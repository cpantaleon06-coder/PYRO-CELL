import numpy as np
import pytest
from scipy.stats import qmc

from pyrocell import balances as B
from pyrocell.registry import uncertain_names, values
from pyrocell.steady import flowsheet as fs, tea
from pyrocell.units import digestion as dg, pyrolysis as py


@pytest.mark.parametrize("i", range(25))
def test_whole_plant_closure_random_draws(i):
    names = uncertain_names()
    u = qmc.LatinHypercube(d=len(names), seed=i).random(1)[0]
    fs.run(1.2 + 10 * i, values(dict(zip(names, u))))   # raises on any element or mass error > 1e-6


def test_zero_supply_zero_output():
    r = fs.run(1e-9, values())
    assert r["products_kg"]["alginate"] < 1e-6


def test_pyrolysis_no_conversion_at_25C():
    s, l, g = py.batch(25.0, 600, values(), ramp=1e-6)
    assert s > 0.999


def test_first_order_analytic():
    v = values()
    k1, k2, _ = py.rates(500, v)
    s, _, _ = py.batch(500, 60, v, ramp=1e9)       # instant heat-up
    assert s == pytest.approx(np.exp(-(k1 + k2) * 3600), rel=1e-4)


def test_user_time_constant_500C():
    k1, k2, _ = py.rates(500, values())
    assert k1 + k2 == pytest.approx(3.06e-4, rel=0.01)
    assert 1 / (k1 + k2) / 60 == pytest.approx(54, rel=0.02)


def test_A_unit_seconds_reproduces_paper():
    chk = py.kinetics_check(values())
    assert chk["s"]["rmse_pct_points"] < 2.0 < chk["min"]["rmse_pct_points"]


def test_buswell_glucose():
    s = B.zero()
    s["C"], s["H"], s["O"] = 6 * 12.011, 12 * 1.008, 6 * 15.999     # 1 kmol glucose -> 3 CH4 + 3 CO2
    b = dg.buswell(s)
    assert b["CH4"] == pytest.approx(3, rel=1e-3) and b["CO2"] == pytest.approx(3, rel=1e-3)


def test_heat_of_water_heating_and_evaporation():
    feed = B.zero(); feed["H2O"] = 1.0
    _, h = py.pyrolyse(feed | {"C": 1e-9}, values() | {"cp_dry_solid": 0.0, "dH_pyrolysis": 0.0}, T=100.0)
    assert h["duty_MJ"] / 1.15 == pytest.approx(4.186e-3 * 75 + 2.257, rel=1e-3)


@pytest.mark.parametrize("p,k,ref", tea.REGRESSION)
def test_breakeven_regression(p, k, ref):
    b = tea.old_breakeven(p, tea.fit_c(), k, k)
    if ref is None:
        assert b is None
    else:
        # within 1 %, or within half a unit of the last reported digit (refs are given to 0.1 t/d)
        assert abs(b - ref) <= max(0.01 * ref, 0.05)


@pytest.mark.parametrize("i", range(10))
def test_route_T_closes_and_has_no_alginate(i):
    names = uncertain_names()
    u = qmc.LatinHypercube(d=len(names), seed=100 + i).random(1)[0]
    r = fs.run(2.0 + 5 * i, values(dict(zip(names, u))), plant_route="T")   # whole-plant check raises on closure error
    assert r["products_kg"]["alginate"] == 0.0 and r["products_kg"]["fucoidan"] == 0.0
    assert r["info"]["extr"]["heat_MJ"] == 0.0


@pytest.mark.parametrize("plant_route,key,stream", [("B", "biochar_yield_residue", "residue_dry"), ("T", "biochar_yield_bale", "bale")])
def test_registry_yield_char_equals_y_times_dry_feed(plant_route, key, stream):
    v = values()
    r = fs.run(2.0, v, plant_route=plant_route, yield_mode="registry")
    S = r["streams"]
    dry_feed = B.mass(S[stream]) - S[stream]["H2O"]
    assert B.mass(S["biochar"]) == pytest.approx(v[key] * dry_feed, rel=1e-6)


def test_registry_yield_below_ash_is_clipped_and_flagged():
    v = values() | {"biochar_yield_residue": 0.01}
    r = fs.run(2.0, v, yield_mode="registry")
    assert "clipped" in r["info"]["pyro"]["flag"]
    assert r["info"]["pyro"]["yields_daf"][0] == 0.0


from pyrocell import line


@pytest.mark.parametrize("option", ["M200", "M400"])
@pytest.mark.parametrize("plant_route", ["B", "T"])
def test_line_options_close(option, plant_route):
    v = values()
    s = line.option_summary(option, v, plant_route)
    r = fs.run(s["nominal_t_d"], v, plant_route=plant_route)   # whole-plant check raises on closure error
    assert r["dm_t_d"] > 0


def test_line_M400_capacity():
    v = values()
    s = line.option_summary("M400", v, "B")
    assert s["drying_cap_t_d"]["5"] >= 2.0
    assert s["nominal_t_d"] == 2.0 and s["nominal_ok_at_base"]   # Carlo's 2.0 t/d holds at the base rate 3 (flag if this breaks)


def test_line_capacity_scales_with_area():
    v = values()
    c2, c4 = (line.drying_capacity(o, v, 3.0)[0] for o in ("M200", "M400"))
    assert c4 > 2.5 * c2
    assert line.drying_capacity("M400", v, 5.0)[0] == pytest.approx(5 / 3 * line.drying_capacity("M400", v, 3.0)[0])


def test_line_options_differ_only_in_size():
    o = line.load()["options"]
    size = {"label", "building_m2", "modules", "carts", "nominal", "nominal_t_d"}
    assert set(o["M200"]) | set(o["M400"]) <= size
    assert line.load()["machinery_t_d"]["value"] == 2.0   # one machine set for the whole line


@pytest.mark.parametrize("option", ["M200", "M400"])
def test_line_cart_split_matches_cad(option):
    """The S/R split the model picks for route B is the one drawn in the CAD layout (line file)."""
    _, nS, nR = line.drying_capacity(option, values(), 3.0, "B")
    c = line.load()["options"][option]["carts"]
    assert (nS, nR) == (c["S"], c["R"])
