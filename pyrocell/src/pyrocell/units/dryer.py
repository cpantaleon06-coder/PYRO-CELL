"""Drying of press cake (node S) and extraction residue (node R).

Lumped model (per bed):  dX/dt = -E_pot(t) * beta(X) * A / m_d
Detailed model: 1D slab Fick diffusion through the bed depth, same surface energy balance.

X is moisture on dry basis (kg water / kg DM). E_pot is kg water / m2 / h.
Many inputs are tag P (see registry): albedo, X_c, X_eq isotherm, Page exponent, D_eff.
"""
from dataclasses import dataclass

import numpy as np
from scipy.integrate import solve_ivp

SIGMA = 5.67e-8
LV = 2.45e6  # J/kg latent heat near 20 to 30 C (FAO-56)
CP_AIR = 1013.0
R = 8.314


@dataclass
class DryerConfig:
    mode: str = "open"          # open | greenhouse | forced | heated
    albedo: float = 0.15        # P
    ra_coef: float = 208.0      # s/m at u2 = 1 m/s, FAO-56 form ra = 208/u2 (S for a bed)
    X_c: float = 2.0            # P, critical moisture, kg/kg DM
    X_eq80: float = 0.35        # P, equilibrium moisture at aw 0.8 (Henderson anchor)
    henderson_n: float = 1.5    # P
    page_n: float = 1.0         # P, falling-rate exponent
    Ea: float = 35.8e3          # S, J/mol, NOT VERIFIED (Lopez Callejas 2024 blocked)
    T_ref: float = 303.15
    tau_gh: float = 0.75        # S, greenhouse cover transmittance
    wind_gh: float = 0.5        # S, wind factor under cover
    forced_u: float = 2.0       # S, m/s air speed over bed
    heat_dT: float = 0.0        # K, air heating from flue gas (heated mode)
    rain_capture: float = 1.0   # S, share of rain retained by an open bed
    X_max: float = 4.0          # S, max water a bed can hold after rain


def humidity_ratio(T, RH, P_kPa):
    es = 0.6108 * np.exp(17.27 * T / (T + 237.3))
    ea = es * RH / 100
    return 0.622 * ea / (P_kPa - ea)


def air_state(w, cfg):
    """Return T, RH, SW, LW, u10, rain after the dryer option acts on ambient air."""
    T, RH, SW, LW, u, rain, P = w["T_C"], w["RH_pct"], w["SW_Wm2"], w["LW_Wm2"], w["u10_ms"], w["rain_mm"], w["P_kPa"]
    if cfg.mode == "greenhouse":
        return T, RH, SW * cfg.tau_gh, LW, u * cfg.wind_gh, rain * 0, P
    if cfg.mode in ("forced", "heated"):
        if cfg.heat_dT:
            W = humidity_ratio(T, RH, P)  # sensible heating keeps humidity ratio
            T = T + cfg.heat_dT
            es = 0.6108 * np.exp(17.27 * T / (T + 237.3))
            RH = 100 * (W * P / (0.622 + W)) / es
        return T, RH, SW * cfg.tau_gh, LW, np.maximum(u, cfg.forced_u / 0.75), rain * 0, P
    return T, RH, SW, LW, u, rain, P


def e_pot(w, cfg):
    """Potential evaporation from a wet surface, kg/m2/h (Penman-Monteith with rs = 0).

    Negative values (dew) are kept; the bed model decides if water condenses.
    """
    T, RH, SW, LW, u, rain, P = air_state(w, cfg)
    es = 0.6108 * np.exp(17.27 * T / (T + 237.3))
    ea = es * RH / 100
    delta = 4098 * es / (T + 237.3) ** 2 * 1e3          # Pa/K
    gamma = 0.000665 * P * 1e3                           # Pa/K
    u2 = np.maximum(u * 0.748, 0.3)
    ra = cfg.ra_coef / u2
    rho = P * 1e3 / (287.05 * (T + 273.15))
    Rn = (1 - cfg.albedo) * SW + 0.97 * LW - 0.97 * SIGMA * (T + 273.15) ** 4   # W/m2
    lamE = (delta * Rn + rho * CP_AIR * (es - ea) * 1e3 / ra) / (delta + gamma)  # W/m2
    return lamE / LV * 3600, rain, T, RH


def x_eq(RH, cfg):
    """Henderson isotherm X_eq = (-ln(1-aw)/c)^(1/n), anchored at aw 0.8. P: no sargassum isotherm found."""
    aw = np.clip(RH / 100, 1e-3, 0.995)
    c = -np.log(1 - 0.8) / cfg.X_eq80 ** cfg.henderson_n
    return (-np.log(1 - aw) / c) ** (1 / cfg.henderson_n)


def beta(X, Xe, T, cfg):
    """Availability: 1 above X_c, falling-rate power law to X_eq below, Arrhenius on the falling part."""
    f = np.clip((X - Xe) / np.maximum(cfg.X_c - Xe, 1e-6), 0, 1) ** cfg.page_n
    arr = np.exp(-cfg.Ea / R * (1 / (T + 273.15) - 1 / cfg.T_ref))
    return np.where(X >= cfg.X_c, 1.0, np.minimum(1.0, f * arr))


def step_lumped(X, load, w, cfg, dt_h=1.0, nsub=4):
    """Advance bed moisture X (array) over one hour. load = kg DM/m2.

    Returns new X, water evaporated (kg/m2, >= 0 or negative for sorption), rain absorbed (kg/m2).
    Water balance per m2: load*(X_new - X) = rain_in - evap.
    """
    E, rain, T, RH = e_pot(w, cfg)
    Xe = x_eq(RH, cfg)
    X0 = X.copy()
    rain_in = np.minimum(rain * cfg.rain_capture, np.maximum(cfg.X_max - X, 0) * load)
    X = X + rain_in / load
    evap = np.zeros_like(X)
    h = dt_h / nsub
    for _ in range(nsub):
        if E > 0:
            r = E * beta(X, Xe, T, cfg) * h
            r = np.minimum(r, np.maximum(X - Xe, 0) * load)   # cannot dry below X_eq
        else:
            r = -np.minimum(-E * h, np.maximum(Xe - X, 0) * load)  # dew only up to X_eq
        X = X - r / load
        evap += r
    assert np.allclose(load * (X - X0), rain_in - evap, rtol=1e-9, atol=1e-12)
    return X, evap, rain_in


def run_lumped(weather, X0, load, cfg, X_target, max_hours=720):
    """Single bed from start of weather frame until X <= X_target or max_hours. Returns hourly X array."""
    X = np.array([X0], float)
    out = [X0]
    for w in weather.iloc[:max_hours].to_dict("records"):
        X, _, _ = step_lumped(X, load, w, cfg)
        out.append(X[0])
        if X[0] <= X_target:
            break
    return np.array(out)


def run_detailed(weather, X0, load, cfg, rho_dm=150.0, D_ref=1e-9, nz=20, X_target=None, hours=None):
    """1D slab: dX/dt = d/dz(D(T) dX/dz), no flux at the bottom, surface flux from energy balance.

    Thickness L = load / rho_dm (rho_dm = bed dry-matter density, kg DM/m3, S).
    Surface flux = E_pot * beta(X_surface) kg/m2/h. D_ref in m2/s, Arrhenius with cfg.Ea. P.
    Rain adds water to the top cell. Returns hourly mean X.
    """
    L = load / rho_dm
    dz = L / nz
    X = np.full(nz, float(X0))
    out = [X0]
    for w in weather.iloc[: hours or 720].to_dict("records"):
        E, rain, T, RH = e_pot(w, cfg)
        Xe = x_eq(RH, cfg)
        D = D_ref * np.exp(-cfg.Ea / R * (1 / (T + 273.15) - 1 / cfg.T_ref)) * 3600  # m2/h
        X[0] += min(rain * cfg.rain_capture, max(cfg.X_max - X.mean(), 0) * load) / (rho_dm * dz)

        def rhs(t, x):
            flux = np.diff(x) / dz * D                       # positive toward top (index 0 = surface)
            dx = np.zeros_like(x)
            dx[:-1] += flux / dz
            dx[1:] -= flux / dz
            Es = E * beta(np.array([x[0]]), Xe, T, cfg)[0] if E > 0 else E * (x[0] < Xe)
            if E > 0 and x[0] <= Xe:
                Es = 0.0
            dx[0] -= Es / (rho_dm * dz)
            return dx
        X = solve_ivp(rhs, (0, 1), X, method="BDF", rtol=1e-6, atol=1e-9).y[:, -1]
        out.append(X.mean())
        if X_target is not None and X.mean() <= X_target:
            break
    return np.array(out)


def wb_to_db(m):
    return m / (1 - m)


def db_to_wb(X):
    return X / (1 + X)


def yard_year(weather, dm_in_kg_d, area_m2, load, cfg, X0, X_target, max_days=30, load_hour_utc=13):
    """FIFO drying yard over the weather frame, hourly step.

    dm_in_kg_d: pandas Series of daily dry matter arriving as press cake (kg DM/d).
    A new bed is laid at load_hour_utc (8 h local) if free area allows; the rest overflows.
    A bed leaves when X <= X_target (bale) or after max_days (off-spec, counted).
    Returns dict of daily series and a water ledger that must close.
    """
    beds_X, beds_m, beds_age = np.zeros(0), np.zeros(0), np.zeros(0)
    rec = {k: [] for k in ("date", "overflow_kg", "baled_kg", "offspec_kg", "occupied_m2", "evap_kg", "rain_kg")}
    water_in = water_out_evap = water_out_bale = water_out_off = water_overflow = 0.0
    W0 = 0.0
    day = None
    for t, w in zip(weather.index, weather.to_dict("records")):
        if t.hour == load_hour_utc:
            d = t.normalize().tz_localize(None)
            dm = float(dm_in_kg_d.get(d, 0.0))
            free = area_m2 - beds_m.sum() / load
            put = min(dm, max(free, 0) * load)
            if put > 0:
                beds_X, beds_m, beds_age = np.append(beds_X, X0), np.append(beds_m, put), np.append(beds_age, 0)
            water_in += put * X0
            water_overflow += (dm - put) * X0
            rec["date"].append(d); rec["overflow_kg"].append(dm - put)
            rec["baled_kg"].append(0.0); rec["offspec_kg"].append(0.0)
            rec["occupied_m2"].append(beds_m.sum() / load); rec["evap_kg"].append(0.0); rec["rain_kg"].append(0.0)
        if len(beds_X):
            beds_X, evap, rain = step_lumped(beds_X, load, w, cfg)
            A = beds_m / load
            water_out_evap += (evap * A).sum()
            water_in += (rain * A).sum()
            if rec["date"]:
                rec["evap_kg"][-1] += (evap * A).sum(); rec["rain_kg"][-1] += (rain * A).sum()
            beds_age += 1 / 24
            done = beds_X <= X_target
            off = (~done) & (beds_age >= max_days)
            if rec["date"]:
                rec["baled_kg"][-1] += beds_m[done].sum(); rec["offspec_kg"][-1] += beds_m[off].sum()
            water_out_bale += (beds_m[done] * beds_X[done]).sum()
            water_out_off += (beds_m[off] * beds_X[off]).sum()
            keep = ~(done | off)
            beds_X, beds_m, beds_age = beds_X[keep], beds_m[keep], beds_age[keep]
    W1 = (beds_m * beds_X).sum()
    closure = (water_in - water_out_evap - water_out_bale - water_out_off) - (W1 - W0)
    df = __import__("pandas").DataFrame(rec).set_index("date")
    return df, {"water_in": water_in, "evap": water_out_evap, "bale": water_out_bale, "offspec": water_out_off,
                "inventory_end": W1, "overflow_water": water_overflow,
                "rel_closure": abs(closure) / max(water_in, 1.0)}
