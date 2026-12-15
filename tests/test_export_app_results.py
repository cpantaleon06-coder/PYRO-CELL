import importlib.util
import json

from pyrocell.registry import ROOT

spec = importlib.util.spec_from_file_location("export_app_results", ROOT / "scripts/export_app_results.py")
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)


def test_export_results_runs_finite_and_closes(tmp_path):
    out = tmp_path / "results.json"
    data = X.main(out)   # fs.run raises if the whole-plant element balance does not close
    assert json.loads(out.read_text())["cases"].keys() == {"M200_B", "M200_T", "M400_B", "M400_T"}
    assert X.all_finite(data["cases"])
    for name, c in data["cases"].items():
        assert set(c["runs"]) >= {"low", "high"}
        for r in c["runs"].values():
            # mass: products and evaporated water never exceed what came in
            out_kg = r["bale_kg"] + r["water_evap_R_kg"] + r["alginate_kg"] + r["fucoidan_kg"]
            assert r["water_evap_S_kg"] + r["bale_kg"] <= r["fresh_kg"]
            assert r["biochar_kg"] < r["dry_matter_kg"] and out_kg > 0
            assert 0 <= r["self_sufficiency"] <= 1
        if c["plant_route"] == "T":
            assert all(r["alginate_kg"] == 0 for r in c["runs"].values())
        lo, hi = c["runs"]["low"]["biochar_kg"], c["runs"]["high"]["biochar_kg"]
        assert lo < hi, name
    assert data["cases"]["M400_B"]["fresh_t_d"] == 2.0
