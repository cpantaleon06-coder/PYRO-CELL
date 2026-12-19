"""M1.2(g): thermal, electrical and recovered chemical energy stay separate; a sold product's heating
value is never process energy."""
import pytest

from pyrocell.registry import values
from pyrocell.steady import flowsheet as fs, tea


def test_supply_is_only_streams_burned_on_site():
    v = values()
    r = fs.run(20, v)
    e, p = r["energy"], r["info"]["pyro"]
    burned = (e["pyrogas_MJ"] + e["oil_MJ"]) * p["burner_eff"] + e["biogas_MJ"] * 0.85
    assert e["recovered_chemical_MJ"] == pytest.approx(burned, rel=1e-12)
    assert p["char_MJ"] > 0                       # biochar has a heating value, and it is not in the supply
    assert e["external_fuel_MJ"] == pytest.approx(max(0.0, e["thermal_demand_MJ"] - burned), rel=1e-12)
    assert "elec_kWh" in e and "elec_kWh" not in ("supply_MJ", "demand_MJ")


def test_selling_a_fuel_stream_is_refused():
    v = values()
    r = fs.run(20, v)
    prices = {"alginate": 8.0, "fucoidan": 0.0, "biochar": 0.5}
    tea.annual_profit(r, v, 20, prices)
    with pytest.raises(AssertionError):
        tea.annual_profit(r, v, 20, prices | {"biooil": 0.3})


def test_electricity_is_charged():
    v = values()
    r = fs.run(20, v)
    prices = {"alginate": 8.0, "fucoidan": 0.0, "biochar": 0.5}
    p1, parts = tea.annual_profit(r, v, 20, prices)
    p0, _ = tea.annual_profit(r, v | {"elec_price": 0.0}, 20, prices)
    assert parts["elec"] == pytest.approx(v["operating_days"] * v["elec_kwh_per_t_fresh"] * 20 * v["elec_price"])
    assert p0 - p1 == pytest.approx(parts["elec"])


def test_yard_cuts_drying_fuel_and_chp_trades_heat_for_power():
    v = values()
    h, y, c = (fs.run(5, v, **k)["energy"] for k in ({"dryer": "heated"}, {"dryer": "yard"}, {"dryer": "yard", "chp": True}))
    assert y["drying_MJ"] == pytest.approx(h["drying_MJ"] * (1 - v["yard_solar_evap_share"]), rel=1e-12)
    assert c["elec_gen_kWh"] == pytest.approx(c["biogas_MJ"] * v["chp_eff_el"] / 3.6, rel=1e-12)
    assert c["supply_MJ"] - y["supply_MJ"] == pytest.approx(c["biogas_MJ"] * (v["chp_eff_th"] - 0.85), rel=1e-12)
    assert h["elec_gen_kWh"] == 0 and y["elec_gen_kWh"] == 0


def test_waste_heat_and_solar_air_only_cover_yard_heat():
    v = values()
    y = fs.run(5, v, dryer="yard", chp=True)["energy"]
    c = fs.run(5, v, dryer="yard", chp=True, heat_recovery=True, solar_air=True)["energy"]
    assert 0 < c["waste_heat_MJ"] <= y["drying_MJ"]
    assert c["drying_MJ"] + c["waste_heat_MJ"] + c["solar_air_MJ"] == pytest.approx(y["drying_MJ"], rel=1e-12)
    assert c["supply_MJ"] == pytest.approx(y["supply_MJ"], rel=1e-12)   # recovered heat lowers demand, never counts as fuel
    h = fs.run(5, v, dryer="heated", heat_recovery=True, solar_air=True)["energy"]
    assert h["waste_heat_MJ"] == 0 and h["solar_air_MJ"] == 0          # only the yard can use +15 K air
