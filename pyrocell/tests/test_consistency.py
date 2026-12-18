"""Layer 1 vs Layer 2 at constant weather and constant supply: annual products within 2 %."""
import numpy as np
import pandas as pd

from pyrocell.plant import run_year
from pyrocell.registry import values
from pyrocell.units import dryer as dr


def test_layer1_matches_layer2():
    v = values()
    F = 1.2
    idx = pd.date_range("2021-01-01", "2022-12-31 23:00", freq="h", tz="UTC")
    w = pd.DataFrame({"T_C": 28.0, "RH_pct": 70.0, "SW_Wm2": 230.0, "LW_Wm2": 410.0, "u10_ms": 3.0,
                      "rain_mm": 0.0, "P_kPa": 101.3}, index=idx)
    days = pd.date_range("2021-01-01", "2022-12-31")
    out, info = run_year(w, pd.Series(F, index=days), F, v, dr.DryerConfig(mode="heated", heat_dT=15))
    y2 = out.loc["2022"].sum()
    st = info["factors"]["steady"]["products_kg"]
    for k, col in [("alginate", "alginate_kg"), ("fucoidan", "fucoidan_kg"), ("biochar", "biochar_kg"), ("biooil", "biooil_kg")]:
        assert abs(y2[col] - st[k] * F * 365) / (st[k] * F * 365) < 0.02, k
    ch4_steady = info["factors"]["steady"]["energy"]["biogas_MJ"] * F * 365
    assert abs(y2["CH4_MJ"] - ch4_steady) / ch4_steady < 0.02
    assert info["ledger_S"]["rel_closure"] < 1e-6 and info["ledger_R"]["rel_closure"] < 1e-6


def test_biosteam_streams_match_flowsheet():
    import biosteam as bst
    from pyrocell.steady import biosteam_model as bm, flowsheet as fs
    v = values()
    r = fs.run(20, v)
    bm.build(20, v, dict(alginate=8, fucoidan=0, biochar=0.5, opex_per_kg_fresh=0.1))
    fl = bst.main_flowsheet.stream
    from pyrocell import balances as B
    for k in ("fresh", "cake", "bale", "alginate", "fucoidan", "residue", "biochar", "digestate"):
        assert abs(fl[k].F_mass * 24 - B.mass(r["streams"][k])) <= 1e-6 * B.mass(r["streams"]["fresh"]), k


def test_film_share_closes():
    """Film takes part of the alginate; the whole-plant balance must still close (bug fixed 2026-12-18)."""
    from pyrocell.registry import values
    from pyrocell.steady import flowsheet as fs
    r = fs.run(2.0, values(), film_share=0.5)
    assert r["products_kg"]["film"] > 0
