"""Self-checks of the independent biogas plant script."""
import importlib.util

from pyrocell.registry import ROOT, values

spec = importlib.util.spec_from_file_location("biogas_plant", ROOT / "scripts/biogas_plant.py")
bp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bp)


def test_cases_below_ceiling_and_scale_lowers_fee():
    v, b, pt, cs, ceiling, sd, eco, low_util = bp.run()
    assert all(c["CH4"] <= ceiling for n, c in cs.items() if "100" not in n)
    # user 100 m3/t: above the Buswell ceiling once moisture is read as received (sand inside), on it for clean algae
    assert ceiling < cs["Usuario 100 m3/t"]["CH4"] <= ceiling * (1 + values()["sand_db"]) * 1.02
    assert 70 < sd < 90                                                  # seasonal storage from the registry supply shape
    for n in cs:
        fees = [eco[n][F]["fee_be"] for F in (25, 50, 100, 200, 400)]
        assert fees == sorted(fees, reverse=True), n                     # economies of scale
        assert low_util[n] > eco[n][100]["fee_be"]                       # a weak year costs more per tonne
