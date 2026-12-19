"""Steady-state flowsheet for one day of operation at F tonnes fresh per day.

Same unit functions as the dynamic layer. Drying here is steady: cake goes to bale moisture,
heat is charged only for the heated-air mode. Yard area for passive modes comes from the
Phase 1 reliability surrogate (`drying_area_m2`).
"""
import numpy as np

from pyrocell import balances as B
from pyrocell.guards import validate_inputs
from pyrocell.steady import energy as en
from pyrocell.units import digestion as dg, extraction as ex, film as fm, press as pr, pyrolysis as py, water as wt

LV = 2.45  # MJ/kg



FUELS = ("pyrogas", "biooil", "CH4")   # burned on site for process heat; may never be sold

def to_moisture(s, wb):
    """Return (dried stream, water removed kg). Raises if stream is drier than target."""
    dm = B.mass(s) - s["H2O"]
    w = wb / (1 - wb) * dm
    out = dict(s); out["H2O"] = min(s["H2O"], w)
    vap = B.zero(); vap["H2O"] = s["H2O"] - out["H2O"]
    return out, vap


AS_TOL = 1e-6   # relative to the arsenic input, same limit as every other closure


def run(F, v, dryer="heated", route="lowT", film_share=0.0, a_unit="s", plant_route="B", yield_mode="registry", chp=False, heat_recovery=False, wet_extraction=False):
    """dryer "heated": all evaporation from fuel heat; "heat_pump": closed-loop heat pump dryer, electricity only;
    "hybrid": the plant's own spare heat dries first, the heat pump the rest (no bought fuel for drying).
    chp: biogas to an engine (electricity plus engine heat).
    heat_recovery: flue economizer, pyrolysis vapour condenser and biochar cooler make hot water for extraction and drying.
    wet_extraction: route B only; in season the press cake goes wet to extraction, only cake_dried_share is dried and stored.
    plant_route "B": press, dry, extract (route lowT/highT), dry residue, pyrolyse residue, digest liquors.
    "T" (tower): the dried bale goes straight to pyrolysis; only the press liquor is digested."""
    validate_inputs(F, v)
    if plant_route not in ("B", "T"):
        raise ValueError(f"plant_route {plant_route!r}")
    if plant_route == "T" and film_share > 0:
        raise ValueError("route T has no alginate, so no film")
    r = {"streams": {}, "energy": {}, "checks": [], "plant_route": plant_route}
    S = r["streams"]
    S["fresh"] = pr.fresh(F, v)
    S["cake"], S["press_liquor"], S["wash_effluent"], S["wash_in"] = pr.press(S["fresh"], v)
    S["bale"], S["vap_S"] = to_moisture(S["cake"], v["bale_moisture_wb"])
    if wet_extraction and plant_route == "B":   # in season the cake goes wet to extraction; only the stored share is dried
        keep = S["vap_S"]["H2O"] * (1 - v["cake_dried_share"])
        S["bale"]["H2O"] += keep
        S["vap_S"]["H2O"] -= keep
    B.check([S["cake"]], [S["bale"], S["vap_S"]], name="dryer S")
    if plant_route == "B":
        prods, xinfo = ex.extract(S["bale"], v, route=route, total_liquid=wet_extraction)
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
    S.update({"pyro_feed": p_feed, "biochar": pyro["char"], "biooil": pyro["oil"], "pyrogas": pyro["gas"], "vap_P": pyro["vapour"]})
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
    fuel_share = 1.0 if dryer == "heated" else 0.0
    q_dry = evap * LV * fuel_share / v["dryer_heat_eff"]
    # "heat_pump": closed-loop heat pump dryer in the cart chambers; recovers the latent heat, needs electricity only
    hp_kWh = evap / v["hp_smer"] if dryer == "heat_pump" else 0.0
    ch4_heat_eff = v["chp_eff_th"] if chp else 0.85   # S boiler 0.85
    # heat_recovery: flue economizer, pyrolysis vapour condenser and biochar cooler make hot water for the
    # low-temperature uses (extraction at 50 C and a fuel-heated dryer), never for the reactor.
    waste = 0.0
    if heat_recovery:
        burned = pinfo["gas_MJ"] + pinfo["oil_MJ"]
        waste = (burned * (1 - pinfo["burner_eff"]) * v["flue_heat_recovery"]
                 + S["vap_P"]["H2O"] * 2.26 + B.mass(S["biochar"]) * 1.0e-3 * (v["pyro_T_C"] - 50))
    waste = min(waste, q_dry + xinfo["heat_MJ"])
    q_dry_net = max(0.0, q_dry - waste)
    x_net = xinfo["heat_MJ"] - (waste - (q_dry - q_dry_net))
    q_dry = q_dry_net
    elec_gen = dinfo["CH4_MJ"] * v["chp_eff_el"] / 3.6 if chp else 0.0
    # Recovered chemical energy: only streams burned on site (FUELS). Sold products (alginate, fucoidan,
    # biochar) never count as process heat; electricity is kept apart in kWh.
    supply = (pinfo["gas_MJ"] + pinfo["oil_MJ"]) * pinfo["burner_eff"] + dinfo["CH4_MJ"] * ch4_heat_eff
    if dryer == "hybrid":   # own heat dries first (fuel-heated carts); the heat pump evaporates only what is left
        spare = max(0.0, supply - (pinfo["duty_MJ"] + x_net + finfo["heat_MJ"]))
        q_full = evap * LV / v["dryer_heat_eff"]
        q_dry = min(q_full, spare)
        hp_kWh = (evap * (1 - q_dry / q_full) if q_full else 0.0) / v["hp_smer"]
    demand = pinfo["duty_MJ"] + x_net + q_dry + finfo["heat_MJ"]
    r["energy"] = {"supply_MJ": supply, "recovered_chemical_MJ": supply, "thermal_demand_MJ": demand, "demand_MJ": demand, "pyro_duty_MJ": pinfo["duty_MJ"],
                   "extraction_MJ": xinfo["heat_MJ"], "drying_MJ": q_dry, "film_MJ": finfo["heat_MJ"],
                   "biogas_MJ": dinfo["CH4_MJ"], "pyrogas_MJ": pinfo["gas_MJ"], "oil_MJ": pinfo["oil_MJ"],
                   "external_fuel_MJ": max(0.0, demand - supply),
                   "self_sufficiency": min(1.0, supply / demand) if demand else 1.0,
                   "elec_kWh": v["elec_kwh_per_t_fresh"] * F + hp_kWh, "dryer_elec_kWh": hp_kWh, "hp_kW": hp_kWh / 24, "elec_gen_kWh": elec_gen, "chp_kWe": elec_gen / 24,
                   "waste_heat_MJ": waste, "recovery_kW": waste / 86.4}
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
    r["water"] = wt.indicators(S, v, F, r["water_m3"]["in_extraction"])
    r["dm_t_d"] = dm(S["fresh"]) / 1000
    # whole plant closure: every input stream vs every terminal output stream
    ins = [S["fresh"], S["wash_in"], *chem_ins]
    outs = [S[k] for k in ("wash_effluent", "vap_S", "vap_R", "vap_P", "alginate", "fucoidan", "biochar", "biooil",
                           "pyrogas", "biogas", "digestate", "ethanol_loss")]
    if film_share > 0:
        outs += [S["film"], f["film_waste"], f["vapour"]]
        ins += [_film_inputs(a, f)]
    B.check(ins, outs, name="whole plant")
    c = B.closure(ins, outs)
    if c["As_rel"] > AS_TOL:   # Master Plan 5.7: arsenic must not vanish
        raise AssertionError(f"whole plant: arsenic closure error {c['As_rel']:.2e}")
    r["checks"].append({"node": "whole plant", **c})
    r["energy_breakdown"] = en.breakdown(r, v, F)
    return r


def _chem_inputs(S, v, xinfo):
    """Chemicals and process water entering extraction, recovered as the extraction closure difference."""
    outs = B.add(*[S[k] for k in ("alginate", "fucoidan", "residue", "liquor", "ethanol_loss")])
    return [{k: outs[k] - S["bale"][k] for k in outs}]


def _film_inputs(a, f):
    outs = B.add(f["film"], f["film_waste"], f["vapour"])
    return {k: outs[k] - a[k] for k in outs}
