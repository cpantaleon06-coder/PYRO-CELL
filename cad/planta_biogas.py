"""Planta de biogas independiente (Carlo 2026-12-18): sargazo fresco -> digestion humeda -> motores (CHP).

Lee los tamanos de cad/biogas/diseno_biogas.json (generado por pyrocell/scripts/biogas_plant.py) y arma la
planta de conjunto en FreeCAD. Revision automatica: todo dentro de la cerca y separacion minima entre
equipos (S: 3 m acceso de mantenimiento; 15 m de la antorcha a todo).

Uso:  freecadcmd cad/planta_biogas.py           (modelo .FCStd + revision)
      freecad cad/planta_biogas.py              (ademas capturas PNG; PYROCELL_SALIR=1 cierra al final)
Medidas de equipo y obra civil: S. Rendimiento de biogas: ver docs/plan-maestro/biogas-planta-v0.md.
"""
import json
import math
import os

import FreeCAD as App
import Part

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biogas")
GUI = App.GuiUp
if GUI:
    import FreeCADGui as Gui
M = 1000.0
SITIO = (170.0, 140.0)      # cerca, m (S)
SEP, SEP_ANTORCHA = 3.0, 15.0
CONT = (12.2, 2.5, 2.9)     # contenedor de 40 pies del motor-generador

COL = dict(concreto=(0.78, 0.78, 0.75), membrana=(0.30, 0.45, 0.30), acero=(0.55, 0.57, 0.60), nave=(0.92, 0.90, 0.86),
           asfalto=(0.45, 0.45, 0.45), sargazo=(0.55, 0.45, 0.15), agua=(0.35, 0.60, 0.85), motor=(0.20, 0.45, 0.30),
           biogas=(0.95, 0.60, 0.00), torta=(0.35, 0.28, 0.20), rojo=(0.80, 0.10, 0.10), pasto=(0.62, 0.72, 0.50))


def V(x, y, z):
    return App.Vector(x * M, y * M, z * M)


def cajab(x0, y0, x1, y1, z0, z1):
    return Part.makeBox((x1 - x0) * M, (y1 - y0) * M, (z1 - z0) * M, V(x0, y0, z0))


def cil(x, y, z, r, h):
    return Part.makeCylinder(r * M, h * M, V(x, y, z))


def domo(x, y, z, r, h):
    """Casquete esferico de radio de base r y altura h (cubierta de doble membrana)."""
    R = (r * r + h * h) / (2 * h)
    return Part.makeSphere(R * M, V(x, y, z + h - R)).common(cil(x, y, z, r, h + 0.01))


def barra(a, b, r):
    a, b = V(*a), V(*b)
    return Part.makeCylinder(r * M, (b - a).Length, a, b - a)


def hueco(a, b):
    """Distancia libre entre dos huellas (rectangulo o circulo inscrito en su caja)."""
    if a[6] and b[6]:
        ca, cb = ((a[1] + a[3]) / 2, (a[2] + a[4]) / 2), ((b[1] + b[3]) / 2, (b[2] + b[4]) / 2)
        return math.dist(ca, cb) - a[6] - b[6]
    if a[6] or b[6]:
        c, q = (a, b) if a[6] else (b, a)
        cx, cy = (c[1] + c[3]) / 2, (c[2] + c[4]) / 2
        dx, dy = max(q[1] - cx, 0, cx - q[3]), max(q[2] - cy, 0, cy - q[4])
        return math.hypot(dx, dy) - c[6]
    return max(b[1] - a[3], a[1] - b[3], b[2] - a[4], a[2] - b[4])


assert abs(hueco(("a", 0, 0, 2, 2, 0, 1), ("b", 5, 0, 7, 2, 0, 1)) - 3) < 1e-9          # dos circulos
assert abs(hueco(("a", 0, 0, 2, 2, 0, 1), ("b", 4, 0, 6, 2, 0, 0)) - 2) < 1e-9          # circulo y caja
assert abs(hueco(("a", 0, 0, 2, 2, 0, 0), ("b", 3, 3, 4, 4, 0, 0)) - 1) < 1e-9          # cajas en diagonal: max de ejes


class Planta:
    def __init__(s, d):
        s.d = d
        s.doc = App.newDocument("PyroCell_biogas")
        s.huellas = []          # (nombre, x0, y0, x1, y1, separacion, radio): radio > 0 = huella circular
        s.rotulos = []
        s.objs = {}

    def add(s, grupo, nombre, sh, color, huella=None, sep=SEP, radio=0.0):
        o = s.doc.addObject("Part::Feature", nombre.replace(" ", "_")[:60])
        o.Label, o.Shape = nombre, sh
        if GUI:
            o.ViewObject.ShapeColor = color
        s.objs.setdefault(grupo, []).append(o)
        if huella:
            s.huellas.append((nombre, *huella, sep, radio))
        return o

    def rotulo(s, texto, x, y, z=0.3, size=2.2):
        s.rotulos.append((texto, x, y, z, size))

    def tanque(s, grupo, nombre, x, y, r, h, color=COL["concreto"], tapa=None, sep=SEP):
        sh = cil(x, y, 0, r, h).cut(cil(x, y, 0.3, r - 0.3, h))
        s.add(grupo, nombre, sh, color, (x - r, y - r, x + r, y + r), sep, r)
        if tapa:
            s.add(grupo, nombre + " cubierta", domo(x, y, h, r, tapa), COL["membrana"])
        s.rotulo(nombre, x - r * 0.7, y)

    def nave(s, grupo, nombre, x0, y0, x1, y1, h, abierta=""):
        """Nave de acero con lamina: muros, techo a dos aguas simple (losa) y portones en las caras de 'abierta'."""
        e = 0.2
        sh = cajab(x0, y0, x1, y1, 0, h).cut(cajab(x0 + e, y0 + e, x1 - e, y1 - e, 0.01, h - e))
        for cara in abierta:
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            hue = {"S": cajab(xm - 3, y0 - 0.1, xm + 3, y0 + e + 0.1, 0, 5.5), "N": cajab(xm - 3, y1 - e - 0.1, xm + 3, y1 + 0.1, 0, 5.5),
                   "W": cajab(x0 - 0.1, ym - 3, x0 + e + 0.1, ym + 3, 0, 5.5), "E": cajab(x1 - e - 0.1, ym - 3, x1 + 0.1, ym + 3, 0, 5.5)}[cara]
            sh = sh.cut(hue)
        o = s.add(grupo, nombre, sh, COL["nave"], (x0, y0, x1, y1))
        if GUI:
            o.ViewObject.Transparency = 35
        s.rotulo(nombre, x0 + 1, y1 - 3)

    # ---------------- Areas ----------------
    def sitio(s):
        W, D = SITIO
        s.add("sitio", "Terreno", cajab(-5, -5, W + 5, D + 5, -0.3, -0.05), COL["pasto"])
        cerca = [barra((0, 0, 0), (0, D, 0), 0.05)]
        for a, b in (((0, D), (W, D)), ((W, D), (W, 0)), ((W, 0), (36, 0)), ((22, 0), (0, 0))):
            cerca.append(barra((a[0], a[1], 1.0), (b[0], b[1], 1.0), 0.04))
            cerca.append(barra((a[0], a[1], 2.0), (b[0], b[1], 2.0), 0.04))
        s.add("sitio", "Cerca perimetral (porton sur)", Part.makeCompound(cerca), COL["acero"])
        vias = [cajab(22, -5, 36, 34, -0.05, 0.0), cajab(22, 30, 160, 36, -0.05, 0.0), cajab(68, 36, 76, 134, -0.05, 0.0),
                cajab(76, 92, 160, 98, -0.05, 0.0), cajab(154, 36, 160, 92, -0.05, 0.0)]
        s.add("sitio", "Vialidades", Part.makeCompound(vias), COL["asfalto"])

    def acceso(s):
        s.add("acceso", "Bascula camionera 18 x 3.5 m", cajab(24.5, 8, 33.5, 26, 0, 0.3), COL["acero"], (24.5, 8, 33.5, 26), 1.0)
        s.add("acceso", "Caseta de vigilancia", cajab(38, 8, 42, 12, 0, 3), COL["nave"], (38, 8, 42, 12))
        s.nave("acceso", "Oficinas, control y laboratorio", 4, 6, 20, 20, 4)
        s.add("acceso", "Estacionamiento", cajab(4, 22, 20, 28, 0, 0.05), COL["asfalto"])
        s.tanque("acceso", "Tanque de agua dulce", 52, 18, 3.0, 5)
        s.add("acceso", "Camion de sargazo", Part.makeCompound([cajab(26, 14, 32, 16.5, 0.5, 3.5), cajab(26, 16.5, 32, 19, 0.5, 2.8)]),
              COL["rojo"])

    def recepcion(s):
        """Nave cerrada (olores): piso de descarga, trommel de enjuague, desarenador y trituradora."""
        x0, y0, x1, y1 = 4, 40, 64, 66
        s.nave("recepcion", "Nave de recepcion y pretratamiento", x0, y0, x1, y1, 9, abierta="SE")
        s.add("recepcion", "Piso de descarga con sargazo", cajab(6, 42, 28, 64, 0, 1.6), COL["sargazo"])
        s.add("recepcion", "Trommel de enjuague 2.5 x 10 m", barra((32, 56, 2.5), (42, 56, 2.0), 1.25), COL["acero"])
        s.add("recepcion", "Desarenador", cajab(32, 44, 46, 48, -1.5, 0.4).cut(cajab(32.2, 44.2, 45.8, 47.8, -1.3, 0.5)), COL["concreto"])
        s.add("recepcion", "Trituradora", cajab(46, 54, 50, 58, 0, 3), COL["acero"])
        s.tanque("recepcion", "Tanque de premezcla", 56, 51, 3.5, 5, sep=0.5)
        s.huellas.pop()   # dentro de la nave

    def ensilado(s):
        """Bunkers de ensilado para la temporada (volumen del JSON), muros de concreto en U abiertos al este."""
        area = s.d["silo_m3"] / s.d["silo_wall_m"]
        n, ancho = 4, 14.0
        largo = area / (n * ancho)
        x0, y0 = 4.0, 72.0
        h = s.d["silo_wall_m"]
        muros = []
        for i in range(n + 1):
            y = y0 + i * (ancho + 0.4)
            muros.append(cajab(x0, y, x0 + largo, y + 0.4, 0, h))
        muros.append(cajab(x0 - 0.4, y0, x0, y0 + n * (ancho + 0.4) + 0.4, 0, h))
        s.add("ensilado", "Bunkers de ensilado (%d x %.0f x %.0f m)" % (n, ancho, largo), Part.makeCompound(muros), COL["concreto"],
              (x0 - 0.4, y0, x0 + largo, y0 + n * (ancho + 0.4) + 0.4))
        for i in range(n):
            y = y0 + 0.4 + i * (ancho + 0.4)
            s.add("ensilado", "Sargazo ensilado %d (lona)" % (i + 1), cajab(x0, y, x0 + largo * (1 - 0.2 * i), y + ancho, 0, h - 0.3), COL["sargazo"])
        s.rotulo("Ensilado %.0f m3 (%.0f dias)" % (s.d["silo_m3"], s.d["storage_days"]), x0 + 2, y0 + 30, h + 0.5)
        s.ensilado_x1 = x0 + largo

    def digestion(s):
        n, r, h = s.d["n_dig"], s.d["D_dig_m"] / 2, s.d["H_liq_m"] + 1.0
        paso = 2 * r + 7.0
        cols = 2
        s.centros = []
        for i in range(n):
            x = 90 + (i % cols) * paso
            y = 50 + (i // cols) * paso
            s.centros.append((x, y))
            s.tanque("digestion", "Digestor %d (%.0f m3)" % (i + 1, s.d["V_each_m3"]), x, y, r, h, tapa=6.0)
        xm = 90 + paso / 2
        ym = 50 + (math.ceil(n / cols) - 1) * paso / 2
        s.add("digestion", "Cuarto de bombas y calefaccion", cajab(xm - 3.5, ym - 3.5, xm + 3.5, ym + 3.5, 0, 4), COL["nave"], (xm - 3.5, ym - 3.5, xm + 3.5, ym + 3.5), 1.0)
        tubos = [barra((59.5, 51, 1.0), (xm - 3.5, ym, 1.0), 0.15)]
        for x, y in s.centros:
            tubos.append(barra((xm, ym, 2.5), (x, y, 2.5), 0.12))
        s.add("digestion", "Tuberia de alimentacion y recirculacion", Part.makeCompound(tubos), (0.10, 0.45, 0.20))
        s.tanque("digestion", "Tanque de digestato (post-digestor)", 140, 52, 9.0, 7, tapa=4.0)
        s.xm, s.ym = xm, ym

    def gas(s):
        """Linea de gas: domos -> desulfuracion biologica -> enfriador -> carbon activado -> motores / antorcha."""
        s.tanque("gas", "Desulfuracion biologica", 112, 18, 1.8, 10, color=COL["acero"])
        s.add("gas", "Enfriador y carbon activado", Part.makeCompound([cajab(117, 15, 121, 21, 0, 2.5), cil(124, 16, 0, 0.8, 3.0), cil(124, 20, 0, 0.8, 3.0)]),
              COL["acero"], (117, 15, 125, 21))
        n = s.d["n_chp_user70"]
        x0 = 130.0
        for i in range(n):
            y = 6.0 + i * (CONT[1] + 3.0)
            fase = "" if i < s.d["n_chp_salgado"] else " (fase 2)"
            sh = Part.makeCompound([cajab(x0, y, x0 + CONT[0], y + CONT[1], 0, CONT[2]),
                                    cil(x0 + 10.5, y + 1.25, CONT[2], 0.25, 3.0)])
            s.add("gas", "Motor-generador %d, %d kWe%s" % (i + 1, s.d["chp_unit_kwe"], fase), sh, COL["motor"], (x0, y, x0 + CONT[0], y + CONT[1]), 1.5)
        s.add("gas", "Transformador y tablero de interconexion", cajab(146, 6, 152, 11, 0, 2.5), COL["acero"], (146, 6, 152, 11))
        s.add("gas", "Antorcha de emergencia", Part.makeCompound([cil(165, 50, 0, 0.6, 1.0), cil(165, 50, 1.0, 0.35, 8.0)]), COL["acero"],
              (164.4, 49.4, 165.6, 50.6), SEP_ANTORCHA, 0.6)
        s.rotulo("Antorcha", 161, 53)
        s.rotulo("Motores CHP", 130, 2)
        lin = [barra((x, y, s.d["H_liq_m"] + 1.5), (x, y - s.d["D_dig_m"] / 2 - 2, s.d["H_liq_m"] + 1.5), 0.1) for x, y in s.centros]
        yb = 50 - s.d["D_dig_m"] / 2 - 2
        lin += [barra((min(x for x, _ in s.centros), yb, s.d["H_liq_m"] + 1.5), (max(x for x, _ in s.centros), yb, s.d["H_liq_m"] + 1.5), 0.15),
                barra((112, yb, s.d["H_liq_m"] + 1.5), (112, 18, 10.0), 0.15),
                barra((121, 18, 2.0), (130, 18, 2.0), 0.1), barra((130, 18, 2.0), (130, 6, 2.0), 0.1),
                barra((125, 18, 2.0), (125, 27, 2.0), 0.08), barra((125, 27, 2.0), (165, 27, 2.0), 0.08), barra((165, 27, 2.0), (165, 49.4, 2.0), 0.08)]
        for x, y in s.centros:
            lin.append(barra((x, y, s.d["H_liq_m"] + 1.0), (x, y, s.d["H_liq_m"] + 1.5), 0.1))
        s.add("gas", "Tuberia de biogas", Part.makeCompound(lin), COL["biogas"])

    def digestato(s):
        s.nave("digestato", "Deshidratacion (prensas de tornillo)", 127, 72, 153, 88, 7, abierta="S")
        s.add("digestato", "Prensa de tornillo 1", cajab(131, 76, 139, 78, 0, 2.2), COL["acero"])
        s.add("digestato", "Prensa de tornillo 2", cajab(131, 81, 139, 83, 0, 2.2), COL["acero"])
        s.nave("digestato", "Bodega de torta (%.0f t/d a relleno)" % s.d["cake_t_d"], 127, 100, 153, 116, 6, abierta="S")
        s.add("digestato", "Torta de digestato", cajab(129, 102, 151, 112, 0, 2.0), COL["torta"])
        s.tanque("digestato", "Tanque de filtrado (%.0f m3/d)" % s.d["filtrate_m3_d"], 162, 108, 5.0, 6)
        s.add("digestato", "Laguna de lixiviados y pluvial", cajab(80, 104, 112, 124, -1.5, -0.05), COL["agua"], (80, 104, 112, 124))

    # ---------------- Revision ----------------
    def verificar(s):
        W, D = SITIO
        err = []
        for n, x0, y0, x1, y1, _, _ in s.huellas:
            if x0 < 0 or y0 < 0 or x1 > W or y1 > D:
                err.append("fuera de la cerca: " + n)
        for i, a in enumerate(s.huellas):
            for b in s.huellas[i + 1:]:
                if hueco(a, b) < max(a[5], b[5]):
                    err.append("separacion < %.1f m: %s / %s" % (max(a[5], b[5]), a[0], b[0]))
        return err

    def construir(s):
        for paso in (s.sitio, s.acceso, s.recepcion, s.ensilado, s.digestion, s.gas, s.digestato):
            paso()
        for g, objs in s.objs.items():
            grp = s.doc.addObject("App::DocumentObjectGroup", g)
            for o in objs:
                grp.addObject(o)
        s.doc.recompute()
        err = s.verificar()
        os.makedirs(OUT, exist_ok=True)
        s.doc.saveAs(os.path.join(OUT, "PyroCell_biogas_%dtd.FCStd" % s.d["F_t_d"]))
        if GUI:
            s.capturas()
        return err

    def capturas(s):
        import Draft
        for t, x, y, z, size in s.rotulos:
            o = Draft.make_text([t], App.Placement(V(x, y, z + 16), App.Rotation()))
            o.ViewObject.FontSize = size * M
            o.ViewObject.TextColor = (0.05, 0.05, 0.05)
        Gui.Selection.clearSelection()
        Gui.Selection.clearPreselection()
        Gui.SendMsgToActiveView("ViewFit")
        v = Gui.activeDocument().activeView()
        base = os.path.join(OUT, "biogas_%dtd_" % s.d["F_t_d"])
        textos = [o for o in s.doc.Objects if o.TypeId.startswith("App::FeaturePython") or "Text" in o.TypeId]

        def foto(nombre, vista, rot=True):
            for o in textos:
                o.ViewObject.Visibility = rot
            getattr(v, vista)()
            v.fitAll()
            Gui.updateGui()
            v.saveImage(base + nombre + ".png", 1800, 1200, "White")

        foto("conjunto", "viewTop")
        foto("exterior", "viewIsometric", rot=False)
        for o in s.objs["recepcion"] + s.objs["digestato"]:
            if o.Label.startswith(("Nave", "Deshidratacion", "Bodega")):
                o.ViewObject.Transparency = 75
        foto("iso_equipos", "viewIsometric", rot=False)
        for o in textos:
            o.ViewObject.Visibility = True


def main():
    d = json.load(open(os.path.join(OUT, "diseno_biogas.json")))
    pl = Planta(d)
    err = pl.construir()
    print("BIOGAS %d t/d: %d digestores de %.0f m3 (D %.1f m), %d motores, ensilado %.0f m3; %d problemas" % (
        d["F_t_d"], d["n_dig"], d["V_each_m3"], d["D_dig_m"], d["n_chp_user70"], d["silo_m3"], len(err)))
    for e in err:
        print("  ", e)
    if GUI and os.environ.get("PYROCELL_SALIR"):
        os._exit(0)


main()
