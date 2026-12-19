import numpy as np
import pytest
from scipy.stats import qmc

from pyrocell.registry import uncertain_names, values
from pyrocell.steady import flowsheet as fs


def run(R, F=2.0, **kw):
    return fs.run(F, {**values(), "recycle_fraction": R, **kw})


def test_recycle_zero_is_one_pass_wash():
    r0 = run(0.0)
    v = values()
    assert v["recycle_fraction"] == 0.0
    assert r0["water"]["recovered_share"] == 0.0 and r0["water"]["na_g_L"] > 0   # one pass still dissolves salt
    assert r0["water_m3"]["in_wash"] == pytest.approx(v["wash_water_m3_per_t"] * sum(r0["streams"]["fresh"].values()) / 1000, rel=1e-12)
    # the same pickup at any recycle: no jump between R = 0 and R > 0
    assert run(1e-9)["arsenic_kg"]["biochar"] == pytest.approx(r0["arsenic_kg"]["biochar"], rel=1e-6)


def test_salt_rises_with_recycle_and_stays_finite():
    na = [run(R)["water"]["na_g_L"] for R in (0.0, 0.3, 0.6, 0.9, 0.999)]
    assert na == sorted(na) and na[1] > 0 and np.isfinite(na[-1])
    assert na[2] == pytest.approx(run(0.6)["water"]["na_g_L"])


def test_recycle_one_raises():
    with pytest.raises(ValueError, match="recycle_fraction"):
        run(1.0)


def test_fresh_water_falls_with_recycle():
    f = [run(R)["water"]["fresh_m3_per_t"] for R in (0.0, 0.4, 0.8)]
    assert f[0] > f[1] > f[2]
    assert run(0.8)["water"]["recovered_share"] == pytest.approx(0.8)
    assert run(0.8)["water"]["purge_m3_d"] < run(0.0)["water"]["purge_m3_d"]


def test_arsenic_removed_by_wash_and_limit_flag():
    # at steady state the purge carries what the wash dissolves, so recycling does not change As removed
    assert run(0.5)["water"]["as_removed_kg_d"] == pytest.approx(run(0.0)["water"]["as_removed_kg_d"])
    assert run(0.99, water_na_limit_g_L=1e-6)["water"]["na_above_limit"]


@pytest.mark.parametrize("i", range(10))
def test_closure_random_draws_with_recycle(i):
    names = uncertain_names()
    u = qmc.LatinHypercube(d=len(names), seed=100 + i).random(1)[0]
    v = values(dict(zip(names, u)))
    v["recycle_fraction"] = 0.05 + 0.09 * i
    fs.run(2.0 + i, v)   # raises on any mass, element or arsenic error > 1e-6
