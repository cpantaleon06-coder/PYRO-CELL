// Deriva del sargazo en el Atlántico tropical: un campo de corrientes estilizado (no es un modelo) y
// partículas que lo siguen. Puro, sin DOM, para probarlo sin canvas.
import { LAND_ROWS, LAT0, LON0, MASK_COLS, MASK_ROWS } from "../data/atlanticMask";

export type Particle = { lon: number; lat: number; age: number; life: number };

/** Caja del mapa en grados. */
export const BOX = { lon0: LON0, lon1: LON0 + MASK_COLS, lat0: LAT0 - MASK_ROWS, lat1: LAT0 };

export const isLand = (lon: number, lat: number) => {
  const r = Math.floor(LAT0 - lat), c = Math.floor(lon - LON0);
  return r >= 0 && r < MASK_ROWS && c >= 0 && c < MASK_COLS && LAND_ROWS[r][c] === "1";
};

// Anclas [lon, lat, u, v, radio] en grados por segundo de animación, trazadas a lo largo de cada corriente.
// El campo es el promedio pesado (gaussiano) de las anclas: se mezclan suave, sin costuras.
const ANCHORS: [number, number, number, number, number?][] = [
  // Corriente Norecuatorial: hacia el oeste entre 5 y 20 N
  [-20, 12, -1.0, 0], [-28, 14, -1.2, 0], [-35, 15, -1.3, 0], [-42, 15, -1.3, 0.05], [-50, 15, -1.4, 0.1],
  [-25, 8, -1.0, 0.05], [-32, 10, -1.2, 0.1], [-40, 11, -1.3, 0.15], [-48, 12, -1.4, 0.2], [-57, 13, -1.5, 0.15],
  [-30, 19, -1.0, -0.1], [-45, 19, -1.1, 0], [-58, 18, -1.3, 0.1],
  // Corriente Norte de Brasil y de Guayana: al noroeste pegada a la costa, con la pluma del Amazonas
  [-34, -4, -1.0, 0.6], [-39, -2, -1.3, 0.8], [-44, 0, -1.4, 0.9], [-48, 3, -1.4, 0.9], [-53, 6, -1.5, 0.7], [-57, 9, -1.5, 0.5],
  // Corriente del Caribe: al oeste, subiendo hacia el canal de Yucatán
  [-62, 14, -1.7, 0.1], [-67, 14, -1.8, 0.05], [-72, 13.5, -1.8, 0.1], [-77, 13.5, -1.6, 0.3], [-81, 15, -1.3, 0.6],
  [-84, 17, -0.9, 1.0], [-68, 17, -1.6, 0.2], [-76, 17, -1.4, 0.5],
  // frente a Quintana Roo el viento empuja hacia la costa: ahí recala
  [-86.8, 18.6, -1.4, 0.5, 1.3], [-86.3, 20.2, -1.0, 1.1, 1.3],
  // Corriente de Yucatán y de Lazo: al norte por el canal, gira al este y baja al estrecho de Florida.
  // Son angostas, así que sus anclas pesan en un radio corto.
  [-86, 19.5, -0.3, 1.6, 1.3], [-86, 21.5, 0, 1.9, 1.3], [-86, 23.5, 0.1, 1.7, 1.3], [-86.3, 25.2, 0.5, 1.0, 1.3],
  [-85.6, 26.3, 1.4, 0, 1.3], [-84.5, 25.6, 0.9, -1.1, 1.3], [-83.6, 24.6, 1.5, -0.3, 1.3], [-82, 24.2, 1.9, 0, 1.3],
  [-80.3, 24.4, 2.0, 0, 1.3], [-79.1, 25, 0.6, 1.9, 1.3], [-79.4, 26.5, 0, 2.3, 1.3], [-79.4, 28, 0.2, 2.4, 1.3], [-79.2, 30.5, 0.8, 2.1, 1.3],
  // Golfo de México occidental: casi quieto
  [-93, 25, 0, 0.1], [-94, 21, 0.1, 0.2], [-90, 27.5, 0.3, -0.1],
  // Corriente de las Antillas y de Florida, luego la del Golfo hacia el noreste
  [-66, 22, -1.0, 0.4], [-73, 24, -0.8, 0.8], [-77, 26, -0.3, 1.2],
  [-77, 33, 1.8, 1.5], [-75, 35, 2.3, 1.0], [-71, 36.5, 2.4, 0.6], [-65, 37.5, 2.3, 0.4], [-58, 38.5, 2.1, 0.2], [-50, 39, 1.8, 0.1],
  [-74, 39, 0.9, -0.3],
  // Giro subtropical y corriente de Canarias: lento, cierra el giro hacia el sur y el oeste
  [-60, 30, -0.3, -0.1], [-45, 30, -0.3, -0.2], [-30, 30, -0.3, -0.4], [-18, 28, -0.4, -0.7], [-20, 20, -0.7, -0.4],
  // Corriente Surecuatorial: al oeste bajo el ecuador
  [-25, -3, -0.9, 0.2], [-15, 0, -0.8, 0.1],
];

function rawFlow(lon: number, lat: number): [number, number] {
  let w = 1e-300, u = 0, v = 0;
  for (const [x, y, a, b, r = 3.2] of ANCHORS) {
    const k = Math.exp(-((lon - x) ** 2 + (lat - y) ** 2) / (r * r));
    w += k;
    u += k * a;
    v += k * b;
  }
  return [u / w, v / w];
}

// El campo se precalcula en una malla de medio grado y se interpola: avanzar mil partículas es barato.
const RES = 2;
const GW = MASK_COLS * RES + 1, GH = MASK_ROWS * RES + 1;
let grid: Float32Array | null = null;
const field = () => {
  if (grid) return grid;
  grid = new Float32Array(GW * GH * 2);
  for (let j = 0; j < GH; j++)
    for (let i = 0; i < GW; i++) {
      const [u, v] = rawFlow(LON0 + i / RES, LAT0 - j / RES);
      grid[(j * GW + i) * 2] = u;
      grid[(j * GW + i) * 2 + 1] = v;
    }
  return grid;
};

/** Velocidad de la corriente en (lon, lat), en grados por segundo de animación. */
export function flow(lon: number, lat: number): [number, number] {
  const g = field();
  const x = Math.min(GW - 1.001, Math.max(0, (lon - LON0) * RES));
  const y = Math.min(GH - 1.001, Math.max(0, (LAT0 - lat) * RES));
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j;
  const at = (ii: number, jj: number, k: number) => g[(jj * GW + ii) * 2 + k];
  const mix = (k: number) =>
    (at(i, j, k) * (1 - fx) + at(i + 1, j, k) * fx) * (1 - fy) + (at(i, j + 1, k) * (1 - fx) + at(i + 1, j + 1, k) * fx) * fy;
  return [mix(0), mix(1)];
}

/** Punto de origen en el cinturón tropical; una parte sale de la pluma del Amazonas. Nunca en tierra. */
export function spawn(rand: () => number): [number, number] {
  for (;;) {
    const amazon = rand() < 0.25;
    const lon = amazon ? -50 + 10 * rand() : -55 + 37 * rand();
    const lat = amazon ? 6 * rand() : 4 + 12 * rand();
    if (!isLand(lon, lat)) return [lon, lat];
  }
}

export function newParticle(rand: () => number): Particle {
  const [lon, lat] = spawn(rand);
  return { lon, lat, age: 0, life: 70 + 70 * rand() };
}

// Costa del Caribe mexicano (Quintana Roo): lo que toca tierra aquí cuenta como llegada.
const arrives = (lon: number, lat: number) => lon >= -88.5 && lon <= -86.5 && lat >= 18 && lat <= 21.6;

/** Avanza `dt` segundos. Reaparece lo que toca tierra, sale de la caja o envejece. Devuelve las llegadas. */
export function step(ps: Particle[], dt: number, rand: () => number = Math.random): number {
  let arrivals = 0;
  for (const p of ps) {
    const [u, v] = flow(p.lon, p.lat);
    // un poco de difusión para que no vayan en fila india
    p.lon += (u + (rand() - 0.5) * 0.6) * dt;
    p.lat += (v + (rand() - 0.5) * 0.6) * dt;
    p.age += dt;
    const out = p.lon < BOX.lon0 || p.lon >= BOX.lon1 || p.lat <= BOX.lat0 || p.lat > BOX.lat1;
    const land = !out && isLand(p.lon, p.lat);
    if (land && arrives(p.lon, p.lat)) arrivals++;
    if (out || land || p.age > p.life) Object.assign(p, newParticle(rand));
  }
  return arrivals;
}
