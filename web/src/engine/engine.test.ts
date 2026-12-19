// El motor del navegador debe reproducir el modelo Python. reference.generated.json lo genera
// pyrocell/scripts/export_platform.py con pyrocell.steady.flowsheet.run y los valores centrales.
import { describe, expect, it } from "vitest";
import REF from "./reference.generated.json";
import { centralValues } from "./params";
import { run, type RunOptions } from "./flowsheet";
import { KEYS, type Stream } from "./balances";

type Case = { F: number; kwargs: Record<string, unknown>; overrides: Record<string, number>; streams: Record<string, Stream>;
  energy: Record<string, number>; products_kg: Record<string, number>; arsenic_mgkg: Record<string, number>; yields_daf: number[] };
const cases = REF.cases as unknown as Record<string, Case>;

function opts(kw: Record<string, unknown>): RunOptions {
  return { plantRoute: kw.plant_route as "B" | "T", route: kw.route as "lowT" | "highT", dryer: kw.dryer as "heated" | "passive",
    yieldMode: kw.yield_mode as "registry" | "kinetic", filmShare: kw.film_share as number };
}
const rel = (a: number, b: number) => Math.abs(a - b) / Math.max(Math.abs(b), 1e-9);

describe("motor TS = modelo Python (flowsheet estacionario)", () => {
  for (const [name, c] of Object.entries(cases)) {
    it(name, () => {
      const r = run(c.F, { ...centralValues(), ...c.overrides }, opts(c.kwargs));
      for (const [sid, ps] of Object.entries(c.streams)) {
        const ts = r.raw[sid];
        expect(ts, sid).toBeDefined();
        for (const k of KEYS) {
          // 1e-6 de la masa de la corriente (o 1e-9 kg absolutos)
          const tol = Math.max(1e-6 * Object.values(ps).reduce((a, b) => a + Math.abs(b), 0), 1e-9);
          expect(Math.abs(ts[k] - ps[k]), `${sid}.${k}`).toBeLessThan(tol);
        }
      }
      expect(rel(r.energy.supplyMJ, c.energy.supply_MJ)).toBeLessThan(1e-6);
      expect(rel(r.energy.demandMJ, c.energy.demand_MJ)).toBeLessThan(1e-6);
      expect(rel(r.energy.dryingMJ + 1e-12, c.energy.drying_MJ + 1e-12)).toBeLessThan(1e-6);
      expect(rel(r.products.biochar, c.products_kg.biochar)).toBeLessThan(1e-6);
      expect(rel(r.products.CH4, c.products_kg.CH4)).toBeLessThan(1e-6);
      expect(rel(r.arsenic.mgkg.biochar, c.arsenic_mgkg.biochar)).toBeLessThan(1e-6);
    });
  }
});

describe("balances del MVP", () => {
  const v = centralValues();
  for (const plantRoute of ["B", "T"] as const) {
    it(`cierran masa, agua y arsénico (ruta ${plantRoute})`, () => {
      const r = run(3.7, v, { plantRoute, filmShare: plantRoute === "B" ? 0.3 : 0 });
      expect(Math.abs(r.mass.closure)).toBeLessThan(1e-9);
      expect(Math.abs(r.water.closure)).toBeLessThan(1e-9);
      expect(Math.abs(r.arsenic.closure)).toBeLessThan(1e-9);
    });
  }
  it("es lineal en la capacidad (masas y energía)", () => {
    const a = run(1, v), b = run(7.5, v);
    expect(rel(b.products.biochar, 7.5 * a.products.biochar)).toBeLessThan(1e-9);
    expect(rel(b.energy.demandMJ, 7.5 * a.energy.demandMJ)).toBeLessThan(1e-9);
  });
});

describe("escenarios y economía", async () => {
  const { evaluate, newScenario, ARSENIC_CASES } = await import("./scenario");
  const { npv, irr } = await import("./economics");
  it("el caso alto de arsénico pasa 74.07 mg/kg fresco a base seca", () => {
    expect(ARSENIC_CASES.alto.toDb(0.8)).toBeCloseTo(370.35, 2);
    const base = evaluate(newScenario({ arsenicCase: "base" }));
    const alto = evaluate(newScenario({ arsenicCase: "alto" }));
    // g/t de MS algal = mg/kg (MS algal = MS tal como llega sin la arena)
    expect(base.r.arsenic.inG / ((2.0 * (1 - base.v.fresh_moisture_wb)) / (1 + base.v.sand_db))).toBeCloseTo(74.2, 6);
    expect(alto.r.arsenic.inG / 2.0).toBeCloseTo(74.07, 6); // g/t fresca = mg/kg fresco
    expect(alto.r.arsenic.mgkg.biochar / base.r.arsenic.mgkg.biochar).toBeCloseTo((370.35 * (1 + base.v.sand_db)) / 74.2, 2); // casi proporcional: el As también pesa en el biochar
  });
  it("la capacidad es una variable", () => {
    const a = evaluate(newScenario({ capacityTd: 1.2 })), b = evaluate(newScenario({ capacityTd: 12 }));
    expect(b.r.products.biochar / a.r.products.biochar).toBeCloseTo(10, 9);
    expect(b.scale.lines).toBe(6);
    expect(b.econ.capex).toBeGreaterThan(a.econ.capex);
  });
  it("VAN y TIR son coherentes", () => {
    expect(npv(0.1, 100, 0, 10)).toBe(-100);
    const i = irr(100, 20, 10)!;
    expect(Math.abs(npv(i, 100, 20, 10))).toBeLessThan(1e-6);
    expect(irr(100, 5, 10)).toBeNull();
  });
});
