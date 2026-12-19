import { describe, expect, it } from "vitest";
import { flameFrame, GLYPHS } from "./algaFlame";

describe("alga-llama", () => {
  const cols = 60, rows = 48;
  const f = flameFrame(cols, rows, 2.3);
  const at = (c: number, r: number) => f[r * cols + c];

  it("arde en la base y deja vacías las esquinas", () => {
    expect(at(cols / 2, rows - 3)).toBeGreaterThanOrEqual(0);
    expect(at(0, 0)).toBe(-1);
    expect(at(cols - 1, rows - 1)).toBe(-1);
  });

  it("se angosta hacia la punta", () => {
    const width = (r: number) => Array.from({ length: cols }, (_, c) => at(c, r)).filter((v) => v >= 0).length;
    expect(width(Math.round(rows * 0.25))).toBeLessThan(width(Math.round(rows * 0.8)));
  });

  it("lleva el tallo y las vesículas del alga", () => {
    const glyphs = new Set(Array.from(f, (v) => (v < 0 ? "" : GLYPHS[v % GLYPHS.length])));
    expect([...glyphs].some((g) => "|/\\".includes(g) && g !== "")).toBe(true);
    expect(glyphs.has("o")).toBe(true);
  });
});
