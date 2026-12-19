#!/usr/bin/env python3
"""The single quality gate. Exit 0 means the task may be committed.
Steps: tests, ledger regeneration, C++ engine build and tests (skipped with a message when there is no
toolchain), memory caps, banned characters in new text files.
Use --smoke to also run a very small scenario (needs network once for weather cache and phase1 results).
"""
import os, pathlib, shutil, subprocess, sys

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


def vs_path():
    """Visual Studio or Build Tools folder that has the C++ compiler (Windows only), or None."""
    vswhere = pathlib.Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft Visual Studio/Installer/vswhere.exe"
    if os.name != "nt" or not vswhere.is_file():
        return None
    out = subprocess.run([str(vswhere), "-latest", "-products", "*", "-requires", "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
                          "-property", "installationPath"], capture_output=True, text=True).stdout.strip()
    return pathlib.Path(out) if out else None


def engine_step():
    """Build engine/ with CMake and run ctest. Returns None (ok or skipped) or the name of what failed."""
    src, build = ROOT / "engine", ROOT / "engine/build"
    if not (src / "CMakeLists.txt").is_file():
        print("ENGINE SKIPPED: engine/CMakeLists.txt does not exist")
        return None
    vs = vs_path()
    cmake = shutil.which("cmake")
    if not cmake and vs:
        bundled = vs / "Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe"
        cmake = str(bundled) if bundled.is_file() else None
    if not cmake:
        print("ENGINE SKIPPED: CMake not found. The C++ engine was NOT built or tested on this machine.")
        return None
    if not vs and not os.environ.get("CXX") and not any(shutil.which(c) for c in ("c++", "g++", "clang++", "cl")):
        print("ENGINE SKIPPED: no C++ compiler found. The C++ engine was NOT built or tested on this machine.")
        return None
    ctest = str(pathlib.Path(cmake).with_name("ctest" + pathlib.Path(cmake).suffix))
    if run([cmake, "-S", str(src), "-B", str(build)]):
        return "engine configure"
    if run([cmake, "--build", str(build), "--config", "Release"]):
        return "engine build"
    if run([ctest, "--test-dir", str(build), "-C", "Release", "--output-on-failure", "--no-tests=error"]):
        return "engine tests"
    return None


def changed_text_files():
    out = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, capture_output=True, text=True).stdout
    for line in out.splitlines():
        p = ROOT / line[3:].strip().strip('"')
        rel = p.relative_to(ROOT).as_posix() if p.is_file() else ""
        scoped = rel in {"NEEDS_CARLO.md", "PLAN.md", "CLAUDE.md"} or rel.startswith(("memory/", "outbox/", "out/", "docs/engine/", "data/"))
        if scoped and rel != "docs/engine/MASTER_PLAN_v1.0.md" and not rel.startswith("memory/archive/") and p.suffix in {".md", ".yaml", ".csv"}:
            yield p


def main():
    if not check_python():
        return 1
    fails = []
    if run([PY, "-m", "pytest", "-q", "tests"], cwd=PKG):
        fails.append("tests")
    if run([PY, "-m", "pyrocell.cli", "ledger"], cwd=PKG):
        fails.append("ledger")
    engine = engine_step()
    if engine:
        fails.append(engine)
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
