"""Own power generation options for the PyroCell line (E): which part of the plant could make electricity.

Compares, per scale, the plant's own electricity bill with two options:
  A. biogas to a CHP engine instead of the boiler: makes electricity, but the boiler heat it no longer gives
     must be bought as external fuel (the heat balance is already short, self-sufficiency about 0.24);
  B. rooftop / carport photovoltaic sized to the yearly electricity use.
Pyro gas and bio-oil stay in the burner (raw bio-oil does not run engines without upgrading), and biochar is sold,
so its heating value is never counted (M1.2 g). Usage: python scripts/energy_options.py [out.md]
"""
import importlib.util
import sys

from pyrocell.registry import ROOT, values
from pyrocell.steady import flowsheet as fs
from pyrocell.steady.tea import CRF

_spec = importlib.util.spec_from_file_location("bp", ROOT / "scripts/biogas_plant.py")
bp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bp)

BOILER = 0.85            # S, same value as the flowsheet boiler
SMALL_CHP_FACTOR = 2.0   # S: engines under 50 kWe cost about twice the per-kWe price of the 250 kWe units in biogas_plant.yaml
PV_YIELD = 1600          # S: kWh per kWp per year, Yucatan peninsula, NOT VERIFIED
PV_CAPEX = 900           # S: USD per kWp installed, NOT VERIFIED
PV_SELF_USE = 0.6        # S: share of PV energy used on site while the plant runs; the rest exported at 0 USD (no net metering assumed)
PV_M2_PER_KWP = 5.0      # S: panel area per kWp


def options(F, v, b):
    e = fs.run(F, v)["energy"]
    days, pe, pf = v["operating_days"], v["elec_price"], v["external_fuel_price"] * 1e-3   # pf: USD per MJ
    use = e["elec_kWh"] * days
    ch4 = e["biogas_MJ"] * days
    chp_kwh = ch4 * b["chp_eff_el"] / 3.6
    heat_lost = ch4 * (BOILER - b["chp_eff_th"])                    # MJ/yr now bought as external fuel
    kwe = chp_kwh / (days * 24)
    chp_capex = kwe * b["chp_capex_usd_kwe"] * (SMALL_CHP_FACTOR if kwe < 50 else 1.0)
    chp_net = min(chp_kwh, use) * pe - heat_lost * pf - chp_kwh * b["chp_om_usd_kwh"] - CRF * chp_capex
    kwp = use / PV_YIELD
    pv_net = kwp * PV_YIELD * PV_SELF_USE * pe - CRF * kwp * PV_CAPEX
    return {"F": F, "use": use, "bill": use * pe, "heat_bill": e["external_fuel_MJ"] * days * pf,
            "chp_kwh": chp_kwh, "kwe": kwe, "heat_lost": heat_lost, "chp_capex": chp_capex, "chp_net": chp_net,
            "kwp": kwp, "pv_m2": kwp * PV_M2_PER_KWP, "pv_capex": kwp * PV_CAPEX, "pv_net": pv_net}


def report(rows):
    k = lambda x: f"{x / 1e3:,.1f}"
    out = ["# Generación propia de electricidad, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)", "",
           "Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días. "
           "CHP con las eficiencias de `params/biogas_plant.yaml`. Todo S (supuesto), sin cotizaciones.", "",
           "| t/d | Electricidad MWh/año | Recibo eléctrico kUSD/año | Recibo de calor externo kUSD/año | "
           "A: CHP biogás kWe | A: cubre % | A: utilidad neta kUSD/año | B: FV kWp | B: m² paneles | B: CAPEX kUSD | B: utilidad neta kUSD/año |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append(f"| {r['F']} | {r['use'] / 1e3:,.0f} | {k(r['bill'])} | {k(r['heat_bill'])} | {r['kwe']:.0f} | "
                   f"{100 * min(1, r['chp_kwh'] / r['use']):.0f} | {k(r['chp_net'])} | {r['kwp']:.0f} | {r['pv_m2']:,.0f} | "
                   f"{k(r['pv_capex'])} | {k(r['pv_net'])} |")
    out += ["", "Cómo leerlo:",
            "- El calor pesa más que la electricidad: el recibo de calor externo es unas 4 veces el eléctrico. El secado se lleva "
            "86 % del calor. Quemar gas, aceite o biogás para hacer electricidad quita calor que luego se compra.",
            "- A (CHP de biogás): genera alrededor de 40 % de la electricidad, pero cada MJ de biogás deja de dar "
            f"{BOILER - 0.425:.2f} MJ de calor de caldera. Gana poco y solo a escala; abajo de 50 kWe el motor cuesta el doble por kWe (S).",
            f"- B (fotovoltaica): no toca el balance de calor. Supone {PV_YIELD} kWh/kWp/año, {PV_CAPEX} USD/kWp y "
            f"{PV_SELF_USE:.0%} de autoconsumo sin venta de excedentes: así pierde un poco. Se paga solo si se usa en sitio más de "
            f"{CRF * PV_CAPEX / (PV_YIELD * 0.14):.0%} de lo que produce, o con medición neta de CFE (VERIFICAR reglas vigentes), "
            f"que daría unos {(PV_YIELD * 0.14 - CRF * PV_CAPEX) / 1e3:.2f} kUSD/año por kWp.",
            "- No se cuentan: gas y aceite de pirólisis en motor (el aceite crudo es ácido y necesita mejora), ni el biochar (se vende), "
            "ni calor residual a electricidad (ORC), que no tiene escala abajo de cientos de kW.",
            "- Lo que más baja el costo de energía no es generar electricidad sino reducir el calor de secado (patio solar, prensado más seco)."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    v, b = values(), bp.plant_values()
    rows = [options(F, v, b) for F in (2, 5, 20, 60)]
    r = rows[1]   # self-check: CHP heat bookkeeping and PV sizing
    assert abs(r["heat_lost"] - r["chp_kwh"] * 3.6 / b["chp_eff_el"] * (BOILER - b["chp_eff_th"])) < 1e-6 * r["heat_lost"]
    assert abs(r["kwp"] * PV_YIELD - r["use"]) < 1e-6 * r["use"]
    md = report(rows)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(md)
    print(md)
