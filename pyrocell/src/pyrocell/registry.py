"""Load the parameter registry and sample its distributions."""
import copy
from functools import lru_cache
from pathlib import Path
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]


@lru_cache(maxsize=4)
def _load_text(path):
    return yaml.safe_load(Path(path).read_text())


def load(path=ROOT / "params/registry.yaml"):
    return copy.deepcopy(_load_text(str(path)))


def params():
    return {p["name"]: p for p in _load_text(str(ROOT / "params/registry.yaml"))["params"]}  # read-only view


def central(p):
    """Point value for deterministic runs: value, or the distribution mode or median or midpoint."""
    if "value" in p:
        return p["value"]
    d = p["dist"]
    return {"triangular": lambda: d["mode"], "uniform": lambda: (d["low"] + d["high"]) / 2,
            "lognormal": lambda: d["median"]}[d["type"]]()


def sample(p, u):
    """Inverse CDF sample for u in (0, 1)."""
    if "value" in p:
        return p["value"]
    d = p["dist"]
    if d["type"] == "uniform":
        return d["low"] + u * (d["high"] - d["low"])
    if d["type"] == "triangular":
        a, c, b = d["low"], d["mode"], d["high"]
        f = (c - a) / (b - a)
        return a + np.sqrt(u * (b - a) * (c - a)) if u < f else b - np.sqrt((1 - u) * (b - a) * (b - c))
    if d["type"] == "lognormal":
        from scipy.stats import norm
        return d["median"] * d["gsd"] ** norm.ppf(u)
    raise ValueError(d["type"])


def values(u=None, names=None):
    """Dict name -> value. u: dict name -> uniform draw in (0,1) for sampled names; others central."""
    ps = params()
    u = u or {}
    return {n: (sample(p, u[n]) if n in u else central(p)) for n, p in ps.items() if names is None or n in names}


def uncertain_names():
    """Names of tag S or P parameters that carry a scalar distribution (epistemic Monte Carlo set)."""
    return [n for n, p in params().items() if p["tag"] in ("S", "P") and "dist" in p]


def git_hash():
    """Short commit hash, with '-dirty' when tracked files have uncommitted changes."""
    import subprocess
    run = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    return run("rev-parse", "--short", "HEAD") + ("-dirty" if run("status", "--porcelain", "--untracked-files=no") else "")
