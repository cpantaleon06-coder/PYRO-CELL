"""Drying heat for the PyroCell line (E), without a drying yard: every option fits inside the building.
Fuel-heated dryer vs wet extraction (only the seasonal surplus is dried) vs waste-heat recovery vs a hybrid
dryer (the plant's own spare heat first, a closed-loop heat pump for the rest). All numbers come from
steady/flowsheet.run and steady/tea, the same the profitability report uses.
Usage: python scripts/energy_options.py [out.md] [cad.json]
"""
import json
import sys

from pyrocell import balances as B
from pyrocell.registry import values
from pyrocell.steady import flowsheet as fs
from pyrocell.steady.tea import CRF

CONFIGS = (("Secador con combustible", {"dryer": "heated"}),
           ("+ extracción en húmedo", {"dryer": "heated", "wet_extraction": True}),
           ("+ calor residual", {"dryer": "heated", "wet_extraction": True, "heat_recovery": True}),
           ("+ bomba de calor (híbrido)", {"dryer": "hybrid", "wet_extraction": True, "heat_recovery": True}),
           ("+ motor de biogás", {"dryer": "hybrid", "wet_extraction": True, "heat_recovery": True, "chp": True}))
PLANT = CONFIGS[2][1]    # what profitability uses: cheapest and fewest machines (kaizen); hybrid costs the same
SITE = {"M200": 0.69, "M400": 2.0, "M800": 5.0}   # t/d fresh, line_pyrocell.yaml nominal (M800: vertical option at 5 t/d)
PV_YIELD = 1600          # S: kWh per kWp per year, Yucatan peninsula, NOT VERIFIED
PV_CAPEX = 900           # S: USD per kWp installed, NOT VERIFIED
PV_SELF_USE = 0.6        # S: share used on site; the rest exported at 0 USD (no net metering assumed)


def bills(F, v, cfg):
    r = fs.run(F, v, **cfg)
    e, d = r["energy"], v["operating_days"]
    heat = d * e["external_fuel_MJ"] * 1e-3 * v["external_fuel_price"]
    elec = d * max(0.0, e["elec_kWh"] - e["elec_gen_kWh"]) * v["elec_price"]
    eq = d * e["elec_gen_kWh"] * v["chp_om_usd_kwh"] + CRF * (e["chp_kWe"] * v["chp_capex_usd_kwe"]
                                                             + e["recovery_kW"] * v["recovery_capex_usd_kw"] + e["hp_kW"] * v["hp_capex_usd_kw"])   # same as tea
    return {"evap": r["info"]["evap_kg"], "self": e["self_sufficiency"], "kwe": e["chp_kWe"], "hp": e["hp_kW"],
            "rec": e["recovery_kW"], "heat": heat, "elec": elec, "eq": eq, "total": heat + elec + eq,
            "dig_m3": B.mass(r["streams"]["dig_feed"]) / 1000 * v["digestion_hrt_d"]}


def pv(F, v):
    kwp = v["elec_kwh_per_t_fresh"] * F * v["operating_days"] / PV_YIELD
    return kwp, kwp * PV_YIELD * PV_SELF_USE * v["elec_price"] - CRF * kwp * PV_CAPEX


def report(v, scales):
    k = lambda x: f"{x / 1e3:,.1f}"
    peak = max(v["supply_monthly_shape"]) / (sum(v["supply_monthly_shape"]) / 12)
    out = ["# Calor de secado y energía propia, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)", "",
           "Sin patio de secado: todo cabe dentro del edificio que ya existe. Valores centrales del registro: 90 kWh/t fresca a "
           "0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días, eficiencia del secador 0.5.", "",
           "| t/d | Configuración | Agua a evaporar kg/día | Autosuficiencia térmica | Bomba de calor kW | Recuperadores kW | Motor kWe | "
           "Calor comprado kUSD/año | Electricidad kUSD/año | Equipos (CAPEX anual + O&M) kUSD/año | **Energía total kUSD/año** |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for F in scales:
        for name, cfg in CONFIGS:
            b = bills(F, v, cfg)
            out.append(f"| {F} | {name} | {b['evap']:,.0f} | {b['self']:.2f} | {b['hp']:.1f} | {b['rec']:.0f} | {b['kwe']:.1f} | "
                       f"{k(b['heat'])} | {k(b['elec'])} | {k(b['eq'])} | **{k(b['total'])}** |")
    out += ["", "## Las tres plantas (configuración de la rentabilidad: extracción en húmedo y calor residual)", "",
            "| Planta | t/d | Agua a evaporar kg/día (antes) | Recuperadores kW | Calor comprado kUSD/año | Energía total kUSD/año (antes) | Digestor necesario m³ |",
            "|---|---|---|---|---|---|---|"]
    for name, F in SITE.items():
        a, b = bills(F, v, CONFIGS[0][1]), bills(F, v, PLANT)
        out.append(f"| {name} | {F} | {b['evap']:,.0f} ({a['evap']:,.0f}) | {b['rec']:.0f} | {k(b['heat'])} | "
                   f"{k(b['total'])} ({k(a['total'])}) | {b['dig_m3']:,.0f} |")
    out += ["", "Cómo leerlo:",
            f"- **Extracción en húmedo** (S, falta prueba de laboratorio): en temporada la torta de la prensa va directo a la "
            f"extracción, que de todos modos la moja (su agua cuenta para la relación líquido a sólido). Solo se seca y se guarda "
            f"como paca el excedente de temporada alta, {v['cake_dried_share']:.0%} del año según `supply_monthly_shape`, para "
            f"trabajar parejo en temporada baja. Es lo que más ahorra: el agua a evaporar baja a la mitad y no ocupa espacio.",
            f"- Los carros de secado de torta se dimensionan para el mes pico: llegan {peak:.2f} veces la media y se seca el "
            f"excedente, {(peak - 1):.0%} de la torta media contra 100 % hoy. Los carros que ya tiene cada edificio alcanzan con margen (P: liberar carros).",
            f"- **Calor residual**: economizador en los gases de los quemadores ({v['flue_heat_recovery']:.0%} de su pérdida), "
            f"condensador de los vapores de pirólisis y enfriador de biochar de {v['pyro_T_C']:.0f} a 50 °C hacen agua caliente "
            "para la extracción (50 °C) y el secado. Son intercambiadores de catálogo junto a las chimeneas.",
            f"- **Secador híbrido**: primero se usa el calor sobrante de la planta (gas y aceite de pirólisis, biogás en caldera); "
            f"lo que falta lo evapora una bomba de calor de circuito cerrado en las cámaras de carros, que recupera el calor latente "
            f"del aire húmedo: {v['hp_smer']:.1f} kg de agua por kWh eléctrico (S, medido 1.6 a 2.6 en algas). Con esto la planta no "
            "compra combustible para secar, pero cuesta lo mismo que comprarlo y suma un equipo con compresor. Por kaizen la "
            "rentabilidad usa el secador que ya existe con combustible; el híbrido queda para un sitio sin gas o con electricidad barata.",
            "- **Motor de biogás**: a esta escala son 1 a 8 kWe; casi no hay motores de ese tamaño y el ahorro es menor que su costo de "
            "mantenimiento real. El biogás va a la caldera. Se reconsidera arriba de ~20 t/d.",
            "- **Digestor**: volumen con el tiempo de retención del registro "
            f"({v['digestion_hrt_d']:.1f} días) para los licores de prensa y extracción.",
            f"- Fotovoltaica: {PV_YIELD} kWh/kWp/año, {PV_CAPEX} USD/kWp, {PV_SELF_USE:.0%} de autoconsumo sin venta de excedentes; "
            f"se paga si se usa en sitio más de {CRF * PV_CAPEX / (PV_YIELD * v['elec_price']):.0%} de lo que produce, o con medición "
            "neta de CFE (VERIFICAR). No entra en la rentabilidad.", "",
            "| t/d | kWp para cubrir el consumo | m² de paneles | Utilidad neta kUSD/año |", "|---|---|---|---|"]
    for F in scales:
        kwp, net = pv(F, v)
        out.append(f"| {F} | {kwp:,.0f} | {kwp * 5:,.0f} | {k(net)} |")
    out += ["", "Descartado por no realista: patio de secado (al norte o en azotea), colector solar en fachada o pérgola sobre el "
            "patio de maniobras. Ocupan terreno o carga sobre la losa que una planta en espacio limitado no tiene."]
    return "\n".join(out) + "\n"


def cad_values(v):
    out = {}
    for name, F in SITE.items():
        b = bills(F, v, PLANT)
        out[name] = {"t_d": F, "recovery_kW": round(b["rec"], 1), "digester_m3": round(b["dig_m3"]),
                     "cake_dried_share": v["cake_dried_share"]}
    return out


if __name__ == "__main__":
    v = values()
    a, w = bills(5, v, CONFIGS[0][1]), bills(5, v, CONFIGS[1][1])
    assert w["evap"] < a["evap"]            # self-check: wet extraction only dries the stored share
    assert bills(5, v, CONFIGS[3][1])["heat"] == 0  # self-check: the hybrid dryer buys no drying fuel at 5 t/d
    md = report(v, (2, 5, 20, 60))
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(md)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(json.dumps(cad_values(v), indent=2) + "\n")
    print(md)
