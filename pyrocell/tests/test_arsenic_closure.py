"""Master Plan 5.7: every run reports its arsenic closure error, relative to the arsenic input."""
import pytest
from scipy.stats import qmc
from pyrocell import balances as B
from pyrocell.registry import uncertain_names, values
from pyrocell.steady import flowsheet as fs


@pytest.mark.parametrize("route", ["B", "T"])
@pytest.mark.parametrize("i", range(4))
def test_arsenic_closes_and_is_reported(route, i):
    names = uncertain_names()
    u = qmc.LatinHypercube(d=len(names), seed=100 + i).random(1)[0]
    r = fs.run(2.0 + 3 * i, values(dict(zip(names, u))), plant_route=route, wet_extraction=route == "B", heat_recovery=True)
    c = r["checks"][0]
    assert c["node"] == "whole plant" and c["As_in_kg"] > 0
    assert c["As_rel"] < fs.AS_TOL and c["mass_rel"] < 1e-6


def test_closure_sees_vanished_arsenic():
    s = B.zero(); s["C"], s["As"] = 1000.0, 0.01
    out = dict(s, As=0.005)   # half the arsenic lost: mass error 5e-6, arsenic error 0.5
    c = B.closure([s], [out])
    assert c["As_rel"] == pytest.approx(0.5) and c["mass_rel"] < 1e-5
