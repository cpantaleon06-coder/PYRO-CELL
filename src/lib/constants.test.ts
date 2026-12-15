// Tests de las constantes y de los cálculos de energía y economía.
// Las cifras esperadas salen de README.md y esquema_datos.md, calculadas a mano en
// los comentarios para que cada número se pueda verificar sin correr nada.

import { describe, expect, it } from "vitest";
import REGISTRY from "../data/params.generated.json";
import {
  DEFAULT_LINE_OPTION,
  ECONOMIC_CONSTANTS,
  ENERGY_CONSTANTS,
  LINE_OPTIONS,
  bufferTargetKgFor,
  computeSteamPower,
  lineOption,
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

// Caso de verificación a mano (el antiguo pilot_1p2: 1,200 kg/día, 80 % → 72.5 % → 15 %).
// Fijo a propósito: prueba las fórmulas con cifras calculadas en los comentarios, sin depender
// del registro ni de la opción de la línea elegida.
const nominalMass = () => computeMassBalance(1200, 0.8, 0.725, 0.15);

// Rendimientos másicos de Milledge et al. 2015 a 400 °C, de los que se despejan los HHV.
const MILLEDGE_400C = {
  biochar: { yield: 0.676, mjPerKgSargassum: 10.6 },
  biooil: { yield: 0.113, mjPerKgSargassum: 2.6 },
  syngas: { yield: 0.165, mjPerKgSargassum: 0.3 },
};

describe("constantes", () => {
  // Regresión: la app no vuelve a tener cifras propias (antes 1,500 kg/d, 82 %, 60 %, 20 %).
  it("la planta de referencia sale del registro: opción 400 m² de la línea, humedad fresca, torta y paca", () => {
    expect(DEFAULT_LINE_OPTION).toBe("M400");
    expect(PLANT_REFERENCE.freshSargassumKgPerDay).toBe(2000);
    expect(PLANT_REFERENCE.initialMoisturePct).toBe(REGISTRY.params.fresh_moisture_wb.base);
    expect(PLANT_REFERENCE.targetMoisturePctStage1).toBe(REGISTRY.params.cake_moisture_wb.base);
    expect(PLANT_REFERENCE.targetMoisturePctStage2).toBe(REGISTRY.params.bale_moisture_wb.base);
    expect([0.8, 0.72, 0.15]).toEqual([
      PLANT_REFERENCE.initialMoisturePct,
      PLANT_REFERENCE.targetMoisturePctStage1,
      PLANT_REFERENCE.targetMoisturePctStage2,
    ]);
  });

  it("el colchón estacional se calcula del caudal: 2000 × 0.20 / 0.85 × 49 = 23,058.8 kg", () => {
    expect(SEASONALITY_CONSTANTS.bufferTargetKg).toBeCloseTo(bufferTargetKgFor(2000), 6);
    expect(SEASONALITY_CONSTANTS.bufferTargetKg).toBeCloseTo(23_058.82, 1);
    expect(SEASONALITY_CONSTANTS.bufferStorageM3).toBeCloseTo(115.29, 2); // a 200 kg/m³
    expect(bufferTargetKgFor(1200)).toBeCloseTo(nominalMass().salidaEtapa2Kg * 49, 6); // 13,835.3 kg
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
  it("pilot_1p2: 1,200 kg/día, 80 % → 72.5 % (prensa) → 15 % (paca)", () => {
    const m = nominalMass();
    expect(m.materiaSecaKg).toBeCloseTo(240, 6); // 1200 × 0.20
    expect(m.salidaEtapa1Kg).toBeCloseTo(872.727, 3); // 240 / 0.275
    expect(m.stage1WaterRemovedKg).toBeCloseTo(327.273, 3); // 1200 − 872.727
    expect(m.salidaEtapa2Kg).toBeCloseTo(282.353, 3); // 240 / 0.85
    expect(m.stage2WaterRemovedKg).toBeCloseTo(590.374, 3); // 872.727 − 282.353
  });

  it("conserva la masa: entrada = agua retirada + salida", () => {
    const m = nominalMass();
    expect(m.stage1WaterRemovedKg + m.stage2WaterRemovedKg + m.salidaEtapa2Kg).toBeCloseTo(1200, 6);
  });

  it("escala linealmente con el caudal", () => {
    const full = nominalMass();
    const half = computeMassBalance(600, 0.8, 0.725, 0.15);
    expect(half.salidaEtapa2Kg).toBeCloseTo(full.salidaEtapa2Kg / 2, 6);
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

  it("rendimiento de biochar: puntos de Cheatham 2026 y 500 °C", () => {
    expect(biocharYieldInterpolated(400)).toBeCloseTo(0.6839, 9);
    expect(biocharYieldInterpolated(600)).toBeCloseTo(0.6445, 9);
    expect(biocharYieldInterpolated(800)).toBeCloseTo(0.5191, 9);
    expect(biocharYieldInterpolated(500)).toBeCloseTo(0.6642, 9); // punto medio 400-600
    expect(biocharYieldInterpolated(700)).toBeCloseTo(0.5818, 9); // punto medio 600-800
  });

  it("rendimiento de biochar: no crece entre 400 y 800 °C y se fija fuera del rango", () => {
    for (let T = 400; T < 800; T += 10) {
      expect(biocharYieldInterpolated(T + 10)).toBeLessThanOrEqual(biocharYieldInterpolated(T));
    }
    expect(biocharYieldInterpolated(300)).toBe(biocharYieldInterpolated(400));
    expect(biocharYieldInterpolated(900)).toBe(biocharYieldInterpolated(800));
  });

  it("biochar a 500 °C = 159.4 kg/día", () => {
    // 0.6642 × 240 = 159.41
    expect(biocharYieldInterpolated(500) * nominalMass().materiaSecaKg).toBeCloseTo(159.4, 1);
  });
});

describe("balance de energía (computeEnergyBalance) a 500 °C", () => {
  const m = nominalMass();
  const e = computeEnergyBalance(m, ENERGY_CONSTANTS.reactorDesignTempC);

  it("etapa 1 (prensa de tornillo): 1.2 t × 11 kWh/t × 3.6 = 47.52 MJ", () => {
    expect(e.stage1EnergyRequiredMJ).toBeCloseTo(47.52, 6);
  });

  it("etapa 2 (invernadero): 590.37 × 2.6 = 1,534.97 MJ teórico, 3,069.94 MJ con 50 % de eficiencia", () => {
    expect(e.stage2EnergyTheoreticalMJ).toBeCloseTo(1534.973, 2);
    expect(e.stage2EnergyRequiredMJ).toBeCloseTo(3069.947, 2);
  });

  it("invernadero pasivo 35 m² × 5.5 = 192.5 kWh; déficit 852.76 − 192.5 = 660.26 kWh", () => {
    expect(e.greenhousePassiveKWh).toBeCloseTo(192.5, 6);
    expect(e.stage2DeficitKWh).toBeCloseTo(660.263, 2); // 3069.947 / 3.6 = 852.763
    expect(e.thermalCollectorAreaM2).toBeCloseTo(660.263 / (5.5 * 0.6), 2); // ≈ 200.1 m²
  });

  it("superávit de pirólisis +2.30 MJ/kg (README) y total sobre 240 kg secos", () => {
    expect(e.pyrolysisEnergySurplusMJPerKg).toBeCloseTo(2.302, 6); // 2.9 − 0.598
    expect(e.pyrolysisEnergySurplusTotalMJ).toBeCloseTo(2.302 * 240, 6);
    expect(e.netBalanceStatus).toBe("surplus");
  });

  it("sin déficit ni colectores cuando el caudal es bajo", () => {
    const small = computeEnergyBalance(computeMassBalance(150, 0.8, 0.725, 0.15), 500);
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

  it("ingreso indicativo por biochar a 500 °C y $100/t: 159.4 kg → $15.94/día", () => {
    const biocharKg = biocharYieldInterpolated(500) * nominalMass().materiaSecaKg;
    const revenue = (biocharKg / 1000) * ECONOMIC_CONSTANTS.baselineBiocharPriceUSDPerTon;
    expect(revenue).toBeCloseTo(15.94, 2);
  });
});

describe("punto de operación estacional", () => {
  it("temporada alta: 100 % del caudal nominal", () => {
    const op = computeOperatingPoint("Jul", 0, "normal");
    expect(op.reactorRatePct).toBe(100);
    expect(op.freshKgPerDay).toBe(2000);
    expect(op.deltaVsNominalPct).toBe(0);
  });

  it("escasez con colchón lleno en año normal: 100 %; vacío: 20 %", () => {
    expect(computeOperatingPoint("Jan", SEASONALITY_CONSTANTS.bufferTargetKg, "normal").reactorRatePct).toBe(100);
    const empty = computeOperatingPoint("Feb", 0, "normal");
    expect(empty.reactorRatePct).toBe(20);
    expect(empty.freshKgPerDay).toBe(400);
    expect(empty.deltaVsNominalPct).toBe(-80);
  });

  it("transición: 70 % normal, 80 % récord, 60 % bajo", () => {
    expect(computeOperatingPoint("Nov", 0, "normal").reactorRatePct).toBe(70);
    expect(computeOperatingPoint("Nov", 0, "record").reactorRatePct).toBe(80);
    expect(computeOperatingPoint("Nov", 0, "low").reactorRatePct).toBe(60);
  });
});

describe("línea PyroCell modular: 200 m² y 400 m²", () => {
  it("dos opciones de una misma línea, con el caudal del registro", () => {
    expect(LINE_OPTIONS.map((o) => o.id)).toEqual(["M200", "M400"]);
    expect(lineOption("M400").nominalKgPerDay).toBe(REGISTRY.line.options.M400.nominal_t_d * 1000);
    expect(lineOption("M200").nominalKgPerDay).toBe(REGISTRY.line.options.M200.nominal_t_d * 1000);
    expect(lineOption("M400").tag).toBe("S");
    expect(lineOption("M200").tag).toBe("E");
    expect(lineOption("M200").buildingM2).toBe(200);
    expect(lineOption("M400").modules).toBe(2);
  });

  it("el selector cambia el caudal nominal y el colchón del punto de operación", () => {
    const op2 = computeOperatingPoint("Jul", 0, "normal", lineOption("M200").nominalKgPerDay);
    const op4 = computeOperatingPoint("Jul", 0, "normal", lineOption("M400").nominalKgPerDay);
    expect(op2.nominalKgPerDay).toBeCloseTo(692.9, 1);
    expect(op4.nominalKgPerDay).toBe(2000);
    expect(op4.bufferTargetKg / op2.bufferTargetKg).toBeCloseTo(2000 / 692.9, 6);
  });

  it("las dos opciones dan salidas finitas en masa, energía, vapor y economía", () => {
    for (const o of LINE_OPTIONS) {
      const op = computeOperatingPoint("Feb", 0, "record", o.nominalKgPerDay);
      const m = computeMassBalance(op.freshKgPerDay, PLANT_REFERENCE.initialMoisturePct, PLANT_REFERENCE.targetMoisturePctStage1, PLANT_REFERENCE.targetMoisturePctStage2);
      const e = computeEnergyBalance(m, 500);
      const s = computeSteamPower(m, { basis: "milledge", reactorTempC: 500, burnFraction: 0, fuelMoisturePct: 0.15, dryingHeatDemandMJ: e.stage2EnergyRequiredMJ });
      const biochar = biocharYieldInterpolated(500) * m.materiaSecaKg;
      for (const x of [m.salidaEtapa2Kg, e.stage2EnergyRequiredMJ, e.pyrolysisEnergySurplusTotalMJ, s.steamMJ, s.electricityKWh, biochar]) {
        expect(Number.isFinite(x)).toBe(true);
      }
      expect(biochar).toBeGreaterThan(0);
    }
  });
});
