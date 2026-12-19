"""Drying heat and own power for the PyroCell line (E): heated dryer vs covered heated yard vs yard plus biogas engine,
and rooftop photovoltaic on top. All three configurations come from steady/flowsheet.run and steady/tea, so the
numbers here are the ones the profitability report uses. Usage: python scripts/energy_options.py [out.md]
"""
import sys

from pyrocell.registry import ROOT, values
from pyrocell.steady import flowsheet as fs
from pyrocell.steady.tea import CRF

CONFIGS = (("Secador con combustible", {"dryer": "heated"}), ("Patio cubierto +15 K", {"dryer": "yard"}),
           ("Patio + motor de biogás", {"dryer": "yard", "chp": True}),
           ("+ calor residual", {"dryer": "yard", "chp": True, "heat_recovery": True}),
           ("+ colector solar de aire", {"dryer": "yard", "chp": True, "heat_recovery": True, "solar_air": True}))
PV_YIELD = 1600          # S: kWh per kWp per year, Yucatan peninsula, NOT VERIFIED
PV_CAPEX = 900           # S: USD per kWp installed, NOT VERIFIED
PV_SELF_USE = 0.6        # S: share used on site; the rest exported at 0 USD (no net metering assumed)


def bills(F, v, cfg):
    e = fs.run(F, v, **cfg)["energy"]
    d = v["operating_days"]
    heat = d * e["external_fuel_MJ"] * 1e-3 * v["external_fuel_price"]
    elec = d * max(0.0, e["elec_kWh"] - e["elec_gen_kWh"]) * v["elec_price"]
    chp = d * e["elec_gen_kWh"] * v["chp_om_usd_kwh"] + CRF * e["chp_kWe"] * v["chp_capex_usd_kwe"]
    chp += CRF * (e["recovery_kW"] * v["recovery_capex_usd_kw"] + e["collector_m2"] * v["collector_capex_usd_m2"])   # same as tea
    return {"dry": e["drying_MJ"] * d / 1e3, "self": e["self_sufficiency"], "gen": e["elec_gen_kWh"] / e["elec_kWh"],
            "kwe": e["chp_kWe"], "heat": heat, "elec": elec, "chp": chp, "total": heat + elec + chp}


def pv(F, v):
    kwp = v["elec_kwh_per_t_fresh"] * F * v["operating_days"] / PV_YIELD
    return kwp, kwp * PV_YIELD * PV_SELF_USE * v["elec_price"] - CRF * kwp * PV_CAPEX


def yard_variants():
    """Evaporation per m2 of bed in the covered heated yard (dryer.e_pot, weather 2014-2023) when the roof lets
    through less sun (PV panels on the roof, lower tiers of a rack): rate, solar share and area relative to today."""
    import numpy as np
    from pyrocell.site import weather as wm
    from pyrocell.units import dryer as dr
    w = wm.load(range(2014, 2024))
    ev = lambda **k: float(np.maximum(np.asarray(dr.e_pot(w, dr.DryerConfig(**k))[0]), 0).mean() * 24)
    out = {tau: (ev(mode="heated", heat_dT=15, tau_gh=tau), ev(mode="forced", tau_gh=tau)) for tau in (0.75, 0.6, 0.47, 0.3, 0.0)}
    return out, float(w["SW_Wm2"].mean()) * 24 * 3.6e-3   # MJ/m2/d global irradiance


def report(v, scales, yv=None):
    k = lambda x: f"{x / 1e3:,.1f}"
    out = ["# Calor de secado y energía propia, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)", "",
           "Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días, "
           "eficiencia del secador 0.5. Motor de biogás: 38 % eléctrico, 43 % térmico, 2,000 USD/kWe (S).", "",
           "| t/d | Configuración | Calor de secado GJ/año | Autosuficiencia térmica | Electricidad propia | Motor kWe | "
           "Calor comprado kUSD/año | Electricidad comprada kUSD/año | Equipos: motor, intercambiadores, colector (CAPEX anual + O&M) kUSD/año | **Energía total kUSD/año** |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for F in scales:
        for name, cfg in CONFIGS:
            b = bills(F, v, cfg)
            out.append(f"| {F} | {name} | {b['dry']:,.0f} | {b['self']:.2f} | {b['gen']:.0%} | {b['kwe']:.0f} | "
                       f"{k(b['heat'])} | {k(b['elec'])} | {k(b['chp'])} | **{k(b['total'])}** |")
    out += ["", "Fotovoltaica en techo, además del motor (no toca el balance de calor):", "",
            "| t/d | kWp para cubrir el consumo | m² de paneles | Utilidad neta kUSD/año |", "|---|---|---|---|"]
    for F in scales:
        kwp, net = pv(F, v)
        out.append(f"| {F} | {kwp:,.0f} | {kwp * 5:,.0f} | {k(net)} |")
    out += ["", "Cómo leerlo:",
            f"- Patio cubierto con aire calentado 15 K (modelo de patio de Fase 1, clima 2014 a 2023): el sol y el aire ambiente "
            f"ponen {v['yard_solar_evap_share']:.0%} de la evaporación, el combustible solo el resto. Al aire libre o en invernadero "
            f"sin calor no se llega a la humedad de paca en este clima. Necesita {v['yard_area_m2_per_tpd']:.0f} m² de patio por t/d fresca. "
            "El costo del patio cubierto con ventiladores no está aparte: va dentro del CAPEX escalado (S).",
            "- Motor de biogás: el calor de camisa y escape va al aire del patio (solo necesita +15 K). Gana poco porque cada MJ de "
            "biogás que va al motor deja de dar 0.42 MJ de calor de caldera, que se compra. Sin venta de excedentes.",
            f"- Fotovoltaica: supone {PV_YIELD} kWh/kWp/año, {PV_CAPEX} USD/kWp y {PV_SELF_USE:.0%} de autoconsumo sin venta "
            f"de excedentes. Se paga si se usa en sitio más de {CRF * PV_CAPEX / (PV_YIELD * v['elec_price']):.0%} de lo que produce, "
            "o con medición neta de CFE (VERIFICAR). Por eso no entra en la rentabilidad.",
            "- No se cuentan: gas y aceite de pirólisis en motor (el aceite crudo es ácido), el biochar (se vende), ni calor "
            "residual a electricidad (ORC), sin escala abajo de cientos de kW.",
            "- Los escenarios del Monte Carlo (`params/scenarios/*.yaml`) siguen con `dryer: heated`; la rentabilidad usa patio + motor."]
    if yv:
        out += yard_report(v, *yv)
    return "\n".join(out) + "\n"


def yard_report(v, rates, sw):
    k = lambda x: f"{x / 1e3:,.1f}"
    h0 = rates[0.75][0]
    out = ["", "## ¿El patio ahorra espacio, genera energía o da ingresos? (modelo de patio, clima 2014 a 2023)", "",
           "| Luz que deja pasar el techo | Evaporación kg/m²/día | Parte que pone el sol y el aire | Área de patio contra hoy |", "|---|---|---|---|"]
    for tau, (h, f) in rates.items():
        out.append(f"| {tau:.2f} | {h:.2f} | {f / h:.0%} | x{h0 / h:.2f} |")
    e = fs.run(5, v, dryer="yard", chp=True)["energy"]
    area = v["yard_area_m2_per_tpd"] * 5
    racks = (h0 + 2 * rates[0.0][0]) / h0
    share3 = (h0 * rates[0.75][1] / rates[0.75][0] + 2 * rates[0.0][1]) / (h0 + 2 * rates[0.0][0])
    kwp = v["elec_kwh_per_t_fresh"] * 5 * v["operating_days"] / PV_YIELD
    full = fs.run(5, v, dryer="yard", chp=True, heat_recovery=True, solar_air=True)["energy"]
    out += ["", f"A 5 t/d el patio ocupa {area:,.0f} m². Opciones:",
            f"- **Espacio, camas en 3 niveles**: abajo no llega el sol, así que esas camas secan solo con aire caliente. "
            f"El terreno baja a {1 / racks:.0%} del actual, pero la parte que pone el sol cae de {rates[0.75][1] / h0:.0%} a {share3:.0%}: "
            f"el combustible de secado sube {((1 - share3) / (1 - rates[0.75][1] / h0) - 1):.0%}. Conviene solo donde el terreno sea caro.",
            f"- **Energía, paneles fotovoltaicos en el techo del patio**: para cubrir el consumo hacen falta {kwp:,.0f} kWp, unos "
            f"{kwp * 5:,.0f} m² de panel opaco, {kwp * 5 / area:.0%} del techo. La luz baja y el patio tiene que crecer "
            "casi lo mismo que ocuparían los paneles en otro lado: casi no ahorra terreno, y la fotovoltaica sigue sin pagarse (tabla de arriba). No conviene.",
            f"- **Circular, calor residual al aire del patio** (ya en la rentabilidad): el patio solo necesita +15 K, así que sirve "
            f"calor que hoy se tira: gases de los quemadores ({v['flue_heat_recovery']:.0%} de su pérdida), vapor de agua de la pirólisis "
            f"que se condensa y biochar que se enfría de {v['pyro_T_C']:.0f} a 50 °C. A 5 t/d son {full['waste_heat_MJ']:,.0f} MJ/día, "
            f"de día y de noche, con intercambiadores de unos {full['recovery_kW']:.0f} kW y sin ocupar terreno.",
            f"- **Colector solar de aire en el techo del edificio** (ya en la rentabilidad; no en el techo del patio, para no quitarle sol): "
            f"da de día el resto del calor del patio, {full['solar_air_MJ']:,.0f} MJ/día con {full['collector_m2']:,.0f} m². "
            f"Con las dos, la autosuficiencia térmica sube a {full['self_sufficiency']:.0%}.",
            "- **Ingresos**: el patio no vende nada por sí solo. Su valor es de amortiguador: las pacas secas se guardan meses, "
            "así que en temporada alta la planta puede recibir más sargazo del que procesa ese día. Si hoteles o municipios pagan "
            "por recibirlo (cuota de recepción, P, sin confirmar), ese es el ingreso que el patio habilita. Falta el dato de la cuota "
            "y modelar la temporada con `plant.run_year`."]
    return out


if __name__ == "__main__":
    v = values()
    a, b = bills(5, v, CONFIGS[0][1]), bills(5, v, CONFIGS[1][1])
    assert abs(b["dry"] / a["dry"] - (1 - v["yard_solar_evap_share"])) < 1e-9   # self-check: the yard cuts fuel heat by the solar share
    yv = yard_variants()
    assert abs(yv[0][0.75][1] / yv[0][0.75][0] - v["yard_solar_evap_share"]) < 0.01   # registry value matches the yard model
    md = report(v, (2, 5, 20, 60), yv)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(md)
    # sizes for the FreeCAD plants (cad/planta_pyrocell.py reads them; FreeCAD has no pyrocell install)
    import json
    cad = {}
    for name, F in (("M200", 0.69), ("M400", 2.0), ("M800", 5.0)):
        e = fs.run(F, v, dryer="yard", chp=True, heat_recovery=True, solar_air=True)["energy"]
        cad[name] = {"t_d": F, "yard_m2": round(v["yard_area_m2_per_tpd"] * F, 1), "collector_m2": round(e["collector_m2"], 1),
                     "recovery_kW": round(e["recovery_kW"], 1), "chp_kWe": round(e["chp_kWe"], 1),
                     "thermal_self_sufficiency": round(e["self_sufficiency"], 3)}
    (ROOT.parent / "cad/v4_linea/energia_planta.json").write_text(json.dumps(
        {"_note": "Generated by pyrocell/scripts/energy_options.py: yard, waste heat, solar air collector, biogas engine", **cad}, indent=1) + "\n")
    print(md)
