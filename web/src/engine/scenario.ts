// Escenario de la plataforma: capacidad (variable), ruta, caso de arsénico y demás decisiones.
// Cada escenario se traduce a sobreescrituras del registro y a opciones del flowsheet.
import { bounds, centralValues, LINE, type Tag, type Values } from "./params";
import { run, type Dryer, type FlowsheetResult, type PlantRoute } from "./flowsheet";
import { economics, type EconInputs, type EconResult } from "./economics";

export type ArsenicCase = "base" | "alto" | "registro";
export type YieldCase = "low" | "base" | "high";

export interface Scenario {
  id: string;
  name: string;
  capacityTd: number; // t frescas/día: variable del modelo, no 1.2 t/d fijo (Plan Maestro §15.1)
  plantRoute: PlantRoute;
  extractionRoute: "lowT" | "highT";
  dryer: Dryer;
  arsenicCase: ArsenicCase;
  pyroT: number;
  biocharYield: YieldCase;
  filmShare: number;
  econ: EconInputs;
}

/** Casos de arsénico. Ninguno es un análisis de laboratorio; todos son supuestos (S). */
export const ARSENIC_CASES: Record<ArsenicCase, { label: string; detail: string; tag: Tag; toDb: (moisture: number, sand?: number) => number }> = {
  base: {
    label: "Base: 74.2 mg/kg seco",
    detail: "Valor de Carlo. El registro lo marca como no verificado (BINGI2026 cita 61.2 mg/kg).",
    tag: "S",
    toDb: () => 74.2,
  },
  alto: {
    label: "Alto: 74.07 mg/kg fresco",
    detail: "Dato verbal: 20 g de As en 270 kg frescos (Plan Maestro §4.1). Base seca = 74.07 / (1 − humedad); a 80 % de humedad son 370 mg/kg seco.",
    tag: "S",
    toDb: (moisture, sand = 0) => (74.07 * (1 + sand)) / (1 - moisture), // humedad tal como llega: la arena está en la muestra
  },
  registro: {
    label: "Registro: 61.2 mg/kg seco",
    detail: "Valor central del registro (BINGI2026, Tabla 1, cita de literatura). Rango 40–90.",
    tag: "S",
    toDb: () => bounds("arsenic_total_db").base,
  },
};

export const YIELD_LABEL: Record<YieldCase, string> = { low: "Bajo", base: "Central", high: "Alto" };
export const YIELD_PARAM: Record<PlantRoute, string> = { B: "biochar_yield_residue", T: "biochar_yield_bale" };

let seq = 0;
export function newScenario(partial: Partial<Scenario> = {}): Scenario {
  seq += 1;
  const sc: Scenario = {
    name: `Escenario ${seq}`,
    capacityTd: 2.0,
    plantRoute: "B",
    extractionRoute: "lowT",
    dryer: "heated",
    arsenicCase: "base",
    pyroT: bounds("pyro_T_C").base,
    biocharYield: "base",
    filmShare: 0,
    econ: defaultEcon(),
    ...partial,
    id: partial.id || `esc-${Date.now().toString(36)}-${seq}`,
  };
  return sc;
}

export function defaultEcon(): EconInputs {
  const v = centralValues();
  return {
    operatingDays: v.operating_days,
    alginateUsdKg: v.alginate_price_usd,
    fucoidanUsdKg: v.fucoidan_price_TNO * v.eur_usd,
    biocharUsdT: v.biochar_price,
    elecUsdKWh: v.elec_price,
    fuelUsdGJ: v.external_fuel_price,
    capexFactor: 1,
    discountRate: 0.1,
    years: 10,
  };
}

/** Valores del registro con las sobreescrituras del escenario. */
export function scenarioValues(sc: Scenario): Values {
  const v = centralValues();
  v.arsenic_total_db = ARSENIC_CASES[sc.arsenicCase].toDb(v.fresh_moisture_wb, v.sand_db);
  v.pyro_T_C = sc.pyroT;
  const yp = YIELD_PARAM[sc.plantRoute];
  v[yp] = bounds(yp)[sc.biocharYield];
  v.operating_days = sc.econ.operatingDays;
  return v;
}

export interface Evaluation {
  sc: Scenario;
  v: Values;
  r: FlowsheetResult;
  econ: EconResult;
  scale: ScaleCheck;
}

/** Dimensionamiento preliminar: área de secado y líneas de 2.0 t/d para la capacidad pedida. */
export interface ScaleCheck {
  dryingRate: number;
  bedM2: number;
  carts: number;
  lines: number;
  fits: Record<string, boolean>;
}
export function scaleCheck(r: FlowsheetResult, v: Values): ScaleCheck {
  const rate = v.drying_rate_design;
  const bedM2 = r.evapKg / rate;
  const carts = Math.ceil(bedM2 / LINE.cart_bed_m2 - 1e-9);
  const fits = Object.fromEntries(Object.entries(LINE.options).map(([k, o]) => [k, carts <= o.carts && r.F <= LINE.machinery_t_d]));
  return { dryingRate: rate, bedM2, carts, lines: Math.ceil(r.F / LINE.machinery_t_d - 1e-9), fits };
}

export function evaluate(sc: Scenario): Evaluation {
  const v = scenarioValues(sc);
  const r = run(sc.capacityTd, v, { plantRoute: sc.plantRoute, route: sc.extractionRoute, dryer: sc.dryer, filmShare: sc.filmShare });
  return { sc, v, r, econ: economics(r, v, sc.econ), scale: scaleCheck(r, v) };
}

/** Nombres de parámetros del registro que el cálculo del escenario lee de verdad (registro por Proxy). */
export function usedParams(sc: Scenario): Set<string> {
  const used = new Set<string>();
  const v = scenarioValues(sc);
  const p = new Proxy(v, {
    get(t, k) {
      if (typeof k === "string" && k in t) used.add(k);
      return t[k as string];
    },
  });
  const r = run(sc.capacityTd, p, { plantRoute: sc.plantRoute, route: sc.extractionRoute, dryer: sc.dryer, filmShare: sc.filmShare });
  economics(r, p, sc.econ);
  scaleCheck(r, p);
  return used;
}

/** Supuestos que viven en el código del modelo (no en el registro). Todos S, del modelo Python. */
export const CODE_ASSUMPTIONS: { what: string; value: string; where: string }[] = [
  { what: "Eficiencia del quemador de gas y aceite de pirólisis", value: "0.80", where: "units/pyrolysis.py" },
  { what: "Eficiencia de la caldera de biogás", value: "0.85", where: "steady/flowsheet.py" },
  { what: "Pérdida de calor por la carcasa del reactor de pirólisis", value: "15 % del calor útil", where: "units/pyrolysis.py" },
  { what: "Composición másica del gas de pirólisis (CO₂, CO, CH₄, H₂, H₂S)", value: "55 / 25 / 12 / 2 / 6 %", where: "units/pyrolysis.py (NO VERIFICADO)" },
  { what: "PCS del bio-aceite", value: "25 MJ/kg", where: "units/pyrolysis.py (NO VERIFICADO)" },
  { what: "Tiempo de calentamiento del sólido en el reactor", value: "10 min", where: "units/pyrolysis.py" },
  { what: "Cenizas, Na y Cl quedan en el biochar", value: "100 %", where: "units/pyrolysis.py" },
  { what: "As que se volatiliza: lineal desde 350 °C hasta el valor a 600 °C", value: "forma lineal", where: "units/pyrolysis.py" },
  { what: "Agua a evaporar al secar alginato y fucoidano", value: "1 kg por kg de producto", where: "units/extraction.py" },
  { what: "Composición elemental de alginato y fucoidano", value: "igual a la del sargazo (daf)", where: "units/extraction.py" },
  { what: "Todo el S degradado en la digestión sale como H₂S (cota superior)", value: "100 %", where: "units/digestion.py" },
  { what: "Película: glicerol / CaCl₂ / merma / agua de colado por kg de alginato", value: "0.3 / 0.02 / 10 % / 50 kg", where: "units/film.py (baja confianza)" },
  { what: "Planta de referencia para escalar CAPEX y OPEX", value: "20 000 t MS/año", where: "steady/tea.py (FLORES2025, NO VERIFICADO)" },
  { what: "Tasa de descuento y horizonte del VAN", value: "editables en la pestaña Economía", where: "plataforma (MVP)" },
];
