"""Economics: old-model regression (break-even scale) and the annualised profit used in Monte Carlo.

Old model (reconstructed, documented in VALIDATION.md):
  D = F * 0.2 * 330                                    t DM/yr
  profit(F) = D * (145 * p_alg + c - 583 * k_opex) - CRF * k_capex * CAPEX_ref * (D / 20000)^0.6 - 150000
The biochar revenue term c (USD per t DM) is not stated in the old notes. It is FITTED on one case
(8 USD/kg, x1) and then checked on the other seven cases.
"""
import numpy as np
from scipy.optimize import brentq

CAPEX_REF, D_REF, OPEX_T, CRF, OVERHEAD = 30.772e6, 20000.0, 583.0, 0.177, 150000.0


def old_profit(F, p_alg, c, k_opex=1.0, k_capex=1.0):
    D = F * 0.2 * 330
    return D * (145 * p_alg + c - OPEX_T * k_opex) - CRF * k_capex * CAPEX_REF * (D / D_REF) ** 0.6 - OVERHEAD


def old_breakeven(p_alg, c, k_opex=1.0, k_capex=1.0, hi=5000.0):
    f = lambda F: old_profit(F, p_alg, c, k_opex, k_capex)
    if f(hi) <= 0:
        return None
    return brentq(f, 1e-3, hi)


def fit_c(F_target=39.8, p_alg=8.0):
    """Solve c so the break-even at p_alg, x1 equals F_target."""
    D = F_target * 0.2 * 330
    return (CRF * CAPEX_REF * (D / D_REF) ** 0.6 + OVERHEAD) / D - 145 * p_alg + OPEX_T


REGRESSION = [(8.0, 1.0, 39.8), (8.0, 1.5, 379.6), (13.35, 1.0, 8.0), (13.35, 1.5, 27.2),
              (20.0, 1.0, 3.2), (20.0, 1.5, 7.3), (1.65, 1.0, None), (1.65, 1.5, None)]


def annual_profit(r, v, F, prices, k_capex=1.0):
    """Annualised profit (USD/yr) of the new model for one steady flowsheet result r (per day at F)."""
    from pyrocell import balances as B
    from pyrocell.steady.flowsheet import FUELS
    sold = {k for k, p in prices.items() if k != "k_opex" and p}
    assert not sold & set(FUELS), "a stream burned for process heat cannot also be sold: %s" % (sold & set(FUELS))
    days = v["operating_days"]
    pk = r["products_kg"]
    rev = days * (pk["alginate"] * prices["alginate"] + pk["fucoidan"] * prices["fucoidan"] + pk["biochar"] * prices["biochar"])
    D = r["dm_t_d"] * days
    opex = D * v["opex_ref"] * 1e6 / D_REF * prices.get("k_opex", 1.0)   # registry, Flores 2025 at D_REF
    fuel = days * r["energy"]["external_fuel_MJ"] * 1e-3 * v["external_fuel_price"]
    e = r["energy"]
    # S: OPEX_T (old model) may already hold some utilities. Own generation only offsets purchases, no export credit.
    elec = days * max(0.0, e["elec_kWh"] - e.get("elec_gen_kWh", 0.0)) * v["elec_price"]
    crf = v["crf"]
    chp = days * e.get("elec_gen_kWh", 0.0) * v.get("chp_om_usd_kwh", 0.0) + crf * e.get("chp_kWe", 0.0) * v.get("chp_capex_usd_kwe", 0.0)
    chp += crf * e.get("hp_kW", 0.0) * v.get("hp_capex_usd_kw", 0.0)
    chp += crf * e.get("recovery_kW", 0.0) * v.get("recovery_capex_usd_kw", 0.0)
    # CAPEX_REF (Flores 2025, Case I) is the alginate plant only: digesters are added apart, sized by the HRT
    dig_m3 = B.mass(r["streams"]["dig_feed"]) / 1000 * v["digestion_hrt_d"]
    # ... and so is pyrolysis: kiln, oxidiser and feed handling scaled from a 10,000 t DM/yr design (DESNZ 2025)
    pf = r["streams"].get("pyro_feed")
    pyro_t = (B.mass(pf) - pf["H2O"]) / 1000 * days if pf is not None else 0.0
    pyro_capex = v.get("pyro_capex_ref_musd", 0.0) * 1e6 * (pyro_t / v.get("pyro_capex_ref_t_dm_y", 1.0)) ** v["capex_scale_exponent"]
    capex = k_capex * (v["capex_ref"] * 1e6 * (D / D_REF) ** v["capex_scale_exponent"] + dig_m3 * v.get("digester_capex_usd_m3", 0.0) + pyro_capex)
    return rev - opex - fuel - elec - chp - crf * capex - v["fixed_overhead"], {"revenue": rev, "opex": opex, "fuel": fuel, "elec": elec, "chp": chp, "capex": capex}
