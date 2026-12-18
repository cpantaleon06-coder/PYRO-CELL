import importlib.util

from pyrocell.registry import ROOT, params

spec = importlib.util.spec_from_file_location("export_platform", ROOT / "scripts/export_platform.py")
X = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X)


def test_registry_export_has_every_param():
    reg = X.registry()
    assert len(reg["params"]) == len(params())
    assert all({"name", "unit", "tag", "base"} <= set(p) for p in reg["params"])


def test_reference_cases_run_and_close():
    ref = X.reference()   # fs.run raises if a case does not close
    assert set(ref["cases"]) == {c[0] for c in X.CASES}
