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
    assert {s["name"] for s in data["scenarios"]} >= {"pilot_1p2", "plant_20", "plant_60"}
