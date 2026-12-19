"""Model validation suite: one group per check. Random draws follow tests/test_units.py (LatinHypercube)."""
import numpy as np
import pandas as pd
import pytest
from scipy.stats import qmc
from scipy.optimize import brentq

from pyrocell import balances as B
from pyrocell.guards import validate_inputs
from pyrocell.plant import run_year
from pyrocell.registry import params, uncertain_names, values
from pyrocell.site import supply as sp
from pyrocell.steady import flowsheet as fs, tea
from pyrocell.uncertainty import montecarlo as mc
from pyrocell.units import dryer as dr

DRYERS = ("heated", "heat_pump", "hybrid")


def draw(i, n=1):
    names = uncertain_names()
    u = qmc.LatinHypercube(d=len(names), seed=i).random(n)
    return [values(dict(zip(names, row))) for row in u]


def dm(s):
    return B.mass(s) - s["H2O"]


def weather(start, end):
    idx = pd.date_range(start, end + " 23:00", freq="h", tz="UTC")
    return pd.DataFrame({"T_C": 28.0, "RH_pct": 70.0, "SW_Wm2": 230.0, "LW_Wm2": 410.0, "u10_ms": 3.0,
                         "rain_mm": 0.0, "P_kPa": 101.3}, index=idx)


# ---- 1. mass balance with accumulation (dynamic year) ----
@pytest.mark.parametrize("i", range(3))
def test_dynamic_year_dry_matter_balance(i):
    v = draw(i)[0] if i else values()
    F = 2.0
    days = pd.date_range("2021-01-01", "2021-12-31")
    # supply stops 40 days before year end so every yard bed drains: nothing is left in a bed
    sup = pd.Series(F * np.where(np.arange(len(days)) < len(days) - 40, 1.5, 0.0), index=days)
    out, info = run_year(weather("2021-01-01", "2021-12-31"), sup, F, v, dr.DryerConfig(mode="heated", heat_dT=15))
    f = info["factors"]
    dm_in = (out.fresh_t * f["cake_dm_per_t"]).sum()                 # cake dry matter entering yard S
    assert out.overflow_S_kg.sum() == 0
    assert dm_in == pytest.approx(out.bale_dm_kg.sum(), rel=1e-6)    # yard S: in = baled (no bed left, no off-spec)
    # bale store: baled = extracted + inventory change
    assert out.bale_dm_kg.sum() == pytest.approx(out.extracted_dm_kg.sum() + info["bale_inventory_end"], rel=1e-6)
    # residue yard R: extracted residue dry matter all leaves as dried residue
    assert out.extracted_dm_kg.sum() * f["res_dm_per_bale_dm"] == pytest.approx(out.residue_dry_dm_kg.sum(), rel=1e-6)
    # digester VS pool: in = degraded + washed out + pool at end, rebuilt hourly as in run_year
    k, hrt = v["k_hydrolysis_salgado"], v["digestion_hrt_d"]
    vs_in = out.extracted_dm_kg / f["cake_dm_per_t"] * f["vs_per_t"]
    pool, deg, wash = 0.0, 0.0, 0.0
    for x in vs_in:
        for _ in range(24):
            d_, w_ = k * pool / 24, pool / hrt / 24
            pool += x / 24 - d_ - w_
            deg, wash = deg + d_, wash + w_
    assert vs_in.sum() == pytest.approx(deg + wash + pool, rel=1e-9)
    assert pool >= 0
    assert (out.CH4_MJ.sum() / f["ch4_MJ_per_vs_degraded"]) == pytest.approx(deg, rel=1e-6)


# ---- 2. energy balance, no impossible results ----
@pytest.mark.parametrize("route", ("B", "T"))
@pytest.mark.parametrize("dryer", DRYERS)
def test_energy_balance_physical(route, dryer):
    for i, v in enumerate(draw(7, 6)):
        for hr in (False, True):
            r = fs.run(5.0 + i, v, dryer=dryer, plant_route=route, heat_recovery=hr)
            e = r["energy"]
            for k, x in e.items():
                assert np.isfinite(x) and x >= 0, (k, x)
            assert 0 <= e["self_sufficiency"] <= 1
            assert e["external_fuel_MJ"] >= 0
            hhv_feed = v["hhv_feed"] * dm(r["streams"]["fresh"])    # MJ of chemical energy in the fresh dry matter
            assert e["supply_MJ"] <= hhv_feed
            if not hr:
                assert e["waste_heat_MJ"] == 0
            else:
                off = fs.run(5.0 + i, v, dryer=dryer, plant_route=route)["energy"]
                assert e["waste_heat_MJ"] <= off["thermal_demand_MJ"] + 1e-9   # cannot recover more heat than the uses need
                if dryer != "hybrid":   # hybrid re-splits spare heat vs heat pump, so the demand drop is not 1:1
                    assert off["thermal_demand_MJ"] - e["thermal_demand_MJ"] == pytest.approx(e["waste_heat_MJ"], rel=1e-9, abs=1e-9)


# ---- 3. moisture basis ----
def test_moisture_basis_end_to_end():
    for i, v in enumerate(draw(3, 8)):
        r = fs.run(10.0, v)
        S = r["streams"]
        assert S["cake"]["H2O"] / B.mass(S["cake"]) == pytest.approx(v["cake_moisture_wb"], rel=1e-9)
        assert S["bale"]["H2O"] / B.mass(S["bale"]) == pytest.approx(v["bale_moisture_wb"], rel=1e-9)
    # wet extraction keeps part of the water in the bale, so the bale is wetter, never drier
    v = values()
    rw = fs.run(10.0, v, wet_extraction=True)["streams"]["bale"]
    assert rw["H2O"] / B.mass(rw) >= v["bale_moisture_wb"]


@pytest.mark.xfail(strict=True, reason="BUG (design, not fixed): pr.fresh adds sand_db on top of the algal DM, so the fresh stream is wetter-basis "
                   "lower than fresh_moisture_wb (0.8227 requested, 0.8136 delivered at one draw) and 1 t fresh weighs more than 1 t. "
                   "Fix needs a decision: sand inside or outside the stated moisture basis.")
def test_fresh_stream_moisture_equals_input():
    for v in draw(3, 8):
        S = fs.run(10.0, v)["streams"]
        assert S["fresh"]["H2O"] / B.mass(S["fresh"]) == pytest.approx(v["fresh_moisture_wb"], rel=1e-9)
        assert B.mass(S["fresh"]) == pytest.approx(10000.0, rel=1e-9)


def test_wb_db_inverse():
    m = np.linspace(1e-6, 0.99, 500)
    assert dr.db_to_wb(dr.wb_to_db(m)) == pytest.approx(m, rel=1e-12)
    X = dr.wb_to_db(m)
    assert dr.wb_to_db(dr.db_to_wb(X)) == pytest.approx(X, rel=1e-12)


# ---- 4. biochar yield within limits ----
@pytest.mark.parametrize("route,key", (("B", "biochar_yield_residue"), ("T", "biochar_yield_bale")))
def test_biochar_yield_in_registry_bounds(route, key):
    d = params()[key]["dist"]
    for v in draw(11, 12) + [values()]:
        r = fs.run(8.0, v, plant_route=route)
        S = r["streams"]
        y = B.mass(S["biochar"]) / dm(S["pyro_feed"])
        assert 0 < y < 1
        assert d["low"] - 1e-9 <= y <= d["high"] + 1e-9, (y, v[key])
        if r["info"]["pyro"]["flag"]:   # clipped by the model (yield below the ash+salt share, or element-limited): flagged, never silent
            assert "clipped" in r["info"]["pyro"]["flag"] or "adjusted" in r["info"]["pyro"]["flag"]
        else:
            assert y == pytest.approx(v[key], abs=1e-6)   # unclipped: the registry yield is what is delivered


# ---- 5. economics ----
def test_npv_zero_profit_is_minus_after_tax_capex():
    for capex in (0.0, 1e5, 3.7e6):
        # zero profit: taxable income is negative while depreciating, so tax is 0 (no refund as coded): NPV = -capex
        assert mc.npv(0.0, capex) == pytest.approx(-capex)


def test_npv_monotone_in_profit():
    p = np.linspace(-1e6, 5e6, 60)
    n = np.array([mc.npv(x, 2e6) for x in p])
    assert np.all(np.diff(n) > 0)


def test_npv_known_case():
    # profit above depreciation: tax = 30 % of (profit - dep) for 10 y, then 30 % of profit
    cap, pr = 1e6, 4e5
    t = np.arange(1, 21)
    cf = pr - 0.3 * np.where(t <= 10, pr - cap / 10, pr)
    assert mc.npv(pr, cap) == pytest.approx(-cap + (cf / 1.1 ** t).sum(), rel=1e-12)


def test_breakeven_scale_gives_zero_npv_and_profit(monkeypatch):
    monkeypatch.setattr(mc, "area_needed_m2_per_tpd", lambda *a, **k: 0.0)   # yard area is not in NPV; its CSV is a build output
    v = values()
    prices = mc.prices_from(v)
    f = lambda x: mc.evaluate(v, x, prices, 1.0, "heated")["NPV_MUSD"]
    assert f(0.5) < 0 < f(2000)
    s_be = brentq(f, 0.5, 2000)          # same definition as make_report breakeven_scale_t_d
    assert abs(f(s_be)) < 1e-6
    assert f(0.9 * s_be) < 0 < f(1.1 * s_be)
    # annual profit before capital charge is positive at breakeven and covers the capital exactly
    r = fs.run(s_be, v)
    profit, parts = tea.annual_profit(r, v, s_be, prices)
    pre = profit + tea.CRF * parts["capex"]
    capex = tea.CAPEX_REF * (r["dm_t_d"] * v["operating_days"] / tea.D_REF) ** v["capex_scale_exponent"]
    assert mc.npv(pre, capex) == pytest.approx(0, abs=1.0)


def test_old_model_breakeven_zero_profit():
    c = tea.fit_c()
    F = tea.old_breakeven(8.0, c)
    assert tea.old_profit(F, 8.0, c) == pytest.approx(0, abs=1e-3)


# ---- 6. seasonality ----
def test_supply_follows_monthly_shape():
    shape = np.array(values()["supply_monthly_shape"])
    acc = np.zeros(12)
    for s in range(40):
        x = sp.daily_supply(2019, 10.0, np.random.default_rng(s))
        acc += x.groupby(x.index.month).mean().to_numpy()
    acc /= 40
    assert np.corrcoef(acc, shape)[0, 1] > 0.95
    assert acc[5:9].mean() > 2 * acc[[0, 1, 10, 11]].mean()   # Jun-Sep far above Nov-Feb


def test_run_year_output_follows_supply_until_capacity():
    v = values()
    F = 2.0
    days = pd.date_range("2021-01-01", "2021-12-31")
    level = np.select([days.month <= 3, days.month <= 6, days.month <= 9], [0.3, 0.6, 3.0], 0.0)   # last quarter: none
    sup = pd.Series(F * level, index=days)
    out, info = run_year(weather("2021-01-01", "2021-12-31"), sup, F, v, dr.DryerConfig(mode="heated", heat_dT=15))
    q = out.groupby(out.index.quarter).sum()
    assert q.fresh_t[1] < q.fresh_t[2]
    assert q.alginate_kg[1] < q.alginate_kg[2] < q.alginate_kg[3] * 1.01
    # above capacity the intake is capped: fresh_t never exceeds F and daily extraction never exceeds the design
    assert out.fresh_t.max() <= F + 1e-12
    assert out.extracted_dm_kg.max() <= F * info["factors"]["cake_dm_per_t"] * (1 + 1e-9)
    # supply 3x design in Q3 gives the same intake as 1.0x design would
    assert q.fresh_t[3] == pytest.approx(F * 92, rel=1e-9)


def test_zero_year_zero_output():
    v = values()
    days = pd.date_range("2021-01-01", "2021-06-30")
    out, info = run_year(weather("2021-01-01", "2021-06-30"), pd.Series(0.0, index=days), 2.0, v, dr.DryerConfig(mode="heated"))
    assert (out.abs().to_numpy() == 0).all()
    assert info["bale_inventory_end"] == 0


# ---- 7. extreme cases ----
@pytest.mark.parametrize("F", (0.0, 1e-9))
@pytest.mark.parametrize("route", ("B", "T"))
def test_tiny_feed_zero_products_no_nan(F, route):
    r = fs.run(F, values(), plant_route=route)
    for k, x in r["products_kg"].items():
        assert np.isfinite(x) and 0 <= x < 1e-6, (k, x)
    for e in r["energy"].values():
        assert np.isfinite(e)
    assert all(np.isfinite(x) for x in r["arsenic_kg"].values())


BAD = [("fresh_moisture_wb", 1.0), ("fresh_moisture_wb", 1.2), ("fresh_moisture_wb", -0.01),
       ("cake_moisture_wb", 0.9), ("cake_moisture_wb", -0.1), ("bale_moisture_wb", 1.0), ("bale_moisture_wb", 0.8),
       ("pyro_T_C", 100.0), ("pyro_T_C", 901.0), ("pyro_T_C", float("nan")),
       ("pyro_tau_min", 0.0), ("pyro_tau_min", -5.0), ("digestion_hrt_d", -1.0), ("digestion_hrt_d", 0.0)]


@pytest.mark.parametrize("k,val", BAD)
def test_out_of_range_input_raises_clear_error(k, val):
    with pytest.raises(ValueError, match="invalid input"):
        fs.run(10.0, values() | {k: val})


def test_negative_feed_raises_and_registry_draws_pass():
    with pytest.raises(ValueError, match="invalid input"):
        fs.run(-1.0, values())
    for i in range(5):
        for v in draw(i, 20):
            validate_inputs(5.0, v)   # every registry draw is inside the guard
