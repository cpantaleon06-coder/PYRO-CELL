"""Stochastic daily sargassum supply at the plant gate.

WHOLE MODULE IS TAG S. No downloadable monthly or daily arrival data was found
(URIBE2022 states data on request only; CHAVEZ2020 gives a few peak-month figures).
The generator follows the published qualitative pattern: peak June to September,
decline from October, multi-month persistence, some near-zero years.
"""
import numpy as np
import pandas as pd

from pyrocell.registry import central, params


def daily_supply(year, capacity_t_d, rng, p=None):
    """Fresh tonnes available per day for one year, scaled so a normal year's peak months
    exceed plant capacity. Returns a pandas Series indexed by date.

    Model: s(d) = capacity * shape(month) * I_year * exp(z_d), z AR(1) in log space with
    about 3 week memory (rafts last weeks), plus zero-arrival spells.
    """
    p = p or params()
    shape = np.array(central(p["supply_monthly_shape"]))
    days = pd.date_range(f"{year}-01-01", f"{year}-12-31", freq="D")
    phi, sd = np.exp(-1 / 21), 0.6  # S: 21 day memory, log sd 0.6
    z = np.zeros(len(days))
    for i in range(1, len(days)):
        z[i] = phi * z[i - 1] + np.sqrt(1 - phi**2) * sd * rng.standard_normal()
    low_year = rng.random() < central(p["supply_zero_year_prob"])
    I = rng.lognormal(np.log(0.15 if low_year else 1.0), 0.3)
    s = capacity_t_d * shape[days.month - 1] * I * np.exp(z - sd**2 / 2)
    # zero spells: about 10 % of days in runs of 3 to 10 days (S)
    i = 0
    while i < len(days):
        if rng.random() < 0.02:
            n = rng.integers(3, 11)
            s[i:i + n] = 0
            i += n
        i += 1
    return pd.Series(s, index=days, name="fresh_t")


def composition(n, rng, p=None):
    """Per-delivery composition samples (moisture wet basis, ash on DM, arsenic mg/kg DM)."""
    from pyrocell.registry import sample
    p = p or params()
    u = rng.random((n, 3))
    return pd.DataFrame({
        "moisture_wb": [sample(p["fresh_moisture_wb"], x) for x in u[:, 0]],
        "ash_db": [sample(p["ash_db"], x) for x in u[:, 1]],
        "as_mgkg_db": [sample(p["arsenic_total_db"], x) for x in u[:, 2]],
    })
