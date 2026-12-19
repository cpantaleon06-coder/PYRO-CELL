// Registro de parámetros del modelo (pyrocell/params/registry.yaml), exportado por
// pyrocell/scripts/export_platform.py a src/data/registry.generated.json. No se edita aquí.
import REG from "../data/registry.generated.json";

export type Tag = "V" | "E" | "S" | "P";
/** Clases de dato del Plan Maestro §6.3 y §10.4. */
export type DataClass = "medido" | "bibliografico" | "supuesto" | "calculado";

export interface Dist {
  type: "triangular" | "uniform" | "lognormal";
  low?: number;
  mode?: number;
  high?: number;
  median?: number;
  gsd?: number;
}
export interface Param {
  name: string;
  unit: string;
  tag: Tag;
  source: string;
  base: unknown;
  dist?: Dist;
  how?: string;
  conflict?: string;
  note?: string;
}

export const REGISTRY_GIT: string = REG.registry_git;
export const PARAMS: Param[] = REG.params as Param[];
export const SOURCES = REG.sources as Record<string, { cite: string; url?: string; doi?: string; opened?: boolean | string; note?: string }>;
export const LINE = REG.line;
export const PARAM_BY_NAME: Record<string, Param> = Object.fromEntries(PARAMS.map((p) => [p.name, p]));

/**
 * Clase de dato según el Plan Maestro. V (leído en una fuente publicada) = bibliográfico;
 * E (calculado de valores V) = calculado; S (supuesto) y P (pendiente de laboratorio o cotización)
 * = supuesto. "Medido" queda reservado para datos de laboratorio propios: hoy el registro no
 * tiene ninguno, así que ningún parámetro se marca como medido.
 */
export function dataClass(tag: Tag | "M"): DataClass {
  if (tag === "M") return "medido";
  if (tag === "V") return "bibliografico";
  if (tag === "E") return "calculado";
  return "supuesto";
}

/** Valores centrales del registro (moda, mediana o punto medio de la distribución). */
export type Values = Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
export function centralValues(): Values {
  return Object.fromEntries(PARAMS.map((p) => [p.name, p.base]));
}

/** Valor bajo / central / alto de un parámetro escalar (extremos de su distribución si la tiene). */
export function bounds(name: string): { low: number; base: number; high: number } {
  const p = PARAM_BY_NAME[name];
  const base = p.base as number;
  const d = p.dist;
  if (d && d.low !== undefined && d.high !== undefined) return { low: d.low, base, high: d.high };
  return { low: base, base, high: base };
}
