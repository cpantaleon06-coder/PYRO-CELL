# -*- coding: utf-8 -*-
"""Modelo 3D de la planta PyroCell en FreeCAD: linea modular con dos opciones, 200 y 400 m2 construidos.

Version 4 (linea modular, 2026-12-15, decision de Carlo): la opcion de 400 m2 es la de 200 m2
(modulo 1, 10 x 10 m, 2 pisos, identico) mas un modulo 2 igual de 10 x 10 m pegado al este.
El modulo 1 tiene todo el proceso, escalera, montacargas, sala caliente y control; el modulo 2
agrega carros de secado (S y R) en el piso alto y almacen de pacas y sanitario en planta baja.
La maquinaria es la misma en las dos opciones, dimensionada para 2.0 t/d (S); en 200 m2 la
limita el secadero. Version 3 (dos disenos separados) guardada en v3_2026-12-12/.

Base: ADR-001 rev. 2 (nodos A S L X R F D P W), PDF "hallazgos y diseno de planta"
(dic 2026) y EDB v1 (200/400 m2 = superficie construida total; caldera de vapor con
motor de contrapresion cuyo escape calienta el secado).

Version 3 (arquitectura): accesos, circulacion, escalera en U, montacargas, salidas de
emergencia, sanitarios, oficina/control, cuarto electrico, ventilacion, estructura,
tuberias por fluido, charolas, PLC/CCM/HMI, sensores y puestos de trabajo.

Etiquetas: V verificado, E estimado, S supuesto, P pendiente. Todas las medidas de equipo
y de arquitectura son S (no hay cotizaciones ni proyecto ejecutivo). El objeto
"Supuestos" dentro de cada .FCStd lista lo supuesto, las revisiones y el balance.

Uso:
  freecad planta_pyrocell.py                 -> .FCStd + capturas (con PYROCELL_SALIR=1 cierra)
  freecadcmd planta_pyrocell.py              -> solo .FCStd y revisiones
  PYROCELL_VARIANTE=200|400                  -> una sola variante
"""
import json
import math
import os

import FreeCAD as App
import Part

OUT = os.path.dirname(os.path.abspath(__file__))
GUI = App.GuiUp
if GUI:
    import FreeCADGui as Gui

# ---------------- Proceso (E, ADR-001 / PDF / EDB v1) ----------------
# Agua por t fresca del flowsheet del modelo Python (pyrocell.line.water_per_t, ruta B, valores centrales),
# para que el reparto S/R de carros del plano sea el mismo que usa el modelo (antes 479.0 / 194.9).
AGUA_TORTA_A_PACA = 467.76  # kg por t fresca, torta -> paca (vap_S)
AGUA_RESIDUO = 259.80       # kg por t fresca, residuo -> paca (vap_R)
TASA = 3.0                  # kg agua/m2/d, caso base conservador (S, Parameter Register v1, 2026-12-13)
TASA_SENS = 5.0             # sensibilidad: aire forzado + calor de vapor (S, EDB-07)

# ---------------- Arquitectura (S) ----------------
H_PB = 3.8                  # altura libre de planta baja a lecho bajo de losa
LOSA = 0.25
Z1 = H_PB + LOSA            # nivel de piso alto = 4.05
H_PA = 3.5
ZT = Z1 + H_PA              # lecho bajo de azotea = 7.55
PRETIL = 0.9
E_MURO = 0.2
PERALTE_VIGA = 0.45
RACK = (2.0, 1.0, 2.2)      # carro de bandejas: largo, fondo, alto
NIVELES = 10
CAMA = RACK[0] * RACK[1] * NIVELES   # 20 m2 de cama por carro
ESC_N = 23                  # contrahuellas de 4.05/23 = 0.176 m
ESC_T = 0.28                # huella
ESC_A = 1.2                 # ancho de tramo


def zp(piso):
    """Nivel de piso terminado: PB 0, PA Z1; los pisos 2.. (solo la opcion vertical) suben de H_PA + LOSA en H_PA + LOSA."""
    return 0.0 if piso == 0 else Z1 + (piso - 1) * (H_PA + LOSA)


def capa_piso(piso, base=""):
    return {0: base + "bajo", 1: base + "alto"}.get(piso, base + "piso%d" % piso)

T_LINEA = 2.0               # t/d frescas: maquinaria de la linea, igual en las dos opciones (S; decision de Carlo 2026-12-13)
VARIANTES = {   # opcion: numero de modulos de 10 x 10 m
    200: dict(W=10.0, D=10.0, T_dis=T_LINEA, modulos=1, cols=(0.1, 5.0, 9.9)),
    400: dict(W=20.0, D=10.0, T_dis=T_LINEA, modulos=2, cols=(0.1, 5.0, 10.0, 15.0, 19.9)),
    # Ruta B a 5 t/d (Carlo 2026-12-18, tras docs/plan-maestro/rentabilidad-v0.md): modulo 1 + 4 modulos de secado.
    # 5 t/d x 727.6 kg/t = 3,638 kg agua/d -> 1,213 m2 de cama a 3 kg/m2/d -> 61 carros; 9 + 16 x 4 = 73 caben (E).
    1000: dict(W=50.0, D=10.0, T_dis=5.0, modulos=5, cols=(0.1,) + tuple(5.0 * i for i in range(1, 10)) + (49.9,)),
    # Ruta B a 5 t/d hacia arriba (Carlo 2026-12-18, kaizen): la nave de 400 m2 (20 x 10 m) con 2 pisos de secado mas.
    # PB + PA = opcion de 400 m2 sin cambios; pisos 2 y 3 identicos, solo secado. 4 niveles x 200 m2 = 800 m2.
    800: dict(W=20.0, D=10.0, T_dis=5.0, modulos=2, pisos=3, cols=(0.1, 5.0, 10.0, 15.0, 19.9)),
}
OUT_V4 = os.path.join(OUT, "v4_linea")

COLOR = {
    "A": (0.20, 0.50, 0.80), "S": (0.95, 0.75, 0.20), "R": (0.95, 0.55, 0.10),
    "L": (0.60, 0.40, 0.80), "X": (0.25, 0.65, 0.45), "F": (0.85, 0.40, 0.60),
    "D": (0.45, 0.60, 0.30), "P": (0.75, 0.25, 0.20), "W": (0.30, 0.70, 0.85),
    "V": (0.55, 0.55, 0.60), "EDIF": (0.92, 0.90, 0.86), "PACA": (0.70, 0.55, 0.35),
    "AUT": (0.95, 0.45, 0.05), "TUB": (0.5, 0.5, 0.5), "SERV": (0.85, 0.85, 0.88),
    "PERS": (0.15, 0.35, 0.70), "EXT": (0.6, 0.6, 0.6),
    "LAV": (0.25, 0.60, 0.85), "PV": (0.10, 0.17, 0.32), "VERDE": (0.36, 0.56, 0.26),
}
C = dict(
    acero=(0.55, 0.57, 0.60), inox=(0.80, 0.82, 0.84), motor=(0.15, 0.30, 0.55),
    negro=(0.15, 0.15, 0.15), concreto=(0.78, 0.78, 0.75), muro=(0.95, 0.95, 0.93),
    fuego=(0.88, 0.80, 0.78), vidrio=(0.60, 0.80, 0.95), piel=(0.85, 0.68, 0.52),
    casco=(1.0, 0.85, 0.10), blanco=(0.96, 0.96, 0.96), tablero=(0.85, 0.86, 0.80),
    banda=(0.20, 0.20, 0.22), mesa=(0.75, 0.75, 0.72), sargazo=(0.55, 0.45, 0.15),
    bolsa=(0.92, 0.92, 0.85), camion=(0.85, 0.20, 0.15), asfalto=(0.45, 0.45, 0.45),
    membrana=(0.30, 0.45, 0.30), rojo=(0.80, 0.10, 0.10),
    marco=(0.17, 0.18, 0.20), panel=(0.10, 0.17, 0.32), pasto=(0.36, 0.56, 0.26),
    arbusto=(0.20, 0.42, 0.20), tierra=(0.35, 0.27, 0.20),
)
# Colores de tuberia segun NOM-026-STPS (S, verificar): verde = agua y licores,
# amarillo/naranja = vapor, biogas y gas de pirolisis.
FLUIDO = {
    "agua": (0.15, 0.65, 0.25), "condensado": (0.45, 0.80, 0.45), "licor": (0.10, 0.45, 0.20),
    "vapor": (0.95, 0.80, 0.10), "escape": (0.95, 0.70, 0.30), "biogas": (0.95, 0.60, 0.00),
    "gas_pir": (0.90, 0.45, 0.10), "humos": (0.35, 0.35, 0.35),
}
NOMBRE = {
    "A": "A Acopio, lavado y prensa", "S": "S Secado de biomasa", "R": "R Secado de residuo",
    "L": "L Laboratorio / arsenico", "X": "X Extraccion alginato y fucoidano",
    "F": "F Pelicula de alginato", "D": "D Digestion anaerobia (exterior)",
    "P": "P Pirolisis lenta", "W": "W Recuperacion de agua",
    "V": "V Caldera de vapor + motor de contrapresion", "EDIF": "Edificio y estructura",
    "PACA": "Almacen de pacas", "AUT": "Automatizacion e instrumentos", "TUB": "Tuberias y charolas",
    "SERV": "Servicios: sanitarios, oficina, control", "PERS": "Puestos de trabajo (personas)",
    "EXT": "Exterior: patio, camion, escalera de emergencia",
    "LAV": "Zona de lavado", "PV": "Techo solar", "VERDE": "Techo verde y balcones jardin",
}

M = 1000.0  # el script trabaja en metros; FreeCAD guarda en mm


# ---------------- Primitivas en metros ----------------
def V(x, y, z):
    return App.Vector(x * M, y * M, z * M)


def caja(x, y, z, l, w, h):
    return Part.makeBox(l * M, w * M, h * M, V(x, y, z))


def cajab(x0, y0, x1, y1, z0, z1):
    return caja(x0, y0, z0, x1 - x0, y1 - y0, z1 - z0)


def cil(x, y, z, r, h, eje=(0, 0, 1)):
    return Part.makeCylinder(r * M, h * M, V(x, y, z), App.Vector(*eje))


def cono(x, y, z, r1, r2, h, eje=(0, 0, 1)):
    return Part.makeCone(r1 * M, r2 * M, h * M, V(x, y, z), App.Vector(*eje))


def esfera(x, y, z, r):
    return Part.makeSphere(r * M, V(x, y, z))


def barra(p1, p2, r):
    """Cilindro entre dos puntos (m)."""
    a, b = V(*p1), V(*p2)
    d = b - a
    return Part.makeCylinder(r * M, d.Length, a, d)


def tolva_sh(cx, cy, z, abajo, arriba, h):
    """Tronco de piramide: rectangulo abajo (a, b) a rectangulo arriba (a, b)."""
    def rect(zz, a, b):
        p = [V(cx - a / 2, cy - b / 2, zz), V(cx + a / 2, cy - b / 2, zz),
             V(cx + a / 2, cy + b / 2, zz), V(cx - a / 2, cy + b / 2, zz)]
        return Part.makePolygon(p + [p[0]])
    return Part.makeLoft([rect(z, *abajo), rect(z + h, *arriba)], True)


def casquete(cx, cy, z, r, arriba=True):
    """Cabeza toriesferica aproximada: casquete de esfera R = 2r."""
    R = 2 * r
    h = R - math.sqrt(R * R - r * r)
    if arriba:
        return esfera(cx, cy, z - (R - h), R).common(cil(cx, cy, z, r, h))
    return esfera(cx, cy, z + (R - h), R).common(cil(cx, cy, z - h, r, h))


def girar(sh, cx, cy, ang):
    sh = sh.copy()
    sh.rotate(V(cx, cy, 0), App.Vector(0, 0, 1), ang)
    return sh


def comp(lista):
    return Part.makeCompound(lista)


class Planta:
    def __init__(s, v):
        p = VARIANTES[v]
        s.v, s.W, s.D, s.T_dis, s.cols, s.modulos = v, p["W"], p["D"], p["T_dis"], p["cols"], p["modulos"]
        s.pisos = p.get("pisos", 1)              # pisos sobre la PB
        s.ZTOP = zp(s.pisos) + H_PA              # lecho bajo de la azotea (= ZT con 1 piso)
        s.bajante = None                         # (x0, y0, x1, y1) de la bajante de pacas, solo opcion vertical
        s.T = s.T_dis
        s.doc = App.newDocument("PyroCell_%d" % v)
        s.grupos, s.items, s.arq, s.libres, s.capas = {}, {}, [], [], {}
        s.instr, s.puestos, s.tubos, s.notas_arq = [], [], [], []
        s.web = []                               # (grupo, nombre, forma, color, transp, capa, cat) para el visor web

    # ---------------- Infraestructura del documento ----------------
    def grupo(s, k):
        if k not in s.grupos:
            g = s.doc.addObject("App::DocumentObjectGroup", "Grupo_" + k)
            g.Label = NOMBRE.get(k, k)
            s.grupos[k] = g
        return s.grupos[k]

    def add(s, k, nombre, shape, color=None, piso=0, cat="equipo", item=None, ext=False,
            transp=0, capa=None):
        """cat: equipo/mueble/persona (se revisan choques); arq, pared, instr, tuberia,
        ducto y visual no se revisan entre si."""
        o = s.doc.addObject("Part::Feature", "o")
        o.Shape = shape
        o.Label = nombre
        s.grupo(k).addObject(o)
        if GUI:
            o.ViewObject.ShapeColor = color or COLOR.get(k, (0.7, 0.7, 0.7))
            o.ViewObject.Transparency = transp
        capa = capa or ("exterior" if ext else capa_piso(piso))
        s.capas.setdefault(capa, []).append(o)
        s.web.append((k, nombre, shape, color or COLOR.get(k, (0.7, 0.7, 0.7)), transp, capa, cat))
        if cat in ("equipo", "mueble", "persona"):
            it = s.items.setdefault(item or nombre, dict(sh=[], piso=piso, cat=cat, ext=ext))
            it["sh"].append(shape)
        return o

    def arqadd(s, nombre, shape, color=None, capa="bajo", pisos=(0, 1), transp=0, revisar=True, k="EDIF"):
        o = s.add(k, nombre, shape, color or C["muro"], cat="arq", capa=capa, transp=transp)
        if revisar:
            s.arq.append((nombre, set(pisos), shape))
        return o

    def libre(s, nombre, piso, x0, y0, x1, y1):
        z0 = zp(piso)
        s.libres.append((nombre, piso, cajab(x0, y0, x1, y1, z0 + 0.05, z0 + 2.0)))

    def rotulo(s, k, texto, x, y, z, piso=0, size=0.22):
        if not GUI:
            return
        import Draft
        t = Draft.make_text([texto], App.Placement(V(x, y, z), App.Rotation()))
        t.Label = "Rotulo " + texto
        t.ViewObject.FontSize = size * M
        t.ViewObject.TextColor = (0.05, 0.05, 0.05)
        s.grupo(k).addObject(t)
        s.capas.setdefault(capa_piso(piso, "rotulos_"), []).append(t)

    def sensor(s, tag, desc, x, y, z, piso=0):
        sh = comp([cil(x, y, z, 0.03, 0.12), caja(x - 0.045, y - 0.045, z + 0.12, 0.09, 0.09, 0.08)])
        s.add("AUT", tag, sh, C["rojo"] if tag.startswith(("AT-9", "XS")) else COLOR["AUT"], piso=piso, cat="instr")
        s.instr.append("%s  %s" % (tag, desc))

    def botonera(s, tag, x, y, piso=0):
        z = zp(piso)
        sh = comp([cil(x, y, z, 0.04, 1.1), caja(x - 0.12, y - 0.08, z + 1.1, 0.24, 0.16, 0.3)])
        s.add("AUT", tag, sh, (0.85, 0.85, 0.2), piso=piso, cat="instr")
        s.instr.append("%s  estacion local de botones con paro de emergencia" % tag)

    def tubo(s, nombre, pts, r, fluido, capa=None):
        partes = [barra(a, b, r) for a, b in zip(pts, pts[1:]) if math.dist(a, b) > 1e-6]
        partes += [esfera(p[0], p[1], p[2], r * 1.15) for p in pts[1:-1]]
        alto = min(p[2] for p in pts) >= Z1 - 0.01
        s.add("TUB", nombre, comp(partes), FLUIDO[fluido], cat="tuberia",
              capa=capa or ("alto" if alto else "bajo"))
        s.tubos.append("%s (%s, DN ~%d mm)" % (nombre, fluido, round(2 * r * 1000 / 5) * 5))

    def charola(s, nombre, pts, piso=0):
        partes = []
        for a, b in zip(pts, pts[1:]):
            x0, x1 = sorted((a[0], b[0]))
            y0, y1 = sorted((a[1], b[1]))
            z0, z1 = sorted((a[2], b[2]))
            partes.append(cajab(x0 - 0.15, y0 - 0.15, x1 + 0.15, y1 + 0.15, z0 - 0.05, z1 + 0.05))
        s.add("TUB", nombre, comp(partes), (0.70, 0.70, 0.72), cat="tuberia", capa=capa_piso(piso))

    def persona(s, rol, x, y, ang=0, piso=0):
        z = zp(piso)
        ropa = comp([cil(-0.1, 0, z, 0.07, 0.85), cil(0.1, 0, z, 0.07, 0.85),
                     caja(-0.2, -0.12, z + 0.85, 0.4, 0.24, 0.6),
                     barra((-0.26, 0, z + 1.42), (-0.26, 0.05, z + 0.9), 0.05),
                     barra((0.26, 0, z + 1.42), (0.26, 0.05, z + 0.9), 0.05)])
        cab = comp([cil(0, 0, z + 1.45, 0.05, 0.08), esfera(0, 0, z + 1.63, 0.11)])
        casco = esfera(0, 0, z + 1.68, 0.125).common(cil(0, 0, z + 1.68, 0.14, 0.15))
        for nom, sh, col in (("ropa", ropa, COLOR["PERS"]), ("cabeza", cab, C["piel"]), ("casco", casco, C["casco"])):
            sh = girar(sh, 0, 0, ang)
            sh.translate(V(x, y, 0))
            s.add("PERS", "Puesto %s (%s)" % (rol, nom), sh, col, piso=piso, cat="persona", item="Puesto " + rol)
        s.puestos.append(rol)

    # ---------------- Edificio ----------------
    def edificio(s, huecos, ventanas, rejillas, extractores):
        W, D, e = s.W, s.D, E_MURO
        H = s.ZTOP + LOSA + PRETIL
        pan = {"S": cajab(0, 0, W, e, 0, H), "N": cajab(0, D - e, W, D, 0, H),
               "W": cajab(0, e, e, D - e, 0, H), "E": cajab(W - e, e, W, D - e, 0, H)}

        def hueco(cara, a0, a1, z0, z1):
            if cara in "SN":
                y = 0 if cara == "S" else D - e
                return cajab(a0, y - 0.05, a1, y + e + 0.05, z0, z1)
            x = 0 if cara == "W" else W - e
            return cajab(x - 0.05, a0, x + e + 0.05, a1, z0, z1)

        def disco(cara, a, z, r):
            if cara in "SN":
                y = (0 if cara == "S" else D - e) - 0.05
                return cil(a, y, z, r, e + 0.1, (0, 1, 0))
            x = (0 if cara == "W" else W - e) - 0.05
            return cil(x, a, z, r, e + 0.1, (1, 0, 0))

        for h in huecos + ventanas + rejillas:
            pan[h[0]] = pan[h[0]].cut(hueco(*h[:5]))
        for cara, a, z in extractores:
            pan[cara] = pan[cara].cut(disco(cara, a, z, 0.36))
        s.aberturas = huecos + ventanas + rejillas
        s.muros = {}
        for cara, sh in pan.items():
            s.muros[cara] = (s.arqadd("Muro exterior " + cara, sh, capa="muros"), len(s.arq) - 1, len(s.web) - 1)
        for cara, a0, a1, z0, z1 in ventanas:
            if cara in "SN":
                y = 0.08 if cara == "S" else D - 0.12
                g = cajab(a0, y, a1, y + 0.04, z0, z1)
            else:
                x = 0.08 if cara == "W" else W - 0.12
                g = cajab(x, a0, x + 0.04, a1, z0, z1)
            s.arqadd("Ventana", g, C["vidrio"], capa="muros", transp=55, revisar=False)
        for cara, a0, a1, z0, z1 in rejillas:
            lamas = []
            n = max(2, int((z1 - z0) / 0.12))
            for i in range(n):
                zz = z0 + (i + 0.5) * (z1 - z0) / n
                if cara in "SN":
                    y = 0.05 if cara == "S" else D - 0.15
                    lamas.append(cajab(a0, y, a1, y + 0.1, zz - 0.01, zz + 0.01))
                else:
                    x = 0.05 if cara == "W" else W - 0.15
                    lamas.append(cajab(x, a0, x + 0.1, a1, zz - 0.01, zz + 0.01))
            s.arqadd("Rejilla de ventilacion", comp(lamas), C["acero"], capa="muros", revisar=False)
        for cara, a, z in extractores:
            if cara in "SN":
                y = 0.0 if cara == "S" else D - E_MURO
                aro = cil(a, y, z, 0.42, E_MURO, (0, 1, 0)).cut(cil(a, y - 0.1, z, 0.36, 0.5, (0, 1, 0)))
                hub = cil(a, y + 0.05, z, 0.12, 0.15, (0, 1, 0))
                asp = comp([cajab(a - 0.34, y + 0.08, a + 0.34, y + 0.1, z - 0.05, z + 0.05),
                            cajab(a - 0.05, y + 0.08, a + 0.05, y + 0.1, z - 0.34, z + 0.34)])
            else:
                x = 0.0 if cara == "W" else W - E_MURO
                aro = cil(x, a, z, 0.42, E_MURO, (1, 0, 0)).cut(cil(x - 0.1, a, z, 0.36, 0.5, (1, 0, 0)))
                hub = cil(x + 0.05, a, z, 0.12, 0.15, (1, 0, 0))
                asp = comp([cajab(x + 0.08, a - 0.34, x + 0.1, a + 0.34, z - 0.05, z + 0.05),
                            cajab(x + 0.08, a - 0.05, x + 0.1, a + 0.05, z - 0.34, z + 0.34)])
            s.add("V", "Extractor de pared %s %.1f" % (cara, a), comp([aro, hub, asp]), C["acero"],
                  piso=max(k for k in range(s.pisos + 1) if zp(k) <= z), cat="pared")

        # losas, estructura y azotea
        s.arqadd("Losa de piso PB", cajab(0, 0, W, D, -0.15, 0), C["concreto"], capa="exterior", pisos=(0,))
        hueco_esc = cajab(s.esc[0], s.esc[1], s.esc[0] + 4.0, s.esc[1] + 2.5, H_PB - 0.1, Z1 + 0.1)
        hueco_mc = cajab(*s.mc, H_PB - 0.1, Z1 + 0.1)
        def hueco_baj(z0, z1):
            return cajab(*s.bajante, z0 - 0.1, z1 + 0.1) if s.bajante else None
        losa = cajab(0, 0, W, D, H_PB, Z1).cut(hueco_esc).cut(hueco_mc)
        if s.bajante:
            losa = losa.cut(hueco_baj(H_PB, Z1))
        s.arqadd("Losa de entrepiso (losacero)", losa, C["concreto"], capa="losa_alta", pisos=(0, 1))
        for k in range(2, s.pisos + 1):          # entrepisos de los pisos de secado (opcion vertical)
            z = zp(k) - LOSA
            lk = cajab(0, 0, W, D, z, zp(k)).cut(cajab(s.esc[0], s.esc[1], s.esc[0] + 4.0, s.esc[1] + 2.5, z - 0.1, zp(k) + 0.1))
            lk = lk.cut(cajab(*s.mc, z - 0.1, zp(k) + 0.1)).cut(hueco_baj(z, zp(k)))
            s.arqadd("Losa de entrepiso piso %d" % k, lk, C["concreto"], capa="losa_n%d" % k, pisos=(k - 1, k))
        azotea = cajab(0, 0, W, D, s.ZTOP, s.ZTOP + LOSA).cut(cajab(*s.mc, s.ZTOP - 0.1, s.ZTOP + LOSA + 0.1))
        s.arqadd("Losa de azotea", azotea, C["concreto"], capa="techo", pisos=(s.pisos,))
        for i, x in enumerate(s.cols):
            for y in (0.1, D - 0.1) + ((D / 2,) if x in (s.cols[0], s.cols[-1]) else ()):
                s.arqadd("Columna", cajab(x - 0.15, y - 0.15, x + 0.15, y + 0.15, 0, s.ZTOP + LOSA), C["concreto"], capa="muros")
            if 0 < i < len(s.cols) - 1:   # vigas de acero de 10 m de claro bajo cada losa
                for z, capa, pis in ((H_PB, "vigas_pb", (0,)), (ZT, "vigas_pa", (1,))) + tuple(
                        (zp(k) + H_PA, "vigas_n%d" % k, (k,)) for k in range(2, s.pisos + 1)):
                    vg = cajab(x - 0.1, E_MURO, x + 0.1, D - E_MURO, z - PERALTE_VIGA, z)
                    vg = vg.cut(cajab(s.mc[0] - 0.05, s.mc[1] - 0.05, s.mc[2] + 0.05, s.mc[3] + 0.05, 0, 99))
                    s.arqadd("Viga IPR", vg, C["acero"], capa=capa, pisos=pis)
        for i in range(int(s.W // 5)):
            x, y = 2.5 + 5 * i, s.D * 0.5
            zr = s.ZTOP + LOSA
            s.add("V", "Ventilador eolico", comp([cil(x, y, zr, 0.18, 0.4), cil(x, y, zr + 0.4, 0.3, 0.25),
                                                  esfera(x, y, zr + 0.65, 0.3)]), C["inox"], cat="visual", capa="techo")

    # ---------------- Fachada moderna, techo solar y verde, lavado ----------------
    def zona_lavado(s):
        """Lavado exterior frente a la fachada sur: desarenador y tanque de agua de lavado recirculada.
        El agua de lluvia del techo baja al tanque (kaizen: agua dulce sin pozo para quitar la sal)."""
        it = "Zona de lavado exterior"
        s.add("LAV", "Losa de lavado con bordillo", comp([cajab(4.4, -4.6, 9.4, -0.05, -0.01, 0.06),
                                                         cajab(4.4, -4.6, 9.4, -4.45, 0.06, 0.2),
                                                         cajab(4.4, -4.6, 4.55, -0.05, 0.06, 0.2)]),
              C["concreto"], ext=True, cat="visual")
        ds = cajab(4.7, -4.3, 8.7, -3.3, 0, 0.9).cut(cajab(4.8, -4.2, 8.6, -3.4, 0.15, 1.0))
        rej = [cajab(4.8 + 0.2 * i, -4.2, 4.84 + 0.2 * i, -3.4, 0.86, 0.9) for i in range(19)]
        s.add("LAV", "Desarenador de agua de lavado", comp([ds] + rej), C["concreto"], ext=True, item=it)
        s.add("LAV", "Tanque de agua de lavado recirculada", comp([cil(5.5, -1.6, 0.06, 0.85, 2.4), casquete(5.5, -1.6, 2.46, 0.85)]),
              C["inox"], ext=True, item=it)
        s.add("LAV", "Filtro de agua de lavado", comp([cil(6.85, -1.6, 0.06, 0.28, 1.3), cil(6.85, -2.2, 0.06, 0.28, 1.3)]),
              C["inox"], ext=True, item=it)
        zr = s.ZTOP + LOSA + PRETIL
        s.add("LAV", "Bajante de agua de lluvia al tanque", comp([barra((5.5, -0.12, zr - 0.3), (5.5, -0.12, 2.9), 0.06),
                                                                barra((5.5, -0.12, 2.9), (5.5, -1.0, 2.6), 0.06)]),
              C["marco"], ext=True, cat="visual")
        s.notas_arq.append("LAVADO: tina y tambor de lavado dentro (linea A) + desarenador y tanque de agua recirculada afuera, "
                           "con el agua de lluvia del techo (P: dimensionar tanque y purga de sal).")

    def techo(s):
        """Azotea: paneles solares al sur (inclinados 20 grados hacia el sur), pasillo central con ventiladores,
        techo verde extensivo al norte alrededor del cuarto del montacargas."""
        z = s.ZTOP + LOSA
        x0, x1 = 0.5, s.W - 0.5
        for j, y0 in enumerate((0.45, 1.9, 3.35)):
            mods = []
            n = int((x1 - x0) // 1.02)
            for i in range(n):
                xm = x0 + i * 1.02
                m = cajab(xm, y0, xm + 1.0, y0 + 1.1, z + 0.45, z + 0.49)
                m.rotate(V(xm, y0, z + 0.45), App.Vector(1, 0, 0), 20)
                mods.append(m)
            pies = [cajab(x0 + i * 2.04, y, x0 + i * 2.04 + 0.06, y + 0.06, z, z + 0.47 + (0.36 if y > y0 + 0.5 else 0))
                    for i in range(n // 2 + 1) for y in (y0 + 0.05, y0 + 0.95)]
            s.add("PV", "Paneles solares fila %d" % (j + 1), comp(mods), C["panel"], cat="visual", capa="techo")
            s.add("PV", "Soportes de paneles fila %d" % (j + 1), comp(pies), C["acero"], cat="visual", capa="techo")
        mc = cajab(s.mc[0] - 0.3, s.mc[1] - 0.3, s.mc[2] + 0.3, s.mc[3] + 0.3, z - 1, z + 1)
        sus = cajab(0.4, 5.6, s.W - 0.4, s.D - 0.4, z, z + 0.14).cut(mc)
        s.add("VERDE", "Techo verde: sustrato y pasto", sus, C["pasto"], cat="visual", capa="techo")
        arb = []
        for i in range(int((s.W - 1.2) // 1.6) + 1):
            for j, y in enumerate((6.3, 7.7, 9.0)):
                x = 0.9 + i * 1.6 + (0.5 if j % 2 else 0)
                if x > s.W - 0.7 or (s.mc[0] - 0.6 < x < s.mc[2] + 0.6 and y > s.mc[1] - 0.6):
                    continue
                arb.append(esfera(x, y, z + 0.14, 0.32 + 0.08 * ((i + j) % 3)))
        s.add("VERDE", "Techo verde: arbustos nativos", comp(arb), C["arbusto"], cat="visual", capa="techo")
        s.notas_arq.append("TECHO: paneles solares al sur y techo verde al norte (P: calculo estructural por la carga, acceso al techo y "
                           "aporte de los paneles al balance de energia; hoy no entran en el modelo).")

    def balcones(s):
        """Balcones jardin al sur en los pisos de secado (opcion vertical): jardinera al borde, barandal de vidrio,
        puerta de vidrio en el pasillo transversal. Dan sombra a la fachada de abajo."""
        for k in range(2, s.pisos + 1):
            z = zp(k)
            ca = capa_piso(k)
            s.add("VERDE", "Balcon piso %d: losa" % k, cajab(0.6, -1.5, s.W - 0.6, 0, z - 0.2, z), C["concreto"], cat="visual", capa=ca)
            jard = cajab(0.6, -1.5, s.W - 0.6, -1.05, z, z + 0.6).cut(cajab(0.7, -1.42, s.W - 0.7, -1.13, z + 0.1, z + 0.7))
            s.add("VERDE", "Balcon piso %d: jardinera" % k, jard, C["concreto"], cat="visual", capa=ca)
            s.add("VERDE", "Balcon piso %d: tierra" % k, cajab(0.7, -1.42, s.W - 0.7, -1.13, z + 0.1, z + 0.52), C["tierra"], cat="visual", capa=ca)
            pl = [esfera(1.0 + 0.9 * i, -1.27, z + 0.62, 0.26 + 0.06 * (i % 3)) for i in range(int((s.W - 1.6) // 0.9) + 1)]
            s.add("VERDE", "Balcon piso %d: plantas" % k, comp(pl), C["arbusto"], cat="visual", capa=ca)
            vid = comp([cajab(0.6, -1.52, s.W - 0.6, -1.5, z + 0.6, z + 1.1),
                        cajab(0.58, -1.5, 0.6, 0, z, z + 1.1), cajab(s.W - 0.6, -1.5, s.W - 0.58, 0, z, z + 1.1)])
            s.add("VERDE", "Balcon piso %d: barandal de vidrio" % k, vid, C["vidrio"], cat="visual", capa=ca, transp=55)
        s.notas_arq.append("BALCONES JARDIN: pisos 2 a %d al sur, volado de 1.5 m con jardinera (P: estructura del volado y riego)." % s.pisos)

    def ventanas_corridas(s):
        """Fachada moderna: franja de ventana corrida en cada nivel y cara, partida donde el muro ya tiene
        huecos, rejillas o extractores, o donde por dentro hay columna, muro, escalera, montacargas o equipo
        pegado al muro. Vidrio con parteluces de aluminio; parasoles verticales al sur donde no hay balcon."""
        e = E_MURO
        largo = {"S": s.W, "N": s.W, "W": s.D, "E": s.D}
        estorbos = [sh for n, ps, sh in s.arq if not n.startswith("Muro exterior")]
        estorbos += [w[2] for w in s.web if w[6] in ("equipo", "mueble", "pared") and w[5] != "exterior"
                     and not w[1].startswith(("S Carro", "R Carro", "Pacas"))]   # carros y pacas se mueven: no tapan ventana
        cortes = {c: [] for c in "SNWE"}
        for k in range(s.pisos + 1):
            z0, z1 = zp(k) + (1.1 if k == 0 else 0.9), zp(k) + 2.4
            for cara in "SNWE":
                libres = [(0.45, largo[cara] - 0.45)]

                def quita(a0, a1):
                    libres[:] = [t for l0, l1 in libres for t in ((l0, min(l1, a0)), (max(l0, a1), l1)) if t[1] - t[0] > 1e-6]
                for h in s.aberturas:
                    if h[0] == cara and h[3] < z1 + 0.25 and h[4] > z0 - 0.25:
                        quita(h[1] - 0.3, h[2] + 0.3)
                if cara in "SN":
                    y = 0 if cara == "S" else s.D - e - 0.3
                    banda = cajab(0, y, s.W, y + e + 0.3, z0, z1).BoundBox
                else:
                    x = 0 if cara == "W" else s.W - e - 0.3
                    banda = cajab(x, 0, x + e + 0.3, s.D, z0, z1).BoundBox
                for sh in estorbos:
                    bb = sh.BoundBox
                    if bb.intersect(banda):
                        a0, a1 = (bb.XMin, bb.XMax) if cara in "SN" else (bb.YMin, bb.YMax)
                        quita(a0 / M - 0.1, a1 / M + 0.1)
                cortes[cara] += [(a0, a1, z0, z1, k) for a0, a1 in libres if a1 - a0 >= 1.0]
        n = 0
        for cara, lista in cortes.items():
            if not lista:
                continue
            o, ia, iw = s.muros[cara]
            sh = o.Shape
            vid, mar, par = [], [], []
            for a0, a1, z0, z1, k in lista:
                if cara in "SN":
                    y = 0 if cara == "S" else s.D - e
                    sh = sh.cut(cajab(a0, y - 0.05, a1, y + e + 0.05, z0, z1))
                    yg = 0.08 if cara == "S" else s.D - 0.12
                    vid.append(cajab(a0, yg, a1, yg + 0.04, z0, z1))
                    m = max(1, round((a1 - a0) / 1.4))
                    mar += [cajab(a0 + (a1 - a0) * i / m - 0.025, yg - 0.03, a0 + (a1 - a0) * i / m + 0.025, yg + 0.07, z0, z1) for i in range(m + 1)]
                    mar.append(cajab(a0, yg - 0.03, a1, yg + 0.07, z0 - 0.05, z0))
                    if cara == "S" and not (s.pisos > 1 and k >= 2):
                        par += [cajab(a0 + 0.3 + 0.6 * i, -0.45, a0 + 0.35 + 0.6 * i, 0, z0 - 0.1, z1 + 0.1) for i in range(int((a1 - a0 - 0.3) // 0.6) + 1)]
                else:
                    x = 0 if cara == "W" else s.W - e
                    sh = sh.cut(cajab(x - 0.05, a0, x + e + 0.05, a1, z0, z1))
                    xg = 0.08 if cara == "W" else s.W - 0.12
                    vid.append(cajab(xg, a0, xg + 0.04, a1, z0, z1))
                    m = max(1, round((a1 - a0) / 1.4))
                    mar += [cajab(xg - 0.03, a0 + (a1 - a0) * i / m - 0.025, xg + 0.07, a0 + (a1 - a0) * i / m + 0.025, z0, z1) for i in range(m + 1)]
                    mar.append(cajab(xg - 0.03, a0, xg + 0.07, a1, z0 - 0.05, z0))
                n += 1
            o.Shape = sh
            s.arq[ia] = s.arq[ia][:2] + (sh,)
            s.web[iw] = s.web[iw][:2] + (sh,) + s.web[iw][3:]
            s.arqadd("Ventana corrida " + cara, comp(vid), C["vidrio"], capa="muros", transp=55, revisar=False)
            s.arqadd("Ventana corrida: parteluces " + cara, comp(mar), C["marco"], capa="muros", revisar=False)
            if par:
                s.arqadd("Ventana corrida: parasoles", comp(par), C["marco"], capa="muros", revisar=False)
        H = s.ZTOP + LOSA + PRETIL
        rem = comp([cajab(-0.03, -0.03, s.W + 0.03, 0.03, H - 0.3, H + 0.04), cajab(-0.03, s.D - 0.03, s.W + 0.03, s.D + 0.03, H - 0.3, H + 0.04),
                    cajab(-0.03, 0, 0.03, s.D, H - 0.3, H + 0.04), cajab(s.W - 0.03, 0, s.W + 0.03, s.D, H - 0.3, H + 0.04)])
        s.arqadd("Pretil: remate de aluminio", rem, C["marco"], capa="muros", revisar=False)
        s.notas_arq.append("FACHADA: %d tramos de ventana corrida con parteluces de aluminio y parasoles al sur (S: vidrio y ventilacion, verificar)." % n)

    def tabique(s, nombre, x0, y0, x1, y1, piso, puertas=(), fuego=False):
        z0, z1 = (0.0, H_PB) if piso == 0 else (zp(piso), zp(piso) + H_PA)
        sh = cajab(x0, y0, x1, y1, z0, z1)
        for px0, py0, px1, py1 in puertas:
            sh = sh.cut(cajab(px0, py0, px1, py1, z0 - 0.01, z0 + 2.1))
        s.arqadd(nombre, sh, C["fuego"] if fuego else C["muro"], capa=capa_piso(piso), pisos=(piso,))

    def escalera_u(s, z0=0.0, h=Z1, sufijo="", pisos=(0, 1)):
        """Escalera en U de z0 a z0 + h: contrahuellas de ~0.176 m, huella 0.28, tramos de 1.2 m.
        Con h = Z1 son 23 contrahuellas (PB-PA); los pisos de la opcion vertical repiten la misma U encima."""
        x0, y0 = s.esc
        n = int(round(h / 0.176))
        r = h / n
        n1 = (n - 1) // 2
        xa = x0 + 4.28
        xl = xa - n1 * ESC_T
        pasos = []
        for i in range(1, n1 + 1):             # tramo 1, mitad norte, sube hacia el oeste
            pasos.append(cajab(xa - i * ESC_T, y0 + 1.3, xa - (i - 1) * ESC_T, y0 + 2.5, z0 + i * r - 0.18, z0 + i * r))
        zd = z0 + (n1 + 1) * r
        pasos.append(cajab(x0, y0, xl, y0 + 2.5, zd - 0.2, zd))      # descanso
        for j in range(1, n - n1 - 1):         # tramo 2, mitad sur, sube hacia el este
            pasos.append(cajab(xl + (j - 1) * ESC_T, y0, xl + j * ESC_T, y0 + 1.2, zd + j * r - 0.18, zd + j * r))
        s.arqadd("Escalera U (%d x %.1f cm)%s" % (n, r * 100, sufijo), comp(pasos), C["concreto"], capa="escalera", pisos=pisos)
        bar = []
        zt = z0 + h
        for (xa_, xb_, ya_, za_, zb_) in ((xa, xl, y0 + 2.45, z0 + r + 0.9, zd + 0.9),
                                          (xl, x0 + 4.0, y0 + 0.05, zd + 0.9, zt + 0.9),
                                          (xl, xa, y0 + 1.25, zd + 0.9, z0 + r + 0.9)):
            bar.append(barra((xa_, ya_, za_), (xb_, ya_, zb_), 0.025))
        for x in (x0 + 0.2, x0 + 2.0, x0 + 4.0):          # barandal en el borde del hueco en el piso de llegada
            bar.append(cil(x, y0 + 1.27, zt, 0.025, 0.9))
        bar.append(barra((x0 + 0.2, y0 + 1.27, zt + 0.9), (x0 + 4.0, y0 + 1.27, zt + 0.9), 0.025))
        s.arqadd("Barandal escalera" + sufijo, comp(bar), C["acero"], capa="escalera", revisar=False)
        if not sufijo:
            s.notas_arq.append("Escalera en U: %d contrahuellas de %.3f m, huella %.2f m, tramos de %.1f m (S; revisar reglamento municipal)." % (n, r, ESC_T, ESC_A))

    def montacargas(s):
        x0, y0, x1, y1 = s.mc
        t = 0.15
        top = s.ZTOP + LOSA + 2.2
        cubo = cajab(x0, y0, x1, y1, 0, top).cut(cajab(x0 + t, y0 + t, x1 - t, y1 - t, -1, top - 0.2))
        xm = (x0 + x1) / 2
        for z in [zp(k) for k in range(s.pisos + 1)]:
            cubo = cubo.cut(cajab(xm - 0.65, y0 - 0.05, xm + 0.65, y0 + t + 0.05, z, z + 2.2))
        s.arqadd("Montacargas: cubo y cuarto de maquinas", cubo, C["concreto"], capa="montacargas")
        cab = cajab(x0 + 0.25, y0 + 0.25, x1 - 0.25, y1 - 0.25, 0.05, 2.35).cut(
            cajab(x0 + 0.3, y0 + 0.2, x1 - 0.3, y1 - 0.3, 0.1, 2.3))
        s.add("EDIF", "Montacargas: cabina 1,000 kg", cab, C["acero"], cat="visual", capa="bajo", transp=30)
        s.notas_arq.append("Montacargas de carga 1,000 kg, cabina 1.6 x 1.6 m, cubo 2.2 x 2.2 m (S): sube carros de torta y residuo, baja pacas y biochar.")

    def escalera_emergencia(s, x, y, eje, signo):
        """Escalera metalica exterior: descanso a nivel Z1 y tramo recto de 22 escalones."""
        r = Z1 / ESC_N
        p = []
        if eje == "y":
            p.append(cajab(x, y, x + 1.2, y + 1.4, Z1 - 0.15, Z1))
            ys = y + 1.4 if signo > 0 else y
            for j in range(1, 23):
                yy = ys + signo * (j - 1) * ESC_T
                p.append(cajab(x, min(yy, yy + signo * ESC_T), x + 1.2, max(yy, yy + signo * ESC_T), Z1 - j * r - 0.05, Z1 - j * r))
            for k in range(4):
                yy = ys + signo * k * 2.0
                p.append(cil(x + 0.05, yy, 0, 0.05, Z1 - k * 2.0 / ESC_T * r))
                p.append(cil(x + 1.15, yy, 0, 0.05, Z1 - k * 2.0 / ESC_T * r))
            p.append(barra((x + 1.2, ys, Z1 + 0.9), (x + 1.2, ys + signo * 22 * ESC_T, 0.9), 0.025))
        else:
            p.append(cajab(x, y, x + 1.4, y + 1.2, Z1 - 0.15, Z1))
            xs = x if signo < 0 else x + 1.4
            for j in range(1, 23):
                xx = xs + signo * (j - 1) * ESC_T
                p.append(cajab(min(xx, xx + signo * ESC_T), y, max(xx, xx + signo * ESC_T), y + 1.2, Z1 - j * r - 0.05, Z1 - j * r))
            for k in range(4):
                xx = xs + signo * k * 2.0
                p.append(cil(xx, y + 0.05, 0, 0.05, Z1 - k * 2.0 / ESC_T * r))
                p.append(cil(xx, y + 1.15, 0, 0.05, Z1 - k * 2.0 / ESC_T * r))
            p.append(barra((xs, y + 1.2, Z1 + 0.9), (xs + signo * 22 * ESC_T, y + 1.2, 0.9), 0.025))
        s.add("EXT", "Escalera de emergencia exterior (acero)", comp(p), C["acero"], ext=True, cat="visual")

    def torre_emergencia(s, x, y):
        """Escalera de emergencia exterior de la opcion vertical: dos carriles en ida y vuelta pegados a la
        fachada este, descanso en cada nivel frente a la puerta (y a y+1.5) y descanso intermedio al norte."""
        p = []
        xa, xb = (x, x + 1.2), (x + 1.3, x + 2.5)
        niveles = [zp(k) for k in range(s.pisos + 1)]
        for z in niveles[1:]:
            p.append(cajab(x, y, x + 2.5, y + 1.5, z - 0.15, z))
        for zl, zh in zip(niveles, niveles[1:]):
            n = int(round((zh - zl) / 0.176))
            r = (zh - zl) / n
            na = n // 2
            ym = y + 1.5 + na * ESC_T                    # borde sur del descanso intermedio
            zm = zh - na * r
            for j in range(1, na):                       # carril oeste: baja hacia el norte
                yy = y + 1.5 + (j - 1) * ESC_T
                p.append(cajab(xa[0], yy, xa[1], yy + ESC_T, zh - j * r - 0.05, zh - j * r))
            p.append(cajab(x, ym - ESC_T, x + 2.5, ym + 1.2, zm - 0.15, zm))
            for j in range(1, n - na):                   # carril este: baja hacia el sur
                yy = ym - ESC_T - j * ESC_T
                p.append(cajab(xb[0], yy, xb[1], yy + ESC_T, zm - j * r - 0.05, zm - j * r))
        ytop = y + 1.5 + (int(round((niveles[-1] - niveles[-2]) / 0.176)) // 2) * ESC_T + 1.2
        for xx in (x + 0.05, x + 2.45):
            for yy in (y + 0.05, ytop - 0.05):
                p.append(cil(xx, yy, 0, 0.06, niveles[-1] + 1.0))
        s.add("EXT", "Escalera de emergencia exterior (torre de acero)", comp(p), C["acero"], ext=True, cat="visual")
        s.notas_arq.append("Escalera de emergencia exterior en ida y vuelta (torre de acero de 2.5 x %.1f m) con descanso en cada nivel (S: Proteccion Civil, verificar ancho y distancia de recorrido)." % (ytop - y))

    def exterior_comun(s, x):
        W = s.W
        s.add("EXT", "Patio de maniobras", cajab(-1.5, -9.5, W + 1.5, 0, -0.15, -0.01), C["asfalto"], ext=True, cat="visual")
        y = -9.2   # camion de volteo en reversa hacia el porton: cabina lejos, caja junto al edificio
        cam = [cajab(x, y, x + 2.2, y + 7.0, 0.5, 1.0),
               cajab(x + 0.05, y + 2.4, x + 2.15, y + 6.4, 1.0, 2.2).cut(
                   cajab(x + 0.15, y + 2.5, x + 2.05, y + 6.3, 1.1, 2.3))]
        cab = cajab(x + 0.05, y, x + 2.15, y + 2.0, 1.0, 2.6)
        rue = [cil(xx, yy, 0.45, 0.45, 0.3, (1, 0, 0)) for xx in (x - 0.1, x + 2.0) for yy in (y + 0.9, y + 4.6, y + 5.7)]
        s.add("EXT", "Camion de volteo (escala)", comp(cam), C["camion"], ext=True, cat="visual")
        s.add("EXT", "Camion cabina", cab, C["blanco"], ext=True, cat="visual")
        s.add("EXT", "Camion llantas", comp(rue), C["negro"], ext=True, cat="visual")
        s.add("EXT", "Sargazo en caja", cajab(x + 0.15, y + 2.5, x + 2.05, y + 6.3, 1.1, 1.9), C["sargazo"], ext=True, cat="visual")

    def digestores(s):
        """Digestores de concreto al oeste, en fila sobre y; el volumen total sale del modelo
        (pyrocell/scripts/energy_options.py -> v4_linea/energia_planta.json, TRH del registro)."""
        import json
        V = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "v4_linea", "energia_planta.json")))
        V = V.get("M%d" % s.v, V["M800"])["digester_m3"]   # M1000 (5 t/d en horizontal) usa el valor de M800, misma t/d
        n, h = {200: 1, 400: 2, 800: 3}.get(s.v, 1), 6.0          # S: muro de 6 m, como los digestores agricolas de concreto
        r = math.sqrt(V / n / (math.pi * h))
        cx, paso = -2.3 - r, 2 * r + 1.0                              # borde este a 2.3 m del muro: deja pasar los colectores
        ys = [5.0 + paso * (i - (n - 1) / 2) for i in range(n)]
        for i, cy in enumerate(ys):
            s.digestor(cx, cy, r, h, (-1.4, 7.9) if i == 0 else None, i + 1)
        xc, yb = -2.15, [cy + 0.8 for cy in ys]                       # colectores entre los tanques y la antorcha
        s.tubo("Colector de licores a digestores", [(-1.0, 4.6, 0.5), (xc, 4.6, 0.5)] + ([(xc, min(yb), 0.5), (xc, max(yb), 0.5)] if n > 1 else []), 0.04, "licor")
        s.tubo("Colector de biogas de digestores", [(-1.0, 5.65, 3.0), (xc, 5.65, 3.0)] + ([(xc, min(yb), 3.0), (xc, max(yb), 3.0)] if n > 1 else []), 0.035, "biogas")
        for cy in ys:
            xw = cx + math.sqrt(r * r - 0.64) + 0.05
            s.tubo("Alimentacion a digestor", [(xc, cy + 0.8, 0.5), (xw, cy + 0.8, 0.5)], 0.04, "licor")
            s.tubo("Biogas de digestor", [(xw, cy + 0.8, h - 0.3), (xc, cy + 0.8, h - 0.3), (xc, cy + 0.8, 3.0)], 0.035, "biogas")
        s.notas_arq.append("DIGESTION (E): %d digestor%s de concreto de %.0f m3 (%.1f m de diametro, muro de %.0f m), %.0f m3 en total: "
                           "licores de prensa y extraccion con el tiempo de retencion del registro. Al oeste, sin ocupar el patio de maniobras."
                           % (n, "es" if n > 1 else "", V / n, 2 * r, h, V))

    def digestor(s, cx, cy, r, h, antorcha, i=1):
        s.add("D", "D Digestor %d de concreto %.0f m3" % (i, math.pi * r * r * h), cil(cx, cy, 0, r, h), C["concreto"], ext=True)
        domo = esfera(cx, cy, h, r).common(cil(cx, cy, h, r, r))
        s.add("D", "D Gasometro de doble membrana %d" % i, domo, C["membrana"], ext=True, transp=10)
        esc = [cajab(cx + r, cy - 0.3, cx + r + 0.1, cy + 0.3, 0, h + 0.9)] + \
              [cajab(cx + r + 0.1, cy - 0.25, cx + r + 0.35, cy + 0.25, z, z + 0.04) for z in [0.3 * i for i in range(1, int(h / 0.3) + 1)]]
        s.add("D", "D Escalera marina %d" % i, comp(esc), C["acero"], ext=True, cat="visual")
        s.sensor("PT-4%d1" % i, "presion de biogas en gasometro %d" % i, cx + r * 0.7, cy, h + 0.25)
        s.sensor("LT-4%d1" % i, "nivel del digestor %d" % i, cx - r * 0.7, cy, h + 0.25)
        s.sensor("TT-4%d1" % i, "temperatura del digestor %d" % i, cx, cy - r, 1.2)
        if not antorcha:
            return
        ax, ay = antorcha
        s.add("D", "D Antorcha de biogas", comp([cil(ax, ay, 0, 0.3, 0.3), cil(ax, ay, 0.3, 0.08, 4.0), cil(ax, ay, 4.3, 0.15, 0.5)]),
              C["acero"], ext=True)
        s.add("D", "D Filtro de H2S y soplador", comp([cajab(ax - 0.6, ay - 1.6, ax + 0.6, ay - 0.8, 0, 0.15),
                                                     cil(ax - 0.3, ay - 1.2, 0.15, 0.2, 1.2), caja(ax + 0.05, ay - 1.45, 0.15, 0.45, 0.5, 0.4)]),
              C["inox"], ext=True)
        s.sensor("AT-401", "analizador CH4 / H2S de biogas", ax - 0.3, ay - 1.2, 1.4)
        s.sensor("FT-401", "flujo de biogas a quemadores", ax + 0.3, ay - 1.0, 0.6)

    def chimenea(s, nombre, pts, r=0.12):
        partes = [barra(a, b, r) for a, b in zip(pts, pts[1:])] + [esfera(*p, r * 1.1) for p in pts[1:-1]]
        x, y, z = pts[-1]
        partes.append(cil(x, y, z, r * 1.6, 0.3))
        s.add("TUB", nombre, comp(partes), FLUIDO["humos"], cat="ducto", capa="bajo")

    # ---------------- Maquinaria ----------------
    def linea_A(s, x, y, tol, tina, prensa, piso=0):
        """Tolva de recepcion -> tornillo -> tina de lavado -> banda -> prensa de tornillo."""
        it = "A Linea de recepcion y prensa"
        tl, tw = tol
        cx, cy = x + tl / 2, y + tw / 2
        patas = 0.9 if tl < 2.3 else 1.0
        sh = [tolva_sh(cx, cy, patas, (0.35 * tl, 0.35 * tw), (tl, tw), 1.3)]
        sh += [cil(px, py, 0, 0.05, patas + 0.3) for px in (x + 0.1, x + tl - 0.1) for py in (y + 0.1, y + tw - 0.1)]
        sh.append(cajab(x, y, x + tl, y + tw, patas + 1.3, patas + 1.36).cut(cajab(x + 0.06, y + 0.06, x + tl - 0.06, y + tw - 0.06, 0, 9)))
        s.add("A", "A Tolva de recepcion", comp(sh), C["acero"], piso=piso, item=it)
        nl, nw, sep = tina
        ty0 = y + tw + sep
        s.add("A", "A Tornillo transportador", comp([barra((cx, cy, patas - 0.1), (cx, ty0 + 0.4, 1.25), 0.12),
                                                    caja(cx - 0.2, cy - 0.15, patas - 0.45, 0.4, 0.3, 0.3)]),
              C["acero"], piso=piso, item=it)
        tn = cajab(x, ty0, x + nl, ty0 + nw, 0, 1.0).cut(cajab(x + 0.06, ty0 + 0.06, x + nl - 0.06, ty0 + nw - 0.06, 0.08, 1.1))
        s.add("LAV", "Tina de lavado", tn, C["inox"], piso=piso, item=it)
        s.add("LAV", "Tambor de lavado", comp([cil(x + 0.15, ty0 + nw / 2, 0.55, 0.32, nl - 0.3, (1, 0, 0)),
                                              barra((x + 0.1, ty0 + 0.15, 1.2), (x + nl - 0.1, ty0 + 0.15, 1.2), 0.03)]),
              C["acero"], piso=piso, item=it, transp=20)
        s.sensor("FT-101", "flujo de agua de lavado", x + nl - 0.3, ty0 + 0.15, 1.25, piso)
        s.sensor("AT-101", "conductividad / salinidad del agua de lavado", x + 0.3, ty0 + nw - 0.1, 1.0, piso)
        pl, pr, pw = prensa
        py0 = ty0 + nw + 0.4
        pc = py0 + pw / 2
        za = 0.8 + pr + 0.02
        pr_sh = [cajab(x, py0, x + 0.1, py0 + pw, 0, 0.8), cajab(x + pl - 0.1, py0, x + pl, py0 + pw, 0, 0.8),
                 cajab(x, py0, x + pl, py0 + 0.08, 0.68, 0.8), cajab(x, py0 + pw - 0.08, x + pl, py0 + pw, 0.68, 0.8)]
        s.add("A", "A Bastidor de prensa", comp(pr_sh), C["acero"], piso=piso, item=it)
        cuerpo = [cil(x + 0.6, pc, za, pr, pl - 0.9, (1, 0, 0))]
        for i in range(6):
            cuerpo.append(cil(x + 0.6 + i * (pl - 0.95) / 5, pc, za, pr + 0.04, 0.05, (1, 0, 0)))
        s.add("A", "A Prensa de tornillo (criba)", comp(cuerpo), C["inox"], piso=piso, item=it)
        s.add("A", "A Prensa: tolva de alimentacion", tolva_sh(x + 0.9, pc, za + pr - 0.05, (0.35, 0.3), (0.6, pw - 0.05), 0.45),
              C["inox"], piso=piso, item=it)
        s.add("A", "A Prensa: motorreductor", comp([caja(x + 0.25, pc - 0.2, za - 0.2, 0.35, 0.4, 0.42),
                                                  cil(x + 0.02, pc, za, 0.14, 0.25, (1, 0, 0))]), C["motor"], piso=piso, item=it)
        s.add("A", "A Prensa: charola de licor", cajab(x + 0.6, py0 + 0.08, x + pl - 0.3, py0 + pw - 0.08, 0.45, 0.55),
              C["inox"], piso=piso, item=it)
        s.add("A", "A Prensa: descarga de torta", tolva_sh(x + pl - 0.2, pc, 0.6, (0.3, 0.3), (0.3, pw - 0.1), za - 0.6),
              C["inox"], piso=piso, item=it)
        b = cajab(x + 0.75, ty0 + nw - 0.55, x + 1.15, ty0 + nw + 0.55, 0.95, 1.0)
        b.rotate(V(x, ty0 + nw - 0.55, 0.95), App.Vector(1, 0, 0), 38)
        s.add("A", "A Banda inclinada tina-prensa", comp([b, cil(x + 0.95, ty0 + nw + 0.2, 0, 0.04, 1.5)]), C["banda"], piso=piso, item=it)
        s.sensor("ST-101", "velocidad del tornillo de prensa (VFD)", x + 0.4, pc + pw / 2 + 0.05, za + 0.2, piso)
        s.sensor("MT-101", "humedad de la torta (NIR) en la descarga", x + pl - 0.2, pc - pw / 2 - 0.05, za + 0.3, piso)
        s.sensor("WT-101", "celdas de carga de la tolva", x + 0.1, y + 0.1, patas + 0.3, piso)
        return dict(licor=(x + pl / 2, pc, 0.5), agua=(x + nl / 2, ty0 + 0.15, 1.2), py1=py0 + pw)

    def carro(s, nombre, x, y, piso=0, l=0.8, w=0.6):
        z = zp(piso)
        sh = comp([cajab(x, y, x + l, y + w, z + 0.15, z + 0.85).cut(cajab(x + 0.04, y + 0.04, x + l - 0.04, y + w - 0.04, z + 0.2, z + 1)),
                   barra((x + l, y + 0.1, z + 0.8), (x + l + 0.12, y + 0.1, z + 1.0), 0.02)] +
                  [cil(xx, yy, z + 0.07, 0.07, 0.04, (0, 1, 0)) for xx in (x + 0.12, x + l - 0.12) for yy in (y, y + w - 0.04)])
        s.add("A", nombre, sh, C["inox"], piso=piso, cat="mueble")

    def reactor(s, k, nombre, cx, cy, r, h, patas=0.45):
        sh = [cil(cx + 0.85 * r * math.cos(a), cy + 0.85 * r * math.sin(a), 0, 0.045, patas + 0.25)
              for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
        s.add(k, nombre + " patas", comp(sh), C["acero"], item=nombre)
        s.add(k, nombre + " cuerpo enchaquetado", comp([cil(cx, cy, patas, r, h), casquete(cx, cy, patas, r, False),
                                                       casquete(cx, cy, patas + h, r, True),
                                                       cil(cx, cy, patas + 0.15 * h, r + 0.03, 0.7 * h)]), C["inox"], item=nombre)
        zt = patas + h + 0.268 * r
        s.add(k, nombre + " agitador", comp([caja(cx - 0.15, cy - 0.15, zt - 0.02, 0.3, 0.3, 0.25),
                                            cil(cx, cy, zt + 0.23, 0.11, 0.38), cil(cx + 0.5 * r, cy, zt - 0.1, 0.16, 0.15),
                                            cil(cx - 0.55 * r, cy, zt - 0.12, 0.05, 0.25)]), C["motor"], item=nombre)
        s.add(k, nombre + " descarga", comp([cil(cx, cy, 0.15, 0.04, max(patas - 0.25 * r - 0.05, 0.05)),
                                            caja(cx - 0.08, cy - 0.06, 0.2, 0.16, 0.12, 0.12)]), C["acero"], item=nombre)
        return zt

    def filtro_prensa(s, nombre, x, y, L, Wd, eje="x"):
        p = []
        n = int((L - 0.9) / 0.07)
        if eje == "x":
            p += [cajab(x, y, x + 0.25, y + Wd, 0, 1.2), cajab(x + L - 0.3, y, x + L, y + Wd, 0, 1.2)]
            p += [barra((x + 0.25, yy, 1.0), (x + L - 0.3, yy, 1.0), 0.05) for yy in (y + 0.1, y + Wd - 0.1)]
            p += [cajab(x + 0.35 + i * 0.07, y + 0.12, x + 0.39 + i * 0.07, y + Wd - 0.12, 0.3, 1.1) for i in range(n)]
            p.append(cil(x + L - 0.3, y + Wd / 2, 0.75, 0.08, 0.3, (-1, 0, 0)))
            p.append(cajab(x + 0.25, y + 0.05, x + L - 0.3, y + Wd - 0.05, 0.05, 0.15))
        else:
            p += [cajab(x, y, x + Wd, y + 0.25, 0, 1.2), cajab(x, y + L - 0.3, x + Wd, y + L, 0, 1.2)]
            p += [barra((xx, y + 0.25, 1.0), (xx, y + L - 0.3, 1.0), 0.05) for xx in (x + 0.1, x + Wd - 0.1)]
            p += [cajab(x + 0.12, y + 0.35 + i * 0.07, x + Wd - 0.12, y + 0.39 + i * 0.07, 0.3, 1.1) for i in range(n)]
            p.append(cil(x + Wd / 2, y + L - 0.3, 0.75, 0.08, 0.3, (0, -1, 0)))
            p.append(cajab(x + 0.05, y + 0.25, x + Wd - 0.05, y + L - 0.3, 0.05, 0.15))
        s.add("X", nombre, comp(p), (0.30, 0.45, 0.70))

    def horno(s, nombre, cx, y0, L, r, rh):
        """Horno rotatorio de pirolisis lenta, calentamiento indirecto, eje a lo largo de y."""
        za = rh + 0.5
        it = nombre
        s.add("P", nombre + " bastidor", cajab(cx - rh, y0 + 0.05, cx + rh, y0 + L - 0.05, 0, 0.25), C["acero"], item=it)
        ped = []
        for yy in (y0 + 0.12 * L, y0 + 0.88 * L):
            for sx in (-1, 1):
                ped.append(cajab(cx + sx * 0.55 * r - 0.1, yy - 0.12, cx + sx * 0.55 * r + 0.1, yy + 0.12, 0.25, za - 0.9 * r))
                ped.append(cil(cx + sx * 0.55 * r, yy - 0.1, za - 0.9 * r, 0.12, 0.2, (0, 1, 0)))
        s.add("P", nombre + " rodillos de apoyo", comp(ped), C["acero"], item=it)
        kil = [cil(cx, y0, za, r, L, (0, 1, 0))]
        for yy in (y0 + 0.12 * L, y0 + 0.88 * L):
            kil.append(cil(cx, yy - 0.07, za, r + 0.07, 0.14, (0, 1, 0)))
        kil.append(cil(cx, y0 + 0.04 * L, za, r + 0.12, 0.08, (0, 1, 0)))     # corona dentada
        s.add("P", nombre + " tambor rotatorio", comp(kil), (0.40, 0.40, 0.42), item=it)
        hood = cil(cx, y0 + 0.2 * L, za, rh, 0.6 * L, (0, 1, 0))
        s.add("P", nombre + " camara de combustion (refractario)", comp([hood, cajab(cx - rh * 0.8, y0 + 0.25 * L, cx + rh * 0.8, y0 + 0.75 * L, 0.25, za)]),
              (0.80, 0.45, 0.35), item=it)
        s.add("P", nombre + " quemador biogas/gas de pirolisis", comp([cajab(cx - rh - 0.3, y0 + 0.3 * L, cx - rh + 0.05, y0 + 0.3 * L + 0.4, za - 0.35, za + 0.05),
                                                                     cil(cx - rh - 0.3, y0 + 0.3 * L + 0.2, za - 0.15, 0.08, 0.12, (-1, 0, 0))]),
              C["rojo"], item=it)
        s.add("P", nombre + " motorreductor", cajab(cx - rh - 0.4, y0 + 0.01 * L, cx - rh, y0 + 0.01 * L + 0.4, 0.25, 0.7), C["motor"], item=it)
        s.add("P", nombre + " tolva y tornillo de alimentacion", comp([tolva_sh(cx, y0 - 0.25, za + 0.25, (0.2, 0.2), (0.6, 0.45), 0.55),
                                                                      cil(cx, y0 - 0.45, za, 0.12, 0.65, (0, 1, 0)),
                                                                      cajab(cx - 0.15, y0 - 0.5, cx + 0.15, y0 - 0.2, 0.25, za - 0.1)]),
              C["acero"], item=it)
        s.add("P", nombre + " caja de descarga", cajab(cx - r - 0.1, y0 + L, cx + r + 0.1, y0 + L + 0.5, 0.3, za + r + 0.15), C["acero"], item=it)
        s.sensor("TT-501", "temperatura del solido en el horno", cx + r + 0.12, y0 + L + 0.25, za)
        s.sensor("TT-502", "temperatura de la camara de combustion", cx + rh, y0 + 0.5 * L, za)
        s.sensor("ST-501", "velocidad de giro del horno", cx - rh - 0.2, y0 + 0.01 * L + 0.2, 0.75)
        s.sensor("AT-501", "O2 en gases de combustion", cx, y0 + 0.5 * L, za + rh + 0.15)
        return dict(gas=(cx, y0 + L + 0.25, za + r + 0.15), quemador=(cx - rh - 0.15, y0 + 0.3 * L + 0.2, za + 0.05),
                    humos=(cx, y0 + 0.4 * L, za + rh))

    def ciclon(s, nombre, cx, cy, r):
        p = [cil(cx + 0.9 * r * math.cos(a), cy + 0.9 * r * math.sin(a), 0, 0.03, 1.2) for a in (0.5, 2.6, 4.7)]
        p += [cono(cx, cy, 0.55, 0.06, r, 0.65), cil(cx, cy, 1.2, r, 2.2 * r), cil(cx, cy, 1.2 + 2.2 * r, 0.35 * r, 0.25),
              cajab(cx + r * 0.3, cy - r - 0.1, cx + r, cy - r + 0.1, 1.2 + 1.4 * r, 1.2 + 2.1 * r), cil(cx, cy, 0.35, 0.05, 0.2)]
        s.add("P", nombre, comp(p), C["acero"])
        return (cx, cy, 1.2 + 2.2 * r + 0.25)

    def condensador(s, nombre, cx, cy, r, h):
        p = [cil(cx + 0.8 * r * math.cos(a), cy + 0.8 * r * math.sin(a), 0, 0.03, 0.5) for a in (0.3, 2.4, 4.5)]
        p += [cil(cx, cy, 0.45, r, h), casquete(cx, cy, 0.45, r, False), casquete(cx, cy, 0.45 + h, r, True),
              cil(cx + r - 0.02, cy, 0.45 + 0.2 * h, 0.05, 0.12, (1, 0, 0)), cil(cx + r - 0.02, cy, 0.45 + 0.8 * h, 0.05, 0.12, (1, 0, 0))]
        s.add("P", nombre, comp(p), C["inox"])
        s.sensor("TT-503", "temperatura de salida del condensador", cx - r - 0.05, cy, 0.45 + 0.5 * h)
        return (cx, cy, 0.45 + h + 0.268 * r)

    def bigbag(s, nombre, cx, cy, a):
        x0, y0 = cx - a / 2, cy - a / 2
        p = [cil(xx, yy, 0, 0.04, 1.9) for xx in (x0 + 0.04, x0 + a - 0.04) for yy in (y0 + 0.04, y0 + a - 0.04)]
        p.append(cajab(x0, y0, x0 + a, y0 + a, 1.85, 1.95).cut(cajab(x0 + 0.08, y0 + 0.08, x0 + a - 0.08, y0 + a - 0.08, 1.8, 2.0)))
        s.add("P", nombre + " estructura", comp(p), C["acero"], item=nombre)
        s.add("P", nombre + " tarima y big bag de biochar", comp([cajab(x0 + 0.1, y0 + 0.1, x0 + a - 0.1, y0 + a - 0.1, 0, 0.14),
                                                                 cajab(x0 + 0.13, y0 + 0.13, x0 + a - 0.13, y0 + a - 0.13, 0.14, 1.25)]),
              C["bolsa"], item=nombre)
        s.sensor("WT-501", "bascula de big bag de biochar", x0 + 0.1, y0 + 0.1, 0.15)

    def caldera(s, nombre, cx, y0, r, L):
        """Caldera pirotubular horizontal (vapor saturado), eje a lo largo de y."""
        za = r + 0.35
        it = nombre
        s.add("V", nombre + " silletas", comp([cajab(cx - 0.8 * r, yy - 0.1, cx + 0.8 * r, yy + 0.1, 0, za - 0.6 * r)
                                             for yy in (y0 + 0.2 * L, y0 + 0.8 * L)]), C["acero"], item=it)
        s.add("V", nombre + " cuerpo aislado", comp([cil(cx, y0, za, r, L, (0, 1, 0)), cil(cx, y0 + L, za, 0.9 * r, 0.15, (0, 1, 0))]),
              C["blanco"], item=it)
        s.add("V", nombre + " quemador frontal", comp([cajab(cx - 0.8 * r, y0 - 0.25, cx + 0.8 * r, y0, za - 0.8 * r, za + 0.8 * r),
                                                     cil(cx, y0 - 0.25, za, 0.13, 0.2, (0, -1, 0))]), C["rojo"], item=it)
        s.add("V", nombre + " valvulas y nivel", comp([cil(cx, y0 + 0.3 * L, za + r - 0.02, 0.06, 0.3), caja(cx - 0.1, y0 + 0.3 * L - 0.08, za + r + 0.28, 0.2, 0.16, 0.12),
                                                      cil(cx, y0 + 0.6 * L, za + r - 0.02, 0.05, 0.25),
                                                      cil(cx + r - 0.05, y0 + 0.1 * L, za - 0.3, 0.04, 0.6)]), C["acero"], item=it)
        s.add("V", nombre + " tablero local", cajab(cx + 0.8 * r, y0 - 0.25, cx + 0.8 * r + 0.2, y0 + 0.3, 0.6, 1.5), C["tablero"], item=it)
        s.sensor("PT-601", "presion de vapor (caldera)", cx, y0 + 0.45 * L, za + r + 0.05)
        s.sensor("LT-601", "nivel de agua de la caldera", cx + r + 0.03, y0 + 0.1 * L, za)
        s.sensor("TT-601", "temperatura de gases de chimenea", cx, y0 + L + 0.08, za + 0.9 * r + 0.05)
        s.sensor("XS-601", "flama / corte de seguridad del quemador", cx - 0.8 * r - 0.05, y0 - 0.15, za)
        return dict(vapor=(cx, y0 + 0.3 * L, za + r + 0.4), humos=(cx, y0 + L + 0.08, za + 0.9 * r), za=za,
                    quemador=(cx + 0.3, y0 - 0.15, za + 0.8 * r), alim=(cx - 0.6 * r, y0 + 0.5 * L, 0.3))

    def motor_vapor(s, nombre, cx, y0, w, Le, Lg, rf):
        """Motor de vapor de piston (contrapresion) + generador sobre un patin, eje a lo largo de y."""
        it = nombre
        zc = rf + 0.2
        ytot = Le + 0.2 + Lg
        s.add("V", nombre + " patin", cajab(cx - w / 2, y0, cx + w / 2, y0 + ytot, 0, 0.15), C["acero"], item=it)
        s.add("V", nombre + " carter y cilindro", comp([cajab(cx - 0.25, y0 + 0.05, cx + 0.25, y0 + Le, 0.15, zc + 0.25),
                                                       cil(cx - 0.25, y0 + 0.4 * Le, zc + 0.05, 0.16, w / 2 - 0.3, (-1, 0, 0)),
                                                       cil(cx - w / 2 + 0.05, y0 + 0.4 * Le, zc + 0.05, 0.2, 0.06, (1, 0, 0)),
                                                       cajab(cx - w / 2 + 0.1, y0 + 0.4 * Le - 0.08, cx - 0.25, y0 + 0.4 * Le + 0.08, zc + 0.2, zc + 0.35)]),
              (0.25, 0.30, 0.35), item=it)
        s.add("V", nombre + " volante", comp([cil(cx, y0 + Le, zc, rf, 0.1, (0, 1, 0)).cut(cil(cx, y0 + Le - 0.1, zc, rf - 0.08, 0.3, (0, 1, 0))),
                                             cil(cx, y0 + Le, zc, 0.08, 0.1, (0, 1, 0))] +
                                            [barra((cx, y0 + Le + 0.05, zc), (cx + (rf - 0.05) * math.cos(a), y0 + Le + 0.05, zc + (rf - 0.05) * math.sin(a)), 0.025)
                                             for a in [i * math.pi / 3 for i in range(6)]]), C["negro"], item=it)
        s.add("V", nombre + " acoplamiento", cil(cx, y0 + Le + 0.1, zc, 0.05, 0.1, (0, 1, 0)), C["acero"], item=it)
        g0 = y0 + Le + 0.2
        s.add("V", nombre + " generador", comp([cil(cx, g0, zc, 0.27, Lg, (0, 1, 0)), cajab(cx - 0.3, g0 + 0.05, cx + 0.3, g0 + Lg - 0.05, 0.15, zc - 0.15),
                                               caja(cx - 0.12, g0 + 0.25 * Lg, zc + 0.25, 0.24, 0.3, 0.2)]), C["motor"], item=it)
        s.sensor("JT-601", "medidor de potencia del generador", cx + 0.12, g0 + 0.3 * Lg, zc + 0.47)
        s.sensor("ST-601", "velocidad del motor de vapor", cx + 0.25, y0 + 0.2, zc + 0.3)
        return dict(entrada=(cx - w / 2 + 0.2, y0 + 0.4 * Le, zc + 0.35), escape=(cx - w / 2 + 0.2, y0 + 0.4 * Le + 0.3, zc + 0.35))

    def tanque(s, k, nombre, cx, cy, r, h, tag, desc):
        p = [cil(cx + 0.8 * r * math.cos(a), cy + 0.8 * r * math.sin(a), 0, 0.04, 0.35) for a in (0.8, 2.4, 3.9, 5.5)]
        p += [cil(cx, cy, 0.3, r, h), cono(cx, cy, 0.3 + h, r, 0.08, 0.3 * r), cil(cx, cy, 0.3 + h + 0.3 * r, 0.1, 0.1)]
        s.add(k, nombre, comp(p), C["inox"])
        s.sensor(tag, desc, cx + r * 0.5, cy, 0.3 + h + 0.2)
        return (cx, cy, 0.3 + h + 0.3 * r + 0.1)

    def rack_sh(s, x, y, z):
        L, Wd, H = RACK
        p = [caja(x + dx, y + dy, z + 0.1, 0.04, 0.04, H - 0.1) for dx in (0, L - 0.04) for dy in (0, Wd - 0.04)]
        p += [caja(x, y, z + 0.1, L, Wd, 0.04), caja(x, y, z + H - 0.04, L, Wd, 0.04)]
        p += [caja(x + 0.05, y + 0.05, z + 0.3 + i * (H - 0.45) / (NIVELES - 1), L - 0.1, Wd - 0.1, 0.02) for i in range(NIVELES)]
        p += [cil(x + dx, y + dy - 0.02, z + 0.055, 0.05, 0.04, (0, 1, 0)) for dx in (0.12, L - 0.12) for dy in (0.12, Wd - 0.1)]
        return comp(p)

    def aerotermo(s, nombre, x, y, z, piso=1):
        sh = comp([cajab(x - 0.35, y, x + 0.35, y + 0.38, z, z + 0.6), cil(x, y + 0.38, z + 0.3, 0.24, 0.04, (0, 1, 0))])
        s.add("V", nombre, sh, (0.75, 0.35, 0.25), piso=piso, cat="pared")

    # ---------------- Mobiliario ----------------
    def gabinete(s, k, nombre, x0, y0, x1, y1, h, piso=0, color=None):
        z = zp(piso)
        sh = [cajab(x0, y0, x1, y1, z, z + h)]
        if (x1 - x0) > (y1 - y0):
            sh.append(cajab((x0 + x1) / 2 - 0.005, y0 - 0.01, (x0 + x1) / 2 + 0.005, y1 + 0.01, z + 0.1, z + h - 0.1))
        else:
            sh.append(cajab(x0 - 0.01, (y0 + y1) / 2 - 0.005, x1 + 0.01, (y0 + y1) / 2 + 0.005, z + 0.1, z + h - 0.1))
        s.add(k, nombre, comp(sh), color or C["tablero"], piso=piso, cat="mueble")

    def mesa(s, k, nombre, x0, y0, x1, y1, h=0.9, piso=0, color=None):
        z = zp(piso)
        p = [cajab(x0, y0, x1, y1, z + h - 0.04, z + h)]
        p += [cajab(xx, yy, xx + 0.05, yy + 0.05, z, z + h - 0.04) for xx in (x0 + 0.03, x1 - 0.08) for yy in (y0 + 0.03, y1 - 0.08)]
        p.append(cajab(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, z + 0.15, z + 0.18))
        s.add(k, nombre, comp(p), color or C["mesa"], piso=piso, cat="mueble")

    def banco_lab(s, nombre, x0, y0, x1, y1, piso=0, tarja=False):
        z = zp(piso)
        top = cajab(x0, y0, x1, y1, z + 0.85, z + 0.9)
        if tarja:
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            top = top.cut(cajab(cx - 0.2, cy - 0.15, cx + 0.2, cy + 0.15, z + 0.7, z + 0.95))
        s.add("L", nombre, comp([cajab(x0, y0, x1, y1, z, z + 0.85), top]), (0.9, 0.9, 0.92), piso=piso, cat="mueble")

    def campana(s, nombre, x0, y0, x1, y1, piso=0):
        z = zp(piso)
        top = z + (H_PB if piso == 0 else H_PA) - 0.05
        if (x1 - x0) > (y1 - y0):
            hueco = cajab(x0 + 0.05, y0 - 0.1, x1 - 0.05, y1 - 0.1, z + 0.9, z + 1.9)
        else:
            hueco = cajab(x0 - 0.1, y0 + 0.05, x1 - 0.1, y1 - 0.05, z + 0.9, z + 1.9)
        cuerpo = cajab(x0, y0, x1, y1, z, z + 2.3).cut(hueco)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        s.add("L", nombre, comp([cuerpo, cil(cx, cy, z + 2.3, 0.12, top - z - 2.3)]), (0.92, 0.92, 0.95), piso=piso, cat="mueble")

    def silla(s, nombre, x, y, piso=0, k="SERV"):
        z = zp(piso)
        sh = comp([cil(x, y, z, 0.28, 0.04), cil(x, y, z, 0.03, 0.45), cil(x, y, z + 0.45, 0.22, 0.06),
                   cajab(x - 0.2, y + 0.18, x + 0.2, y + 0.22, z + 0.55, z + 0.95)])
        s.add(k, nombre, sh, C["negro"], piso=piso, cat="mueble")

    def taburete(s, nombre, x, y, piso=0):
        z = zp(piso)
        s.add("L", nombre, comp([cil(x, y, z, 0.2, 0.03), cil(x, y, z, 0.025, 0.65), cil(x, y, z + 0.65, 0.17, 0.05)]), C["negro"], piso=piso, cat="mueble")

    def escritorio_hmi(s, nombre, x0, y0, x1, y1, piso=0, monitores=2):
        z = zp(piso)
        tabla = [cajab(x0, y0, x1, y1, z + 0.72, z + 0.75), cajab(x0, y0, x0 + 0.04, y1, z, z + 0.72),
                 cajab(x1 - 0.04, y0, x1, y1, z, z + 0.72)]
        s.add("SERV", nombre, comp(tabla), C["mesa"], piso=piso, cat="mueble")
        mon = []
        for i in range(monitores):
            mx = x0 + (i + 0.5) * (x1 - x0) / monitores
            yb = max(y0, y1 - 0.25)
            mon += [cajab(mx - 0.27, yb, mx + 0.27, yb + 0.03, z + 0.9, z + 1.25), cil(mx, yb + 0.05, z + 0.75, 0.02, 0.15)]
        s.add("AUT", nombre + " monitores HMI/SCADA", comp(mon), C["negro"], piso=piso, cat="instr")

    def sanitario(s, nombre, x0, y0, x1, y1, piso=0):
        """Cuarto con puerta al sur entre x0+0.2 y x0+1.0: lockers al sur-este, regadera al este,
        WC al noreste, lavabo al noroeste."""
        z = zp(piso)
        wc = comp([cajab(x1 - 0.55, y1 - 0.75, x1 - 0.15, y1 - 0.2, z, z + 0.4), cil(x1 - 0.35, y1 - 0.65, z + 0.38, 0.19, 0.04),
                   cajab(x1 - 0.55, y1 - 0.2, x1 - 0.15, y1 - 0.02, z + 0.4, z + 0.8)])
        s.add("SERV", nombre + " WC", wc, C["blanco"], piso=piso, cat="mueble")
        lav = comp([cajab(x0 + 0.05, y1 - 0.5, x0 + 0.55, y1 - 0.02, z + 0.8, z + 0.88), cil(x0 + 0.3, y1 - 0.26, z, 0.06, 0.8)])
        s.add("SERV", nombre + " lavabo", lav, C["blanco"], piso=piso, cat="mueble")
        d = comp([cajab(x1 - 0.87, y0 + 0.55, x1 - 0.02, y0 + 1.4, z, z + 0.08),
                  cajab(x1 - 0.9, y0 + 0.55, x1 - 0.87, y0 + 1.4, z + 0.08, z + 2.0)])
        s.add("SERV", nombre + " regadera", d, C["vidrio"], piso=piso, cat="mueble", transp=40)
        s.add("SERV", nombre + " lockers", cajab(x0 + 1.1, y0 + 0.02, x1 - 0.02, y0 + 0.42, z, z + 1.8), (0.45, 0.55, 0.65), piso=piso, cat="mueble")

    def tarima_pacas(s, nombre, x, y, piso=0, niveles=3):
        z = zp(piso)
        p = [cajab(x, y, x + 1.2, y + 1.0, z, z + 0.14)]
        for n in range(niveles):
            for i in range(2):
                for j in range(2):
                    p.append(cajab(x + 0.02 + i * 0.59, y + 0.02 + j * 0.49, x + 0.59 + i * 0.59, y + 0.49 + j * 0.49,
                                   z + 0.14 + n * 0.36, z + 0.5 + n * 0.36))
        s.add("PACA", nombre, comp(p), C["sargazo"], piso=piso, cat="mueble")

    def mesa_pelicula(s, nombre, x0, y0, x1, y1, piso=0):
        z = zp(piso)
        tr = cajab(x0, y0, x1, y1, z + 0.85, z + 0.92).cut(cajab(x0 + 0.04, y0 + 0.04, x1 - 0.04, y1 - 0.04, z + 0.88, z + 1.0))
        p = [tr] + [cajab(xx, yy, xx + 0.05, yy + 0.05, z, z + 0.85) for xx in (x0 + 0.03, x1 - 0.08) for yy in (y0 + 0.03, y1 - 0.08)]
        p.append(cajab(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, z + 0.25, z + 0.28))
        if (x1 - x0) > (y1 - y0):
            p.append(cajab(x0 + 0.3, y0, x0 + 0.4, y1, z + 0.92, z + 1.0))      # cuchilla de colado
        else:
            p.append(cajab(x0, y0 + 0.3, x1, y0 + 0.4, z + 0.92, z + 1.0))
        s.add("F", nombre, comp(p), C["inox"], piso=piso, cat="mueble")
        s.add("F", nombre + " pelicula", cajab(x0 + 0.05, y0 + 0.05, x1 - 0.05, y1 - 0.05, z + 0.885, z + 0.89), (0.85, 0.75, 0.40),
              piso=piso, cat="visual")

    # ---------------- Racks del secadero ----------------
    def colocar_racks(s, filas, piso=1):
        """filas: (y, x0, x1) o (y, x0, x1, piso). Recorre cada fila y descarta posiciones que chocan con pasillos,
        muros, escalera o montacargas: la capacidad sale de lo que cabe de verdad."""
        ok = []
        for f in filas:
            y, xa, xb = f[:3]
            piso = f[3] if len(f) > 3 else 1
            z = zp(piso)
            x = xa
            while x + RACK[0] <= xb + 1e-9:
                bb = cajab(x, y, x + RACK[0], y + RACK[1], z + 0.01, z + RACK[2])
                choca = any(lp == piso and bb.common(sh).Volume > 1e3 for _, lp, sh in s.libres)
                choca = choca or any(piso in ps and bb.BoundBox.intersect(sh.BoundBox) and bb.common(sh).Volume > 1e3
                                     for _, ps, sh in s.arq)
                if choca:
                    x += 0.1
                else:
                    ok.append((x, y, z, piso))
                    x += RACK[0] + 0.1
        return ok

    def poner_racks(s, posiciones, n_s, n_r):
        for i, (x, y, z, piso) in enumerate(posiciones[:n_s + n_r]):
            k = "S" if i < n_s else "R"
            s.add(k, "%s Carro de %d bandejas %d" % (k, NIVELES, i + 1), s.rack_sh(x, y, z), COLOR[k], piso=piso)
        for j, (x, y, z, piso) in enumerate(posiciones[:n_s + n_r:4]):
            s.sensor("TT/MT-2%02d" % (j + 1), "temperatura y humedad del aire en el secadero", x + 1.0, y + 0.5, z + RACK[2] + 0.02, piso)

    # ---------------- Revisiones ----------------
    def verificar(s):
        errores = []
        Wb = App.BoundBox(0, 0, -1, s.W * M, s.D * M, (s.ZTOP + LOSA + PRETIL + 3) * M)
        dentro = cajab(0, 0, s.W, s.D, 0, s.ZTOP)
        lista = list(s.items.items())
        for n, it in lista:
            for sh in it["sh"]:
                bb = sh.BoundBox
                if it["ext"]:
                    if Wb.intersect(bb) and dentro.common(sh).Volume > 1e3:
                        errores.append("exterior dentro del edificio: " + n)
                    continue
                if not Wb.isInside(bb):
                    errores.append("fuera del edificio: " + n)
                for an, ps, ash in s.arq:
                    if it["piso"] in ps and bb.intersect(ash.BoundBox) and sh.common(ash).Volume > 1e4:
                        errores.append("choca con %s: %s" % (an, n))
                if it["cat"] != "persona":
                    for ln, lp, lsh in s.libres:
                        if lp == it["piso"] and bb.intersect(lsh.BoundBox) and sh.common(lsh).Volume > 1e4:
                            errores.append("invade %s: %s" % (ln, n))
        for i in range(len(lista)):
            for j in range(i + 1, len(lista)):
                (na, a), (nb, b) = lista[i], lista[j]
                if a["piso"] != b["piso"] or a["ext"] != b["ext"]:
                    continue
                if any(sa.BoundBox.intersect(sb.BoundBox) and sa.common(sb).Volume > 1e4 for sa in a["sh"] for sb in b["sh"]):
                    errores.append("choque: %s / %s" % (na, nb))
        s.errores = sorted(set(errores))
        assert abs((s.pisos + 1) * s.W * s.D - s.v) < 1e-6
        return s.errores

    # ---------------- Balance ----------------
    def balance(s, T):
        agua = T * (AGUA_TORTA_A_PACA + AGUA_RESIDUO)
        calor_sec = agua * 2.6 / 3.6
        residuo = 81.4 * T
        q_pir = residuo * 1.44
        falta = q_pir * (1 - 0.708)
        ch4_pir = falta / 35.8
        ch4_max = 10.0 / 1.2 * T
        sobra = max(ch4_max - ch4_pir, 0)
        cal_ch4 = sobra * 35.8 * 0.8 / 3.6
        return [
            "BALANCE a %.2f t/d frescas (E):" % T,
            "  Agua por evaporar: %.0f kg/d -> calor de secado %.0f kWh_t/d (2.6 MJ/kg, S)." % (agua, calor_sec),
            "  Escape del motor de vapor: ~26 %% del calor de secado = %.0f kWh_t/d (EDB-11, Milledge)." % (0.26 * calor_sec),
            "  Electricidad del motor: ~%.0f kWh/d (~%.1f kW medios), EDB-11 escalado lineal (S)." % (10.8 / 1.5 * T, 10.8 / 1.5 * T / 24),
            "  Pirolisis: %.0f kg MS/d de residuo; pide %.0f MJ/d; faltan %.0f MJ/d = %.1f m3 CH4/d (gas propio 70.8 %%, E)." % (residuo, q_pir, falta, ch4_pir),
            "  Metano maximo de los liquidos: %.0f m3/d (mejor dato TNO, sin medir: P)." % ch4_max,
            "  Caldera solo con el metano sobrante: %.0f kWh_t/d = %.0f %% del secado -> el 26 %% de EDB-11 pide otro combustible (EDB-13)." % (cal_ch4, 100 * cal_ch4 / calor_sec),
            "  Biochar: %.0f a %.0f kg/d. Alginato %.0f t/a, fucoidano crudo %.0f t/a (330 d, S). Agua condensada hasta %.1f m3/d (E)." % (
                0.30 * residuo, 0.55 * residuo, 29.0 * T * 330 / 1000, 8.6 * T * 330 / 1000, 0.48 * T),
        ]

    # ---------------- Capturas ----------------
    def vis(s, capas, on):
        for c in capas:
            for o in s.capas.get(c, []):
                o.ViewObject.Visibility = on

    def enfocar(s, objs, margen=1.06):
        """Encuadra la union de las cajas de objs: fitAll fija la distancia y los planos de
        corte, luego se mueve la camara ortografica al centro y se ajusta su altura."""
        from pivy import coin
        v = Gui.activeDocument().activeView()
        v.fitAll()
        cam = v.getCameraNode()
        bb = App.BoundBox()
        for o in objs:
            if hasattr(o, "Shape") and not o.Shape.isNull():
                bb.add(o.Shape.BoundBox)
        rot = cam.orientation.getValue()
        d = rot.multVec(coin.SbVec3f(0, 0, -1))
        up = rot.multVec(coin.SbVec3f(0, 1, 0))
        rt = rot.multVec(coin.SbVec3f(1, 0, 0))
        esq = [coin.SbVec3f(x, y, z) for x in (bb.XMin, bb.XMax) for y in (bb.YMin, bb.YMax) for z in (bb.ZMin, bb.ZMax)]
        pu = [up.dot(e) for e in esq]
        pr = [rt.dot(e) for e in esq]
        c = coin.SbVec3f(bb.Center.x, bb.Center.y, bb.Center.z)
        fd = cam.focalDistance.getValue()
        cam.position.setValue(c - d * fd)
        cam.height.setValue(max(max(pu) - min(pu), (max(pr) - min(pr)) * 1100 / 1800) * margen)

    def capturas(s):
        Gui.Selection.clearSelection()
        v = Gui.activeDocument().activeView()
        base = os.path.join(OUT_V4, "pyrocell_%dm2" % s.v)
        todas = list(s.capas)
        muros = s.capas.get("muros", [])
        def arriba(k):   # capas sobre el piso k (pisos de la opcion vertical)
            return tuple(c for j in range(k + 1, s.pisos + 1)
                         for c in ("piso%d" % j, "rotulos_piso%d" % j, "losa_n%d" % j, "vigas_n%d" % j))
        pb = ("techo", "vigas_pa", "losa_alta", "alto", "rotulos_alto", "vigas_pb", "montacargas") + arriba(1)
        caliente = [o for g in ("V", "P", "W") for o in s.grupo(g).Group
                    if o.TypeId == "Part::Feature" and not o.Label.startswith(("Extractor", "Ventilador", "V Aerotermo"))]

        def foto(nombre, vista, ocultar=(), transp=(), foco=None):
            s.vis(todas, True)
            s.vis(ocultar, False)
            for o, t in transp:
                o.ViewObject.Transparency = t
            getattr(v, vista)()
            Gui.updateGui()
            vis = [o for o in s.doc.Objects if o.TypeId == "Part::Feature" and o.ViewObject.Visibility]
            s.enfocar(foco or vis, 1.06 if foco is None else 1.15)
            Gui.updateGui()
            Gui.updateGui()
            v.saveImage(base + "_" + nombre + ".png", 1800, 1100, "White")
            for o, t in transp:
                o.ViewObject.Transparency = 0

        foto("exterior", "viewIsometric")
        foto("iso_corte", "viewIsometric", ocultar=("techo", "vigas_pa") + tuple("vigas_n%d" % k for k in range(2, s.pisos + 1)),
             transp=[(o, 80) for o in muros] + [(o, 55) for c in ["losa_alta"] + ["losa_n%d" % k for k in range(2, s.pisos + 1)]
                                                for o in s.capas.get(c, [])])
        foto("planta_baja", "viewTop", ocultar=pb)
        foto("planta_alta", "viewTop", ocultar=("techo", "vigas_pa", "rotulos_bajo") + arriba(1))
        for k in range(2, s.pisos + 1):
            foto("planta_piso%d" % k, "viewTop", ocultar=("techo", "vigas_n%d" % k, "rotulos_bajo", "rotulos_alto") + arriba(k))
        foto("zona_caliente", "viewIsometric", ocultar=pb + ("rotulos_bajo",),
             transp=[(o, 85) for o in muros], foco=caliente)
        foto("linea_A_y_X", "viewIsometric", ocultar=pb + ("rotulos_bajo",),
             transp=[(o, 85) for o in muros], foco=s.grupo("A").Group + s.grupo("X").Group)
        foto("secadero", "viewIsometric", ocultar=("techo", "vigas_pa", "rotulos_alto", "rotulos_bajo"),
             transp=[(o, 85) for o in muros], foco=s.grupo("S").Group + s.grupo("R").Group)
        s.vis(todas, True)
        v.viewIsometric()
        v.fitAll()

    # ---------------- Texto de supuestos ----------------
    def supuestos(s):
        t = s.doc.addObject("App::TextDocument", "Supuestos")
        lin = ["PyroCell variante %d m2 construidos: %d niveles de %.0f x %.0f m (%.0f m2 cada uno), altura a azotea %.2f m." % (
                   s.v, s.pisos + 1, s.W, s.D, s.W * s.D, s.ZTOP + LOSA),
               "Etiquetas: V verificado, E estimado, S supuesto, P pendiente. Medidas de equipo y arquitectura: S.",
               "Linea PyroCell modular: %d modulo(s) de 10 x 10 m. Modulo 1 identico en las dos opciones (200 m2 = modulo 1; 400 m2 = modulo 1 + modulo 2)." % s.modulos,
               "Capacidad de la maquinaria (la misma en las dos opciones): %.2f t/d (S)." % s.T_dis,
               "Capacidad del secadero con circulacion real: %.2f t/d a %.0f kg/m2/d (base) y %.2f t/d a %.0f kg/m2/d (sensibilidad) (E)." % (
                   s.cap_sec, TASA, s.cap_sec_sens, TASA_SENS),
               "Caudal de operacion = minimo de maquinaria y secadero a la tasa base = %.2f t/d." % s.T,
               "Secadero: %d carros de %d bandejas (%.0f m2 de cama c/u, S) -> S %d (%.0f m2), R %d (%.0f m2) (S, P curva de secado)." % (
                   s.n_s + s.n_r, NIVELES, CAMA, s.n_s, s.n_s * CAMA, s.n_r, s.n_r * CAMA),
               "", "ARQUITECTURA (S):",
               "  Alturas: PB libre %.1f m, entrepiso %.2f m, PA libre %.1f m, pretil %.1f m. Marcos de acero, vigas IPR de 10 m de claro, losacero; falta calculo estructural (P)." % (H_PB, LOSA, H_PA, PRETIL),
               "  Escaleras exteriores, patio y anden no cuentan como superficie construida (S: confirmar con el reglamento municipal)."]
        lin += ["  " + n for n in s.notas_arq]
        lin += ["", "PASILLOS LIBRES REVISADOS:"] + ["  %s (piso %d)" % (n, p) for n, p, _ in s.libres]
        lin += ["", "PUESTOS DE TRABAJO (%d visibles por turno): %s" % (len(s.puestos), ", ".join(s.puestos))]
        lin += ["", "TUBERIAS:"] + ["  " + x for x in s.tubos]
        lin += ["", "INSTRUMENTOS Y AUTOMATIZACION (%d):" % len(s.instr)] + ["  " + x for x in s.instr]
        lin += ["", "REVISION AUTOMATICA: %s" % ("sin choques, todo dentro del edificio y pasillos libres" if not s.errores else "%d problemas" % len(s.errores))]
        lin += ["  " + e for e in s.errores]
        lin += [""] + s.balance(s.T)
        if s.T < s.T_dis:
            lin += ["", "Referencia: balance si el secado alcanzara la maquinaria:"] + s.balance(s.T_dis)
        t.Text = "\n".join(lin)
        return t.Text

    def construir(s):
        getattr(s, "layout_%d" % s.v)()
        s.techo()
        if s.pisos > 1:
            s.balcones()
        s.ventanas_corridas()
        s.doc.recompute()
        s.verificar()
        txt = s.supuestos()
        if GUI:
            s.capturas()
        os.makedirs(OUT_V4, exist_ok=True)
        ruta = os.path.join(OUT_V4, "PyroCell_planta_%dm2.FCStd" % s.v)
        s.doc.saveAs(ruta)
        print("OK", ruta)
        print(txt)
        return s.errores

    def secadero(s, filas):
        """Llena con carros todo lo que cabe y los reparte entre S y R para la mayor capacidad.
        La capacidad es lineal en la tasa, asi que el reparto optimo es el mismo a 3 y a 5."""
        pos = s.colocar_racks(filas)
        N = len(pos)
        cap = lambda ns, tasa: min(ns * CAMA * tasa / AGUA_TORTA_A_PACA, (N - ns) * CAMA * tasa / AGUA_RESIDUO)
        s.n_s = max(range(1, N), key=lambda ns: cap(ns, TASA))
        s.n_r = N - s.n_s
        s.cap_sec, s.cap_sec_sens = cap(s.n_s, TASA), cap(s.n_s, TASA_SENS)
        s.T = min(s.T_dis, s.cap_sec)
        s.poner_racks(pos, s.n_s, s.n_r)

    # ================================================================
    #          MODULO 1 (10 x 10 m): igual en las dos opciones
    # ================================================================
    def modulo_1(s, fachada_m2=None):
        """Construye el modulo 1. fachada_m2: (huecos, ventanas, rejillas, extractores) del modulo 2;
        si se da, la cara este del modulo 1 deja de ser fachada (queda la junta). Devuelve las filas de carros."""
        s.esc = (0.2, 7.3)
        s.mc = (5.85, 7.6, 8.05, 9.8)
        huecos = [("S", 0.6, 3.4, 0, 3.2), ("S", 3.5, 4.4, 0, 2.1), ("S", 7.3, 8.2, 0, 2.2),
                  ("E", 6.2, 7.2, Z1, Z1 + 2.1),
                  ("E", 1.85, 2.15, 2.85, 3.25), ("E", 2.4, 2.7, 2.85, 3.25)]
        ventanas = [("E", 0.8, 2.6, Z1 + 1.0, Z1 + 2.2), ("E", 4.3, 5.6, Z1 + 1.0, Z1 + 2.2),
                    ("N", 8.6, 9.4, 1.6, 2.2), ("N", 8.4, 9.6, Z1 + 1.4, Z1 + 2.2), ("S", 4.6, 5.8, 1.2, 2.6)]
        rejillas = [("S", 1.0, 6.5, Z1 + 2.75, Z1 + 3.25), ("S", 8.4, 9.6, 2.6, 3.2), ("E", 3.2, 5.2, 2.4, 3.2),
                    ("W", 0.8, 4.0, 2.6, 3.2), ("N", 1.0, 4.0, Z1 + 2.75, Z1 + 3.25)]
        extractores = [("W", 2.3, Z1 + 2.3), ("W", 4.4, Z1 + 2.3)]
        if fachada_m2:
            quita = lambda l: [h for h in l if h[0] != "E"]
            huecos, ventanas, rejillas, extractores = (quita(a) + b for a, b in zip((huecos, ventanas, rejillas, extractores), fachada_m2))
        s.edificio(huecos, ventanas, rejillas, extractores)
        s.escalera_u()
        s.montacargas()
        s.notas_arq += ["Accesos PB: porton de 2.8 m a la tolva, puerta de personal de 0.9 m al pasillo, puerta exterior de 0.9 m a la sala caliente.",
                        "Salidas del piso alto: escalera interior + puerta de emergencia al este con escalera metalica exterior.",
                        "Sala caliente (caldera, horno) con muro cortafuego de 15 cm y acceso exterior propio (S: NOM-020-STPS / Proteccion Civil, verificar).",
                        "Pasillo de servicio de la sala caliente: 0.75 m. Es el minimo; 1.0 m pide una sala mas grande (no cabe en 200 m2).",
                        "Sanitario: 1 WC, 1 lavabo, 1 regadera, lockers (S: 4 personas por turno; NOM-001-STPS, verificar).",
                        "Control y oficina comparten cuarto en el piso alto. Laboratorio y pelicula comparten cuarto (F a escala de mesa).",
                        "W (condensado) es el tanque de alimentacion de la caldera, dentro de la sala caliente."]
        s.tabique("Muro cortafuego sala caliente O", 6.0, 0.2, 6.15, 5.95, 0, fuego=True)
        s.tabique("Muro cortafuego sala caliente N", 6.15, 5.8, 9.8, 5.95, 0, puertas=[(7.3, 5.75, 8.2, 6.0)], fuego=True)
        s.tabique("Muro sanitario O", 8.05, 6.8, 8.2, 9.8, 0)
        s.tabique("Muro sanitario S", 8.2, 6.8, 9.8, 6.92, 0, puertas=[(8.4, 6.75, 9.2, 6.97)])
        s.tabique("Muro lab/control O", 8.05, 0.2, 8.17, 6.1, 1, puertas=[(8.0, 2.95, 8.22, 3.75), (8.0, 4.3, 8.22, 5.1)])
        s.tabique("Muro lab/control", 8.17, 3.9, 9.8, 4.02, 1)
        s.tabique("Muro control N", 8.17, 5.98, 9.8, 6.1, 1)
        s.libre("pasillo de proceso PB", 0, 3.4, 0.2, 4.4, 5.95)
        s.libre("pasillo de sala caliente", 0, 7.35, 0.2, 8.1, 5.8)
        s.libre("corredor norte PB", 0, 0.2, 5.95, 9.8, 6.8)
        s.libre("arranque de escalera PB", 0, 4.28, 6.8, 5.7, 9.8)
        s.libre("vestibulo montacargas PB", 0, 5.85, 6.8, 8.05, 7.6)
        s.libre("pasillos entre carros 1", 1, 0.2, 1.7, 6.7, 2.9)
        s.libre("pasillos entre carros 2", 1, 0.2, 4.9, 6.7, 6.1)
        s.libre("pasillo de servicio PA", 1, 6.7, 0.2, 7.9, 6.1)
        s.libre("corredor PA a salida de emergencia", 1, 0.2, 6.1, s.W - 0.2, 7.3)
        s.libre("llegada de escalera PA", 1, 4.2, 7.3, 5.7, 9.8)
        s.libre("vestibulo montacargas PA", 1, 5.85, 7.3, 8.05, 7.6)

        # ---- PB: linea A
        a = s.linea_A(0.6, 0.4, (2.0, 1.5), (2.0, 1.0, 0.3), (2.6, 0.25, 0.6))
        s.carro("A Carro de torta", 2.4, a["py1"] + 0.12)
        s.botonera("HS-101", 0.35, 3.45)
        s.persona("operador de recepcion y prensa", 3.75, 2.6, ang=90)
        s.rotulo("A", "A acopio, lavado, prensa", 0.6, 5.3, 2.4)
        # ---- PB: X
        zr = [s.reactor("X", "X Reactor de extraccion %d (0.9 m3)" % (i + 1), 5.1, cy, 0.55, 1.2) for i, cy in enumerate((1.0, 2.4))]
        s.filtro_prensa("X Filtro prensa", 4.7, 3.3, 2.0, 0.8, eje="y")
        for i, cy in enumerate((1.0, 2.4)):
            s.sensor("TT-30%d" % (i + 1), "temperatura del reactor %d" % (i + 1), 5.1 + 0.6, cy, 1.0)
            s.sensor("AT-30%d" % (i + 1), "pH del reactor %d" % (i + 1), 5.1, cy - 0.3, zr[i] + 0.02)
        s.botonera("HS-301", 4.5, 5.6)
        s.persona("operador de extraccion", 3.9, 1.7, ang=-90)
        s.rotulo("X", "X extraccion", 4.5, 5.6, 2.6)
        # ---- PB: sala caliente
        b = s.caldera("V Caldera pirotubular 100 kg/h", 6.75, 0.85, 0.45, 1.6)
        m = s.motor_vapor("V Motor de vapor + generador", 6.75, 2.8, 1.1, 0.7, 0.6, 0.4)
        wt = s.tanque("W", "W Tanque de condensado / alimentacion", 6.75, 4.9, 0.45, 1.1, "LT-701", "nivel del tanque de condensado")
        h = s.horno("P Horno rotatorio de pirolisis", 9.1, 0.9, 2.2, 0.35, 0.55)
        s.bigbag("P Estacion de big bag", 9.1, 4.15, 0.9)
        cy_ = s.ciclon("P Ciclon de gas de pirolisis", 9.1, 4.85, 0.2)
        cd = s.condensador("P Condensador", 9.1, 5.42, 0.17, 0.9)
        s.botonera("HS-501", 7.45, 5.65)
        s.sensor("AT-901", "detector de CH4 (sala caliente)", 7.8, 5.75, 2.6)
        s.sensor("AT-902", "detector de CO (sala caliente)", 7.8, 0.25, 2.0)
        s.persona("operador termico (caldera y horno)", 7.72, 3.0, ang=180)
        s.rotulo("V", "sala caliente: V caldera + motor, P horno", 6.3, 5.3, 3.0)
        # ---- PB: sanitario
        s.sanitario("Sanitario", 8.2, 6.92, 9.8, 9.8)
        s.rotulo("SERV", "sanitario y vestidor", 8.25, 7.0, 2.4)
        s.rotulo("EDIF", "escalera", 1.0, 7.6, 2.6)
        s.rotulo("EDIF", "montacargas", 6.0, 8.6, 2.6)
        # ---- PA: secadero (los carros se ponen al final, con los del modulo 2)
        filas = [(0.7, 0.4, 6.7), (2.9, 0.4, 6.7), (3.9, 0.4, 6.7)]
        for x in (1.6, 4.2):
            s.aerotermo("V Aerotermo de vapor", x, 0.2, Z1 + 1.9)
        s.persona("operador de secadero", 3.0, 2.3, ang=180, piso=1)
        # ---- PA: laboratorio y pelicula
        s.mesa_pelicula("F Mesa de colado de pelicula", 8.9, 0.4, 9.75, 2.8, piso=1)
        s.campana("L Campana de extraccion", 9.1, 2.95, 9.75, 3.85, piso=1)
        s.taburete("L Taburete", 8.5, 1.0, piso=1)
        s.persona("laboratorista (L y F)", 8.5, 2.2, ang=90, piso=1)
        s.rotulo("L", "L lab + F pelicula", 8.2, 0.3, Z1 + 2.4, piso=1)
        # ---- PA: control
        s.gabinete("AUT", "PLC y E/S remotas", 9.3, 4.15, 9.75, 4.95, 1.8, piso=1)
        s.gabinete("AUT", "CCM y tablero general", 9.3, 5.0, 9.75, 5.9, 2.0, piso=1)
        s.escritorio_hmi("Escritorio de control HMI", 8.25, 5.3, 9.15, 5.95, piso=1)
        s.silla("Silla de control", 8.7, 4.85, piso=1)
        s.persona("supervisor de control", 8.6, 4.35, ang=0, piso=1)
        s.rotulo("SERV", "control / oficina", 8.2, 4.1, Z1 + 2.4, piso=1)
        # ---- PA: pacas
        s.tarima_pacas("Pacas secas 1", 8.3, 7.5, piso=1)
        s.tarima_pacas("Pacas secas 2", 8.3, 8.65, piso=1)
        s.rotulo("PACA", "pacas", 8.3, 7.4, Z1 + 1.8, piso=1)
        s.sensor("AT-903", "detector de humo (secadero)", 3.4, 3.4, ZT - 0.2, 1)

        # ---- Exterior
        s.exterior_comun(0.9)
        s.zona_lavado()
        s.digestores()
        xe = s.W + 0.3   # las chimeneas salen por la fachada este (en 400 m2 cruzan el modulo 2 bajo la losa)
        if s.pisos == 1:
            s.escalera_emergencia(s.W + 0.05, 5.95, "y", +1)
        else:
            s.torre_emergencia(s.W + 0.05, 5.95)
        s.chimenea("Chimenea de caldera", [b["humos"], (6.75, b["humos"][1], 3.05), (6.75, 2.55, 3.05), (xe, 2.55, 3.05), (xe, 2.55, s.ZTOP + LOSA + PRETIL + 1.5)])
        s.chimenea("Chimenea del horno", [h["humos"], (9.1, h["humos"][1], 3.05), (9.1, 2.0, 3.05), (xe, 2.0, 3.05), (xe, 2.0, s.ZTOP + LOSA + PRETIL + 1.5)])
        rec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "v4_linea", "energia_planta.json"))).get("M%d" % s.v, {}).get("recovery_kW", 0)
        s.add("TUB", "Economizador de humos (agua caliente, %.0f kW con condensador de vapores y enfriador de biochar)" % rec,
              cajab(xe - 0.3, 1.7, xe + 0.3, 2.85, 3.6, 4.6), C["inox"], cat="ducto", capa="exterior")
        s.notas_arq.append("CALOR (E): sin patio de secado. La torta va humeda a la extraccion en temporada y solo se seca el excedente "
                           "para guardar pacas (22 %% del ano); el economizador en las chimeneas, el condensador de vapores y el enfriador "
                           "de biochar dan %.0f kW de agua caliente a la extraccion y al secadero (pyrocell/scripts/energy_options.py)." % rec)

        # ---- Tuberias
        s.tubo("Agua de lavado", [(-0.6, 2.75, 2.6), (1.6, 2.75, 2.6), (1.6, 2.75, 1.25)], 0.025, "agua")
        s.tubo("Licor de prensa a digestor", [a["licor"], (a["licor"][0], 4.6, 0.5), (-1.0, 4.6, 0.5)], 0.04, "licor")
        s.tubo("Licores de extraccion a digestor", [(5.5, 5.2, 0.3), (5.85, 5.2, 0.3), (5.85, 5.2, 2.9), (5.85, 5.45, 2.9), (-1.0, 5.45, 2.9), (-1.0, 5.45, 0.55), (-1.0, 4.65, 0.55)], 0.04, "licor")
        s.tubo("Biogas a caldera", [(-1.0, 5.65, 3.0), (7.7, 5.65, 3.0), (7.7, 5.65, 3.45), (7.7, 0.6, 3.45), (7.25, 0.6, 3.45),
                                    (7.25, 0.6, b["quemador"][2]), b["quemador"]], 0.035, "biogas")
        s.tubo("Biogas al quemador del horno", [(7.7, h["quemador"][1], 3.45), h["quemador"][:2] + (3.45,), h["quemador"]], 0.03, "biogas")
        s.tubo("Biogas a antorcha", [(-1.0, 5.65, 3.0), (-0.5, 5.65, 3.0), (-0.5, 7.9, 3.0), (-1.4, 7.9, 3.0), (-1.4, 7.9, 3.5)], 0.03, "biogas")
        s.tubo("Gas de pirolisis a ciclon", [h["gas"], (9.1, h["gas"][1], 2.35), (9.1, 4.62, 2.35), (9.35, 4.62, 2.35), (9.35, 4.62, 1.55)], 0.05, "gas_pir")
        s.tubo("Gas de ciclon a condensador", [cy_, (9.1, 4.85, 2.55), (9.1, 5.42, 2.55), cd], 0.05, "gas_pir")
        s.tubo("Gas no condensable al quemador", [(9.27, 5.42, 1.2), (9.6, 5.42, 1.2), (9.6, 5.42, 2.75), (8.3, 5.42, 2.75),
                                                  (8.3, h["quemador"][1] + 0.1, 2.75), (8.3, h["quemador"][1] + 0.1, h["quemador"][2])], 0.035, "gas_pir")
        s.tubo("Vapor vivo caldera-motor", [b["vapor"], (6.75, b["vapor"][1], 2.45), (6.3, b["vapor"][1], 2.45), (6.3, m["entrada"][1], 2.45), m["entrada"]], 0.03, "vapor")
        s.tubo("Vapor de escape al secadero", [m["escape"], (6.3, m["escape"][1], 2.65), (6.3, 0.45, 2.65), (7.65, 0.45, 2.65), (7.65, 0.45, Z1 + 2.65), (0.6, 0.45, Z1 + 2.65)], 0.05, "escape")
        for x in (1.6, 4.2):
            s.tubo("Bajante a aerotermo", [(x, 0.45, Z1 + 2.65), (x, 0.45, Z1 + 2.5)], 0.03, "escape", capa="alto")
        s.tubo("Retorno de condensado", [(1.6, 0.4, Z1 + 1.9), (1.6, 0.3, Z1 + 0.12), (7.8, 0.3, Z1 + 0.12), (7.8, 0.3, 2.75), (7.8, 4.9, 2.75), (6.75, 4.9, 2.75), wt], 0.02, "condensado")
        s.tubo("Agua de alimentacion a caldera", [(6.4, 4.9, 0.25), (6.4, 3.6, 0.25), (7.32, 3.6, 0.25), (7.32, 1.65, 0.25), b["alim"]], 0.02, "agua")
        s.tubo("Agua de proceso a reactores", [(6.75, 4.6, 1.6), (6.75, 4.6, 2.75), (5.1, 4.6, 2.75), (5.1, 1.7, 2.75), (5.1, 1.7, zr[0] + 0.05)], 0.02, "condensado")
        s.charola("Charola electrica PA", [(9.0, 5.0, ZT - 0.6), (0.5, 5.0, ZT - 0.6)], piso=1)
        s.charola("Charola electrica bajante", [(7.98, 6.2, Z1 + 0.1), (7.98, 6.2, H_PB - 0.6)], piso=0)
        s.charola("Charola electrica PB", [(7.98, 6.2, H_PB - 0.6), (0.5, 6.2, H_PB - 0.6)], piso=0)
        s.charola("Charola electrica PB sala caliente", [(7.72, 6.2, H_PB - 0.6), (7.72, 0.5, H_PB - 0.6)], piso=0)
        return filas

    # ================================================================
    #          MODULO 2 (10 x 10 m al este): solo en la opcion de 400 m2
    # ================================================================
    def fachada_m2(s, X=10.0, este=True):
        """Huecos de la fachada de un modulo de secado (x X a X+10). La cara este (solo el ultimo modulo)
        repite la del modulo 1 de 200 m2."""
        d = X - 10.0
        huecos = [("S", 12.0 + d, 14.8 + d, 0, 3.0)]                           # porton de pacas y big bags
        ventanas = [("N", 11.0 + d, 13.0 + d, 1.4, 2.2), ("N", 15.0 + d, 17.0 + d, 1.4, 2.2), ("N", 18.6 + d, 19.4 + d, 1.6, 2.2)]
        rejillas = [("S", 10.5 + d, 19.3 + d, Z1 + 2.75, Z1 + 3.25), ("N", 10.5 + d, 17.5 + d, Z1 + 2.75, Z1 + 3.25)]
        extractores = []
        if este:
            huecos += [("E", 6.2, 7.2, Z1, Z1 + 2.1),                               # salida de emergencia PA (como en 200 m2)
                       ("E", 1.85, 2.15, 2.85, 3.25), ("E", 2.4, 2.7, 2.85, 3.25),  # pasos de chimenea
                       ("E", 7.4, 8.3, 0, 2.1)]                                     # puerta de personal PB
            rejillas += [("E", 3.2, 5.2, 2.4, 3.2)]
            extractores += [("E", 2.0, Z1 + 2.3), ("E", 4.4, Z1 + 2.3)]
        return huecos, ventanas, rejillas, extractores

    def junta(s, X=10.0):
        """Muro entre modulos en x X-0.2 a X (en X = 10 donde estaba la fachada este de 200 m2). Cortafuego en la
        sala caliente. Puertas: corredor norte PB y corredor PA a la salida de emergencia."""
        n = int(X // 10)
        s.tabique("Junta modulo %d-%d PB%s" % (n, n + 1, " (cortafuego en sala caliente)" if n == 1 else ""), X - 0.2, 0.2, X, 9.8, 0,
                  puertas=[(X - 0.25, 5.97, X + 0.05, 6.78)], fuego=(n == 1))
        s.tabique("Junta modulo %d-%d PA" % (n, n + 1), X - 0.2, 0.2, X, 9.8, 1, puertas=[(X - 0.25, 6.2, X + 0.05, 7.2)])
        if n > 1:
            return
        s.notas_arq += ["Junta entre modulos en el eje x = 10 m: cortafuego de la sala caliente en PB; puertas al corredor norte PB y al corredor PA.",
                        "En 400 m2 la sala caliente pierde la rejilla este de 200 m2 (queda la del sur) y las chimeneas cruzan el modulo 2 a 3.05 m, bajo las vigas: P revisar ventilacion y ruta de chimeneas.",
                        "Modulo 2 PB: almacen de pacas y big bags con porton al sur, segundo sanitario y puerta de personal al este.",
                        "Modulo 2 PA: secadero adicional (S y R), aerotermos de vapor de escape, salida de emergencia al este (escalera exterior)."]

    def modulo_2(s, X=10.0):
        """Modulo de secado de 10 x 10 m en x X a X+10. En X = 10 es el modulo 2 de 400 m2; los siguientes
        (solo en 1000 m2) repiten su piso alto y usan la planta baja como almacen, sin sanitario."""
        d, n = X - 10.0, int(X // 10) + 1
        m = "" if n == 2 else " M%d" % n
        # ---- PB: almacen de pacas y sanitario 2
        s.libre("corredor PB modulo %d" % n, 0, X, 5.95, X + 9.8, 6.8)
        s.libre("frente del porton de pacas" + m, 0, X + 2.0, 0.2, X + 4.8, 5.95)
        if X + 10.0 >= s.W:
            s.libre("acceso PB este", 0, X + 8.0, 6.8, X + 9.8, 7.25)
        for i, (x, y) in enumerate(((10.4, 0.5), (10.4, 1.8), (10.4, 3.1), (15.2, 0.5), (15.2, 1.8), (15.2, 3.1),
                                    (16.7, 0.5), (16.7, 1.8), (16.7, 3.1))):
            s.tarima_pacas("Pacas secas M%d-%d" % (n, i + 1), x + d, y)
        s.bigbag("P Big bag de biochar (almacen)" + m, 11.2 + d, 4.8, 1.0)
        if n == 2:
            s.tabique("Muro sanitario 2 O", 15.05, 6.8, 15.2, 9.8, 0)
            s.tabique("Muro sanitario 2 S", 15.2, 6.8, 16.8, 6.92, 0, puertas=[(15.4, 6.75, 16.2, 6.97)])
            s.sanitario("Sanitario 2", 15.2, 6.92, 16.8, 9.8)
            s.rotulo("SERV", "sanitario 2", 15.25, 7.0, 2.4)
            s.persona("almacenista", 13.4, 3.5, ang=0)
        s.rotulo("PACA", "almacen de pacas y biochar", 10.4 + d, 5.3, 2.6)
        # ---- PA: secadero adicional
        s.libre("pasillo transversal PA modulo %d" % n, 1, X, 0.2, X + 1.2, 6.1)
        s.libre("pasillos entre carros 1 modulo %d" % n, 1, X, 1.7, X + 9.8, 2.9)
        s.libre("pasillos entre carros 2 modulo %d" % n, 1, X, 4.9, X + 9.8, 6.1)
        if n > 2:
            s.libre("corredor PA modulo %d" % n, 1, X, 6.1, X + 9.8, 7.3)
        filas = [(0.7, X + 1.3, X + 9.7), (2.9, X + 1.3, X + 9.7), (3.9, X + 1.3, X + 9.7), (7.35, X + 0.1, X + 9.7)]
        xs = (X + 2.0, X + 5.0, X + 8.0)
        for x in xs:
            s.aerotermo("V Aerotermo de vapor M%d" % n, x, 0.2, Z1 + 1.9)
        s.persona("operador de secadero %d" % n, X + 5.0, 2.3, ang=180, piso=1)
        s.sensor("AT-9%02d" % (n + 2), "detector de humo (secadero modulo %d)" % n, X + 5.0, 3.4, ZT - 0.2, 1)
        s.rotulo("S", "S/R secadero modulo %d" % n, X + 1.3, 5.2, Z1 + 2.6, piso=1)
        if X + 10.0 >= s.W:
            s.rotulo("EDIF", "salida de emergencia", X + 7.0, 6.4, Z1 + 2.4, piso=1)
        x0 = 7.65 if n == 2 else X - 2.0   # el cabezal sigue desde el ultimo aerotermo del modulo anterior
        # ---- tuberias del modulo 2: el cabezal de escape sigue al este, retorno de condensado al modulo 1
        s.tubo("Vapor de escape al secadero modulo %d" % n, [(x0, 0.45, Z1 + 2.65), (xs[-1], 0.45, Z1 + 2.65)], 0.05, "escape", capa="alto")
        for x in xs:
            s.tubo("Bajante a aerotermo M%d" % n, [(x, 0.45, Z1 + 2.65), (x, 0.45, Z1 + 2.5)], 0.03, "escape", capa="alto")
        s.tubo("Retorno de condensado modulo %d" % n, [(xs[-1], 0.4, Z1 + 1.9), (xs[-1], 0.3, Z1 + 0.12), (7.8 if n == 2 else X - 2.0, 0.3, Z1 + 0.12)], 0.02, "condensado")
        s.charola("Charola electrica PA modulo %d" % n, [(9.0 if n == 2 else X - 0.6, 5.0, ZT - 0.6), (X + 9.4, 5.0, ZT - 0.6)], piso=1)
        s.charola("Charola electrica PB modulo %d" % n, [(7.98 if n == 2 else X - 0.6, 6.2, H_PB - 0.6), (X + 9.4, 6.2, H_PB - 0.6)], piso=0)
        return filas

    # ================================================================
    #                    OPCIONES DE LA LINEA
    # ================================================================
    def layout_200(s):
        filas = s.modulo_1()
        s.secadero(filas)
        s.rotulo("S", "S/R secadero (%d+%d carros)" % (s.n_s, s.n_r), 0.4, 5.2, Z1 + 2.6, piso=1)

    def layout_400(s):
        filas = s.modulo_1(s.fachada_m2())
        s.junta()
        filas += s.modulo_2()
        s.secadero(filas)
        s.rotulo("S", "S/R secadero (%d+%d carros en 2 modulos)" % (s.n_s, s.n_r), 0.4, 5.2, Z1 + 2.6, piso=1)

    def layout_1000(s):
        """Ruta B a 5 t/d: modulo 1 + modulos de secado 2..5 al este."""
        xs = [10.0 * k for k in range(1, s.modulos)]
        fach = [s.fachada_m2(X, este=(X == xs[-1])) for X in xs]
        filas = s.modulo_1(tuple(sum((f[i] for f in fach), []) for i in range(4)))
        for X in xs:
            s.junta(X)
            filas += s.modulo_2(X)
        s.secadero(filas)
        s.notas_arq += ["1000 m2 (5 t/d, ruta B): la maquinaria del modulo 1 se dibuja con las medidas de 2 t/d (S); a 5 t/d reactores X, filtro prensa, prensa, caldera y horno deben crecer ~2.5x (P: cotizar, RFQ).",
                        "Las chimeneas cruzan %d m bajo la losa hasta la fachada este (P: mover salida al techo del modulo 1 o al sur)." % int(s.W - 9.8)]
        s.rotulo("S", "S/R secadero (%d+%d carros en %d modulos)" % (s.n_s, s.n_r, s.modulos), 0.4, 5.2, Z1 + 2.6, piso=1)

    # ================================================================
    #          OPCION VERTICAL (800 m2): pisos de secado apilados
    # ================================================================
    BAJANTE = (18.95, 8.5, 19.75, 9.3)   # bajante de pacas en la esquina noreste, igual en todos los pisos

    def fachada_pisos(s):
        """Huecos de los pisos 2.. : puerta de emergencia al este, ventilacion cruzada sur-norte, ventanas al norte."""
        h, v, r, e = [], [], [], []
        for k in range(2, s.pisos + 1):
            z = zp(k)
            h.append(("E", 6.2, 7.2, z, z + 2.1))
            r += [("S", 0.6, 19.4, z + 2.75, z + 3.25), ("N", 0.6, 4.0, z + 2.75, z + 3.25), ("N", 8.5, 18.6, z + 2.75, z + 3.25)]
            v += [("N", 10.5, 12.5, z + 1.4, z + 2.2), ("N", 14.5, 16.5, z + 1.4, z + 2.2), ("S", 9.5, 10.5, z, z + 2.2)]
            e += [("E", 2.4, z + 2.3), ("E", 4.6, z + 2.3)]
        return h, v, r, e

    def bajante_pacas(s):
        """Bajante vertical de pacas secas (kaizen: la paca baja por gravedad; el montacargas solo sube torta y residuo)."""
        x0, y0, x1, y1 = s.bajante
        t = 0.04
        for k in range(s.pisos + 1):
            z0 = zp(k)
            z1 = zp(k + 1) if k < s.pisos else zp(k) + 1.3
            tubo = cajab(x0, y0, x1, y1, max(z0, 0.6), z1).cut(cajab(x0 + t, y0 + t, x1 - t, y1 - t, 0, 99))
            partes = [tubo]
            if k == 0:   # tolva de descarga con big bag / carro de pacas debajo
                partes.append(cajab(x0, y0, x1, y1, 0.0, 0.55).cut(cajab(x0 + t, y0 + t, x1 - t, y1 + 1, 0.05, 0.6)))
            else:        # compuerta de carga en cada piso de secado
                partes.append(cajab(x0 + 0.1, y0 - 0.08, x1 - 0.1, y0, z0 + 0.8, z0 + 1.3))
                s.libre("acceso a la bajante de pacas piso %d" % k, k, 18.5, 7.3, 19.8, 8.4)
            s.add("PACA", "Bajante de pacas (nivel %d)" % k, comp(partes), C["inox"], piso=k, item="Bajante de pacas %d" % k)
        s.notas_arq.append("Bajante de pacas de 0.8 x 0.8 m en la esquina noreste, del piso %d a la PB, con compuerta en cada piso de secado (S: frenos de caida y control de polvo, P)." % s.pisos)

    def piso_secado(s, k):
        """Piso de secado estandar (pisos 2..): mismos pasillos, carros y servicios en cada uno (kaizen: trabajo estandar)."""
        z = zp(k)
        s.libre("corredor piso %d" % k, k, 0.2, 6.1, 19.8, 7.3)
        s.libre("pasillos entre carros 1 piso %d" % k, k, 0.2, 1.7, 19.8, 2.9)
        s.libre("pasillos entre carros 2 piso %d" % k, k, 0.2, 4.9, 19.8, 6.1)
        s.libre("pasillo transversal piso %d" % k, k, 9.4, 0.2, 10.6, 6.1)
        s.libre("llegada de escalera piso %d" % k, k, 4.2, 7.3, 5.7, 9.8)
        s.libre("vestibulo montacargas piso %d" % k, k, 5.85, 7.3, 8.05, 7.6)
        s.escalera_u(zp(k - 1), z - zp(k - 1), " piso %d" % k, pisos=(k - 1, k))
        xs = (1.6, 4.2, 12.0, 15.0, 18.0)
        for x in xs:
            s.aerotermo("V Aerotermo de vapor piso %d" % k, x, 0.2, z + 1.9, piso=k)
        s.tubo("Vapor de escape al secadero piso %d" % k, [(19.3, 0.45, z + 2.65), (xs[0], 0.45, z + 2.65)], 0.05, "escape", capa=capa_piso(k))
        for x in xs:
            s.tubo("Bajante a aerotermo piso %d" % k, [(x, 0.45, z + 2.65), (x, 0.45, z + 2.5)], 0.03, "escape", capa=capa_piso(k))
        s.tubo("Retorno de condensado piso %d" % k, [(xs[0], 0.4, z + 1.9), (xs[0], 0.3, z + 0.12), (19.5, 0.3, z + 0.12)], 0.02, "condensado", capa=capa_piso(k))
        s.charola("Charola electrica piso %d" % k, [(7.98, 5.0, z + H_PA - 0.6), (0.5, 5.0, z + H_PA - 0.6), (19.4, 5.0, z + H_PA - 0.6)], piso=k)
        s.persona("operador de secadero piso %d" % k, 10.0, 3.4, ang=180, piso=k)
        s.sensor("AT-9%02d" % (10 + k), "detector de humo (secadero piso %d)" % k, 10.0, 4.4, z + H_PA - 0.2, k)
        s.rotulo("S", "piso %d: secado S/R" % k, 0.5, 6.4, z + 2.6, piso=k)
        return [(0.7, 0.4, 19.7, k), (2.9, 0.4, 19.7, k), (3.9, 0.4, 19.7, k), (7.35, 8.1, 19.7, k)]

    def layout_800(s):
        """Ruta B a 5 t/d hacia arriba: la opcion de 400 m2 (PB + PA) mas pisos de secado identicos."""
        s.bajante = s.BAJANTE
        f400, fup = s.fachada_m2(), s.fachada_pisos()
        filas = s.modulo_1(tuple(a + b for a, b in zip(f400, fup)))
        s.junta()
        filas += s.modulo_2()
        for k in range(2, s.pisos + 1):
            filas += s.piso_secado(k)
        s.bajante_pacas()
        zt = zp(s.pisos) + 2.65
        s.tubo("Montante de vapor de escape", [(18.0, 0.45, Z1 + 2.65), (19.3, 0.45, Z1 + 2.65), (19.3, 0.45, zt)], 0.06, "escape", capa="alto")
        s.tubo("Montante de retorno de condensado", [(19.5, 0.3, zp(s.pisos) + 0.12), (19.5, 0.3, Z1 + 0.12), (18.0, 0.3, Z1 + 0.12)], 0.025, "condensado", capa="alto")
        s.charola("Charola electrica montante", [(7.98, 5.0, ZT - 0.6), (7.98, 5.0, zp(s.pisos) + H_PA - 0.6)], piso=1)
        s.secadero(filas)
        viajes = 5.0 * (714 + 81.4 / 0.22) / 1000 / 0.9   # t/d de torta + residuo humedo (E) / 0.9 t por viaje
        s.notas_arq += [
            "OPCION VERTICAL (kaizen, 2026-12-18): huella de 20 x 10 m igual a la de 400 m2. PB y PA son la opcion de 400 m2 sin cambios; se agregan %d pisos de secado identicos." % (s.pisos - 1),
            "Flujo: la torta y el residuo suben una vez por el montacargas (~%.0f viajes/d de 0.9 t, E); la paca seca baja por gravedad por la bajante. El montacargas no baja carga." % viajes,
            "Calor: la sala caliente esta en PB y el montante de vapor de escape alimenta 5 aerotermos por piso; el aire humedo sale por rejillas sur-norte de cada piso (P: modelar el tiro).",
            "Un solo montacargas es el cuello de botella: si falla, se para el secado de arriba (P: segundo montacargas o polipasto de respaldo).",
            "Estructura de %d niveles (%.1f m a azotea) en zona de huracanes: P calculo estructural y de viento; pisos de secado sin muros interiores (P: compartimentacion contra fuego)." % (s.pisos + 1, s.ZTOP + LOSA),
            "Maquinaria del modulo 1 dibujada con medidas de 2 t/d (S); a 5 t/d crece ~2.5x (P: cotizar)."]
        s.rotulo("S", "S/R secadero (%d+%d carros en %d niveles)" % (s.n_s, s.n_r, s.pisos), 0.4, 5.2, Z1 + 2.6, piso=1)


def main():
    import json
    sel = os.environ.get("PYROCELL_VARIANTE")
    resumen = {}
    for var in ([int(sel)] if sel else sorted(VARIANTES)):
        pl = Planta(var)
        errores = pl.construir()
        resumen["M%d" % var] = dict(building_m2=var, modules=pl.modulos, levels=pl.pisos + 1, footprint_m2=pl.W * pl.D, carts_S=pl.n_s, carts_R=pl.n_r, cart_bed_m2=CAMA,
                                    drying_area_S_m2=pl.n_s * CAMA, drying_area_R_m2=pl.n_r * CAMA, machinery_t_d=pl.T_dis,
                                    cad_drying_cap_t_d={str(TASA): round(pl.cap_sec, 3), str(TASA_SENS): round(pl.cap_sec_sens, 3)},
                                    cad_water_kg_per_t=dict(cake_to_bale=AGUA_TORTA_A_PACA, residue_to_bale=AGUA_RESIDUO),
                                    clash_problems=len(errores))
        print("VARIANTE %d: %d problemas" % (var, len(errores)))
        for e in errores:
            print("  ", e)
    if not sel:
        os.makedirs(OUT_V4, exist_ok=True)
        with open(os.path.join(OUT_V4, "linea_resumen.json"), "w") as f:
            json.dump({"_note": "Generated by cad/planta_pyrocell.py v4. Drying areas are what fits in the CAD layout.", **resumen}, f, indent=1)
    if GUI and os.environ.get("PYROCELL_SALIR"):
        os._exit(0)


if not os.environ.get("PYROCELL_SOLO_IMPORTAR"):   # exportar_web.py importa el modulo sin construir todo
    main()
