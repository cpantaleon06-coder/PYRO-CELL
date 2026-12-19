// Corrientes como diccionarios de elementos (kg). Puerto de pyrocell/src/pyrocell/balances.py.
// Claves: H2O; C, H, O, N, S de la materia orgánica; Na, Cl de sal y reactivos; ASH otros
// inorgánicos (minerales, arena); As arsénico. El cierre de masa es la suma de todas las claves;
// el cierre por elemento cuenta el H y el O dentro del H2O.
export const KEYS = ["H2O", "C", "H", "O", "N", "S", "Na", "Cl", "ASH", "As"] as const;
export type Key = (typeof KEYS)[number];
export type Stream = Record<Key, number>;
export const ORG = ["C", "H", "O", "N", "S"] as const;
const MH = 1.008, MO = 15.999, MW = 18.015;

export const zero = (): Stream => Object.fromEntries(KEYS.map((k) => [k, 0])) as Stream;

export function add(...ss: Stream[]): Stream {
  const o = zero();
  for (const s of ss) for (const k of KEYS) o[k] += s[k];
  return o;
}
export const scale = (s: Stream, f: number): Stream => Object.fromEntries(KEYS.map((k) => [k, s[k] * f])) as Stream;
export const mass = (s: Stream): number => KEYS.reduce((a, k) => a + s[k], 0);
export const dryMass = (s: Stream): number => mass(s) - s.H2O;

export function elements(s: Stream): Record<string, number> {
  const e: Record<string, number> = {};
  for (const k of KEYS) if (k !== "H2O") e[k] = s[k];
  e.H += (s.H2O * 2 * MH) / MW;
  e.O += (s.H2O * MO) / MW;
  return e;
}

/** Error relativo máximo de cierre (masa total y cada elemento) entre entradas y salidas. */
export function closureError(ins: Stream[], outs: Stream[]): { worst: number; byKey: Record<string, number> } {
  const a = elements(add(...ins)), b = elements(add(...outs));
  const tot = Math.max(mass(add(...ins)), 1e-12);
  const byKey: Record<string, number> = {};
  let worst = 0;
  for (const k of Object.keys(a)) {
    byKey[k] = (b[k] - a[k]) / tot;
    worst = Math.max(worst, Math.abs(byKey[k]));
  }
  return { worst, byKey };
}

/** Lanza si el balance no cierra dentro de tol (relativo a la entrada total), como B.check en Python. */
export function check(ins: Stream[], outs: Stream[], name: string, tol = 1e-6): number {
  const { worst, byKey } = closureError(ins, outs);
  if (worst > tol) throw new Error(`${name}: error de cierre ${JSON.stringify(byKey)}`);
  return worst;
}

/** Materia orgánica de masa dmDaf (kg) con análisis último ult (% en peso daf). */
export function organic(dmDaf: number, ult: Record<string, number>): Stream {
  const s = zero();
  const tot = Object.values(ult).reduce((a, b) => a + b, 0);
  for (const [k, v] of Object.entries(ult)) s[k as Key] = (dmDaf * v) / tot;
  return s;
}
