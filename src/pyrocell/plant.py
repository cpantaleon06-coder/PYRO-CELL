"""Layer 1: dynamic plant. Hourly drying yards (S and R), daily batch extraction, daily pyrolysis
and a dynamic CSTR digester, with bale and residue inventories.

Unit chemistry downstream of drying is linear in mass, so per-kg factors come from the steady
flowsheet run with the same parameters. The dynamics are in the yards, inventories, capacity
limits and the digester volatile-solids pool.
"""
import numpy as np
import pandas as pd

from pyrocell import balances as B
from pyrocell.steady import flowsheet as fs
from pyrocell.units import dryer as dr


def factors(v, dryer):
    r = fs.run(1.0, v, dryer=dryer)
    S = r["streams"]
    dm = lambda s: B.mass(s) - s["H2O"]
    bale_dm = dm(S["bale"])
    res_dm = dm(S["residue_dry"])
    return {
        "cake_dm_per_t": dm(S["cake"]), "cake_X": S["cake"]["H2O"] / dm(S["cake"]),
        "per_bale_dm": {k: r["products_kg"][k] / bale_dm for k in ("alginate", "fucoidan")},
        "res_dm_per_bale_dm": res_dm / bale_dm, "res_X": S["residue"]["H2O"] / dm(S["residue"]),
        "per_res_dm": {k: r["products_kg"][k] / res_dm for k in ("biochar", "biooil")},
        "vs_per_t": r["info"]["dig"]["VS_kg"], "ch4_MJ_per_vs_degraded": r["info"]["dig"]["CH4_MJ"] / (r["info"]["dig"]["VS_kg"] * r["info"]["dig"]["conversion"]),
        "energy_per_t": r["energy"], "steady": r,
    }


def run_year(weather, supply_t_d, F_design, v, dryer_cfg, dryer="heated", area_S=None, area_R=None, load=4.0):
    f = factors(v, dryer)
    Xt = dr.wb_to_db(v["bale_moisture_wb"])
    fresh = np.minimum(supply_t_d, F_design)
    days = fresh.index
    huge = 1e9
    yS, ledS = dr.yard_year(weather, fresh * f["cake_dm_per_t"], area_S or huge, load, dryer_cfg, f["cake_X"], Xt)
    bales = yS.baled_kg.reindex(days).fillna(0)
    ext_cap = F_design * f["cake_dm_per_t"]                     # kg bale DM per day
    inv, ext = 0.0, []
    for b in bales:
        inv += b
        x = min(inv, ext_cap); inv -= x; ext.append(x)
    ext = pd.Series(ext, index=days)
    res_wet_dm = ext * f["res_dm_per_bale_dm"]
    yR, ledR = dr.yard_year(weather, res_wet_dm, area_R or huge, load, dryer_cfg, f["res_X"], Xt)
    res = yR.baled_kg.reindex(days).fillna(0)
    # digester: VS pool, CSTR, first order
    k, hrt = v["k_hydrolysis_salgado"], v["digestion_hrt_d"]
    vs_in = ext / f["cake_dm_per_t"] * f["vs_per_t"]           # liquor VS follows extraction throughput
    V, ch4 = 0.0, []
    for x in vs_in:
        for _ in range(24):                                     # hourly substeps
            deg = k * V / 24
            V += x / 24 - deg - V / hrt / 24
            ch4.append(deg)
    ch4_MJ = pd.Series(np.add.reduceat(np.array(ch4), np.arange(0, len(ch4), 24)), index=days) * f["ch4_MJ_per_vs_degraded"]
    out = pd.DataFrame({"fresh_t": fresh, "bale_dm_kg": bales, "extracted_dm_kg": ext,
                        "alginate_kg": ext * f["per_bale_dm"]["alginate"], "fucoidan_kg": ext * f["per_bale_dm"]["fucoidan"],
                        "residue_dry_dm_kg": res, "biochar_kg": res * f["per_res_dm"]["biochar"],
                        "biooil_kg": res * f["per_res_dm"]["biooil"], "CH4_MJ": ch4_MJ,
                        "overflow_S_kg": yS.overflow_kg.reindex(days).fillna(0)})
    return out, {"ledger_S": ledS, "ledger_R": ledR, "bale_inventory_end": inv, "factors": f}
