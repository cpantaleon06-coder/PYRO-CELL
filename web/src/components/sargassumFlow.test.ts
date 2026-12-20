import { describe, expect, it } from "vitest";
import { BOX, flow, isLand, newParticle, spawn, step } from "./sargassumFlow";

// generador con semilla para que la prueba sea repetible
const seeded = (s: number) => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32);

describe("deriva del sargazo", () => {
  it("la mascara pone tierra y mar donde van", () => {
    expect(isLand(-88, 20)).toBe(true); // Yucatán
    expect(isLand(-79, 22)).toBe(true); // Cuba
    expect(isLand(-40, 20)).toBe(false);
  });

  it("la Norecuatorial va al oeste", () => {
    const [u, v] = flow(-40, 12);
    expect(u).toBeLessThan(-0.5);
    expect(Math.abs(v)).toBeLessThan(Math.abs(u));
  });

  it("por el canal de Yucatán sube al norte", () => {
    const [u, v] = flow(-86, 21.5);
    expect(v).toBeGreaterThan(1);
    expect(Math.abs(u)).toBeLessThan(v);
  });

  it("la del Golfo va al noreste", () => {
    const [u, v] = flow(-74, 35.5);
    expect(u).toBeGreaterThan(0);
    expect(v).toBeGreaterThan(0);
  });

  it("nunca nace en tierra", () => {
    const r = seeded(1);
    for (let i = 0; i < 5000; i++) expect(isLand(...spawn(r))).toBe(false);
  });

  it("todo se queda en la caja y algo recala en Quintana Roo", () => {
    const r = seeded(7);
    const ps = Array.from({ length: 800 }, () => newParticle(r));
    let arrivals = 0;
    for (let i = 0; i < 3000; i++) arrivals += step(ps, 1 / 30, r);
    for (const p of ps) {
      expect(p.lon).toBeGreaterThanOrEqual(BOX.lon0);
      expect(p.lon).toBeLessThan(BOX.lon1);
      expect(p.lat).toBeGreaterThan(BOX.lat0);
      expect(p.lat).toBeLessThanOrEqual(BOX.lat1);
      expect(isLand(p.lon, p.lat)).toBe(false);
    }
    expect(arrivals).toBeGreaterThan(0);
  });
});
