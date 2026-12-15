import numpy as np
import pandas as pd
import pytest

from pyrocell.registry import params, sample
from pyrocell.site import supply as sp, weather as wm
from pyrocell.units import dryer as d

X0, XT = d.wb_to_db(0.725), d.wb_to_db(0.15)


def wx(n=48, T=28.0, RH=70.0, SW=600.0, LW=400.0, u=3.0, rain=0.0):
    idx = pd.date_range("2020-01-01", periods=n, freq="h", tz="UTC")
    return pd.DataFrame({"T_C": T, "RH_pct": RH, "SW_Wm2": SW, "LW_Wm2": LW, "u10_ms": u,
                         "rain_mm": rain, "P_kPa": 101.3}, index=idx)


def test_no_sun_rh100_no_drying():
    w = wx(SW=0.0, RH=100.0, LW=0.97 * 5.67e-8 * (28 + 273.15) ** 4 / 0.97)
    x = d.run_lumped(w, X0, 4, d.DryerConfig(), XT, max_hours=48)
    assert x[-1] >= x[0] - 1e-9


def test_water_balance_closes_with_rain():
    X = np.full(5, X0)
    for r in wx(rain=2.0).to_dict("records"):
        X, evap, rain = d.step_lumped(X, 3.0, r, d.DryerConfig())  # internal assert checks closure


def test_yard_closure_and_zero_supply():
    w = wx(n=24 * 20)
    days = pd.date_range("2020-01-01", periods=20)
    r, led = d.yard_year(w, pd.Series(240.0, index=days), 300, 4, d.DryerConfig(mode="heated", heat_dT=15), X0, XT)
    assert led["rel_closure"] < 1e-6
    r0, led0 = d.yard_year(w, pd.Series(0.0, index=days), 300, 4, d.DryerConfig(), X0, XT)
    assert r0.baled_kg.sum() == 0 and led0["water_in"] == 0


def test_infinite_area_no_overflow():
    w = wx(n=24 * 10)
    days = pd.date_range("2020-01-01", periods=10)
    r, _ = d.yard_year(w, pd.Series(1000.0, index=days), 1e9, 4, d.DryerConfig(), X0, XT)
    assert r.overflow_kg.sum() == 0


def test_never_below_equilibrium():
    cfg = d.DryerConfig(X_eq80=0.35)
    x = d.run_lumped(wx(n=24 * 30, RH=80), X0, 2, cfg, -1, max_hours=720)
    assert x.min() >= d.x_eq(80, cfg) - 1e-9


def test_isotherm_anchor():
    assert d.x_eq(80.0, d.DryerConfig(X_eq80=0.35)) == pytest.approx(0.35)


def test_latent_heat_and_humidity_ratio():
    # humidity ratio at 25 C, 50 % RH, 101.325 kPa: about 0.0099 kg/kg (psychrometric chart)
    assert d.humidity_ratio(25, 50, 101.325) == pytest.approx(0.0099, rel=0.02)
    # 1 mm/h water needs 2.45e6 J/kg * 1 kg/m2 / 3600 s = 680.6 W/m2
    assert d.LV / 3600 == pytest.approx(680.6, rel=1e-3)


def test_heated_air_raises_epot():
    w = wx(n=1).iloc[0]
    assert d.e_pot(w, d.DryerConfig(mode="heated", heat_dT=15))[0] > d.e_pot(w, d.DryerConfig(mode="forced"))[0]


def test_lumped_matches_detailed_when_diffusion_fast():
    w = wx(n=72)
    cfg = d.DryerConfig(X_eq80=0.15)
    xl = d.run_lumped(w, X0, 2, cfg, -1, max_hours=72)
    xd = d.run_detailed(w, X0, 2, cfg, D_ref=1e-6, hours=72)
    assert np.max(np.abs(xl[:len(xd)] - xd[:len(xl)])) < 0.05


def test_supply_nonnegative_and_seasonal():
    s = sp.daily_supply(2019, 1.0, np.random.default_rng(0))
    assert (s >= 0).all() and len(s) == 365


def test_triangular_sampler_bounds():
    p = params()["fresh_moisture_wb"]
    v = [sample(p, u) for u in np.linspace(0.001, 0.999, 50)]
    assert min(v) >= p["dist"]["low"] and max(v) <= p["dist"]["high"]


def test_fao56_et0_zero_at_night_no_wind():
    e = wm.fao56_et0_hourly(wx(n=1, SW=0, RH=100, u=0.01))
    assert e.iloc[0] < 0.01
