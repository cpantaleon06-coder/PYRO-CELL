// Tests de las constantes y de los cálculos de energía y economía.
// Las cifras esperadas salen de README.md y esquema_datos.md, calculadas a mano en
// los comentarios para que cada número se pueda verificar sin correr nada.

import { describe, expect, it } from "vitest";
import REGISTRY from "../data/params.generated.json";
import RESULTS from "../data/results.generated.json";
import CONSTANTS_SRC from "./constants.ts?raw";
import {
  DEFAULT_LINE_OPTION,
  ECONOMIC_CONSTANTS,
  LINE_OPTIONS,
  PLANT_REFERENCE,
  SEASONALITY_CONSTANTS,
  breakevenPrice,
  bufferTargetKgFor,
  computeOperatingPoint,
  isBreakevenExtrapolated,
  lineOption,
} from "./constants";
import { fmtRange, modelCase, range, ROUTES } from "./results";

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

  it("el colchón estacional = 49 días de pacas del modelo: 2000 kg/día → 417.0 kg de paca → 20,431 kg", () => {
    const bale = RESULTS.cases.M400_B.runs.low.bale_kg;
    expect(SEASONALITY_CONSTANTS.bufferTargetKg).toBeCloseTo(49 * bale, 6);
    expect(SEASONALITY_CONSTANTS.bufferTargetKg).toBeCloseTo(20_430.8, 0);
    expect(bufferTargetKgFor(1000)).toBeCloseTo(SEASONALITY_CONSTANTS.bufferTargetKg / 2, 6);
  });

  it("las constantes económicas coinciden con Cheatham et al. 2026", () => {
    expect(ECONOMIC_CONSTANTS.capitalCostUSD).toBe(250_015);
    expect(ECONOMIC_CONSTANTS.npv12yrUSD).toBe(9_620_000);
    expect(ECONOMIC_CONSTANTS.breakevenYear).toBe(5);
    expect(ECONOMIC_CONSTANTS.baselineBiocharPriceUSDPerTon).toBe(100);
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
    expect(op2.nominalKgPerDay).toBeCloseTo(763.6, 1);
    expect(op4.nominalKgPerDay).toBe(2000);
    expect(op4.bufferTargetKg / op2.bufferTargetKg).toBeCloseTo(2000 / 763.6, 6);
  });

  it("las dos opciones y las dos rutas tienen resultados finitos del modelo", () => {
    for (const o of LINE_OPTIONS) {
      for (const r of ROUTES) {
        const c = modelCase(o.id, r);
        if (r === "B") expect(c.fresh_t_d * 1000).toBeCloseTo(o.nominalKgPerDay, 6);
        for (const run of [c.runs.low, c.runs.high]) {
          for (const v of [run.biochar_kg, run.external_fuel_MJ, run.self_sufficiency, run.bale_kg, run.As_mgkg.biochar]) {
            expect(Number.isFinite(v)).toBe(true);
          }
        }
      }
    }
  });
});

describe("resultados del modelo (results.generated.json)", () => {
  it("400 m² ruta B: biochar 43.3–79.3 kg/día, sin alginato en la ruta T", () => {
    const b = range(modelCase("M400", "B"), (r) => r.biochar_kg);
    expect(b.lo).toBeCloseTo(43.28, 1);
    expect(b.hi).toBeCloseTo(79.34, 1);
    expect(range(modelCase("M400", "T"), (r) => r.alginate_kg).hi).toBe(0);
    expect(modelCase("M400", "T").runs.mode?.biochar_kg).toBeCloseTo(184.29, 1);
  });

  it("escala masas con el caudal del mes pero no las razones", () => {
    const c = modelCase("M400", "B");
    expect(range(c, (r) => r.biochar_kg, 1000).lo).toBeCloseTo(range(c, (r) => r.biochar_kg).lo / 2, 6);
    expect(range(c, (r) => r.self_sufficiency, 1000, true).lo).toBe(range(c, (r) => r.self_sufficiency).lo);
  });

  it("fmtRange junta extremos iguales", () => {
    const n = (v: number, d = 0) => v.toFixed(d);
    expect(fmtRange({ lo: 1.04, hi: 1.01 }, n, 1)).toBe("1.0");
    expect(fmtRange({ lo: 47.7, hi: 87.4 }, n)).toBe("48–87");
  });

  it("los resultados son del mismo registro que los parámetros", () => {
    expect(RESULTS.registry_git).toBe(REGISTRY.registry_git);
    expect(DEFAULT_LINE_OPTION).toBe("M400");
  });
});

// Conciliación §7.3 regla 1: ninguna cifra de proceso vive en constants.ts; PLANT_REFERENCE
// solo lee el registro (params.generated.json).
describe("cero literales de proceso", () => {
  it("PLANT_REFERENCE no tiene literales numéricos", () => {
    const src = CONSTANTS_SRC;
    const block = src.slice(src.indexOf("export const PLANT_REFERENCE = {"));
    const body = block.slice(0, block.indexOf("} as const;")).replace(/\/\/.*$/gm, "");
    expect(body.match(/[:=]\s*-?\d[\d_.]*/g)).toBeNull();
  });
});
