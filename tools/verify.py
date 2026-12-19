#!/usr/bin/env python3
"""The single quality gate. Exit 0 means the task may be committed.
Steps: tests, ledger regeneration, memory caps, banned characters in new text files.
No C++ build step until a kernel is ported (PLAN.md M1.5.5, DECISIONS.md 2026-12-19).
Use --smoke to also run a very small scenario (needs network once for weather cache and phase1 results).
Use --fast in the inner loop (about 3 s): stops at the first failure, skips the two slow BioSTEAM checks and the ledger.
"""
import os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "pyrocell"
EM_DASH = "\u2014"
# Use the package venv when it exists, so the gate works from any Python.
PY = next((str(p) for p in (PKG / ".venv/Scripts/python.exe", PKG / ".venv/bin/python") if p.is_file()), sys.executable)
# Always import this checkout's package, even if the interpreter has pyrocell installed from another clone.
ENV = dict(os.environ, PYTHONPATH=os.pathsep.join(filter(None, [str(PKG / "src"), os.environ.get("PYTHONPATH")])))


def run(cmd, cwd=ROOT):
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, env=ENV).returncode


def check_python():
    """Fail early with a clear message when the chosen interpreter cannot run the tests."""
    if PY == sys.executable and not (PKG / ".venv").is_dir():
        print("WARNING: pyrocell/.venv not found, using " + PY + ". Create it: see pyrocell/README.md (Install).")
    ok = subprocess.run([PY, "-c", "import pytest, numpy, pyrocell"], cwd=PKG, env=ENV, capture_output=True).returncode == 0
    if not ok:
        print("VERIFY FAIL: " + PY + " cannot import pytest, numpy and pyrocell. Create pyrocell/.venv as in pyrocell/README.md.")
    return ok


def changed_text_files():
    out = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, capture_output=True, text=True).stdout
    for line in out.splitlines():
        p = ROOT / line[3:].strip().strip('"')
        rel = p.relative_to(ROOT).as_posix() if p.is_file() else ""
        scoped = rel in {"NEEDS_CARLO.md", "PLAN.md", "CLAUDE.md"} or rel.startswith(("memory/", "outbox/", "out/", "docs/engine/", "data/"))
        if scoped and rel != "docs/engine/MASTER_PLAN_v1.0.md" and not rel.startswith("memory/archive/") and p.suffix in {".md", ".yaml", ".csv"}:
            yield p


SLOW = "not test_biosteam_streams_match_flowsheet and not test_layer1_matches_layer2"   # 18 of 21 s


def main():
    if not check_python():
        return 1
    fails = []
    fast = "--fast" in sys.argv   # inner loop: stop at first failure, skip the two slow BioSTEAM checks and the ledger
    if run([PY, "-m", "pytest", "-q", "tests"] + (["-x", "-k", SLOW] if fast else []), cwd=PKG):
        fails.append("tests")
    if fast:
        print("VERIFY FAST FAIL: tests" if fails else "VERIFY FAST OK (run without --fast before a commit)")
        return 1 if fails else 0
    if run([PY, "-m", "pyrocell.cli", "ledger"], cwd=PKG):
        fails.append("ledger")
    if run([sys.executable, "tools/mem.py", "check"]):
        fails.append("memory caps (compact with the scribe agent)")
    bad = [str(p.relative_to(ROOT)) for p in changed_text_files() if EM_DASH in p.read_text(encoding="utf-8", errors="ignore")]
    if bad:
        fails.append("em dash found in: " + ", ".join(bad) + " (use parentheses or commas)")
    if "--smoke" in sys.argv and run([PY, "-m", "pyrocell.cli", "run", "params/scenarios/unit_200.yaml", "--years", "3", "--mc", "50", "--sobol-n", "16"], cwd=PKG):
        fails.append("smoke run")
    print("VERIFY FAIL: " + "; ".join(fails) if fails else "VERIFY OK")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
