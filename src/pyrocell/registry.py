"""Load the parameter registry and sample its distributions."""
from pathlib import Path
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[2]


def load(path=ROOT / "params/registry.yaml"):
    return yaml.safe_load(Path(path).read_text())


def params():
    return {p["name"]: p for p in load()["params"]}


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
