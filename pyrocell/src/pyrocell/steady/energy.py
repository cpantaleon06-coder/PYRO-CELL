"""Energy breakdown report for one day at F t fresh/d (report only; r["energy"] is unchanged).

Thermal (MJ) and electrical (kWh) are kept in separate blocks and never added.
Choice: tea.py keeps charging the lump `elec_kwh_per_t_fresh`; the per-equipment electricity here is
a cross-check, and `elec_ratio_equipment_to_lump` shows how far the two disagree.
Pyrolysis shell loss is the 15 % hardcoded in units/pyrolysis.py (duty = 1.15 x base); the dryer
loss is supplied heat minus latent heat (dryer_heat_eff). Heat-pump electricity is shown apart and
is not in the equipment-vs-lump ratio (the lump excludes it too).
"""
from pyrocell import balances as B

LV = 2.45     # MJ/kg, same as flowsheet
CP_W = 4.186e-3  # MJ/kg/K


def _nonneg(d, path="energy_breakdown"):
    for k, x in d.items():
        if isinstance(x, dict):
            _nonneg(x, f"{path}.{k}")
        elif isinstance(x, (int, float)) and not isinstance(x, bool):
            assert x >= -1e-9, f"{path}.{k} negative: {x}"


def breakdown(r, v, F):
    S, E, I = r["streams"], r["energy"], r["info"]
    t = lambda s: B.mass(s) / 1000          # t
    t_wash = S["wash_in"]["H2O"] / 1000
    t_xliq = (v["extraction_LS_acid"] + v["extraction_LS_alkali"]) * I["extr"]["dm_in"] / 1e6
    t_dig = t(S["dig_feed"])
    t_evap = I["evap_kg"] / 1000
    elec = {"press": v["press_kwh_per_t"] * F,
            "pump_wash": v["pump_wash_kwh_per_t"] * t_wash,
            "pump_extraction": v["pump_extraction_kwh_per_t"] * t_xliq,
            "pump_digester": v["pump_digester_kwh_per_t"] * t_dig,
            "mixers": v["mixer_kwh_per_t"] * t_xliq,
            "conveyors": v["conveyor_kwh_per_t"] * F,
            "dryer_fans": v["dryer_fan_kwh_per_t_evap"] * t_evap}
    total = sum(elec.values())
    lump = v["elec_kwh_per_t_fresh"] * F
    el = {"by_equipment_kWh": elec, "total_equipment_kWh": total, "lump_kWh": lump,
          "elec_ratio_equipment_to_lump": total / lump if lump else 0.0,
          "heat_pump_kWh": E["dryer_elec_kWh"], "per_t_fresh_kWh": total / F if F else 0.0}

    dig_warm = B.mass(S["dig_feed"]) * CP_W * max(0.0, v["T_digester_C"] - v["T_ambient_C"])
    dig_loss = dig_warm * v["digester_wall_loss_frac"]
    pyro = I["pyro"]["duty_MJ"]
    pyro_loss = pyro * 0.15 / 1.15
    xh = I["extr"]["heat_MJ"]
    x_loss = xh * v["extraction_loss_frac"]
    latent = I["evap_kg"] * LV
    q_dry = latent / v["dryer_heat_eff"]
    heat = {"pyrolysis_MJ": pyro, "extraction_MJ": xh, "digester_warmup_MJ": dig_warm, "digester_supplied_MJ": dig_warm + dig_loss}
    losses = {"dryer_MJ": q_dry - latent, "extraction_MJ": x_loss, "pyrolysis_shell_MJ": pyro_loss, "digester_wall_MJ": dig_loss}
    supplied = {"dryer_MJ": q_dry, "extraction_MJ": xh, "pyrolysis_shell_MJ": pyro, "digester_wall_MJ": dig_warm + dig_loss}
    for k, lo in losses.items():
        assert lo <= supplied[k] + 1e-9, f"loss exceeds heat supplied in {k}"
    drying = {"latent_MJ": latent, "heat_supplied_MJ": q_dry,
              "efficiency": latent / q_dry if q_dry else 0.0, "MJ_per_kg_water": q_dry / I["evap_kg"] if I["evap_kg"] else 0.0}
    assert q_dry == 0 or 0 < drying["efficiency"] <= 1, "drying efficiency outside (0, 1]"

    pi = I["pyro"]
    raw = pi["gas_MJ"] + pi["oil_MJ"] + I["dig"]["CH4_MJ"]
    avail = ((pi["gas_MJ"] + pi["oil_MJ"]) * (1 - v["pyrogas_conditioning_loss"]) * pi["burner_eff"]
             + I["dig"]["CH4_MJ"] * (1 - v["biogas_conditioning_loss"]) * v["biogas_burner_eff"])
    assert avail <= raw + 1e-9, "available energy exceeds raw chemical energy"
    gases = {"raw_chemical_MJ": raw, "available_heat_MJ": avail, "available_over_raw": avail / raw if raw else 0.0,
             "available_over_supply_in_energy_block": avail / E["supply_MJ"] if E["supply_MJ"] else 0.0}

    hours = F / v["press_throughput_t_h"]
    press = {"hours_needed_h_d": hours, "operating_h_d": v["press_operating_h_per_d"],
             "keeps_up": hours <= v["press_operating_h_per_d"]}
    out = {"electrical": el, "thermal": {"heat_MJ": heat, "losses_MJ": losses, "drying": drying}, "gases": gases, "press": press}
    _nonneg({k: x for k, x in out.items() if k != "press"})
    return out
