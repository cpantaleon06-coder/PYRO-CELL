// Recorta la mascara de tierra global de EcoDelta (1 grado) al Atlantico tropical del mapa del sargazo.
// Uso: node scripts/build-atlantic-mask.mjs <ruta a EcoDelta/web/src/hero/landMask.ts>
import { readFileSync, writeFileSync } from "node:fs";

const src = readFileSync(process.argv[2], "utf8");
const rows = [...src.matchAll(/'([0-9a-f]+)'/g)].map((m) => m[1]);
if (rows.length !== 180) throw new Error(`se esperaban 180 filas, hay ${rows.length}`);

// celda global: fila 0 = 90N..89N, columna 0 = 180W; bit mas significativo = celda de la izquierda
const land = (lon, lat) => {
  const r = Math.floor(90 - lat), c = Math.floor(lon + 180);
  return (parseInt(rows[r][c >> 2], 16) >> (3 - (c & 3))) & 1;
};
for (const [lon, lat, want] of [[-88, 20, 1], [-79, 22, 1], [-40, 20, 0], [-60, -5, 1], [-30, 0, 0]])
  if (land(lon, lat) !== want) throw new Error(`orden de bits mal: (${lon}, ${lat})`);

const LON0 = -100, LAT0 = 40, COLS = 120, ROWS = 50;
const out = [];
for (let r = 0; r < ROWS; r++) {
  let s = "";
  for (let c = 0; c < COLS; c++) s += land(LON0 + c + 0.5, LAT0 - r - 0.5);
  out.push(`  "${s}",`);
}
writeFileSync(
  new URL("../src/data/atlanticMask.ts", import.meta.url),
  `// Generado por scripts/build-atlantic-mask.mjs desde la mascara de EcoDelta (Natural Earth 1:50m land, dominio publico).
// Celdas de 1 grado, lon ${LON0}..${LON0 + COLS}, lat ${LAT0}..${LAT0 - ROWS}; fila 0 = la mas al norte, 1 = tierra.
export const MASK_COLS = ${COLS};
export const MASK_ROWS = ${ROWS};
export const LON0 = ${LON0};
export const LAT0 = ${LAT0};
export const LAND_ROWS = [
${out.join("\n")}
];
`,
);
