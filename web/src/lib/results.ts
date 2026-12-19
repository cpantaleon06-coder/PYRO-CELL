// Resultados del modelo Python (flowsheet en estado estacionario), no física propia de la app.
// src/data/results.generated.json lo genera pyrocell/scripts/export_app_results.py: un caso por
// opción de la línea (200 / 400 m²) × ruta (B biorrefinería, T torre), al caudal nominal de la
// opción. El rendimiento de biochar es la entrada más abierta, así que cada caso trae sus extremos
// (low / high) y, en la ruta T, la moda. Todo es E (calculado); las entradas llevan su etiqueta.
import RESULTS from "../data/results.generated.json";
import type { LineOptionId } from "./constants";

export type Route = "B" | "T";
export const ROUTES: Route[] = ["B", "T"];
export const DEFAULT_ROUTE: Route = "B";
export const RESULTS_GIT = RESULTS.registry_git;
export const MAIN_INPUTS = RESULTS.main_inputs;

type Case = (typeof RESULTS.cases)["M400_B"];
export type Run = Case["runs"]["low"];
export type ModelCase = Case & { runs: { low: Run; high: Run; mode?: Run } };

export const modelCase = (option: LineOptionId, route: Route): ModelCase =>
  RESULTS.cases[`${option}_${route}`] as ModelCase;

/** Valor de un resultado en los extremos del caso, escalado al caudal real del mes.
 *  El flowsheet es lineal en el caudal (mismas fracciones por t), así que escalar es exacto
 *  para masas y energías; las razones (autosuficiencia, As en mg/kg) no se escalan. */
export interface Range {
  lo: number;
  hi: number;
  mode?: number;
}
export function range(c: ModelCase, pick: (r: Run) => number, freshKgPerDay?: number, ratio = false): Range {
  const k = ratio || freshKgPerDay === undefined ? 1 : freshKgPerDay / (c.fresh_t_d * 1000);
  const v = [c.runs.low, c.runs.high].map((r) => pick(r) * k);
  return { lo: Math.min(...v), hi: Math.max(...v), mode: c.runs.mode && pick(c.runs.mode) * k };
}

/** "48–87" o un solo número si los extremos coinciden al redondear. `n` es el formateador del idioma. */
export function fmtRange(r: Range, n: (v: number, d?: number) => string, digits = 0): string {
  const a = n(r.lo, digits), b = n(r.hi, digits);
  return a === b ? a : `${a}–${b}`;
}
