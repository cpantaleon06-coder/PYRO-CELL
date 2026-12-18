"""PyroCell modular line: one process, two building options (200 and 400 m2).

Drying capacity of an option = the most fresh t/d its carts can dry at a drying rate, with the carts
split between S (cake -> bale) and R (residue -> bale) in whole carts. Carts are identical, so the
split is chosen for the water the flowsheet gives (it can differ from the CAD split, which used the
CAD water figures). Route T has no residue, so every cart dries cake.
Operating capacity = min(machinery, drying capacity at the base rate).
"""
from functools import lru_cache
from pathlib import Path

import yaml

from pyrocell.registry import ROOT, params
from pyrocell.steady import flowsheet as fs

LINE_FILE = ROOT / "params/line_pyrocell.yaml"


@lru_cache(maxsize=2)
def load(path=str(LINE_FILE)):
    return yaml.safe_load(Path(path).read_text())


def rates():
    d = params()["drying_rate_design"]["dist"]
    return d["mode"], d["high"]          # base 3, sensitivity 5


def water_per_t(v, plant_route="B"):
    """kg water evaporated per t fresh in S and in R (flowsheet is linear in F)."""
    S = fs.run(1.0, v, plant_route=plant_route)["streams"]
    return S["vap_S"]["H2O"], S["vap_R"]["H2O"]


def drying_capacity(option, v, rate, plant_route="B"):
    """(t/d, n_S, n_R): best whole-cart split of the option's carts at `rate` kg/m2/d."""
    L = load()
    o = L["options"][option]
    bed = L["cart_bed_m2"]["value"]
    n = o["carts"]["S"] + o["carts"]["R"]
    wS, wR = water_per_t(v, plant_route)
    if wR <= 0:
        return n * bed * rate / wS, n, 0
    return max(((min(k * bed * rate / wS, (n - k) * bed * rate / wR), k, n - k) for k in range(1, n)), key=lambda c: c[0])


def option_summary(option, v, plant_route="B"):
    L = load()
    o = L["options"][option]
    base, sens = rates()
    mach = L["machinery_t_d"]["value"]
    cap3, nS, nR = drying_capacity(option, v, base, plant_route)
    cap5 = drying_capacity(option, v, sens, plant_route)[0]
    operating = min(mach, cap3)
    if "nominal_t_d" in o:
        nominal, tag = o["nominal_t_d"]["value"], o["nominal_t_d"]["tag"]
    else:
        nominal, tag = operating, "E"
    bed = L["cart_bed_m2"]["value"]
    wS, wR = water_per_t(v, plant_route)
    f = lambda x: round(float(x), 4)
    return {"option": option, "label": o["label"], "building_m2": o["building_m2"], "modules": o["modules"],
            "plant_route": plant_route, "machinery_t_d": mach, "drying_cap_t_d": {str(base): f(cap3), str(sens): f(cap5)},
            "operating_t_d": f(operating), "nominal_t_d": f(nominal), "nominal_tag": tag,
            "nominal_ok_at_base": bool(nominal <= cap3 + 1e-9), "margin_at_base": f(cap3 / nominal - 1),
            "carts_cad": {k: o["carts"][k] for k in ("S", "R")}, "carts_split": {"S": nS, "R": nR},
            "drying_area_m2": {"S": nS * bed, "R": nR * bed},
            "area_needed_m2": {str(r): {"S": f(nominal * wS / r), "R": f(nominal * wR / r)} for r in (base, sens)}}


def resolve(sc, v=None):
    """Scenario dict with `line_option` gets F_t_d (nominal of that option) and plant_route filled in."""
    if "line_option" not in sc:
        return sc
    from pyrocell.registry import values
    route = sc.get("plant_route", load()["plant_route"])
    s = option_summary(sc["line_option"], v or values(), route)
    return {**sc, "plant_route": route, "F_t_d": s["nominal_t_d"], "building_m2": s["building_m2"]}
