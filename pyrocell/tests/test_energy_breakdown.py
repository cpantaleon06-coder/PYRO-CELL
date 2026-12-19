import pytest
from scipy.stats import qmc

from pyrocell.registry import uncertain_names, values
from pyrocell.steady import flowsheet as fs


def test_thermal_and_electrical_kept_apart():
    b = fs.run(2.0, values())["energy_breakdown"]
    assert set(b["electrical"]["by_equipment_kWh"]) >= {"press", "pump_wash", "pump_extraction", "pump_digester", "mixers", "conveyors", "dryer_fans"}
    assert all(k.endswith("kWh") or "ratio" in k or "per_t" in k for k in b["electrical"])
    assert all(k.endswith("MJ") for blk in ("heat_MJ", "losses_MJ") for k in b["thermal"][blk])
    assert b["electrical"]["total_equipment_kWh"] == pytest.approx(sum(b["electrical"]["by_equipment_kWh"].values()))


def test_zero_feed_gives_zero():
    b = fs.run(1e-9, values())["energy_breakdown"]
    assert b["electrical"]["total_equipment_kWh"] < 1e-6 and b["gases"]["raw_chemical_MJ"] < 1e-3


@pytest.mark.parametrize("i", range(20))
def test_available_not_above_raw(i):
    names = uncertain_names()
    u = qmc.LatinHypercube(d=len(names), seed=100 + i).random(1)[0]
    b = fs.run(1.0 + 3 * i, values(dict(zip(names, u))))["energy_breakdown"]   # asserts inside breakdown
    assert b["gases"]["available_heat_MJ"] <= b["gases"]["raw_chemical_MJ"] + 1e-9
    assert 0 < b["thermal"]["drying"]["efficiency"] <= 1


def test_press_hours_scale_linearly():
    v = values()
    h = lambda F: fs.run(F, v)["energy_breakdown"]["press"]["hours_needed_h_d"]
    assert h(6.0) == pytest.approx(3 * h(2.0))
