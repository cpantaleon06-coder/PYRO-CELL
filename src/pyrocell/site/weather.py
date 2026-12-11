"""NASA POWER hourly weather: download, cache, FAO-56 reference ET, year resampling.

Parameter codes and units were confirmed against a live API response on 2026-12-10.
With community=RE, radiation is in Wh/m2 per hour, which equals the mean W/m2 over that hour.
POWER is satellite and reanalysis data, not ground truth. Published bias figures: NOT VERIFIED yet.
"""
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from pyrocell.registry import ROOT

URL = "https://power.larc.nasa.gov/api/temporal/hourly/point"
CODES = ["T2M", "RH2M", "WS10M", "PS", "ALLSKY_SFC_SW_DWN", "ALLSKY_SFC_LW_DWN", "PRECTOTCORR"]
NAMES = {"T2M": "T_C", "RH2M": "RH_pct", "WS10M": "u10_ms", "PS": "P_kPa",
         "ALLSKY_SFC_SW_DWN": "SW_Wm2", "ALLSKY_SFC_LW_DWN": "LW_Wm2", "PRECTOTCORR": "rain_mm"}
CACHE = ROOT / "data/cache"


def download_year(year, lat, lon):
    f = CACHE / f"power_{lat}_{lon}_{year}.json"
    if not f.exists():
        q = (f"{URL}?parameters={','.join(CODES)}&community=RE&longitude={lon}&latitude={lat}"
             f"&start={year}0101&end={year}1231&format=JSON&time-standard=UTC")
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(q, timeout=300) as r:
            f.write_bytes(r.read())
    p = json.loads(f.read_text())["properties"]["parameter"]
    df = pd.DataFrame({NAMES[k]: pd.Series(v) for k, v in p.items()})
    df.index = pd.to_datetime(df.index, format="%Y%m%d%H", utc=True)
    df = df.replace(-999.0, np.nan).interpolate(limit=6)
    return df


def load(years, lat=20.85, lon=-86.88):
    return pd.concat([download_year(y, lat, lon) for y in years])


def sat_vp_kpa(T):
    """FAO-56 eq. 11."""
    return 0.6108 * np.exp(17.27 * T / (T + 237.3))


def fao56_et0_hourly(df, albedo=0.23):
    """FAO-56 hourly Penman-Monteith reference ET (eq. 53), mm/h. Cross-check only.

    Uses POWER downward longwave directly for net longwave instead of the FAO empirical form.
    """
    T = df.T_C
    es = sat_vp_kpa(T)
    ea = es * df.RH_pct / 100
    delta = 4098 * es / (T + 237.3) ** 2
    gamma = 0.000665 * df.P_kPa
    u2 = df.u10_ms * 4.87 / np.log(67.8 * 10 - 5.42)  # FAO-56 eq. 47
    sigma = 5.67e-8
    Rn = ((1 - albedo) * df.SW_Wm2 + df.LW_Wm2 - 0.98 * sigma * (T + 273.15) ** 4) * 3600e-6  # MJ/m2/h
    G = np.where(df.SW_Wm2 > 0, 0.1, 0.5) * Rn
    Cn, Cd = 37, np.where(df.SW_Wm2 > 0, 0.24, 0.96)
    et0 = (0.408 * delta * (Rn - G) + gamma * Cn / (T + 273) * u2 * (es - ea)) / (delta + gamma * (1 + Cd * u2))
    return et0.clip(lower=0)


def resample_years(df, n, rng, stress=None):
    """Draw n whole calendar years (keeps within-year correlation).

    stress='wet' or 'dry' draws only from the top or bottom third of years by annual rain.
    """
    yrs = np.array(sorted(set(df.index.year)))
    if stress:
        rain = df.rain_mm.groupby(df.index.year).sum().loc[yrs]
        k = max(1, len(yrs) // 3)
        yrs = rain.sort_values(ascending=(stress == "dry")).index[:k].to_numpy()
    return [df[df.index.year == y] for y in rng.choice(yrs, n)]
