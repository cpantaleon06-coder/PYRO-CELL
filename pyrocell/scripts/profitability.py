"""Profitability of the PyroCell line: building option (M200, M400) x plant route (B, T).

Usage: python scripts/profitability.py [out.md]
Uses steady/tea.annual_profit with registry central values. Char yield at its two ends (no approved
central value for the residue). ADR-001 action 9: report the minimum price that makes profit = 0
(alginate for route B, biochar for route T) instead of an IRR. Every number is E on S/P inputs.
"""
import sys

from pyrocell import line
from pyrocell.registry import values
from pyrocell.steady import flowsheet as fs
from pyrocell.steady import tea

YIELD = {"B": "biochar_yield_residue", "T": "biochar_yield_bale"}
ENDS = {"B": (0.30, 0.55), "T": (0.396, 0.684)}
PLANT = {"dryer": "heated", "wet_extraction": True, "heat_recovery": True}   # docs/plan-maestro/energia-propia-v0.md


def prices_of(v):
    return {"alginate": v["alginate_price_usd"], "fucoidan": v["fucoidan_price_TNO"] * v["eur_usd"],
            "biochar": v["biochar_price"] / 1000.0}  # USD/kg


def min_price(r, v, F, p, key, k_capex=1.0):
    """Price of `key` (USD/kg) at which annual profit = 0; profit is linear in each price."""
    q = r["products_kg"][key] * v["operating_days"]
    if q <= 0:
        return None
    profit, _ = tea.annual_profit(r, v, F, p | {key: 0.0}, k_capex)
    return -profit / q


def run():
    v = values()
    p = prices_of(v)
    rows = []
    for o in line.load()["options"]:
        for route in ("B", "T"):
            F = line.option_summary(o, v, route)["nominal_t_d"]
            for y in ENDS[route]:
                r = fs.run(F, v | {YIELD[route]: y}, plant_route=route, **PLANT)
                profit, parts = tea.annual_profit(r, v, F, p)
                key = "alginate" if route == "B" else "biochar"
                mp = min_price(r, v, F, p, key)
                rows.append({"opt": o, "route": route, "F": F, "yield": y, "profit": profit, **parts,
                             "capex_ann": tea.CRF * parts["capex"], "key": key,
                             "min_price": None if mp is None else (mp if key == "alginate" else mp * 1000),
                             "biochar_t_y": r["products_kg"]["biochar"] * v["operating_days"] / 1000,
                             "alg_t_y": r["products_kg"]["alginate"] * v["operating_days"] / 1000,
                             "As": r["arsenic_mgkg"]["biochar"]})
    sweep = []
    for route, y in (("B", 0.425), ("T", 0.52)):  # midpoint / mode of the char yield
        for F in (2, 5, 10, 20, 40, 60):
            r = fs.run(F, v | {YIELD[route]: y}, plant_route=route, **PLANT)
            profit, parts = tea.annual_profit(r, v, F, p)
            sweep.append({"route": route, "F": F, "profit": profit, "capex": parts["capex"]})
    return v, p, rows, sweep


def report(v, p, rows, sweep=()):
    k = lambda x: f"{x / 1000:,.0f}"
    out = ["# Rentabilidad de la línea PyroCell (E, generado por `pyrocell/scripts/profitability.py`)", "",
           f"Precios centrales del registro (S): alginato {p['alginate']:.2f} USD/kg, fucoidano {p['fucoidan']:.2f} USD/kg, "
           f"biochar {p['biochar'] * 1000:.0f} USD/t; combustible externo {v['external_fuel_price']:.1f} USD/GJ; "
           f"{v['operating_days']:.0f} días/año. CAPEX escalado de Flores 2025 (30.8 MUSD a 20,000 t MS/año, exponente "
           f"{v['capex_scale_exponent']:.2f}; es solo la planta de alginato, Caso I), más digestores aparte a "
           f"{v['digester_capex_usd_m3']:.0f} USD/m³ (S) y pirólisis aparte: horno, oxidador y alimentación escalados de un diseño "
           f"de {v['pyro_capex_ref_t_dm_y']:,.0f} t MS/año a {v['pyro_capex_ref_musd']:.1f} MUSD sin obra civil (DESNZ 2025, S; extrapolado "
           f"muy abajo de su escala, falta cotización). OPEX {tea.OPEX_T:.0f} USD/t MS, CRF {tea.CRF}, fijos {tea.OVERHEAD:,.0f} USD/año.", "",
           "| Edificio | Ruta | t/d | Rend. char | Biochar t/año | Alginato t/año | As biochar mg/kg | Ingreso kUSD/año | OPEX | Combustible | CAPEX (kUSD) | CAPEX anual | **Utilidad kUSD/año** | Precio mínimo |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        mp = "—" if r["min_price"] is None else (f"alginato {r['min_price']:.1f} USD/kg" if r["key"] == "alginate"
                                                 else f"biochar {r['min_price']:,.0f} USD/t")
        out.append(f"| {r['opt']} | {r['route']} | {r['F']:.2f} | {r['yield']:.2f} | {r['biochar_t_y']:.1f} | {r['alg_t_y']:.1f} | "
                   f"{r['As']:.0f} | {k(r['revenue'])} | {k(r['opex'])} | {k(r['fuel'])} | {k(r['capex'])} | {k(r['capex_ann'])} | "
                   f"**{k(r['profit'])}** | {mp} |")
    if sweep:
        out += ["", "## Escala: utilidad contra t frescas/día (mismos precios; rendimiento B 0.425, T 0.52)", "",
                "| t/d | Ruta B utilidad kUSD/año | Ruta B CAPEX kUSD | Ruta T utilidad kUSD/año | Ruta T CAPEX kUSD |", "|---|---|---|---|---|"]
        by = {(x["route"], x["F"]): x for x in sweep}
        for F in sorted({x["F"] for x in sweep}):
            b, t = by[("B", F)], by[("T", F)]
            out.append(f"| {F} | {k(b['profit'])} | {k(b['capex'])} | {k(t['profit'])} | {k(t['capex'])} |")
    out += ["", "Sin patio de secado: extracción en húmedo (solo se seca el excedente de temporada), calor residual de quemadores, "
            "vapores y biochar a agua caliente; el resto del secado con combustible en el secador de carros. Incluye "
            "electricidad (`elec_kwh_per_t_fresh` × `elec_price`, centrales 90 kWh/t y 0.14 USD/kWh). "
            "No incluye: costo de recibir el sargazo, "
            "lavado y control de arsénico, impuestos, venta de biogás o bio-oil. El CAPEX es una extrapolación de una planta 150 veces "
            "mayor (S): solo cotizaciones (RFQ) lo cierran."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    v, p, rows, sweep = run()
    for r in rows:  # self-check: the minimum price really zeroes the profit
        if r["min_price"] is not None:
            assert r["min_price"] > 0, r
    md = report(v, p, rows, sweep)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(md)
    print(md)
