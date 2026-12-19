"""Drying heat and own power for the PyroCell line (E): heated dryer vs covered heated yard vs yard plus biogas engine,
and rooftop photovoltaic on top. All three configurations come from steady/flowsheet.run and steady/tea, so the
numbers here are the ones the profitability report uses. Usage: python scripts/energy_options.py [out.md]
"""
import sys

from pyrocell.registry import values
from pyrocell.steady import flowsheet as fs
from pyrocell.steady.tea import CRF

CONFIGS = (("Secador con combustible", {"dryer": "heated"}), ("Patio cubierto +15 K", {"dryer": "yard"}),
           ("Patio + motor de biogás", {"dryer": "yard", "chp": True}))
PV_YIELD = 1600          # S: kWh per kWp per year, Yucatan peninsula, NOT VERIFIED
PV_CAPEX = 900           # S: USD per kWp installed, NOT VERIFIED
PV_SELF_USE = 0.6        # S: share used on site; the rest exported at 0 USD (no net metering assumed)


def bills(F, v, cfg):
    e = fs.run(F, v, **cfg)["energy"]
    d = v["operating_days"]
    heat = d * e["external_fuel_MJ"] * 1e-3 * v["external_fuel_price"]
    elec = d * max(0.0, e["elec_kWh"] - e["elec_gen_kWh"]) * v["elec_price"]
    chp = d * e["elec_gen_kWh"] * v["chp_om_usd_kwh"] + CRF * e["chp_kWe"] * v["chp_capex_usd_kwe"]
    return {"dry": e["drying_MJ"] * d / 1e3, "self": e["self_sufficiency"], "gen": e["elec_gen_kWh"] / e["elec_kWh"],
            "kwe": e["chp_kWe"], "heat": heat, "elec": elec, "chp": chp, "total": heat + elec + chp}


def pv(F, v):
    kwp = v["elec_kwh_per_t_fresh"] * F * v["operating_days"] / PV_YIELD
    return kwp, kwp * PV_YIELD * PV_SELF_USE * v["elec_price"] - CRF * kwp * PV_CAPEX


def report(v, scales):
    k = lambda x: f"{x / 1e3:,.1f}"
    out = ["# Calor de secado y energía propia, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)", "",
           "Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días, "
           "eficiencia del secador 0.5. Motor de biogás: 38 % eléctrico, 43 % térmico, 2,000 USD/kWe (S).", "",
           "| t/d | Configuración | Calor de secado GJ/año | Autosuficiencia térmica | Electricidad propia | Motor kWe | "
           "Calor comprado kUSD/año | Electricidad comprada kUSD/año | Motor (CAPEX anual + O&M) kUSD/año | **Energía total kUSD/año** |",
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
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    v = values()
    a, b = bills(5, v, CONFIGS[0][1]), bills(5, v, CONFIGS[1][1])
    assert abs(b["dry"] / a["dry"] - (1 - v["yard_solar_evap_share"])) < 1e-9   # self-check: the yard cuts fuel heat by the solar share
    md = report(v, (2, 5, 20, 60))
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(md)
    print(md)
