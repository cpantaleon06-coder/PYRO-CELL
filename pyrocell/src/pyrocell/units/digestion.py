"""Node D: anaerobic digestion of liquors. Lumped CSTR with first-order hydrolysis.

Conversion in a CSTR: X = k HRT / (1 + k HRT). Methane = BMP * VS * X.
Element closure: the degraded organic fraction follows Buswell stoichiometry with the feed's own
C, H, O, N, S. The degraded share D is set so Buswell methane equals BMP-based methane.
If BMP exceeds the Buswell maximum, D is capped at 1 and the cap is reported.
H2S: all degraded S goes to H2S in biogas (upper bound; sulfate reduction details in ADM1 run).
"""
from pyrocell import balances as B

M = {"C": 12.011, "H": 1.008, "O": 15.999, "N": 14.007, "S": 32.06}


def buswell(s):
    """Return moles of products per kg of organic elements in s and water consumed (kmol per stream)."""
    c, h, o, n, sx = (s[k] / M[k] for k in "CHONS")   # kmol
    w = c - h / 4 - o / 2 + 3 * n / 4 + sx / 2
    ch4 = c / 2 + h / 8 - o / 4 - 3 * n / 8 - sx / 4
    co2 = c / 2 - h / 8 + o / 4 + 3 * n / 8 + sx / 4
    return dict(H2O=w, CH4=ch4, CO2=co2, NH3=n, H2S=sx)


def digest(feed, v, bmp_L_kgVS, k_d, hrt_d=20.0):
    vs = sum(feed[k] for k in "CHONS")
    X = k_d * hrt_d / (1 + k_d * hrt_d)
    ch4_target_kmol = bmp_L_kgVS * vs * X / 22.414e3     # NL -> kmol at 0 C, 1 atm
    full = buswell(feed)
    D = min(1.0, ch4_target_kmol / full["CH4"]) if full["CH4"] > 0 else 0.0
    capped = bool(full["CH4"] > 0 and ch4_target_kmol > full["CH4"])
    deg = {k: feed[k] * D for k in "CHONS"}
    st = {k: x * D for k, x in full.items()}
    biogas = B.zero()
    biogas["C"] = (st["CH4"] + st["CO2"]) * M["C"]
    biogas["H"] = st["CH4"] * 4 * M["H"] + st["H2S"] * 2 * M["H"]
    biogas["O"] = st["CO2"] * 2 * M["O"]
    biogas["S"] = st["H2S"] * M["S"]
    dig = dict(feed)
    for k in "CHONS":
        dig[k] -= deg[k]
    dig["H2O"] -= st["H2O"] * (2 * M["H"] + M["O"])
    dig["N"] += st["NH3"] * M["N"]          # ammonia stays in digestate (as N)
    dig["H"] += st["NH3"] * 3 * M["H"]
    B.check([feed], [biogas, dig], name="digestion")
    ch4_kg = st["CH4"] * (M["C"] + 4 * M["H"])
    h2s_ppm = 1e6 * st["H2S"] / max(st["CH4"] + st["CO2"] + st["H2S"], 1e-12)
    return {"biogas": biogas, "digestate": dig}, {
        "CH4_Nm3": st["CH4"] * 22.414, "CH4_MJ": ch4_kg * 55.5, "H2S_ppmv": h2s_ppm,
        "conversion": X, "D": D, "bmp_capped": capped, "VS_kg": vs}
