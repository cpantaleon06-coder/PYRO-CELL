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
SITIO = (0.0, 12.0, 134.0, 126.0)   # cerca x0, y0, x1, y1, m (S): 134 x 114 m; rev. 1 tenia 170 x 140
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
    # Distribucion compacta (rev. 2, Carlo 2026-12-18 "se desperdicia espacio"): tres franjas de proceso
    # oeste -> este (solidos | digestion | gas y energia), una sola calle perimetral en U y el patio del
    # cargador entre la nave y los silos.
    def sitio(s):
        X0, Y0, W, D = SITIO
        s.add("sitio", "Terreno", cajab(X0 - 4, Y0 - 4, W + 4, D + 4, -0.3, -0.05), COL["pasto"])
        cerca = []
        for a, b in (((10, Y0), (W, Y0)), ((W, Y0), (W, D)), ((W, D), (X0, D)), ((X0, D), (X0, Y0))):
            for z in (1.0, 2.0):
                cerca.append(barra((a[0], a[1], z), (b[0], b[1], z), 0.04))
        s.add("sitio", "Cerca perimetral (porton suroeste)", Part.makeCompound(cerca), COL["acero"])
        vias = [cajab(2, Y0 - 4, 10, 106, -0.05, 0.0),        # calle oeste: porton, bascula, nave, silos
                cajab(10, 16, 132, 22, -0.05, 0.0),       # calle sur: nave, digestores, motores
                cajab(10, 100, 132, 106, -0.05, 0.0),     # calle norte: deshidratacion y torta
                cajab(10, 48, 70, 58, -0.05, 0.0)]        # patio del cargador entre nave y silos
        s.add("sitio", "Vialidades y patio de maniobras", Part.makeCompound(vias), COL["asfalto"])

    def acceso(s):
        s.add("acceso", "Bascula camionera 18 x 3.5 m", cajab(4.25, 24, 7.75, 42, 0, 0.3), COL["acero"], (4.25, 24, 7.75, 42), 0.0)
        s.add("acceso", "Caseta de vigilancia", cajab(11, 12.5, 14, 15.5, 0, 3), COL["nave"], (11, 12.5, 14, 15.5), 0.5)
        s.nave("acceso", "Oficinas, control y laboratorio", 52, 36, 66, 45, 4)
        s.add("acceso", "Estacionamiento", cajab(59, 24, 71, 33, 0, 0.05), COL["asfalto"])
        s.tanque("acceso", "Tanque de agua dulce", 54, 29, 3.0, 5)
        s.add("acceso", "Camion de sargazo en bascula", Part.makeCompound([cajab(4.5, 26, 7.5, 32, 0.5, 3.5), cajab(4.5, 32, 7.5, 34.5, 0.5, 2.8)]),
              COL["rojo"])

    def recepcion(s):
        """Nave cerrada (olores) de 32 x 22 m: piso de descarga para ~1 dia, trommel, desarenador, trituradora, premezcla."""
        s.nave("recepcion", "Nave de recepcion y pretratamiento", 14, 24, 46, 46, 9, abierta="WN")
        s.add("recepcion", "Piso de descarga con sargazo", cajab(16, 26, 28, 44, 0, 1.6), COL["sargazo"])
        s.add("recepcion", "Trommel de enjuague 2.5 x 10 m", barra((29, 39, 2.5), (39, 39, 2.0), 1.25), COL["acero"])
        s.add("recepcion", "Desarenador", cajab(29, 27, 41, 31, -1.5, 0.4).cut(cajab(29.2, 27.2, 40.8, 30.8, -1.3, 0.5)), COL["concreto"])
        s.add("recepcion", "Trituradora", cajab(40, 34, 43, 37, 0, 3), COL["acero"])
        s.tanque("recepcion", "Tanque de premezcla", 42.5, 28.5, 2.5, 5, sep=0.5)
        s.huellas.pop()   # dentro de la nave

    def ensilado(s):
        """Bunkers de ensilado abiertos al sur, frente al patio del cargador y la puerta norte de la nave."""
        n, ancho, h = 4, 14.0, s.d["silo_wall_m"]
        largo = s.d["silo_m3"] / h / (n * ancho)
        x0, y0 = 12.0, 58.0
        muros = [cajab(x0 + i * (ancho + 0.4), y0, x0 + i * (ancho + 0.4) + 0.4, y0 + largo, 0, h) for i in range(n + 1)]
        x1 = x0 + n * (ancho + 0.4) + 0.4
        muros.append(cajab(x0, y0 + largo, x1, y0 + largo + 0.4, 0, h))
        s.add("ensilado", "Bunkers de ensilado (%d x %.0f x %.0f m, muro %.0f m)" % (n, ancho, largo, h), Part.makeCompound(muros), COL["concreto"],
              (x0, y0, x1, y0 + largo + 0.4))
        for i in range(n):
            xa = x0 + 0.4 + i * (ancho + 0.4)
            s.add("ensilado", "Sargazo ensilado %d (lona)" % (i + 1), cajab(xa, y0 + 6 * i, xa + ancho, y0 + largo, 0, h - 0.3), COL["sargazo"])
        s.add("ensilado", "Cargador frontal", Part.makeCompound([cajab(30, 50, 34, 52.6, 0.6, 2.4), cajab(31.5, 50.3, 33.5, 52.3, 2.4, 3.6),
                                                                 cajab(28.6, 49.8, 29.4, 52.8, 0.3, 1.4)]), (0.95, 0.75, 0.10))
        s.rotulo("Ensilado %.0f m3 (%.0f dias)" % (s.d["silo_m3"], s.d["storage_days"]), x0 + 2, y0 + largo / 2, h + 0.5)

    def digestion(s):
        n, r, h = s.d["n_dig"], s.d["D_dig_m"] / 2, s.d["H_liq_m"] + 1.0
        paso = 2 * r + 4.0
        cols = 2
        s.centros = []
        for i in range(n):
            x = 84 + (i % cols) * paso
            y = 40 + (i // cols) * paso
            s.centros.append((x, y))
            s.tanque("digestion", "Digestor %d (%.0f m3)" % (i + 1, s.d["V_each_m3"]), x, y, r, h, tapa=6.0)
        xm = 84 + paso / 2
        s.xm_bombas = xm
        ym = 40 + (math.ceil(n / cols) - 1) * paso / 2
        a = 2.25
        s.add("digestion", "Cuarto de bombas y calefaccion", cajab(xm - a, ym - a, xm + a, ym + a, 0, 4), COL["nave"], (xm - a, ym - a, xm + a, ym + a), 1.0)
        tubos = [barra((45, 28.5, -0.8), (xm, 28.5, -0.8), 0.15), barra((xm, 28.5, -0.8), (xm, ym, -0.8), 0.15)]   # enterrada
        tubos += [barra((xm, ym, 2.5), (x, y, 2.5), 0.12) for x, y in s.centros]
        s.add("digestion", "Tuberia de alimentacion y recirculacion", Part.makeCompound(tubos), (0.10, 0.45, 0.20))
        ytop = max(y for _, y in s.centros) + r
        s.post = (xm, ytop + 4 + 9.0)
        s.tanque("digestion", "Post-digestor y tanque de digestato", *s.post, 9.0, 7, tapa=4.0)
        s.add("digestion", "Tuberia de digestato", barra((xm, ym, 1.5), (xm, s.post[1], 1.5), 0.12), (0.45, 0.30, 0.15))
        # dique de contencion (bordo de 1.2 m) alrededor de todos los tanques: obligatorio en plantas de biogas
        x0, x1 = 84 - r - 3, 84 + paso + r + 3
        y0, y1 = 40 - r - 3, s.post[1] + 9.0 + 3
        dq = cajab(x0, y0, x1, y1, 0, 1.2).cut(cajab(x0 + 0.6, y0 + 0.6, x1 - 0.6, y1 - 0.6, -0.1, 1.3))
        s.add("digestion", "Dique de contencion 1.2 m", dq, COL["concreto"])
        s.dique = (x0, y0, x1, y1)

    def gas(s):
        """Linea de gas al este del dique: desulfuracion -> enfriador -> carbon activado -> motores; antorcha al noreste."""
        xg = s.dique[2] + 3.0
        s.tanque("gas", "Desulfuracion biologica", xg + 4, 58, 1.8, 10, color=COL["acero"])
        s.add("gas", "Enfriador y carbon activado", Part.makeCompound([cajab(xg, 63, xg + 4, 67, 0, 2.5), cil(xg + 6, 64, 0, 0.8, 3.0), cil(xg + 6, 66.5, 0, 0.8, 3.0)]),
              COL["acero"], (xg, 63, xg + 6.8, 67.3))
        n = s.d["n_chp_user70"]
        for i in range(n):
            x = xg + i * (CONT[1] + 1.5)
            fase = "" if i < s.d["n_chp_salgado"] else " (fase 2)"
            sh = Part.makeCompound([cajab(x, 32, x + CONT[1], 32 + CONT[0], 0, CONT[2]), cil(x + 1.25, 33.5, CONT[2], 0.25, 3.0)])
            s.add("gas", "Motor-generador %d, %d kWe%s" % (i + 1, s.d["chp_unit_kwe"], fase), sh, COL["motor"], (x, 32, x + CONT[1], 32 + CONT[0]), 1.0)
        s.add("gas", "Transformador y tablero de interconexion", cajab(xg, 24.5, xg + 6, 29, 0, 2.5), COL["acero"], (xg, 24.5, xg + 6, 29), 1.0)
        s.antorcha = (xg + 5, s.post[1] + 2.5)
        s.add("gas", "Antorcha de emergencia", Part.makeCompound([cil(*s.antorcha, 0, 0.6, 1.0), cil(*s.antorcha, 1.0, 0.35, 8.0)]), COL["acero"],
              (s.antorcha[0] - 0.6, s.antorcha[1] - 0.6, s.antorcha[0] + 0.6, s.antorcha[1] + 0.6), SEP_ANTORCHA, 0.6)
        s.rotulo("Antorcha", s.antorcha[0] - 4, s.antorcha[1] + 3)
        s.rotulo("Motores CHP", xg, 30)
        zg = s.d["H_liq_m"] + 1.5
        xs = [x for x, _ in s.centros]
        lin = [barra((x, y, zg - 0.5), (x, y, zg), 0.1) for x, y in s.centros]
        lin += [barra((x, y, zg), (x + s.d["D_dig_m"] / 2 + 1, y, zg), 0.1) for x, y in s.centros if x == max(xs)]
        xr = max(xs) + s.d["D_dig_m"] / 2 + 1
        lin += [barra((x, y, zg), (xr, y, zg), 0.1) for x, y in s.centros if x != max(xs)]
        lin += [barra((xr, min(y for _, y in s.centros), zg), (xr, s.post[1], zg), 0.15),                    # colector en el borde este
                barra((s.post[0] + 9, s.post[1], zg), (xr, s.post[1], zg), 0.1),
                barra((xr, 58, zg), (xg + 4 - 1.8, 58, zg), 0.15),                                            # a la desulfuracion
                barra((xg + 4, 59.8, 2.0), (xg + 4, 63, 2.0), 0.1),
                barra((xg + 2, 63, 1.5), (xg + 2, 44.2, 1.5), 0.1),                                           # a los motores
                barra((xg + 1, 44.2, 1.5), (xg + 1 + (n - 1) * (CONT[1] + 1.5), 44.2, 1.5), 0.08),
                barra((xg + 6, 67.3, 1.0), (xg + 6, s.antorcha[1] - 0.6, 1.0), 0.08)]                         # a la antorcha
        s.add("gas", "Tuberia de biogas", Part.makeCompound(lin), COL["biogas"])
        s.add("gas", "Agua caliente motores -> cuarto de bombas", Part.makeCompound([barra((xg, 38, 0.8), (s.dique[2], 38, 0.8), 0.08),
                                                                                       barra((s.dique[2], 38, 0.8), (s.xm_bombas, 38, 0.8), 0.08)]), COL["rojo"])

    def digestato(s):
        """Al norte, sobre la calle norte: prensas, bodega de torta abierta a la calle, filtrado y laguna junto a los silos."""
        s.nave("digestato", "Deshidratacion y bodega de torta (%.0f t/d a relleno)" % s.d["cake_t_d"], 74, 109, 118, 123, 7, abierta="S")
        s.add("digestato", "Muro divisorio prensas / torta", cajab(96, 109.2, 96.3, 122.8, 0, 4), COL["concreto"])
        s.add("digestato", "Prensa de tornillo 1", cajab(78, 113, 86, 115, 0, 2.2), COL["acero"])
        s.add("digestato", "Prensa de tornillo 2", cajab(78, 118, 86, 120, 0, 2.2), COL["acero"])
        s.add("digestato", "Torta de digestato", cajab(100, 112, 116, 121, 0, 2.0), COL["torta"])
        s.add("digestato", "Camion de torta", Part.makeCompound([cajab(104, 101, 112, 104, 0.5, 3.4), cajab(112, 101, 114.5, 104, 0.5, 2.9)]), COL["rojo"])
        s.tanque("digestato", "Tanque de filtrado (%.0f m3/d)" % s.d["filtrate_m3_d"], 126, 115, 4.0, 6)
        s.add("digestato", "Tuberia a prensas", barra((s.post[0], s.post[1] + 9, 1.5), (s.post[0], 109, 1.5), 0.12), (0.45, 0.30, 0.15))
        s.add("digestato", "Laguna de lixiviados y pluvial", cajab(14, 109, 60, 123, -1.5, 0.02), COL["agua"], (14, 109, 60, 123))
        s.rotulo("Laguna de lixiviados", 16, 115)

    # ---------------- Revision ----------------
    def verificar(s):
        X0, Y0, W, D = SITIO
        err = []
        for n, x0, y0, x1, y1, _, _ in s.huellas:
            if x0 < X0 or y0 < Y0 or x1 > W or y1 > D:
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
