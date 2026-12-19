// Campo del alga-llama del hero: una rama de sargazo (tallo, hojas, vesículas) dentro de una llama
// que se mece. Solo decorativo, no lleva datos. Puro, para poder probarlo sin canvas.

/** Caracteres de menos a más denso; el 0 es vacío. */
export const RAMP = " .:-~=+*o#%@";
/** Capas de color: 0 base azul profunda, 1 azul claro, 2 alga en claro, 3 dorado, 4 brasa. */
export const LAYERS = 5;
const STEM = RAMP.length; // códigos extra para el dibujo del alga: | / \ o
export const GLYPHS = RAMP + "|/\\o";

const FW = 0.6; // ancho de una celda respecto a su alto (fuente monoespaciada)

const hash = (a: number, b: number) => {
  const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453;
  return s - Math.floor(s);
};

/** Centro de la llama a la altura yy (0 base, 1 punta) en el tiempo t: se mece más arriba. */
const sway = (yy: number, t: number) =>
  0.07 * yy ** 1.4 * Math.sin(1.9 * t - 2.6 * yy) + 0.025 * yy * Math.sin(4.7 * t - 8 * yy);

/**
 * Llena `out` con un código por celda (fila por fila, desde arriba): capa * GLYPHS.length + glifo, o -1 si vacía.
 * `grow` va de 0 a 1 en el encendido.
 */
export function flameFrame(cols: number, rows: number, t: number, grow = 1, out = new Int16Array(cols * rows)) {
  out.fill(-1);
  const H = 0.94 * Math.max(0.05, grow);
  const G = GLYPHS.length;
  const put = (c: number, r: number, glyph: number, layer: number) => {
    if (c >= 0 && c < cols && r >= 0 && r < rows) out[r * cols + c] = layer * G + glyph;
  };

  for (let r = 0; r < rows; r++) {
    const yy = (1 - (r + 0.5) / rows) / H;
    for (let c = 0; c < cols; c++) {
      const u = ((c + 0.5 - cols / 2) * FW) / rows;
      const cx = sway(yy, t);
      const dx = u - cx;
      if (yy <= 1) {
        // borde irregular que cambia de cada lado, y lenguas que se separan hacia la punta
        const ragged = 1 + 0.22 * Math.sin(8 * yy - 5 * t + (dx > 0 ? 0 : 2.1)) * yy;
        const w = 0.38 * (1 - yy) ** 0.85 * Math.min(1, (yy + 0.05) / 0.14) * ragged;
        const tongues = Math.max(0, yy - 0.35) * (0.5 + 0.5 * Math.sin(16 * dx - 3.3 * t + 2 * Math.sin(1.7 * t)));
        const I = 1 - Math.abs(dx) / w - 1.3 * tongues + 0.1 * Math.sin(23 * u + 17 * yy - 9 * t);
        if (I > 0) {
          const glyph = 1 + Math.floor(Math.min(0.999, I ** 1.1) * 7); // solo la parte ligera de la rampa: el alga resalta
          const layer = yy < 0.2 ? (I > 0.4 ? 1 : 0) : I > 0.5 ? 3 : 4;
          out[r * cols + c] = layer * G + glyph;
          continue;
        }
      }
      // chispas que suben por encima de la llama
      if (yy > 0.6 && yy < 1.35 && Math.abs(dx) < 0.2 && hash(c, Math.floor(r + t * 9)) < 0.014) {
        put(c, r, 1 + ((c + r) % 2), 4);
      }
    }
  }

  // el alga: tres ramas que suben con la llama, hojas alternadas y vesículas (en claro, sobre el fuego)
  const col = (u: number) => Math.round((u * rows) / FW + cols / 2 - 0.5);
  const row = (yy: number) => Math.round((1 - yy * H) * rows - 0.5);
  const line = (pts: [number, number][]) => {
    for (let i = 1; i < pts.length; i++) {
      const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
      const slope = (x1 - x0) / (y1 - y0 || 1e-6);
      put(col(x1), row(y1), STEM + (slope > 0.35 ? 1 : slope < -0.35 ? 2 : 0), 2);
    }
  };
  const step = 0.45 / rows;
  const branches: { from: number; side: number; top: number }[] = [
    { from: 0, side: 0, top: 0.8 },
    { from: 0.12, side: 1, top: 0.58 },
    { from: 0.2, side: -1, top: 0.5 },
  ];
  branches.forEach(({ from, side, top }, b) => {
    const pts: [number, number][] = [];
    for (let yy = from; yy < top; yy += step) {
      const k = (yy - from) / (top - from);
      pts.push([sway(yy, t) + side * 0.11 * Math.sin(Math.PI * Math.min(1, k * 1.2)) * (1 - 0.4 * k), yy]);
    }
    line(pts);
    // hojas alternadas a lo largo de la rama, y una vesícula en cada punta
    for (let i = 6, n = 0; i < pts.length - 2; i += Math.max(4, Math.round(0.07 / step)), n++) {
      const [x0, y0] = pts[i];
      const dir = (n + b) % 2 ? -1 : 1;
      const L = 0.06 + 0.03 * (1 - y0);
      const lift = 0.7 + 0.2 * Math.sin(2.2 * t + i);
      const leaf: [number, number][] = [[x0, y0]];
      for (let p = step; p <= L; p += step) leaf.push([x0 + dir * p, y0 + lift * p]);
      line(leaf);
      const [lx, ly] = leaf[leaf.length - 1];
      put(col(lx) + dir, row(ly), STEM + 3, 3);
    }
    const [tx, ty] = pts[pts.length - 1];
    put(col(tx), row(ty) - 1, STEM + 3, 2);
  });
  return out;
}
