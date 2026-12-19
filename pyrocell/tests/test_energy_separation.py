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


def test_chp_trades_heat_for_power():
    v = values()
    h, c = (fs.run(5, v, **k)["energy"] for k in ({"dryer": "heated"}, {"dryer": "heated", "chp": True}))
    assert c["elec_gen_kWh"] == pytest.approx(c["biogas_MJ"] * v["chp_eff_el"] / 3.6, rel=1e-12)
    assert c["supply_MJ"] - h["supply_MJ"] == pytest.approx(c["biogas_MJ"] * (v["chp_eff_th"] - 0.85), rel=1e-12)
    assert h["elec_gen_kWh"] == 0


def test_heat_recovery_lowers_demand_and_never_counts_as_fuel():
    v = values()
    h = fs.run(5, v, dryer="heated")["energy"]
    r = fs.run(5, v, dryer="heated", heat_recovery=True)["energy"]
    assert 0 < r["waste_heat_MJ"] <= h["drying_MJ"] + h["extraction_MJ"]
    assert h["demand_MJ"] - r["demand_MJ"] == pytest.approx(r["waste_heat_MJ"], rel=1e-12)
    assert r["supply_MJ"] == pytest.approx(h["supply_MJ"], rel=1e-12)


def test_hybrid_dryer_buys_no_drying_fuel_and_pays_in_electricity():
    v = values()
    h = fs.run(5, v, dryer="heated")["energy"]
    y = fs.run(5, v, dryer="hybrid")["energy"]
    rest = h["demand_MJ"] - h["drying_MJ"]                      # pyrolysis, extraction, film: still fuel-heated
    assert y["external_fuel_MJ"] == pytest.approx(max(0.0, rest - y["supply_MJ"]), rel=1e-12)
    assert 0 < y["dryer_elec_kWh"] <= fs.run(5, v, dryer="heat_pump")["energy"]["dryer_elec_kWh"]
    assert y["elec_kWh"] == pytest.approx(h["elec_kWh"] + y["dryer_elec_kWh"], rel=1e-12)


def test_wet_extraction_dries_only_the_stored_share():
    v = values()
    d, w = fs.run(5, v), fs.run(5, v, wet_extraction=True)
    assert w["streams"]["vap_S"]["H2O"] == pytest.approx(d["streams"]["vap_S"]["H2O"] * v["cake_dried_share"], rel=1e-12)
    assert w["streams"]["vap_R"]["H2O"] == pytest.approx(d["streams"]["vap_R"]["H2O"], rel=1e-6)
    assert w["products_kg"]["alginate"] == pytest.approx(d["products_kg"]["alginate"], rel=1e-9)


def test_capex_adds_digesters_and_pyrolysis_apart_from_the_alginate_plant():
    v = values()
    r = fs.run(5, v)
    prices = {"alginate": 8.0, "fucoidan": 0.0, "biochar": 0.5}
    full = tea.annual_profit(r, v, 5, prices)[1]["capex"]
    base = tea.annual_profit(r, v | {"digester_capex_usd_m3": 0.0, "pyro_capex_ref_musd": 0.0}, 5, prices)[1]["capex"]
    dig = sum(r["streams"]["dig_feed"].values()) / 1000 * v["digestion_hrt_d"] * v["digester_capex_usd_m3"]
    pf = r["streams"]["pyro_feed"]
    pyro = v["pyro_capex_ref_musd"] * 1e6 * ((sum(pf.values()) - pf["H2O"]) / 1000 * v["operating_days"] / v["pyro_capex_ref_t_dm_y"]) ** v["capex_scale_exponent"]
    assert full - base == pytest.approx(dig + pyro, rel=1e-9)
