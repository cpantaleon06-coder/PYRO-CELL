"""Monte Carlo (Latin hypercube) and Sobol sensitivity on the lumped steady model.

Epistemic: every S or P parameter with a distribution, sampled by LHS from the registry.
Aleatory: supply-limited utilisation from the supply generator (random year and seed) and the
yard bale share from the Phase 1 reliability table. The two are reported separately.
"""
from functools import lru_cache

import numpy as np
import pandas as pd
from scipy.stats import qmc

from pyrocell.registry import ROOT, uncertain_names, values
from pyrocell.site import supply as sp
from pyrocell.steady import flowsheet as fs, tea

YARD = ROOT / "out/phase1/yard_area_reliability.csv"
XEQ_GRID = {"low": 0.15, "central": 0.35, "high": 0.60}


@lru_cache(maxsize=8)
def _area_points(mode):
    y = pd.read_csv(YARD)
    g = y[y["mode"] == mode].groupby(["xeq", "area"])[["reliability", "baled_frac"]].mean().reset_index()
    pts = []
    for tag, x in XEQ_GRID.items():
        h = g[(g.xeq == tag) & (g.reliability >= 0.95) & (g.baled_frac >= 0.9)]
        pts.append((x, h.area.min() / 1.2 if len(h) else np.inf))
    return tuple(pts)


def area_needed_m2_per_tpd(xeq80, mode="heated15"):
    """Interpolate the Phase 1 area for 95 % reliability and 90 % baled. inf if not reachable."""
    pts = _area_points(mode)
    xs, ys = zip(*pts)
    if not np.isfinite(np.interp(xeq80, xs, ys)) or xeq80 > max(x for x, a in pts if np.isfinite(a)):
        return np.inf
    return float(np.interp(xeq80, xs, ys))


def npv(profit_pre_capex, capex, rate=0.10, years=20, tax=0.30, dep_years=10):
    """Simple after-tax NPV: CAPEX at year 0, straight-line depreciation, constant annual cash flow."""
    dep = capex / dep_years
    t = np.arange(1, years + 1)
    taxable = profit_pre_capex - np.where(t <= dep_years, dep, 0)
    cf = profit_pre_capex - tax * np.maximum(taxable, 0)
    return -capex + np.sum(cf / (1 + rate) ** t)


def evaluate(v, F, prices, util=1.0, dryer="heated"):
    r = fs.run(F * util, v, dryer=dryer)
    profit, parts = tea.annual_profit(r, v, F * util, prices)
    capex = tea.CAPEX_REF * (r["dm_t_d"] / util * v["operating_days"] / tea.D_REF) ** v["capex_scale_exponent"]
    pre = profit + tea.CRF * parts["capex"]   # undo the annualised capex, use NPV instead
    d = v["operating_days"]
    return {"alginate_t": r["products_kg"]["alginate"] * d / 1000, "biochar_t": r["products_kg"]["biochar"] * d / 1000,
            "self_sufficiency": r["energy"]["self_sufficiency"], "external_fuel_GJ": r["energy"]["external_fuel_MJ"] * d / 1000,
            "area_m2": area_needed_m2_per_tpd(v["X_eq_humid_db"]) * F,
            "NPV_MUSD": npv(pre, capex) / 1e6, "As_alginate_mgkg": r["arsenic_mgkg"]["alginate"],
            "As_biochar_mgkg": r["arsenic_mgkg"]["biochar"], "water_m3_d": r["water_m3"]["in_extraction"] + r["water_m3"]["in_wash"]}


def prices_from(v):
    return {"alginate": v["alginate_price_usd"], "fucoidan": 0.0, "biochar": v["biochar_price"] / 1000}


def run_mc(F, n=2000, seed=0, dryer="heated"):
    names = uncertain_names()
    lhs = qmc.LatinHypercube(d=len(names), seed=seed).random(n)
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        v = values(dict(zip(names, lhs[i])))
        y = int(rng.integers(2014, 2024))
        s = sp.daily_supply(y, F, np.random.default_rng(seed * 100000 + i))
        util = float(np.minimum(s, F).mean() / F)
        out = evaluate(v, F, prices_from(v), util, dryer)
        rows.append({**{n_: v[n_] for n_ in names}, "util": util, **out})
    df = pd.DataFrame(rows)
    return df, names


def convergence(x):
    """Running mean and its relative change over the last 10 % of runs."""
    m = np.cumsum(x) / np.arange(1, len(x) + 1)
    k = max(1, len(x) // 10)
    return float(abs(m[-1] - m[-k]) / max(abs(m[-1]), 1e-12))


def sobol(F, N=256, seed=1, dryer="heated", outputs=("NPV_MUSD", "alginate_t", "biochar_t", "self_sufficiency")):
    from SALib.analyze import sobol as sa
    from SALib.sample import sobol as ss
    names = uncertain_names()
    prob = {"num_vars": len(names), "names": names, "bounds": [[0.001, 0.999]] * len(names)}
    X = ss.sample(prob, N, calc_second_order=False, seed=seed)
    Y = {o: [] for o in outputs}
    for u in X:
        v = values(dict(zip(names, u)))
        o = evaluate(v, F, prices_from(v), 1.0, dryer)
        for k in outputs:
            Y[k].append(o[k])
    return {k: sa.analyze(prob, np.array(y), calc_second_order=False, seed=seed) for k, y in Y.items()}, names
