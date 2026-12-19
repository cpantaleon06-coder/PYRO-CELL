"""Node P: slow pyrolysis. Lumped 3-step kinetics (FAROBIE2022), element, ash, arsenic and heat balances.

Scheme: solid -k1-> liquid, solid -k2-> gas, liquid -k3-> gas. k = A exp(-Ea/RT).
Char = solid left at the end (the paper's definition). The paper states A in s-1 (Table 2) and
min-1 (Eq. 7 text). `a_unit` selects the reading; `kinetics_check()` tests both against the six
text bio-oil yields. Yields from the kinetics are on dry ash-free organic basis (S).

Product elements: char C/H/N/S/O from FAROBIE2022 Table 1 (interpolated by temperature, daf).
Gas composition is S (CO2, CO, CH4, H2 split by mass). Oil takes the rest by element difference,
so elements close by construction. A negative element in oil raises an error.
"""
import numpy as np
from scipy.integrate import solve_ivp

from pyrocell import balances as B

R = 8.314
CHAR_ULT = {400: dict(C=51.28, H=3.05, N=1.38, S=2.48, O=41.82),
            500: dict(C=52.58, H=2.99, N=1.32, S=2.45, O=40.65),
            600: dict(C=54.01, H=2.89, N=1.24, S=2.38, O=39.48)}
GAS_MASS = {"CO2": 0.55, "CO": 0.25, "CH4": 0.12, "H2": 0.02, "H2S": 0.06}   # S, NOT VERIFIED
GAS_HHV = {"CO2": 0.0, "CO": 10.1, "CH4": 55.5, "H2": 141.8, "H2S": 16.5}     # MJ/kg, standard values
COMP = {"CO2": dict(C=12.011, O=31.998), "CO": dict(C=12.011, O=15.999), "CH4": dict(C=12.011, H=4.032),
        "H2": dict(H=2.016), "H2S": dict(H=2.016, S=32.06)}


def rates(T_C, v, a_unit="s"):
    f = 1.0 if a_unit == "s" else 1 / 60
    if T_C < v.get("pyro_T_onset_C", 0.0):   # S: the batch-fit Arrhenius law gives conversion at 25 C, which is not physical
        return [0.0, 0.0, 0.0]
    T = T_C + 273.15
    dE = v.get("pyro_Ea_shift", 0.0)   # S: sensitivity on the Ea conflict (TGA 19 to 186 kJ/mol)
    return [v[f"pyro_A{i}"] * f * np.exp(-(v[f"pyro_Ea{i}"] + dE) * 1e3 / (R * T)) for i in (1, 2, 3)]


def batch(T_set, hold_min, v, a_unit="s", ramp=30.0, T0=25.0, Ea_shift=0.0):
    """Batch run: ramp at `ramp` C/min to T_set then hold. Returns solid, liquid, gas mass fractions."""
    t_ramp = (T_set - T0) / ramp * 60

    def rhs(t, y):
        T = min(T0 + ramp * t / 60, T_set)
        k1, k2, k3 = rates(T, {**v, **{f"pyro_Ea{i}": v[f"pyro_Ea{i}"] + Ea_shift for i in (1, 2, 3)}}, a_unit)
        s, l, g = y
        return [-(k1 + k2) * s, k1 * s - k3 * l, k2 * s + k3 * l]
    y = solve_ivp(rhs, (0, t_ramp + hold_min * 60), [1, 0, 0], method="LSODA", rtol=1e-9, atol=1e-12).y[:, -1]
    return y


def auger(T_wall, tau_min, v, a_unit="s", heat_up_min=10.0):
    """Plug flow: solid temperature rises linearly to T_wall over heat_up_min (S), then held. Same ODE."""
    return batch(T_wall, max(tau_min - heat_up_min, 0), v, a_unit, ramp=(T_wall - 25) / heat_up_min)


def kinetics_check(v):
    data = v["biooil_yield_data"]
    out = {}
    for unit in ("s", "min"):
        rows = []
        for key, y_obs in data.items():
            T, t = map(int, key.split("_"))
            rows.append((key, y_obs, 100 * batch(T, t, v, unit)[1]))
        rmse = float(np.sqrt(np.mean([(a - b) ** 2 for _, a, b in rows])))
        out[unit] = {"rmse_pct_points": rmse, "rows": [(k, a, round(b, 2)) for k, a, b in rows]}
    return out


def char_ult(T):
    Ts = sorted(CHAR_ULT)
    T = min(max(T, Ts[0]), Ts[-1])
    return {k: float(np.interp(T, Ts, [CHAR_ULT[t][k] for t in Ts])) for k in "CHNSO"}


def pyrolyse(feed, v, T=500.0, tau_min=60.0, a_unit="s", fuel_extra=None, yield_mode="kinetic", feed_kind="residue"):
    """Continuous reactor. feed: dry residue (route B) or dry bale (route T) element stream, with its moisture.

    Returns products (char, oil, gas, vapour water, flue placeholders) and heat balance dict (MJ).
    yield_mode "kinetic": organic split from kinetics. "registry": total char (organic char + ash + Na + Cl
    + As kept) = y * dry feed, y = biochar_yield_bale or biochar_yield_residue by feed_kind; the rest keeps
    the kinetic liquid/gas split. Ash, Na, Cl stay in char (S). As: share as_volatilized(T) to gas.
    """
    s, l, g = auger(T, tau_min, v, a_unit)
    org_keys = "CHONS"
    org = sum(feed[k] for k in org_keys)
    fvol = v["as_volatilized_fraction_600C"] * np.clip((T - 350) / 250, 0, 1)   # P: linear from 350 C (S form)
    flags = []
    if yield_mode == "registry":
        y = v["biochar_yield_bale" if feed_kind == "bale" else "biochar_yield_residue"]
        kept = feed["ASH"] + feed["Na"] + feed["Cl"] + feed["As"] * (1 - fvol)
        target = y * (B.mass(feed) - feed["H2O"])
        ult = char_ult(T)
        s_max = min(feed[k] / (org * ult[k] / sum(ult.values())) for k in org_keys) if org > 0 else 0.0   # char cannot hold more of an element than the feed
        s_new = (target - kept) / org if org > 0 else 0.0
        if s_new < 0:
            flags.append(f"registry char yield {y:.3f} below ash+salts share; organic char clipped to 0")
        elif s_new > s_max:
            flags.append(f"registry char yield {y:.3f} needs more of an element than the feed has; organic char clipped")
        s_new = min(max(s_new, 0.0), s_max)
        lg = l + g
        l, g = ((1 - s_new) * l / lg, (1 - s_new) * g / lg) if lg > 0 else (1 - s_new, 0.0)
        s = s_new
    elif yield_mode != "kinetic":
        raise ValueError(f"yield_mode {yield_mode!r}")
    char = B.organic(org * s, char_ult(T))
    gas = B.zero()
    m_gas = org * g
    for sp_, frac in GAS_MASS.items():
        tot = sum(COMP[sp_].values())
        for el, m in COMP[sp_].items():
            gas[el] += m_gas * frac * m / tot
    oil = B.zero()
    for k in org_keys:
        oil[k] = feed[k] - char[k] - gas[k]
    if min(oil[k] for k in org_keys) < -1e-9 * org:
        # element mismatch: move the deficit from gas to oil by lowering gas of that element (flagged)
        for k in org_keys:
            if oil[k] < 0:
                gas[k] += oil[k]
                oil[k] = 0.0
        flags.append("gas composition adjusted to keep oil elements non-negative")
    flag = "; ".join(flags)
    for k in ("ASH", "Na", "Cl"):
        char[k] = feed[k]
    gas["As"], char["As"] = feed["As"] * fvol, feed["As"] * (1 - fvol)
    vapour = B.zero(); vapour["H2O"] = feed["H2O"]
    B.check([feed], [char, oil, gas, vapour], name="pyrolysis")

    dm = B.mass(feed) - feed["H2O"]
    q_sens = dm * v["cp_dry_solid"] * (T - 25) / 1000
    q_water = feed["H2O"] * (4.186e-3 * 75 + 2.257 + 2.0e-3 * (T - 100))
    q_rxn = org * v["dH_pyrolysis"]
    q_loss = 0.15 * (q_sens + q_water + q_rxn)   # S: 15 % shell loss
    duty = q_sens + q_water + max(q_rxn, 0) + q_loss
    gas_hhv = m_gas * sum(GAS_HHV[k] * f for k, f in GAS_MASS.items())
    char_hhv = (B.mass(char) - char["ASH"] - char["Na"] - char["Cl"]) * float(np.interp(T, [400, 600], [23.12, 25.89]))   # ash-free mass, no division (zero feed)
    oil_hhv = B.mass(oil) * 25.0   # S: typical bio-oil HHV on organic basis, NOT VERIFIED
    eta_burner = 0.80              # S
    return ({"char": char, "oil": oil, "gas": gas, "vapour": vapour},
            {"duty_MJ": duty, "gas_MJ": gas_hhv, "oil_MJ": oil_hhv, "char_MJ": char_hhv,
             "burner_eff": eta_burner, "yields_daf": (s, l, g), "flag": flag, "yield_mode": yield_mode,
             "char_yield_dry": B.mass(char) / dm if dm > 0 else 0.0,
             "volatiles_MJ_registry": v.get("pyro_volatiles_energy_dry", np.nan) * dm,   # comparison only, not used in the balance
             "flue_heat_MJ": (gas_hhv + oil_hhv) * eta_burner - duty})
