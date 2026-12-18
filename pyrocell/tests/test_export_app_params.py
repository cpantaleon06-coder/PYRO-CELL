"""The app export carries registry values unchanged."""
import json
import runpy

from pyrocell.registry import ROOT, central, params


def test_export_matches_registry(tmp_path):
    out = tmp_path / "p.json"
    runpy.run_path(str(ROOT / "scripts/export_app_params.py"))["main"](out)
    data = json.loads(out.read_text())
    ps = params()
    for n, e in data["params"].items():
        assert e["base"] == central(ps[n]) and e["tag"] == ps[n]["tag"]
    assert {s["name"] for s in data["scenarios"]} >= {"unit_200", "unit_400", "plant_20", "plant_60"}
    assert set(data["line"]["options"]) == {"M200", "M400"} and data["line"]["options"]["M400"]["nominal_t_d"] == 2.0
