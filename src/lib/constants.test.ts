// Tests de las constantes y de los cálculos de energía y economía.
// Las cifras esperadas salen de README.md y esquema_datos.md, calculadas a mano en
// los comentarios para que cada número se pueda verificar sin correr nada.

import { describe, expect, it } from "vitest";
import {
  ECONOMIC_CONSTANTS,
  ENERGY_CONSTANTS,
  HHV_DERIVED,
  PLANT_REFERENCE,
  SEASONALITY_CONSTANTS,
  biocharYieldInterpolated,
  breakevenPrice,
  computeEnergyBalance,
  computeMassBalance,
  computeOperatingPoint,
  isBreakevenExtrapolated,
  pyrolysisHeatAtDesignTemp,
} from "./constants";

const nominalMass = () =>
  computeMassBalance(
    PLANT_REFERENCE.freshSargassumKgPerDay,
    PLANT_REFERENCE.initialMoisturePct,
    PLANT_REFERENCE.targetMoisturePctStage1,
    PLANT_REFERENCE.targetMoisturePctStage2
  );

// Rendimientos másicos de Milledge et al. 2015 a 400 °C, de los que se despejan los HHV.
const MILLEDGE_400C = {
  biochar: { yield: 0.676, mjPerKgSargassum: 10.6 },
  biooil: { yield: 0.113, mjPerKgSargassum: 2.6 },
  syngas: { yield: 0.165, mjPerKgSargassum: 0.3 },
};

describe("constantes", () => {
  it("la planta de referencia usa 82 % de humedad inicial (no 80 %)", () => {
    expect(PLANT_REFERENCE.initialMoisturePct).toBe(0.82);
    expect(PLANT_REFERENCE.freshSargassumKgPerDay).toBe(1500);
    expect(PLANT_REFERENCE.targetMoisturePctStage1).toBe(0.6);
    expect(PLANT_REFERENCE.targetMoisturePctStage2).toBe(0.2);
  });

  it("el colchón estacional usa la base corregida de 337.5 kg/día × 49 días", () => {
    // 337.5 × 49 = 16,537.5 kg. Con la base vieja de 80 % daba 18,375 kg.
    expect(SEASONALITY_CONSTANTS.bufferTargetKg).toBeCloseTo(337.5 * SEASONALITY_CONSTANTS.bufferTargetDays, 6);
    expect(SEASONALITY_CONSTANTS.bufferTargetKg).not.toBe(18_375);
  });

  it("los HHV derivados reproducen las cifras de Milledge a 400 °C (rendimiento × HHV)", () => {
    expect(MILLEDGE_400C.biochar.yield * HHV_DERIVED.biocharHHVMJPerKg).toBeCloseTo(10.6, 2);
    expect(MILLEDGE_400C.biooil.yield * HHV_DERIVED.biooilHHVMJPerKg).toBeCloseTo(2.6, 2);
    expect(MILLEDGE_400C.syngas.yield * HHV_DERIVED.syngasHHVMJPerKg).toBeCloseTo(0.3, 2);
  });

  it("las constantes económicas coinciden con Cheatham et al. 2026", () => {
    expect(ECONOMIC_CONSTANTS.capitalCostUSD).toBe(250_015);
    expect(ECONOMIC_CONSTANTS.npv12yrUSD).toBe(9_620_000);
    expect(ECONOMIC_CONSTANTS.breakevenYear).toBe(5);
    expect(ECONOMIC_CONSTANTS.baselineBiocharPriceUSDPerTon).toBe(100);
  });
});

describe("balance de masa (computeMassBalance)", () => {
  it("reproduce las cifras del README a 1,500 kg/día y 82 % de humedad", () => {
    const m = nominalMass();
    expect(m.materiaSecaKg).toBeCloseTo(270, 6); // 1500 × 0.18
    expect(m.salidaEtapa1Kg).toBeCloseTo(675, 6); // 270 / 0.40
    expect(m.stage1WaterRemovedKg).toBeCloseTo(825, 6); // 1500 − 675
    expect(m.salidaEtapa2Kg).toBeCloseTo(337.5, 6); // 270 / 0.80
    expect(m.stage2WaterRemovedKg).toBeCloseTo(337.5, 6); // 675 − 337.5
  });

  it("conserva la masa: entrada = agua retirada + salida", () => {
    const m = nominalMass();
    expect(m.stage1WaterRemovedKg + m.stage2WaterRemovedKg + m.salidaEtapa2Kg).toBeCloseTo(1500, 6);
  });

  it("escala linealmente con el caudal", () => {
    const full = nominalMass();
    const half = computeMassBalance(750, 0.82, 0.6, 0.2);
    expect(half.salidaEtapa2Kg).toBeCloseTo(full.salidaEtapa2Kg / 2, 6);
  });

  // Bug histórico 2: humedad 80 % en vez de 82 %.
  it("regresión: con 80 % de humedad las cifras cambian (detecta la base equivocada)", () => {
    const wrong = computeMassBalance(1500, 0.8, 0.6, 0.2);
    expect(wrong.materiaSecaKg).toBeCloseTo(300, 6);
    expect(wrong.salidaEtapa2Kg).toBeCloseTo(375, 6); // 375 × 49 = 18,375 kg (colchón viejo)
    expect(wrong.salidaEtapa2Kg * SEASONALITY_CONSTANTS.bufferTargetDays).toBeCloseTo(18_375, 6);
    expect(nominalMass().salidaEtapa2Kg).not.toBeCloseTo(wrong.salidaEtapa2Kg, 1);
  });
});

describe("pirólisis y temperatura", () => {
  it("a 400 °C desde 20 °C reproduce ~0.5 MJ/kg de Milledge", () => {
    // 1.3 kJ/kg·K × 380 K / 1000 = 0.494 MJ/kg
    expect(pyrolysisHeatAtDesignTemp(400, ENERGY_CONSTANTS.ambientTempC)).toBeCloseTo(0.494, 6);
    expect(pyrolysisHeatAtDesignTemp(400, 20)).toBeCloseTo(ENERGY_CONSTANTS.pyrolysisHeatPerKgDry400C, 1);
  });

  it("por defecto usa 500 °C y 40 °C de precalentado: 0.598 MJ/kg", () => {
    // 1.3 × (500 − 40) / 1000 = 0.598
    expect(pyrolysisHeatAtDesignTemp()).toBeCloseTo(0.598, 6);
  });

  // Bug histórico 3: el calor de pirólisis estaba fijo a 400 °C sin importar la temperatura.
  it("regresión: el calor de pirólisis depende de la temperatura del reactor", () => {
    const q400 = pyrolysisHeatAtDesignTemp(400);
    const q500 = pyrolysisHeatAtDesignTemp(500);
    const q600 = pyrolysisHeatAtDesignTemp(600);
    expect(q500).toBeGreaterThan(q400);
    expect(q600).toBeGreaterThan(q500);
    expect(q600 - q400).toBeCloseTo((1.3 * 200) / 1000, 6);
  });

  it("regresión: computeEnergyBalance usa la temperatura que recibe", () => {
    const m = nominalMass();
    const e400 = computeEnergyBalance(m, 400);
    const e600 = computeEnergyBalance(m, 600);
    expect(e400.pyrolysisHeatRequiredMJPerKg).toBeCloseTo(pyrolysisHeatAtDesignTemp(400), 9);
    expect(e600.pyrolysisHeatRequiredMJPerKg).toBeCloseTo(pyrolysisHeatAtDesignTemp(600), 9);
    expect(e600.pyrolysisEnergySurplusMJPerKg).toBeLessThan(e400.pyrolysisEnergySurplusMJPerKg);
  });

  it("rendimiento de biochar: puntos medidos y 500 °C", () => {
    expect(biocharYieldInterpolated(400)).toBeCloseTo(0.676, 9); // Milledge
    expect(biocharYieldInterpolated(600)).toBeCloseTo(0.5191, 9); // Cheatham
    expect(biocharYieldInterpolated(500)).toBeCloseTo(0.59755, 9); // punto medio
  });

  it("biochar a 500 °C = 161.3 kg/día (README)", () => {
    // 0.59755 × 270 = 161.34
    expect(biocharYieldInterpolated(500) * nominalMass().materiaSecaKg).toBeCloseTo(161.3, 1);
  });
});

describe("balance de energía (computeEnergyBalance) a 500 °C", () => {
  const m = nominalMass();
  const e = computeEnergyBalance(m, ENERGY_CONSTANTS.reactorDesignTempC);

  it("etapa 1 (centrífuga): 825 kg × 0.2 MJ/kg = 165 MJ", () => {
    expect(e.stage1EnergyRequiredMJ).toBeCloseTo(165, 6);
  });

  it("etapa 2 (invernadero): 337.5 × 2.6 = 877.5 MJ teórico, 1,755 MJ con 50 % de eficiencia", () => {
    expect(e.stage2EnergyTheoreticalMJ).toBeCloseTo(877.5, 6);
    expect(e.stage2EnergyRequiredMJ).toBeCloseTo(1755, 6);
  });

  it("invernadero pasivo 35 m² × 5.5 = 192.5 kWh; déficit 487.5 − 192.5 = 295 kWh", () => {
    expect(e.greenhousePassiveKWh).toBeCloseTo(192.5, 6);
    expect(e.stage2DeficitKWh).toBeCloseTo(295, 6); // 1755 / 3.6 = 487.5
    expect(e.thermalCollectorAreaM2).toBeCloseTo(295 / (5.5 * 0.6), 6); // ≈ 89.4 m²
  });

  it("superávit de pirólisis +2.30 MJ/kg (README) y total sobre 270 kg secos", () => {
    expect(e.pyrolysisEnergySurplusMJPerKg).toBeCloseTo(2.302, 6); // 2.9 − 0.598
    expect(e.pyrolysisEnergySurplusTotalMJ).toBeCloseTo(2.302 * 270, 6);
    expect(e.netBalanceStatus).toBe("surplus");
  });

  it("sin déficit ni colectores cuando el caudal es bajo", () => {
    const small = computeEnergyBalance(computeMassBalance(150, 0.82, 0.6, 0.2), 500);
    expect(small.stage2DeficitKWh).toBe(0);
    expect(small.thermalCollectorAreaM2).toBe(0);
  });

  // Bug histórico 1: HHV del syngas (por kg de syngas) multiplicado por toda la masa seca,
  // sin aplicar antes el rendimiento másico. Inflaba la energía del syngas ~6 veces.
  it("regresión: energía del syngas = masa seca × rendimiento × HHV (no × HHV directo)", () => {
    const dry = m.materiaSecaKg;
    const correct = dry * MILLEDGE_400C.syngas.yield * HHV_DERIVED.syngasHHVMJPerKg; // ≈ 81 MJ
    const buggy = dry * HHV_DERIVED.syngasHHVMJPerKg; // ≈ 491 MJ
    expect(correct).toBeCloseTo(dry * MILLEDGE_400C.syngas.mjPerKgSargassum, 0);
    expect(buggy / correct).toBeCloseTo(1 / MILLEDGE_400C.syngas.yield, 6); // ≈ 6.06
    expect(buggy / correct).toBeGreaterThan(6);
  });

  it("regresión: el superávit por kg no supera la energía de syngas+biocrudo medida", () => {
    // Si se volviera a usar un HHV por kg de producto en lugar del rendimiento por kg de
    // sargazo, el superávit saltaría muy por encima de 2.9 MJ/kg.
    expect(e.pyrolysisEnergySurplusMJPerKg).toBeLessThanOrEqual(ENERGY_CONSTANTS.syngasBiocrudeYield);
  });
});

describe("modelo económico", () => {
  it("el ajuste cuadrático pasa por los escenarios de Cheatham et al. 2026 dentro del dominio", () => {
    // (-25, 17.20) queda por debajo del vértice y por tanto se recorta; los otros dos
    // escenarios sí caen dentro del dominio no decreciente.
    expect(breakevenPrice(2)).toBeCloseTo(99.82, 1);
    expect(breakevenPrice(25)).toBeCloseTo(343.68, 1);
  });

  // La parábola tiene su mínimo en x = −b/(2a) = −6.5296 / 0.301706 ≈ −21.64. Por debajo
  // de ese punto el precio volvería a subir al bajar el coste (sin sentido económico), así
  // que breakevenPrice recorta x al vértice.
  it("el valor en el vértice es el mínimo del rango", () => {
    const vertex = -6.5296 / (2 * 0.150853);
    expect(vertex).toBeCloseTo(-21.64, 2);
    expect(breakevenPrice(vertex)).toBeCloseTo(15.5, 1);
    // Cualquier coste menor que el vértice se recorta a su valor.
    expect(breakevenPrice(-25)).toBeCloseTo(breakevenPrice(vertex), 10);
    expect(breakevenPrice(-100)).toBeCloseTo(breakevenPrice(vertex), 10);
  });

  it("el precio de equilibrio es no decreciente en todo [-25, 25]", () => {
    let prev = breakevenPrice(-25);
    for (let x = -24; x <= 25; x++) {
      const cur = breakevenPrice(x);
      expect(cur).toBeGreaterThanOrEqual(prev);
      prev = cur;
    }
  });

  it("fuera de [vértice, 25] recorta el valor y lo marca como extrapolado", () => {
    const vertex = -6.5296 / (2 * 0.150853);
    expect(breakevenPrice(100)).toBe(breakevenPrice(25));
    expect(breakevenPrice(-100)).toBe(breakevenPrice(vertex));
    expect(isBreakevenExtrapolated(25)).toBe(false);
    expect(isBreakevenExtrapolated(vertex)).toBe(false);
    expect(isBreakevenExtrapolated(-21)).toBe(false);
    expect(isBreakevenExtrapolated(25.1)).toBe(true);
    expect(isBreakevenExtrapolated(vertex - 0.01)).toBe(true);
    expect(isBreakevenExtrapolated(-25)).toBe(true);
  });

  it("ingreso indicativo por biochar a 500 °C y $100/t: 161.3 kg → $16.13/día", () => {
    const biocharKg = biocharYieldInterpolated(500) * nominalMass().materiaSecaKg;
    const revenue = (biocharKg / 1000) * ECONOMIC_CONSTANTS.baselineBiocharPriceUSDPerTon;
    expect(revenue).toBeCloseTo(16.13, 2);
  });
});

describe("punto de operación estacional", () => {
  it("temporada alta: 100 % del caudal nominal", () => {
    const op = computeOperatingPoint("Jul", 0, "normal");
    expect(op.reactorRatePct).toBe(100);
    expect(op.freshKgPerDay).toBe(1500);
    expect(op.deltaVsNominalPct).toBe(0);
  });

  it("escasez con colchón lleno en año normal: 100 %; vacío: 20 %", () => {
    expect(computeOperatingPoint("Jan", SEASONALITY_CONSTANTS.bufferTargetKg, "normal").reactorRatePct).toBe(100);
    const empty = computeOperatingPoint("Feb", 0, "normal");
    expect(empty.reactorRatePct).toBe(20);
    expect(empty.freshKgPerDay).toBe(300);
    expect(empty.deltaVsNominalPct).toBe(-80);
  });

  it("transición: 70 % normal, 80 % récord, 60 % bajo", () => {
    expect(computeOperatingPoint("Nov", 0, "normal").reactorRatePct).toBe(70);
    expect(computeOperatingPoint("Nov", 0, "record").reactorRatePct).toBe(80);
    expect(computeOperatingPoint("Nov", 0, "low").reactorRatePct).toBe(60);
  });
});
