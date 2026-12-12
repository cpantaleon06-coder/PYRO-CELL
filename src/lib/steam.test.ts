import { describe, expect, it } from "vitest";
import { computeEnergyBalance, computeMassBalance, computeSteamPower, scenarioId, STEAM_CONSTANTS } from "./constants";

// Planta de referencia: 1,500 kg/día frescos a 82 % → 270 kg de materia seca.
const mass = computeMassBalance(1500, 0.82, 0.6, 0.2);
const drying = computeEnergyBalance(mass, 500).stage2EnergyRequiredMJ;
const base = { reactorTempC: 500, burnFraction: 0, fuelMoisturePct: 0.2, dryingHeatDemandMJ: drying };

describe("computeSteamPower", () => {
  it("Milledge: el gas que sobra de la pirólisis alimenta la caldera", () => {
    const r = computeSteamPower(mass, { ...base, basis: "milledge" });
    // (2.9 − 1.3·(500−40)/1000) · 270 = 2.302 · 270 = 621.54 MJ
    expect(r.boilerFuelMJ).toBeCloseTo(621.54, 1);
    expect(r.electricityKWh).toBeCloseTo((621.54 * 0.0627) / 3.6, 2);
    expect(r.usefulHeatMJ).toBeCloseTo(621.54 * 0.733, 1);
    expect(r.biocharLostKg).toBe(0);
    expect(r.belowCommercialScale).toBe(true);
  });

  it("ADR: el gas no alcanza para el reactor y la caldera queda sin combustible", () => {
    const r = computeSteamPower(mass, { ...base, basis: "adr" });
    expect(r.boilerFuelMJ).toBe(0);
    expect(r.uncoveredPyroDeficitMJ).toBeCloseTo((1.44 - 1.02) * 270, 6);
  });

  it("ADR + 30 % quemado: el sargazo cubre primero al reactor y el resto va a vapor", () => {
    const r = computeSteamPower(mass, { ...base, basis: "adr", burnFraction: 0.3 });
    const burned = 81;
    const direct = burned * (STEAM_CONSTANTS.sargassumHHVMJPerKgDry - 0.25 * STEAM_CONSTANTS.waterLatentHeat25CMJPerKg);
    const deficit = (1.44 - 1.02) * 189;
    expect(r.directFuelMJ).toBeCloseTo(direct, 6);
    expect(r.boilerFuelMJ).toBeCloseTo(direct - deficit, 6);
    expect(r.uncoveredPyroDeficitMJ).toBe(0);
    expect(r.biocharLostKg).toBeGreaterThan(0);
  });

  it("conserva energía: vapor + pérdidas = combustible", () => {
    const r = computeSteamPower(mass, { ...base, basis: "milledge", burnFraction: 0.2 });
    expect(r.steamMJ).toBeLessThanOrEqual(r.boilerFuelMJ);
    expect(r.electricityKWh * 3.6 + r.usefulHeatMJ).toBeLessThanOrEqual(r.steamMJ + 1e-9);
  });

  it("caudal cero no rompe nada", () => {
    const r = computeSteamPower(computeMassBalance(0, 0.82, 0.6, 0.2), { ...base, basis: "milledge", dryingHeatDemandMJ: 0 });
    expect(r.electricityKWh).toBe(0);
    expect(Number.isFinite(r.dryingHeatCoverage)).toBe(true);
  });
});

describe("scenarioId", () => {
  it("nombra versión, base, temperatura y fracción quemada", () => {
    expect(scenarioId("adr", 0.25, 500)).toBe("sim-v1.1/ADR/T500/Q25");
  });
});
