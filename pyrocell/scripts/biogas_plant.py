"""Independent biogas plant: whole fresh sargassum -> wet mesophilic CSTR -> CHP (Carlo 2026-12-18).

Usage: python scripts/biogas_plant.py [out.md]
Writes docs/plan-maestro/biogas-planta-v0.md and cad/biogas/diseno_biogas.json (sizes the CAD reads).
Yield cases: the user's 40-100 m3 biogas/t fresh, and the three raw-sargassum BMP values in registry.yaml
run through units/digestion.py (CSTR conversion at the same HRT). Plant parameters: params/biogas_plant.yaml.
Every result is E on S/P inputs. Economics report the gate fee (USD/t fresh) that makes annual profit = 0.
"""
import json
import math
import sys
from pathlib import Path

import yaml

from pyrocell import balances as B
from pyrocell.registry import ROOT, central, values
from pyrocell.steady.tea import CRF
from pyrocell.units import digestion as dg, press as pr

REPO = ROOT.parent
KWH_M3_CH4 = 9.97          # LHV 35.9 MJ/Nm3
CP_KJ = 4.18


def plant_values():
    ps = yaml.safe_load((ROOT / "params/biogas_plant.yaml").read_text())["params"]
    return {p["name"]: central(p) for p in ps}


def per_tonne(v, b):
    """Mass and water balance per t fresh, independent of the yield case."""
    f = pr.fresh(1, v)
    ts = B.mass(f) - f["H2O"]
    vs = sum(f[k] for k in "CHONS")
    dil = max(ts / b["ts_digester"] - B.mass(f), 0.0)      # kg water to reach digester TS
    feed = dict(f)
    feed["H2O"] += dil
    na_L = f["Na"] / (f["H2O"] + dil * (1 - b["filtrate_recycle"]))  # kg/L = g/mL -> *1000 below
    return {"fresh": f, "feed": feed, "TS": ts, "VS": vs, "dil": dil, "feed_m3": B.mass(feed) / 1000,
            "Na_g_L": na_L * 1000}


def cases(v, b, pt):
    """CH4 Nm3 per t fresh for each yield case, plus the Buswell ceiling."""
    out = {}
    for name, key in (("TNO 2026 (BMP 23.5)", "bmp_raw_TNO"), ("Salgado 2022 (BMP 83.5)", "bmp_raw_salgado"),
                      ("Chikani 2022 (BMP 224)", "bmp_control_chikani")):
        _, info = dg.digest(pt["feed"], v, v[key], v["k_hydrolysis_salgado"], b["hrt_d"])
        out[name] = {"CH4": info["CH4_Nm3"], "H2S_ppmv": info["H2S_ppmv"], "src": "registry BMP x CSTR conversion %.2f" % info["conversion"]}
    for y in (40, 70, 100):
        out["Usuario %d m3/t" % y] = {"CH4": y * b["ch4_frac"], "H2S_ppmv": None, "src": "user, NOT VERIFIED"}
    full = dg.buswell({k: pt["fresh"][k] for k in "CHONS"})
    ceiling = full["CH4"] * 22.414
    for c in out.values():
        c["biogas"] = c["CH4"] / b["ch4_frac"]
        c["share_of_ceiling"] = c["CH4"] / ceiling
    return out, ceiling


def storage_days(v):
    """Days of mean feed the silage bunkers hold so constant feeding absorbs the seasonal supply shape."""
    shape = central(next(p for p in yaml.safe_load((ROOT / "params/registry.yaml").read_text())["params"]
                         if p["name"] == "supply_monthly_shape"))
    mean = sum(shape) / 12
    c, lo, hi = 0.0, 0.0, 0.0
    for s in shape:
        c += (s / mean - 1) * 365 / 12
        lo, hi = min(lo, c), max(hi, c)
    return hi - lo


def design(F, ch4_t, v, b, pt, sd):
    V = F * pt["feed_m3"] * b["hrt_d"]
    n_dig = max(2, math.ceil(V / b["digester_max_m3"]))
    v_each = V / n_dig
    diam = math.sqrt(4 * v_each / math.pi / b["digester_liquid_height_m"])
    kwe = F * ch4_t * KWH_M3_CH4 * b["chp_eff_el"] / 24
    n_chp = max(1, math.ceil(kwe / b["chp_unit_kwe"]))
    silo = sd * F / b["silage_density"]
    return {"F": F, "V_work": V, "n_dig": n_dig, "V_each": v_each, "D_dig": diam, "kWe": kwe, "n_chp": n_chp,
            "silo_m3": silo, "silo_area_m2": silo / b["silage_wall_m"], "storage_days": sd}


def gas_kg(ch4_t):
    """kg of solids that leave as gas per t fresh: CH4 plus CO2 at the Buswell CO2/CH4 ratio of this feed (53/47)."""
    return ch4_t * (16.04 + 44.01 * 0.53 / 0.47) / 22.414


def economics(F, ch4_t, v, b, pt, sd, util=1.0, fee=0.0):
    d = design(F, ch4_t, v, b, pt, sd)
    t_yr = F * v["operating_days"] * util
    ch4 = t_yr * ch4_t * (1 - b["silage_vs_loss"] * sd / 365)   # share of the feed that waits in the silage bunkers
    gross = ch4 * KWH_M3_CH4 * b["chp_eff_el"]
    net = gross * (1 - b["parasitic_el"])
    capex_dig = d["V_work"] * b["digester_capex_usd_m3"]
    capex_chp = d["n_chp"] * b["chp_unit_kwe"] * b["chp_capex_usd_kwe"]
    capex = capex_dig + capex_chp + d["silo_m3"] * b["silo_capex_usd_m3"] + b["bop_factor"] * (capex_dig + capex_chp)
    # digestate: TS minus degraded VS (CH4 + CO2 mass, Buswell ratio), cake at cake_ts, the rest filtrate
    gas_kg_t = gas_kg(ch4_t)
    cake_t = t_yr * (pt["TS"] - gas_kg_t) / 1000 / b["cake_ts"]
    filtrate = t_yr * pt["feed_m3"] - cake_t - t_yr * gas_kg_t / 1000
    treated = filtrate - t_yr * pt["dil"] / 1000 * b["filtrate_recycle"]
    fresh_water = t_yr * pt["dil"] / 1000 * (1 - b["filtrate_recycle"])
    staff = b["staff_base"] + b["staff_per_100t"] * F / 100
    opex = {"Personal": staff * b["salary_usd_yr"], "Mantenimiento": b["om_frac_capex"] * capex,
            "Mantenimiento de motores": b["chp_om_usd_kwh"] * gross, "Torta a relleno sanitario": cake_t * b["cake_disposal_usd_t"],
            "Tratamiento de filtrado": treated * b["filtrate_treat_usd_m3"], "Agua dulce": fresh_water * b["fresh_water_usd_m3"]}
    rev_el = net * v["elec_price"]
    profit = rev_el + fee * t_yr - sum(opex.values()) - CRF * capex
    return {"design": d, "t_yr": t_yr, "net_MWh": net / 1000, "rev_el": rev_el, "capex": capex, "opex": opex,
            "profit": profit, "fee_be": -(rev_el - sum(opex.values()) - CRF * capex) / t_yr,
            "cake_t_d": cake_t / v["operating_days"] / util, "filtrate_m3_d": filtrate / v["operating_days"] / util}


def heat(ch4_t, pt, b):
    need = pt["feed_m3"] * 1000 * CP_KJ * (b["digester_T_C"] - b["ambient_T_C"]) * (1 + b["heat_loss_share"]) / 1000  # MJ/t
    have = ch4_t * KWH_M3_CH4 * 3.6 * b["chp_eff_th"]
    return need, have


def run():
    v, b = values(), plant_values()
    pt = per_tonne(v, b)
    cs, ceiling = cases(v, b, pt)
    sd = storage_days(v)
    F0 = b["design_t_d"]
    eco = {name: {F: economics(F, c["CH4"], v, b, pt, sd) for F in (25, 50, 100, 200, 400)} for name, c in cs.items()}
    low_util = {name: economics(F0, c["CH4"], v, b, pt, sd, util=0.6)["fee_be"] for name, c in cs.items()}
    return v, b, pt, cs, ceiling, sd, eco, low_util


def report(v, b, pt, cs, ceiling, sd, eco, low_util):
    F0 = b["design_t_d"]
    f = pt["fresh"]
    as_fresh = 1e6 * f["As"] / pt["TS"]
    as_dig = {n: 1e6 * f["As"] / (pt["TS"] - gas_kg(cs[n]["CH4"])) for n in ("Salgado 2022 (BMP 83.5)", "Usuario 70 m3/t")}
    L = ["# Planta de biogás independiente: cálculo v0", "",
         "Generado por `pyrocell/scripts/biogas_plant.py`. Sargazo fresco entero, digestor húmedo de mezcla completa (CSTR) mesofílico, motor-generador (CHP). "
         "Parámetros de la planta: `pyrocell/params/biogas_plant.yaml`; composición, BMP y precios: `params/registry.yaml`. "
         "Todo es E (estimado) sobre entradas S/P. Valores centrales.", "",
         "## 1. ¿Cuánto biogás da una tonelada?", "",
         "Por tonelada fresca: %.0f kg de sólidos totales, %.0f kg de sólidos volátiles (SV). Techo físico (Buswell, 100 %% de los SV a gas): **%.0f m³ CH4/t ≈ %.0f m³ de biogás/t** al %.0f %% de CH4. "
         "Se reporta el CH4; el biogás es CH4 / %.2f para todos los casos." % (
             pt["TS"], pt["VS"], ceiling, ceiling / b["ch4_frac"], 100 * b["ch4_frac"], b["ch4_frac"]), "",
         "| Caso | Fuente | m³ CH4/t | m³ biogás/t | % del techo | kWh eléctricos netos/t |", "|---|---|---:|---:|---:|---:|"]
    for n, c in cs.items():
        kwh = c["CH4"] * KWH_M3_CH4 * b["chp_eff_el"] * (1 - b["parasitic_el"])
        L.append("| %s | %s | %.1f | %.0f | %.0f %% | %.0f |" % (n, c["src"], c["CH4"], c["biogas"], 100 * c["share_of_ceiling"], kwh))
    L += ["", "Lectura: tus 40–100 m³/t equivalen a degradar entre %.0f y %.0f %% de los sólidos volátiles. Solo Chikani 2022 (Puerto Morelos) llega a ese rango; "
          "TNO 2026 y Salgado 2022, medidos también en sargazo crudo, dan 3–9 veces menos que 40–100. 100 m³/t es el techo físico con esta composición: no se puede superar, tómalo como cota superior inalcanzable. "
          "**Lo primero es un ensayo BMP con sargazo de la costa donde irá la planta (P).**" % (
              100 * cs["Usuario 40 m3/t"]["share_of_ceiling"], 100 * cs["Usuario 100 m3/t"]["share_of_ceiling"]), "",
          "## 2. Balance de la planta de diseño (%d t/d frescas, media anual)" % F0, ""]
    dsg = design(F0, cs["Usuario 70 m3/t"]["CH4"], v, b, pt, sd)
    dsl = design(F0, cs["Salgado 2022 (BMP 83.5)"]["CH4"], v, b, pt, sd)
    e70 = eco["Usuario 70 m3/t"][F0]
    hn, hh = heat(cs["Usuario 70 m3/t"]["CH4"], pt, b)
    hn2, hh2 = heat(cs["Salgado 2022 (BMP 83.5)"]["CH4"], pt, b)
    L += ["| Partida | Valor |", "|---|---|",
          "| Alimentación al digestor | %.0f m³/d (sargazo + %.2f m³ de agua de dilución por t, para %.0f %% de sólidos) |" % (F0 * pt["feed_m3"], pt["dil"] / 1000, 100 * b["ts_digester"]),
          "| Volumen útil de digestión | %.0f m³ a %d d de retención → %d digestores de %.0f m³ (Ø %.1f m × %.1f m de líquido) |" % (
              dsg["V_work"], b["hrt_d"], dsg["n_dig"], dsg["V_each"], dsg["D_dig"], b["digester_liquid_height_m"]),
          "| Carga orgánica | %.1f kg SV/m³/d |" % (F0 * pt["VS"] / dsg["V_work"]),
          "| Almacén estacional (ensilado) | %.0f días de alimentación = %.0f m³, %.0f m² de búnker a %.0f m de muro |" % (sd, dsg["silo_m3"], dsg["silo_area_m2"], b["silage_wall_m"]),
          "| Motores (caso usuario 70 m³/t) | %.0f kWe → %d módulos de %d kWe |" % (dsg["kWe"], dsg["n_chp"], b["chp_unit_kwe"]),
          "| Motores (caso Salgado) | %.0f kWe → %d módulo(s) |" % (dsl["kWe"], dsl["n_chp"]),
          "| Electricidad neta (usuario 70) | %.0f MWh/año |" % e70["net_MWh"],
          "| Digestato | %.0f t/d de torta al %.0f %% + %.0f m³/d de filtrado (%.0f %% vuelve como agua de dilución) |" % (
              e70["cake_t_d"], 100 * b["cake_ts"], e70["filtrate_m3_d"], 100 * b["filtrate_recycle"]),
          "| Calor del digestor | necesita %.0f MJ/t; el motor da %.0f MJ/t (usuario 70) o %.0f MJ/t (Salgado) |" % (hn, hh, hh2),
          "| Sodio en el digestor | %.1f g/L sin enjuague previo; inhibición desde %.1f–%.1f g/L (S) |" % (pt["Na_g_L"], 3.5, 5.5),
          "| H2S (cota superior) | %.0f ppmv: el sargazo trae %.1f %% de S en base seca libre de cenizas; desulfuración biológica + carbón activado |" % (
              cs["Salgado 2022 (BMP 83.5)"]["H2S_ppmv"], v["ult_S_daf"]),
          "| Arsénico en la torta | sargazo %.0f mg/kg base seca → torta %.0f (Salgado) a %.0f (usuario 70) mg/kg si todo el As queda en sólidos (cota superior; P reparto con el filtrado) vs NOM-004 %d / %d mg/kg (S, verificar): **no sirve como abono → relleno sanitario** |" % (
              as_fresh, as_dig["Salgado 2022 (BMP 83.5)"], as_dig["Usuario 70 m3/t"], b["as_biosolids_limit_mgkg"][0], b["as_biosolids_limit_mgkg"][1]),
          "", "## 3. Rentabilidad: tarifa de recepción para no perder dinero", "",
          "La venta de electricidad sola no paga la planta en ningún caso. La planta es, de hecho, un **servicio de disposición de sargazo** que además produce energía. "
          "La tabla da la tarifa por tonelada fresca recibida (USD/t) que hace la utilidad anual = 0 (CAPEX anualizado con CRF %.3f, electricidad a %.2f USD/kWh, %d días/año)." % (
              CRF, v["elec_price"], v["operating_days"]), "",
          "| Caso | " + " | ".join("%d t/d" % F for F in (25, 50, 100, 200, 400)) + " | %d t/d al 60 %% de uso |" % F0,
          "|---|" + "---:|" * 6]
    for n in cs:
        L.append("| %s | " % n + " | ".join("%.1f" % eco[n][F]["fee_be"] for F in (25, 50, 100, 200, 400)) + " | %.1f |" % low_util[n])
    L += ["", "Referencia: el modelo MATLAB usaba 22 USD/t de tarifa (S, contradice el ADR). Sin tarifa la planta pierde a cualquier escala.", "",
          "### Desglose a %d t/d, caso usuario 70 m³/t" % F0, "",
          "| Concepto | kUSD/año |", "|---|---:|",
          "| Electricidad vendida | %.0f |" % (e70["rev_el"] / 1e3),
          "| CAPEX %.2f MUSD anualizado | −%.0f |" % (e70["capex"] / 1e6, CRF * e70["capex"] / 1e3)]
    L += ["| %s | −%.0f |" % (k, x / 1e3) for k, x in e70["opex"].items()]
    L += ["| Utilidad sin tarifa | %.0f |" % (e70["profit"] / 1e3), "",
          "## 4. Riesgos y pendientes", "",
          "- **Rendimiento (P):** la energía cambia hasta 20× según qué BMP sea el real. Ensayo BMP y digestor piloto antes de dimensionar motores; los motores son modulares y se instalan por fases.",
          "- **Suministro:** el sargazo llega por temporada (pico junio–septiembre) y hay años casi sin arribazón (10–30 %, S). El ensilado de sargazo no está probado (P). La columna \"60 % de uso\" muestra el costo de un año flojo.",
          "- **Sal y azufre:** sodio cerca o arriba del umbral de inhibición sin enjuague; H2S alto. Enjuague con agua dulce y desulfuración son obligatorios.",
          "- **Arsénico:** el arsénico no se va con el gas; se queda en el digestato. La torta va a relleno sanitario y el filtrado necesita tratamiento.",
          "- **Precios y CAPEX:** todos S sin cotizar. La tarifa de recepción real (municipio, hoteles, ZOFEMAT) es el dato que decide el proyecto (P).", "",
          "## 5. Diseño en FreeCAD", "",
          "`cad/planta_biogas.py` lee `cad/biogas/diseno_biogas.json` (lo escribe este script) y arma la planta de conjunto en un terreno compacto de 134 × 114 m (1.5 ha; la primera versión ocupaba 170 × 140 m = 2.4 ha). "
          "Tres franjas de oeste a este (sólidos | digestión | gas y energía) y una sola calle en U. Oeste: portón, báscula, nave cerrada de recepción de 32 × 22 m "
          "(descarga, trommel de enjuague, desarenador, trituradora, premezcla) y, frente a su puerta norte, el patio del cargador y los búnkers de ensilado de 4 m de muro; oficinas, tanque de agua y estacionamiento entre la nave y el dique; tubería de alimentación enterrada. "
          "Centro: %d digestores con cubierta de doble membrana alrededor del cuarto de bombas y el post-digestor, todo dentro de un dique de contención de 1.2 m. "
          "Este: desulfuración, motores (%d en fase 1 con el caso Salgado, %d con el caso usuario 70), transformador y antorcha. "
          "Norte: nave de deshidratación y bodega de torta sobre la calle norte, tanque de filtrado y laguna de lixiviados junto a los silos. Revisión automática: todo dentro de la cerca, 3 m entre equipos y 15 m de la antorcha. "
          "Modelo `cad/biogas/PyroCell_biogas_%dtd.FCStd` e imágenes `cad/biogas/biogas_%dtd_*.png`." % (dsg["n_dig"], dsl["n_chp"], dsg["n_chp"], F0, F0), ""]
    return "\n".join(L), dsg, dsl, e70


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "docs/plan-maestro/biogas-planta-v0.md"
    res = run()
    md, dsg, dsl, e70 = report(*res)
    out.write_text(md)
    v, b, pt = res[0], res[1], res[2]
    cad = REPO / "cad/biogas"
    cad.mkdir(exist_ok=True)
    (cad / "diseno_biogas.json").write_text(json.dumps({
        "_note": "Generated by pyrocell/scripts/biogas_plant.py. Sizes for cad/planta_biogas.py. E on S/P inputs.",
        "F_t_d": b["design_t_d"], "feed_m3_d": b["design_t_d"] * pt["feed_m3"], "hrt_d": b["hrt_d"],
        "n_dig": dsg["n_dig"], "V_each_m3": dsg["V_each"], "D_dig_m": dsg["D_dig"], "H_liq_m": b["digester_liquid_height_m"],
        "n_chp_user70": dsg["n_chp"], "n_chp_salgado": dsl["n_chp"], "chp_unit_kwe": b["chp_unit_kwe"],
        "silo_m3": dsg["silo_m3"], "silo_wall_m": b["silage_wall_m"], "storage_days": dsg["storage_days"],
        "cake_t_d": e70["cake_t_d"], "filtrate_m3_d": e70["filtrate_m3_d"]}, indent=1))
    print(md)


if __name__ == "__main__":
    main()
