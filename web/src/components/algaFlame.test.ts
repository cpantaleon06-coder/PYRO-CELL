import { describe, expect, it } from "vitest";
import { flameFrame, frondTop, GLYPHS } from "./algaFlame";

describe("alga-llama", () => {
  const cols = 70, rows = 56;
  const f = flameFrame(cols, rows, 2.3);
  const at = (c: number, r: number) => f[r * cols + c];
  const width = (r: number) => Array.from({ length: cols }, (_, c) => at(c, r)).filter((v) => v >= 0).length;

  it("crece desde la base y deja vacías las esquinas", () => {
    expect(width(rows - 3)).toBeGreaterThan(0);
    expect(at(0, 0)).toBe(-1);
    expect(at(cols - 1, rows - 1)).toBe(-1);
  });

  it("se angosta hacia la punta como una llama", () => {
    expect(width(Math.round(rows * 0.15))).toBeLessThan(width(Math.round(rows * 0.7)));
  });

  it("las frondas del centro son las más altas", () => {
    expect(frondTop(5, 1)).toBeGreaterThan(frondTop(0, 1));
    expect(frondTop(5, 1)).toBeGreaterThan(frondTop(10, 1));
  });

  it("lleva vesículas de alga", () => {
    expect(Array.from(f).some((v) => v >= 0 && GLYPHS[v % GLYPHS.length] === "o")).toBe(true);
  });
});
