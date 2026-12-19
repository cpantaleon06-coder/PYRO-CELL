"""Fresh feed definition and node A (reception, wash, screw press). Empirical model.

Pressure to moisture curve is P and is NOT modelled. Cake moisture is a random variable.
"""
from pyrocell import balances as B

NA_FRAC = 22.99 / 58.44  # Na share of NaCl


def fresh(t, v):
    """Element stream for t tonnes of fresh sargassum (kg). v: parameter values dict."""
    kg = t * 1000
    dm = kg * (1 - v["fresh_moisture_wb"]) / (1 + v["sand_db"])   # moisture is as received (sand inside); dm is algal
    ult = {k: v[f"ult_{k}_daf"] for k in "CHNSO"}
    s = B.organic(dm * (1 - v["ash_db"]), ult)
    salt = dm * min(v["salt_nacl_db"], v["ash_db"])
    s["Na"], s["Cl"] = salt * NA_FRAC, salt * (1 - NA_FRAC)
    s["As"] = dm * v["arsenic_total_db"] * 1e-6
    s["ASH"] = dm * v["ash_db"] - salt - s["As"] + dm * v["sand_db"]   # As and salt are part of the ash; sand on top (S)
    s["H2O"] = kg * v["fresh_moisture_wb"]
    return s


def press(feed, v, fail=False):
    """Return cake, liquor, wash effluent, wash water in. All element streams in kg.

    Water-proportional salt removal: dissolved Na and Cl leave with the same share as water.
    fail=True uses the 'press fails' cake moisture (NOT VERIFIED vendor recollection).
    """
    wash_in = B.zero()
    w_kg = v["wash_water_m3_per_t"] * 1000 * (B.mass(feed) / 1000)
    R = v["recycle_fraction"]
    if not 0 <= R < 1:
        raise ValueError("recycle_fraction must be in [0, 1): purge = 1 - recycle, at 1 salt and As build up without limit")
    wash_in["H2O"] = w_kg * (1 - R)          # make-up only; the recycled share is internal to the loop
    # removed sand = wash_sand_removal * sand part of ASH
    dm = B.mass(feed) - feed["H2O"]
    sand = dm / (1 + v["sand_db"]) * v["sand_db"] * v["wash_sand_removal"] if v["sand_db"] else 0.0
    effluent = dict(wash_in)
    effluent["ASH"] += sand
    s = dict(feed)
    # the wash dissolves salt and some As at any recycle; at steady state the purge carries exactly that pickup
    for k, share in (("Na", v["wash_salt_pickup"]), ("Cl", v["wash_salt_pickup"]), ("As", v["as_to_wash_effluent"])):
        effluent[k] += s[k] * share
        s[k] -= s[k] * share
    s["ASH"] -= sand
    # organic dry matter loss and arsenic to liquor
    liq = B.zero()
    for k in "CHONS":
        liq[k] = s[k] * v["press_dm_loss"]
        s[k] -= liq[k]
    liq["As"] = s["As"] * v["press_as_to_liquor"]
    s["As"] -= liq["As"]
    cm = v["press_fail_cake_moisture_wb"] if fail else v["cake_moisture_wb"]
    # fixed point: water removed share r sets salt removed, which changes solids
    r = 0.0
    for _ in range(50):
        na, cl = s["Na"] * (1 - r), s["Cl"] * (1 - r)
        solids = sum(s[k] for k in s if k not in ("H2O", "Na", "Cl")) + na + cl
        w_cake = cm * solids / (1 - cm)
        r_new = max(0.0, 1 - w_cake / s["H2O"]) if s["H2O"] > 0 else 0.0   # zero feed
        if abs(r_new - r) < 1e-13:
            break
        r = r_new
    liq["H2O"] = s["H2O"] * r
    liq["Na"], liq["Cl"] = s["Na"] * r, s["Cl"] * r
    cake = {k: s[k] - liq.get(k, 0) if k in ("H2O", "Na", "Cl") else s[k] for k in s}
    B.check([feed, wash_in], [cake, liq, effluent], name="press")
    return cake, liq, effluent, wash_in
