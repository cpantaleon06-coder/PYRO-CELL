"""Input guards for the steady flowsheet: raise a clear ValueError before any unit runs.

Every bound is physics or taken from the registry; the why is on the line.
"""
import math

PYRO_T_MAX_C = 900.0   # above this char gasifies and ash fuses; kinetics and char analysis are fitted to 400-800 C (FAROBIE2022)


def validate_inputs(F, v):
    """F: tonnes fresh per day; v: parameter values dict. Raises ValueError on any violation."""
    def bad(msg):
        raise ValueError(f"invalid input: {msg}")
    if not math.isfinite(F) or F < 0:
        bad(f"feed F={F} t/d must be finite and >= 0")   # a negative mass flow has no meaning
    for k in ("fresh_moisture_wb", "cake_moisture_wb", "bale_moisture_wb"):
        if k in v and not 0.0 <= v[k] < 1.0:
            bad(f"{k}={v[k]} must be in [0, 1) (wet basis: water share of wet mass; 1 means no solids)")
    if "fresh_moisture_wb" in v and "cake_moisture_wb" in v and v["cake_moisture_wb"] > v["fresh_moisture_wb"]:
        bad(f"cake_moisture_wb={v['cake_moisture_wb']} above fresh_moisture_wb={v['fresh_moisture_wb']}; a press only removes water")
    if "cake_moisture_wb" in v and "bale_moisture_wb" in v and v["bale_moisture_wb"] > v["cake_moisture_wb"]:
        bad(f"bale_moisture_wb={v['bale_moisture_wb']} above cake_moisture_wb={v['cake_moisture_wb']}; a dryer only removes water")
    if "pyro_T_C" in v:
        lo = v.get("pyro_T_onset_C", 0.0)   # registry: below onset the kinetics give no conversion (not physical pyrolysis)
        if not lo <= v["pyro_T_C"] <= PYRO_T_MAX_C:
            bad(f"pyro_T_C={v['pyro_T_C']} outside [{lo}, {PYRO_T_MAX_C}] C")
    for k in ("pyro_tau_min", "digestion_hrt_d"):
        if k in v and not v[k] > 0:
            bad(f"{k}={v[k]} must be > 0 (residence time)")
