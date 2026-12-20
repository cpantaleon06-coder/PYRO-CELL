// Campo del alga-llama del hero: frondas de sargazo (cintas con hojas lobuladas y vesículas) que suben,
// se mecen y titilan como las lenguas de una llama. Solo decorativo, no lleva datos. Puro, para probarlo sin canvas.

/** Caracteres de menos a más denso; el 0 es vacío. El último es la vesícula. */
export const GLYPHS = " .:-=+*#%o";
const BLADDER = GLYPHS.length - 1;
/** Capas de opacidad: 0 halo, 1 cuerpo, 2 nervadura y vesículas. El color lo da un degradado por altura. */
export const LAYERS = 3;

const FW = 0.6; // ancho de una celda respecto a su alto (fuente monoespaciada)
const FRONDS = 11;

/** Centro de la fronda k (0..FRONDS-1) a la altura y (0 base, 1 punta) en el tiempo t. */
export function frondX(k: number, y: number, t: number) {
  const s = (k - (FRONDS - 1) / 2) / ((FRONDS - 1) / 2); // -1 a 1, de izquierda a derecha
  const fan = 0.2 * s * Math.sin(Math.PI * 0.8 * y); // se abren y se vuelven a juntar hacia la punta, como llama
  const sway = 0.05 * y ** 1.3 * Math.sin(1.5 * t - 3 * y + k * 0.8) + 0.018 * y * Math.sin(3.7 * t - 7 * y + k);
  return 0.12 * s + fan + sway;
}

/** Alto de la fronda k: las del centro más altas; titila como una lengua de fuego. */
export function frondTop(k: number, t: number) {
  const s = Math.abs(k - (FRONDS - 1) / 2) / ((FRONDS - 1) / 2);
  return 0.98 - 0.36 * s ** 1.6 + 0.05 * Math.sin(2.4 * t + k * 1.9) + 0.025 * Math.sin(5.3 * t + k);
}

/**
 * Llena `out` con un código por celda (fila por fila, desde arriba): capa * GLYPHS.length + glifo, o -1 si vacía.
 * `grow` va de 0 a 1 en el encendido.
 */
export function flameFrame(cols: number, rows: number, t: number, grow = 1, out = new Int16Array(cols * rows)) {
  out.fill(-1);
  const H = 0.95 * Math.max(0.05, grow);
  const G = GLYPHS.length;
  const tops = Array.from({ length: FRONDS }, (_, k) => frondTop(k, t));

  for (let r = 0; r < rows; r++) {
    const y = (1 - (r + 0.5) / rows) / H;
    if (y > 1.05) continue;
    for (let c = 0; c < cols; c++) {
      const u = ((c + 0.5 - cols / 2) * FW) / rows;
      let best = 0;
      let rib = false;
      for (let k = 0; k < FRONDS; k++) {
        const top = tops[k];
        if (y >= top) continue;
        const q = y / top; // 0 base, 1 punta de esta fronda
        // cinta que se angosta hacia la punta, con lóbulos de hoja que suben por la fronda
        const lobe = Math.max(0, Math.sin(22 * q - 2.2 * t + k * 2.3)) ** 3;
        const w = (0.075 + 0.065 * lobe) * (1 - q) ** 0.5 * Math.min(1, (q + 0.04) / 0.12);
        const d = Math.abs(u - frondX(k, y, t));
        const I = 1 - d / w;
        if (I > best) { best = I; rib = d < 0.3 * (FW / rows) && q < 0.9; }
      }
      if (best <= 0) {
        // cuerpo de la llama entre frondas: relleno tenue y moteado para que la silueta tenga volumen
        const e = 1 - Math.abs(u - 0.02 * y * Math.sin(1.3 * t - 2 * y)) / (0.34 * (1 - y / 0.92) ** 0.6 * Math.min(1, (y + 0.03) / 0.12));
        if (y >= 0.92 || e <= 0) continue;
        const n = Math.sin(c * 12.9898 + r * 78.233 + Math.floor(t * 6) * 3.1) * 43758.5453;
        if (n - Math.floor(n) > 0.55 + 0.45 * e) continue;
        out[r * cols + c] = 1 + Math.floor(Math.min(0.999, e) * 4);
        continue;
      }
      // halo suave entre frondas, cuerpo de la cinta y nervadura central
      const glyph = rib ? 4 : 2 + Math.floor(Math.min(0.999, best ** 0.7) * 6);
      const layer = rib ? 2 : best > 0.3 ? 1 : 0;
      out[r * cols + c] = layer * G + glyph;
    }
  }

  // vesículas de flotación: pequeñas esferas pegadas a las frondas, suben con ellas
  for (let k = 0; k < FRONDS; k++) {
    for (let j = 0; j < 4; j++) {
      const q = 0.18 + j * 0.19 + 0.04 * Math.sin(t + k + j);
      const y = q * tops[k];
      const side = (k + j) % 2 ? -1 : 1;
      const c = Math.round(((frondX(k, y, t) + side * 0.05) * rows) / FW + cols / 2 - 0.5);
      const r = Math.round((1 - y * H) * rows - 0.5);
      if (c >= 0 && c < cols && r >= 0 && r < rows) out[r * cols + c] = 2 * G + BLADDER;
    }
  }
  return out;
}
