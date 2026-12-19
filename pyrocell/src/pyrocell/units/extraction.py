"""Node X: low temperature acidic aqueous step (fucoidan) then alkaline step (alginate). TNO2026 route.

Yield kinetics Y(t) = Y_inf (1 - exp(-k t)). Y_inf is set so the TNO hold times return the TNO yields.
The Box-Behnken response surface could NOT be fitted: the open dataset (MOHAMMED2020DIB) lists
concentrations per run but not the factor settings of each run. BINGI2026 gives a fitted crude-yield
equation whose alkali unit is unclear, so it is not used. Both are recorded in VALIDATION.md.

Product organic matter is given the feed ultimate analysis (S): real sodium alginate is closer to
C6H7O6Na. Na2CO3 and HCl leave in the liquor. Ethanol make-up leaves as an emission stream.
"""
import numpy as np

from pyrocell import balances as B

CP_W = 4.186e-3  # MJ/kg/K
LV = 2.45        # MJ/kg
M_NA2CO3 = 105.99
M_HCL = 36.46


def take(pool, keys, amount):
    """Remove `amount` kg from pool over keys in proportion. Returns removed stream."""
    tot = sum(pool[k] for k in keys)
    out = B.zero()
    if tot <= 0 or amount <= 0:
        return out
    f = min(1.0, amount / tot)
    for k in keys:
        out[k] = pool[k] * f
        pool[k] -= out[k]
    return out


def extract(bale, v, t_acid=None, t_alk=2.0, route="lowT", total_liquid=False):
    dm = B.mass(bale) - bale["H2O"]
    k = v["extraction_k_per_h"]
    t_acid = t_acid if t_acid is not None else v["extraction_acid_time_h"]
    f_acid = (1 - np.exp(-k * t_acid)) / (1 - np.exp(-k * v["extraction_acid_time_h"]))
    f_alk = (1 - np.exp(-k * t_alk)) / (1 - np.exp(-k * 2.0))   # 2 h reference hold (S)
    y_alg = (v["Y_alginate_lowT"] if route == "lowT" else v["Y_alginate_highT"]) * f_alk
    y_fuc = (v["Y_crude_fucoidan_lowT"] if route == "lowT" else v["Y_crude_fucoidan_highT"]) * f_acid
    y_res = v["Y_residue_lowT"]

    pool = dict(bale)
    ins = [bale]
    water = B.zero(); water["H2O"] = (v["extraction_LS_acid"] + v["extraction_LS_alkali"]) * dm
    if total_liquid:   # wet press cake: its own water counts toward the liquid-to-solid ratio
        water["H2O"] = max(0.0, water["H2O"] - bale["H2O"])
    na2co3 = B.zero()
    n = v["na2co3_kg_per_kgDM"] * dm / M_NA2CO3 * 1000          # mol
    na2co3["Na"], na2co3["C"], na2co3["O"] = 2 * n * 22.99e-3, n * 12.011e-3, 3 * n * 15.999e-3
    hcl = B.zero()
    m = v["chem_acid_kg_per_tDM"] * dm / 1000 / M_HCL * 1000
    hcl["H"], hcl["Cl"] = m * 1.008e-3, m * 35.45e-3
    etoh_kg = v["ethanol_loss_kg_per_kg_alg"] * y_alg * dm
    etoh = B.zero(); e = etoh_kg / 46.07 * 1000
    etoh["C"], etoh["H"], etoh["O"] = 2 * e * 12.011e-3, 6 * e * 1.008e-3, e * 15.999e-3
    ins += [water, na2co3, hcl, etoh]
    pool = B.add(pool, water)

    org = ["C", "H", "O", "N", "S"]
    prods = {}
    for name, y, af, ask in [("alginate", y_alg, v["alginate_ash_frac"], "as_to_alginate"),
                             ("fucoidan", y_fuc, v["fucoidan_ash_frac"], "as_to_fucoidan"),
                             ("residue", y_res, v["residue_ash_frac"], "as_to_residue")]:
        p = B.add(take(pool, org, y * dm * (1 - af)), take(pool, ["ASH"], y * dm * af))
        p["As"] = bale["As"] * v[ask]
        pool["As"] -= p["As"]
        prods[name] = p
    w_res = v["residue_moisture_wb"]
    prods["residue"]["H2O"] = min(pool["H2O"], w_res / (1 - w_res) * B.mass(prods["residue"]))
    pool["H2O"] -= prods["residue"]["H2O"]
    prods["liquor"] = B.add(pool, na2co3, hcl)
    prods["ethanol_loss"] = etoh
    B.check(ins, list(prods.values()), name="extraction")

    T0 = 25.0
    q = (v["extraction_LS_acid"] * dm * CP_W * (v["extraction_acid_T_C"] - T0)
         + v["extraction_LS_alkali"] * dm * CP_W * max(v["extraction_alkali_T_C"] - T0, 0)) * (1 - v["extraction_heat_recovery"])
    q_dry_products = (B.mass(prods["alginate"]) + B.mass(prods["fucoidan"])) * 1.0 * LV  # S: 1 kg water per kg product to dry
    return prods, {"heat_MJ": q + q_dry_products, "dm_in": dm, "liquor_m3": prods["liquor"]["H2O"] / 1000}
