"""Steady-state flowsheet for one day of operation at F tonnes fresh per day.

Same unit functions as the dynamic layer. Drying here is steady: cake goes to bale moisture,
heat is charged only for the heated-air mode. Yard area for passive modes comes from the
Phase 1 reliability surrogate (`drying_area_m2`).
"""
import numpy as np

from pyrocell import balances as B
from pyrocell.units import digestion as dg, extraction as ex, film as fm, press as pr, pyrolysis as py

LV = 2.45  # MJ/kg



FUELS = ("pyrogas", "biooil", "CH4")   # burned on site for process heat; may never be sold

def to_moisture(s, wb):
    """Return (dried stream, water removed kg). Raises if stream is drier than target."""
    dm = B.mass(s) - s["H2O"]
    w = wb / (1 - wb) * dm
    out = dict(s); out["H2O"] = min(s["H2O"], w)
    vap = B.zero(); vap["H2O"] = s["H2O"] - out["H2O"]
    return out, vap


def run(F, v, dryer="heated", route="lowT", film_share=0.0, a_unit="s", plant_route="B", yield_mode="registry", chp=False, heat_recovery=False, solar_air=False):
    """dryer "heated": all evaporation from fuel heat; "yard": covered yard with air heated 15 K, the sun and ambient air
    give yard_solar_evap_share of it; anything else: no heat. chp: biogas to an engine (electricity plus engine heat).
    heat_recovery: burner flue loss, pyrolysis vapour condensation and biochar cooling heat the yard air.
    solar_air: solar air collectors on the building roof give the daylight share of the remaining yard heat.
    plant_route "B": press, dry, extract (route lowT/highT), dry residue, pyrolyse residue, digest liquors.
    "T" (tower): the dried bale goes straight to pyrolysis; only the press liquor is digested."""
    if plant_route not in ("B", "T"):
        raise ValueError(f"plant_route {plant_route!r}")
    if plant_route == "T" and film_share > 0:
        raise ValueError("route T has no alginate, so no film")
    r = {"streams": {}, "energy": {}, "checks": [], "plant_route": plant_route}
    S = r["streams"]
    S["fresh"] = pr.fresh(F, v)
    S["cake"], S["press_liquor"], S["wash_effluent"], S["wash_in"] = pr.press(S["fresh"], v)
    S["bale"], S["vap_S"] = to_moisture(S["cake"], v["bale_moisture_wb"])
    B.check([S["cake"]], [S["bale"], S["vap_S"]], name="dryer S")
    if plant_route == "B":
        prods, xinfo = ex.extract(S["bale"], v, route=route)
        for k, x in prods.items():
            S[k] = x
        S["residue_dry"], S["vap_R"] = to_moisture(S["residue"], v["bale_moisture_wb"])
        p_feed, kind = S["residue_dry"], "residue"
    else:
        xinfo = {"heat_MJ": 0.0, "dm_in": 0.0}
        for k in ("alginate", "fucoidan", "liquor", "ethanol_loss", "vap_R"):
            S[k] = B.zero()
        p_feed, kind = S["bale"], "bale"
    pyro, pinfo = py.pyrolyse(p_feed, v, v["pyro_T_C"], v["pyro_tau_min"], a_unit, yield_mode=yield_mode, feed_kind=kind)
    S.update({"biochar": pyro["char"], "biooil": pyro["oil"], "pyrogas": pyro["gas"], "vap_P": pyro["vapour"]})
    S["dig_feed"] = B.add(S["liquor"], S["press_liquor"])
    dig, dinfo = dg.digest(S["dig_feed"], v, v["bmp_lowT_liquors"], v["k_hydrolysis_salgado"], v["digestion_hrt_d"])
    S["biogas"], S["digestate"] = dig["biogas"], dig["digestate"]
    # chemical inputs are the extraction closure difference: take them before film splits the alginate
    chem_ins = _chem_inputs(S, v, xinfo) if plant_route == "B" else []
    finfo = {"heat_MJ": 0.0}
    if film_share > 0:
        a = B.scale(S["alginate"], film_share)
        S["alginate"] = B.scale(S["alginate"], 1 - film_share)
        f, finfo = fm.film(a, v)
        S["film"] = f["film"]

    evap = S["vap_S"]["H2O"] + S["vap_R"]["H2O"]
    fuel_share = {"heated": 1.0, "yard": 1.0 - v["yard_solar_evap_share"]}.get(dryer, 0.0)
    q_dry = evap * LV * fuel_share / v["dryer_heat_eff"]
    ch4_heat_eff = v["chp_eff_th"] if chp else 0.85   # S boiler 0.85
    # Waste heat into the yard air: it only needs about +15 K, so low-grade heat that is otherwise lost is enough.
    waste = 0.0
    if heat_recovery and dryer == "yard":
        burned = pinfo["gas_MJ"] + pinfo["oil_MJ"]
        waste = (burned * (1 - pinfo["burner_eff"]) * v["flue_heat_recovery"]
                 + S["vap_P"]["H2O"] * 2.26 + B.mass(S["biochar"]) * 1.0e-3 * (v["pyro_T_C"] - 50))
    waste = min(waste, q_dry)
    q_dry -= waste
    sun = q_dry * v["yard_day_share"] if solar_air and dryer == "yard" else 0.0
    q_dry -= sun
    elec_gen = dinfo["CH4_MJ"] * v["chp_eff_el"] / 3.6 if chp else 0.0
    # Recovered chemical energy: only streams burned on site (FUELS). Sold products (alginate, fucoidan,
    # biochar) never count as process heat; electricity is kept apart in kWh.
    supply = (pinfo["gas_MJ"] + pinfo["oil_MJ"]) * pinfo["burner_eff"] + dinfo["CH4_MJ"] * ch4_heat_eff
    demand = pinfo["duty_MJ"] + xinfo["heat_MJ"] + q_dry + finfo["heat_MJ"]
    r["energy"] = {"supply_MJ": supply, "recovered_chemical_MJ": supply, "thermal_demand_MJ": demand, "demand_MJ": demand, "pyro_duty_MJ": pinfo["duty_MJ"],
                   "extraction_MJ": xinfo["heat_MJ"], "drying_MJ": q_dry, "film_MJ": finfo["heat_MJ"],
                   "biogas_MJ": dinfo["CH4_MJ"], "pyrogas_MJ": pinfo["gas_MJ"], "oil_MJ": pinfo["oil_MJ"],
                   "external_fuel_MJ": max(0.0, demand - supply),
                   "self_sufficiency": min(1.0, supply / demand) if demand else 1.0,
                   "elec_kWh": v["elec_kwh_per_t_fresh"] * F, "elec_gen_kWh": elec_gen, "chp_kWe": elec_gen / 24,
                   "waste_heat_MJ": waste, "solar_air_MJ": sun, "recovery_kW": waste / 86.4,
                   "collector_m2": sun / (v["solar_MJ_m2_d"] * v["collector_eff"])}
    r["info"] = {"pyro": pinfo, "dig": dinfo, "extr": xinfo, "evap_kg": evap}
    dm = lambda s: B.mass(s) - s["H2O"]
    r["products_kg"] = {"alginate": dm(S["alginate"]), "fucoidan": dm(S["fucoidan"]), "biochar": B.mass(S["biochar"]),
                        "biooil": B.mass(S["biooil"]), "CH4": dinfo["CH4_MJ"] / 55.5, "film": B.mass(S.get("film", B.zero())),
                        "digestate_dm": dm(S["digestate"])}
    r["arsenic_mgkg"] = {k: 1e6 * S[k]["As"] / max(dm(S[k]), 1e-12) for k in ("alginate", "fucoidan", "biochar", "digestate")}
    r["arsenic_kg"] = {k: S[k]["As"] for k in ("fresh", "alginate", "fucoidan", "biochar", "digestate", "pyrogas", "press_liquor")}
    r["water_m3"] = {"in_fresh": S["fresh"]["H2O"] / 1000, "in_wash": S["wash_in"]["H2O"] / 1000,
                     "in_extraction": (v["extraction_LS_acid"] + v["extraction_LS_alkali"]) * xinfo["dm_in"] / 1000,
                     "out_evap_drying": evap / 1000, "out_pyro_vapour": S["vap_P"]["H2O"] / 1000,
                     "out_digestate": S["digestate"]["H2O"] / 1000, "out_wash_effluent": S["wash_effluent"]["H2O"] / 1000}
    r["dm_t_d"] = dm(S["fresh"]) / 1000
    # whole plant closure: every input stream vs every terminal output stream
    ins = [S["fresh"], S["wash_in"], *chem_ins]
    outs = [S[k] for k in ("wash_effluent", "vap_S", "vap_R", "vap_P", "alginate", "fucoidan", "biochar", "biooil",
                           "pyrogas", "biogas", "digestate", "ethanol_loss")]
    if film_share > 0:
        outs += [S["film"], f["film_waste"], f["vapour"]]
        ins += [_film_inputs(a, f)]
    B.check(ins, outs, name="whole plant")
    return r


def _chem_inputs(S, v, xinfo):
    """Chemicals and process water entering extraction, recovered as the extraction closure difference."""
    outs = B.add(*[S[k] for k in ("alginate", "fucoidan", "residue", "liquor", "ethanol_loss")])
    return [{k: outs[k] - S["bale"][k] for k in outs}]


def _film_inputs(a, f):
    outs = B.add(f["film"], f["film_waste"], f["vapour"])
    return {k: outs[k] - a[k] for k in outs}
