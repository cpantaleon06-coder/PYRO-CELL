"""Exporta las plantas PyroCell (200, 400, 800 m2) a GLB para el visor web del sitio.
Solo volumen, simplificado y agrupado por area publica: sin tuberias, instrumentos, rotulos,
medidas ni nombres internos de equipos. Uso: freecadcmd exportar_web.py  (escribe ../web/public/plantas/)."""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["PYROCELL_SOLO_IMPORTAR"] = "1"
import planta_pyrocell as pp
import MeshPart

AREA = {"A": "recepcion", "S": "secado", "R": "secado", "PACA": "secado", "X": "extraccion", "F": "extraccion",
        "L": "laboratorio", "P": "pirolisis", "D": "digestores", "V": "energia", "W": "energia",
        "EDIF": "edificio", "SERV": "edificio", "EXT": "exterior",
        "LAV": "lavado", "PV": "solar", "VERDE": "jardin"}
FUERA = ("TUB", "AUT", "PERS")                           # no se publican (personas: solo peso)
CASCARA = ("Muro exterior", "Ventana", "Rejilla", "Losa de azotea", "Pretil", "Parapeto")
TOL, ANG = 120.0, 0.7                                    # mm y rad: teselado grueso a proposito
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web", "public", "plantas")


def nivel(capa):
    if capa in ("bajo", "exterior"):
        return 0
    if capa == "alto":
        return 1
    if capa.startswith("piso"):
        return int(capa[4:])
    return -1                                            # techo, muros, estructura: no se filtra por piso


def mallas(pl):
    """{(area, color, transp, cascara, nivel): triangulos planos en metros, Y arriba}"""
    out = {}
    for k, nombre, sh, col, transp, capa, cat in pl.web:
        if k in FUERA or cat in ("instr", "tuberia", "ducto"):
            continue
        area = AREA.get(k, "edificio")
        cas = capa == "techo" or (area == "edificio" and nombre.startswith(CASCARA))   # techo solar y verde se ocultan con la cascara
        key = (area, tuple(round(c, 3) for c in col[:3]), int(transp), cas, nivel(capa))
        me = MeshPart.meshFromShape(Shape=sh, LinearDeflection=TOL, AngularDeflection=ANG, Relative=False)
        pts, tris = me.Topology
        P = [(p.x / 1000, p.z / 1000, -p.y / 1000) for p in pts]
        out.setdefault(key, []).extend(P[i] for t in tris for i in t)
    return out


def glb(meshes, path):
    """GLB minimo: un nodo por malla, triangulos sin indices y normales planas."""
    bin_, views, accs, mats, nodes, gmeshes = bytearray(), [], [], [], [], []
    for n, ((area, col, transp, cas, lvl), V) in enumerate(sorted(meshes.items(), key=lambda kv: kv[0][0])):
        N = []
        for i in range(0, len(V), 3):
            a, b, c = V[i], V[i + 1], V[i + 2]
            u = [b[j] - a[j] for j in range(3)]
            w = [c[j] - a[j] for j in range(3)]
            nx, ny, nz = u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]
            m = (nx * nx + ny * ny + nz * nz) ** 0.5 or 1.0
            N += [(nx / m, ny / m, nz / m)] * 3
        for data, kind in ((V, "POSITION"), (N, "NORMAL")):
            off = len(bin_)
            bin_ += b"".join(struct.pack("<3f", *p) for p in data)
            views.append({"buffer": 0, "byteOffset": off, "byteLength": len(bin_) - off})
            acc = {"bufferView": len(views) - 1, "componentType": 5126, "count": len(data), "type": "VEC3"}
            if kind == "POSITION":
                acc["min"] = [min(p[j] for p in data) for j in range(3)]
                acc["max"] = [max(p[j] for p in data) for j in range(3)]
            accs.append(acc)
        alpha = 1.0 - transp / 100.0
        mats.append({"pbrMetallicRoughness": {"baseColorFactor": [*col, alpha], "metallicFactor": 0.0, "roughnessFactor": 0.85},
                     **({"alphaMode": "BLEND"} if alpha < 1 else {}), "doubleSided": True})
        gmeshes.append({"primitives": [{"attributes": {"POSITION": len(accs) - 2, "NORMAL": len(accs) - 1}, "material": n}]})
        nodes.append({"mesh": n, "name": area, "extras": {"area": area, "shell": cas, "level": lvl}})
    doc = {"asset": {"version": "2.0", "generator": "PyroCell"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
           "nodes": nodes, "meshes": gmeshes, "materials": mats, "accessors": accs, "bufferViews": views,
           "buffers": [{"byteLength": len(bin_)}]}
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    bin_ += b"\0" * (-len(bin_) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(bin_), 0x004E4942) + bytes(bin_))


def todo(vars=(200, 400, 800)):
  os.makedirs(OUT, exist_ok=True)
  for var in vars:
    pl = pp.Planta(var)
    pl.construir()
    m = mallas(pl)
    p = os.path.join(OUT, "pyrocell_%d.glb" % var)
    glb(m, p)
    print("GLB %d: %d mallas, %.0f kB" % (var, len(m), os.path.getsize(p) / 1024))
    for a in sorted({k[0] for k in m}):
        print("   %-12s %7d triangulos" % (a, sum(len(v) for k, v in m.items() if k[0] == a) // 3))


# Planta de biogas independiente (cad/biogas): se lee del .FCStd ya guardado, porque planta_biogas.py
# reconstruye y guarda al importarse. Grupos del modelo -> areas publicas del visor.
AREA_BIOGAS = {"sitio": "exterior", "acceso": "exterior", "recepcion": "recepcion", "ensilado": "ensilado",
               "digestion": "digestores", "gas": "energia", "digestato": "digestato"}
COLOR_BIOGAS = (("cubierta", (0.30, 0.45, 0.30)), ("Nave", (0.92, 0.90, 0.86)), ("Oficinas", (0.92, 0.90, 0.86)),
                ("Caseta", (0.92, 0.90, 0.86)), ("lona", (0.55, 0.45, 0.15)), ("sargazo", (0.55, 0.45, 0.15)),
                ("Motor", (0.20, 0.45, 0.30)), ("Antorcha", (0.80, 0.10, 0.10)), ("Camion", (0.80, 0.10, 0.10)),
                ("Torta", (0.35, 0.28, 0.20)), ("torta", (0.35, 0.28, 0.20)), ("Laguna", (0.35, 0.60, 0.85)),
                ("agua", (0.35, 0.60, 0.85)), ("Estacionamiento", (0.45, 0.45, 0.45)), ("Bascula", (0.45, 0.45, 0.45)),
                ("Calle", (0.45, 0.45, 0.45)), ("Patio", (0.45, 0.45, 0.45)), ("Terreno", (0.62, 0.72, 0.50)),
                ("Cerca", (0.55, 0.57, 0.60)), ("Desulfuracion", (0.55, 0.57, 0.60)), ("Enfriador", (0.55, 0.57, 0.60)),
                ("Transformador", (0.55, 0.57, 0.60)), ("Prensa", (0.55, 0.57, 0.60)))


def biogas():
    import FreeCAD as App
    doc = App.openDocument(os.path.join(os.path.dirname(os.path.abspath(__file__)), "biogas", "PyroCell_biogas_100td.FCStd"))
    out = {}
    for g in doc.Objects:
        if g.TypeId != "App::DocumentObjectGroup" or g.Label not in AREA_BIOGAS:
            continue
        for o in g.Group:
            if o.Label.startswith(("Tuberia", "Agua caliente")) or not hasattr(o, "Shape"):
                continue
            col = next((c for k, c in COLOR_BIOGAS if k in o.Label), (0.78, 0.78, 0.75))
            nave = o.Label.startswith("Nave")
            key = (AREA_BIOGAS[g.Label], col, 35 if nave else 0, nave, 0)
            me = MeshPart.meshFromShape(Shape=o.Shape, LinearDeflection=TOL, AngularDeflection=ANG, Relative=False)
            pts, tris = me.Topology
            P = [(p.x / 1000, p.z / 1000, -p.y / 1000) for p in pts]
            out.setdefault(key, []).extend(P[i] for t in tris for i in t)
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, "pyrocell_biogas.glb")
    glb(out, p)
    print("GLB biogas: %d mallas, %.0f kB" % (len(out), os.path.getsize(p) / 1024))


QUE = os.environ.get("EXPORTAR_WEB", "todo")              # todo | lineas | biogas
if not os.environ.get("EXPORTAR_WEB_PRUEBA"):
    if QUE in ("todo", "lineas"):
        todo()
    if QUE in ("todo", "biogas"):
        biogas()
