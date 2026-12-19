// Constantes y fórmulas del pipeline de valorización de sargazo.
// Puerto directo de /esquema_datos.md, verificado con Python durante la investigación.
// Cada constante trae su fuente en el comentario. Las marcadas "decisión propia" o
// "estimación propia" no están tomadas de ningún estudio citado: son elecciones de
// diseño del proyecto y deben presentarse como tales.

import type { Lang } from "./lang";
import REGISTRY from "../data/params.generated.json";
import RESULTS from "../data/results.generated.json";
import {
  MONTHLY_REFERENCE_DETECTION,
  WET_TONNES_PER_KM2_DETECTED,
  type MonthlyDetection,
} from "../data/sargassumReference";

// Referencia externa, no resultado de esta planta: cifras del estudio de Cheatham et al. 2026
// (otra planta, otra escala). La UI las muestra rotuladas como tales.
export const ECONOMIC_CONSTANTS = {
  // Cheatham et al. 2026, DOI 10.3390/pr14152403
  capitalCostUSD: 250_015,
  annualManufacturingCostUSD: 4_830_000,
  npv12yrUSD: 9_620_000,
  breakevenYear: 5,
  baselineAcquisitionCostPerTon: 2,
  baselineBiocharPriceUSDPerTon: 100,
} as const;

// ---------- Planta de referencia ----------
// Punto de operación único que comparten los módulos energético y económico. Las cifras
// salen del registro del modelo Python (pyrocell/params/registry.yaml) vía
// src/data/params.generated.json, que genera pyrocell/scripts/export_app_params.py.
// No se editan aquí: se cambian en el registro y se vuelve a exportar.
export type SourceTag = "V" | "E" | "S" | "P";

// ---------- Línea PyroCell modular (dos opciones de una misma línea) ----------
// Mismo proceso y misma maquinaria (2.0 t/d, S); cambia el edificio: 200 m² = módulo 1,
// 400 m² = módulo 1 + módulo 2 de secado. El caudal nominal de cada opción lo calcula
// pyrocell/src/pyrocell/line.py con el área de secado del CAD y la tasa del registro.
export type LineOptionId = keyof typeof REGISTRY.line.options;
export interface LineOption {
  id: LineOptionId;
  buildingM2: number;
  modules: number;
  nominalKgPerDay: number;
  tag: SourceTag; // 400 m²: S (decisión 2.0 t/d); 200 m²: E (capacidad calculada)
  dryingCapTd: { base: number; sens: number }; // a 3 y 5 kg/m²/día
}
export const LINE_NAME = REGISTRY.line.name;
export const LINE_OPTIONS: LineOption[] = (Object.keys(REGISTRY.line.options) as LineOptionId[]).map((id) => {
  const o = REGISTRY.line.options[id];
  return {
    id,
    buildingM2: o.building_m2,
    modules: o.modules,
    nominalKgPerDay: o.nominal_t_d * 1000,
    tag: o.nominal_tag as SourceTag,
    dryingCapTd: { base: o.drying_cap_t_d["3"], sens: o.drying_cap_t_d["5"] },
  };
});
export const DEFAULT_LINE_OPTION = REGISTRY.line.default_option as LineOptionId;
export const lineOption = (id: LineOptionId): LineOption => LINE_OPTIONS.find((o) => o.id === id)!;

export const PLANT_REFERENCE = {
  freshSargassumKgPerDay: lineOption(DEFAULT_LINE_OPTION).nominalKgPerDay, // opción por defecto de la línea (400 m², 2.0 t/día)
  initialMoisturePct: REGISTRY.params.fresh_moisture_wb.base, // fresh_moisture_wb (S)
  targetMoisturePctStage1: REGISTRY.params.cake_moisture_wb.base, // torta de la prensa de tornillo (V, débil)
  targetMoisturePctStage2: REGISTRY.params.bale_moisture_wb.base, // paca tras el secado (S)
} as const;

/** Etiqueta V/E/S/P de cada cifra de PLANT_REFERENCE (el caudal es una elección de escenario: S). */
export const PLANT_REFERENCE_TAGS: Record<keyof typeof PLANT_REFERENCE, SourceTag> = {
  freshSargassumKgPerDay: lineOption(DEFAULT_LINE_OPTION).tag,
  initialMoisturePct: REGISTRY.params.fresh_moisture_wb.tag as SourceTag,
  targetMoisturePctStage1: REGISTRY.params.cake_moisture_wb.tag as SourceTag,
  targetMoisturePctStage2: REGISTRY.params.bale_moisture_wb.tag as SourceTag,
};

// Densidad aparente del material acondicionado en el colchón, implícita en la cifra
// anterior (16,537.5 kg en 82.7 m³ = 200 kg/m³). Supuesto heredado, no citado.
const BUFFER_BULK_DENSITY_KG_M3 = 200;
const BUFFER_TARGET_DAYS = 49;
// Colchón = días de escasez × pacas que salen del secado S a caudal nominal. Las pacas por kg
// fresco salen del modelo (las mismas en las dos rutas y en los dos extremos de rendimiento):
//   400 m² (2,000 kg/día): 449.0 kg/día de paca → × 49 = 22,000 kg → / 200 = 110.0 m³
const BALE_PER_KG_FRESH = RESULTS.cases.M400_B.runs.low.bale_kg / (RESULTS.cases.M400_B.fresh_t_d * 1000);
export const bufferTargetKgFor = (freshKgPerDay: number) => BUFFER_TARGET_DAYS * freshKgPerDay * BALE_PER_KG_FRESH;
const BUFFER_TARGET_KG = bufferTargetKgFor(PLANT_REFERENCE.freshSargassumKgPerDay);

export const SEASONALITY_CONSTANTS = {
  highSeasonMonths: ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"] as const,
  transitionMonths: ["Nov", "Dec", "Mar"] as const,
  coreScarcityMonths: ["Jan", "Feb"] as const,
  // Resolución oficial de estacionalidad (sección 14 del research doc)
  bufferTargetDays: BUFFER_TARGET_DAYS,
  bufferTargetKg: BUFFER_TARGET_KG,
  bufferStorageM3: BUFFER_TARGET_KG / BUFFER_BULK_DENSITY_KG_M3,
  bufferMoistureTargetPct: 10, // base seca, umbral de estabilidad (isotermas de sorción)
} as const;

/** Decimales para mostrar un porcentaje (0-100): 0 si es entero (15 %), 1 si no (72.5 %). */
export const pctDigits = (pct: number) => (Math.round(pct * 10) % 10 === 0 ? 0 : 1);

// La física de planta (balance de masa, secado, pirólisis, energía, vapor) ya no vive aquí: la app
// lee los resultados del modelo Python (src/lib/results.ts, results.generated.json).

// ---------- Módulo económico ----------

/** Ajuste cuadrático propio a los 3 escenarios de Cheatham et al. 2026:
 *  (-25, 17.20), (2, 99.82), (25, 343.68). No es la fórmula real del paper.
 *  Es una parábola con vértice en x = −b/(2a) ≈ −21.64: por debajo de ese punto el
 *  precio volvería a subir al bajar el coste, lo que no tiene sentido económico. Por
 *  eso el recorte inferior es el vértice, no −25: así el precio es no decreciente en
 *  el coste. Fuera de x ∈ [vértice, 25] se recorta (clamp) y se marca como
 *  extrapolación en la UI (ver isBreakevenExtrapolated). */
const BREAKEVEN_QUADRATIC = { a: 0.150853, b: 6.5296, c: 86.1574 } as const;

/** Coste de adquisición en el vértice de la parábola; extremo inferior del dominio
 *  donde breakevenPrice es no decreciente. -b/(2a) ≈ -21.64 USD/t. */
export const BREAKEVEN_VERTEX_X = -BREAKEVEN_QUADRATIC.b / (2 * BREAKEVEN_QUADRATIC.a);

export function breakevenPrice(acquisitionCostPerTon: number): number {
  const { a, b, c } = BREAKEVEN_QUADRATIC;
  const x = Math.max(BREAKEVEN_VERTEX_X, Math.min(25, acquisitionCostPerTon));
  return a * x * x + b * x + c;
}

export function isBreakevenExtrapolated(acquisitionCostPerTon: number): boolean {
  return acquisitionCostPerTon < BREAKEVEN_VERTEX_X || acquisitionCostPerTon > 25;
}

// ---------- Módulo de estacionalidad ----------

export type SupplyStatus = "alta" | "baja" | "transicion";
export type YearType = "record" | "normal" | "low";

export interface SeasonalityResult {
  supplyStatus: SupplyStatus;
  reactorRatePct: number;
}

/** Heurística de diseño propia, no validada en literatura para sargazo. */
export function getReactorStatus(
  month: string,
  bufferLevelKg: number,
  bufferTargetKg: number,
  yearType: YearType
): SeasonalityResult {
  const bufferRatio = Math.min(bufferLevelKg / bufferTargetKg, 1);
  const yearAdjustment = yearType === "record" ? 10 : yearType === "low" ? -10 : 0;

  const isTransition = (SEASONALITY_CONSTANTS.transitionMonths as readonly string[]).includes(month);
  const isCoreScarcity = (SEASONALITY_CONSTANTS.coreScarcityMonths as readonly string[]).includes(month);

  if (!isTransition && !isCoreScarcity) {
    return { supplyStatus: "alta", reactorRatePct: 100 };
  }
  if (isTransition) {
    return { supplyStatus: "transicion", reactorRatePct: Math.min(100, 70 + yearAdjustment) };
  }
  return { supplyStatus: "baja", reactorRatePct: Math.min(100, 20 + 80 * bufferRatio + yearAdjustment) };
}

// ---------- Punto de operación estacional ----------
// Aplica la heurística de estacionalidad al caudal nominal de la planta: si el reactor
// opera al X% de su ritmo, la línea procesa el X% del caudal nominal (PLANT_REFERENCE). Es la
// aplicación directa del Componente 3 de la resolución de estacionalidad (reactor a
// ritmo reducido durante la escasez, NO en pausa total), no un modelo nuevo.

export interface OperatingPoint {
  supplyStatus: SupplyStatus;
  reactorRatePct: number;
  nominalKgPerDay: number; // caudal de diseño de la opción de la línea elegida
  bufferTargetKg: number; // colchón objetivo de esa opción
  freshKgPerDay: number; // caudal real de este mes
  deltaVsNominalPct: number; // 0 en temporada alta, negativo al operar reducido
}

export function computeOperatingPoint(
  month: string,
  bufferLevelKg: number,
  yearType: YearType,
  nominalKgPerDay: number = PLANT_REFERENCE.freshSargassumKgPerDay
): OperatingPoint {
  const bufferTargetKg = bufferTargetKgFor(nominalKgPerDay);
  const { supplyStatus, reactorRatePct } = getReactorStatus(month, bufferLevelKg, bufferTargetKg, yearType);
  const freshKgPerDay = (nominalKgPerDay * reactorRatePct) / 100;
  return {
    supplyStatus,
    reactorRatePct,
    nominalKgPerDay,
    bufferTargetKg,
    freshKgPerDay,
    deltaVsNominalPct: ((freshKgPerDay - nominalKgPerDay) / nominalKgPerDay) * 100,
  };
}

export const ALL_MONTHS = [
  "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
] as const;

// ---------- Módulo de validación IA (Track 3) ----------
// Interfaces del esquema (esquema_datos.md §4). El campo `reasoning` es una extensión
// propia: el modelo razona paso a paso y devolvemos ese rastro como explicabilidad
// adicional del track. `explanation` sigue siendo el resumen en lenguaje llano.

export type Morphotype = "S_natans_I" | "S_natans_VIII" | "S_fluitans_III" | "unknown";

export interface CitizenObservationInput {
  photoDescription: string;
  estimatedTonnage: number;
  gpsLocation: { lat: number; lng: number };
  observedMorphotype?: Morphotype;
}

export interface AIValidationOutput {
  confidenceScore: number; // 0-1
  anomalyFlags: string[];
  explanation: string; // explicabilidad requerida por el track
  humanReviewRequired: boolean;
  reasoning?: string; // razonamiento paso a paso del modelo (extensión propia)
}

// Cajas delimitadoras aproximadas de las zonas de sargazo conocidas.
// Heurística de diseño propia — límites de orden geográfico, NO una capa oficial.
// Fuente de las regiones: PYRO_CELL.md (Caribe mexicano / Golfo de México; se excluye
// el Pacífico por ser otra cuenca oceánica sin sargazo pelágico del Atlántico).
export const SARGASSUM_ZONES = {
  caribeMexicano: { latMin: 17.8, latMax: 21.6, lngMin: -88.0, lngMax: -86.0 }, // costa de Quintana Roo
  golfoDeMexico: { latMin: 18.0, latMax: 30.5, lngMin: -97.5, lngMax: -88.0 },
} as const;

/** Rango plausible de tonelaje para UNA observación ciudadana puntual de playa.
 *  Heurística propia; un solo reporte difícilmente cae fuera de esta banda. */
export const PLAUSIBLE_TONNAGE_RANGE = { min: 0.01, max: 2000 } as const;

export function isWithinSargassumZone(lat: number, lng: number): boolean {
  return Object.values(SARGASSUM_ZONES).some(
    (z) => lat >= z.latMin && lat <= z.latMax && lng >= z.lngMin && lng <= z.lngMax
  );
}

/** Banderas de anomalía deterministas, calculadas sin el modelo. Sirven como red de
 *  seguridad: se pasan al modelo como pistas y se fusionan con su salida, de modo que
 *  un tonelaje absurdo o una ubicación fuera de zona siempre queden marcados. */
/** Textos de las banderas deterministas por idioma. Viven aquí (y no en los diccionarios
 *  de UI) porque las genera la función Edge, que no debe cargar esos diccionarios. */
const FLAG_TEXT: Record<
  Lang,
  { invalidTonnage: string; tonnageRange: string; invalidGps: string; outOfZone: string }
> = {
  es: {
    invalidTonnage: "Tonelaje reportado inválido (debe ser un número positivo).",
    tonnageRange: "Tonelaje ({0} t) fuera del rango plausible [{1}, {2}] t para una observación puntual.",
    invalidGps: "Coordenadas GPS inválidas o ausentes.",
    outOfZone: "Ubicación fuera de las zonas de sargazo conocidas (Caribe mexicano / Golfo de México).",
  },
  en: {
    invalidTonnage: "Invalid reported tonnage (must be a positive number).",
    tonnageRange: "Tonnage ({0} t) outside the plausible range [{1}, {2}] t for a single observation.",
    invalidGps: "Invalid or missing GPS coordinates.",
    outOfZone: "Location outside the known sargassum zones (Mexican Caribbean / Gulf of Mexico).",
  },
  fr: {
    invalidTonnage: "Tonnage déclaré invalide (doit être un nombre positif).",
    tonnageRange: "Tonnage ({0} t) hors de la plage plausible [{1}, {2}] t pour une observation ponctuelle.",
    invalidGps: "Coordonnées GPS invalides ou absentes.",
    outOfZone: "Emplacement hors des zones de sargasses connues (Caraïbes mexicaines / golfe du Mexique).",
  },
  pt: {
    invalidTonnage: "Tonelagem informada inválida (deve ser um número positivo).",
    tonnageRange: "Tonelagem ({0} t) fora da faixa plausível [{1}, {2}] t para uma observação pontual.",
    invalidGps: "Coordenadas GPS inválidas ou ausentes.",
    outOfZone: "Localização fora das zonas de sargaço conhecidas (Caribe mexicano / Golfo do México).",
  },
};

export function deterministicAnomalyFlags(input: CitizenObservationInput, lang: Lang = "es"): string[] {
  const text = FLAG_TEXT[lang];
  const flags: string[] = [];
  const { estimatedTonnage, gpsLocation } = input;

  if (!Number.isFinite(estimatedTonnage) || estimatedTonnage <= 0) {
    flags.push(text.invalidTonnage);
  } else if (estimatedTonnage < PLAUSIBLE_TONNAGE_RANGE.min || estimatedTonnage > PLAUSIBLE_TONNAGE_RANGE.max) {
    flags.push(
      text.tonnageRange
        .replace("{0}", String(estimatedTonnage))
        .replace("{1}", String(PLAUSIBLE_TONNAGE_RANGE.min))
        .replace("{2}", String(PLAUSIBLE_TONNAGE_RANGE.max))
    );
  }

  const { lat, lng } = gpsLocation ?? { lat: NaN, lng: NaN };
  if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
    flags.push(text.invalidGps);
  } else if (!isWithinSargassumZone(lat, lng)) {
    flags.push(text.outOfZone);
  }

  return flags;
}

// ---------- Corriente 02: Río-Limpieza (rio-limpieza.m) ----------
// Mismas cifras que el script de MATLAB, con el mismo grado de respaldo declarado ahí.
export const RIVER_STREAM = {
  interceptorKgPerDay: 50_000, // SPEC REAL: The Ocean Cleanup, Interceptor Original ("fully operational")
  plasticFraction: 0.7, // RESPALDADO: Benioff Ocean Science Lab (66 %) y río Krueng Aceh (77.8 %), redondeo conservador
  pyrolysisSplit: 0.5, // SUPUESTO ilustrativo: no hay caracterización del plástico recolectado
  pyrolysisOilYield: 0.65, // SUPUESTO: cifra típica de literatura, no medida en este proyecto
} as const;

export const RIVER_PLASTIC_KG_PER_DAY = RIVER_STREAM.interceptorKgPerDay * RIVER_STREAM.plasticFraction;
export const RIVER_PYRO_OIL_KG_PER_DAY =
  RIVER_PLASTIC_KG_PER_DAY * RIVER_STREAM.pyrolysisSplit * RIVER_STREAM.pyrolysisOilYield;

// ---------- Módulo de monitoreo (Track 6) ----------
// Arquitectura híbrida de dos capas (esquema_datos.md §5):
//   Capa 1 — histórico real: muestra offline de Odatis (MF-L3S-Sargassum-AFAI-OLCI),
//            ya descargada y convertida, ver src/data/sargassumReference.ts.
//   Capa 2 — proyección: modelo estacional calibrado contra ese histórico real.
//
// Nota de unidades: el satélite mide ÁREA de sargazo detectada (km²), no toneladas. La
// métrica principal es el área real; la toneladas es una conversión DERIVADA y estimada
// (ver WET_TONNES_PER_KM2_DETECTED). El esquema original (esquema_datos.md §5) hablaba de
// toneladas asumiendo una fuente que no existe como tal; aquí se conserva el tonelaje como
// estimación explícita sobre el dato real de área.

export type MonitoringDataSource = "odatis_offline_snapshot" | "seasonal_projection";
export type AlertLevel = "verde" | "amarillo" | "rojo";

export interface MonitoringInput {
  historicalBloomDataSource: MonitoringDataSource;
  alertThresholdAreaKm2: number;
}

export interface MonitoringOutput {
  currentAreaKm2: number; // medición satelital real (o proyección de la misma)
  currentEstimatedTons: number; // DERIVADO: área × WET_TONNES_PER_KM2_DETECTED (estimación)
  dataSourceUsed: "real" | "proyectado"; // cuál capa produjo el valor mostrado
  alertLevel: AlertLevel;
  daysToThreshold: number | null;
}

/** Convierte área detectada (km²) a toneladas húmedas estimadas. DERIVADO, no medido. */
export function areaToEstimatedTons(areaKm2: number): number {
  return areaKm2 * WET_TONNES_PER_KM2_DETECTED;
}

// Factor de ajuste de la proyección para año récord (2026, confirmado por USF Sargassum
// Watch System). Estimación propia, del mismo orden que el ajuste ±10% que ya usa
// getReactorStatus por yearType. No derivado de ningún estudio.
export const PROJECTION_RECORD_YEAR_FACTOR = 1.15;

// Umbrales de nivel de alerta relativos al umbral configurado. Heurística de diseño propia.
const ALERT_YELLOW_RATIO = 0.7; // amarillo a partir del 70% del umbral
const DAYS_PER_MONTH = 30.4; // aproximación para daysToThreshold

/** Serie mensual (12 meses, ene-dic) según la capa seleccionada.
 *  - odatis_offline_snapshot: la muestra real de Odatis tal cual.
 *  - seasonal_projection: la misma forma estacional real, escalada por el factor de año récord. */
export function monitoringMonthlySeries(source: MonitoringDataSource): MonthlyDetection[] {
  if (source === "odatis_offline_snapshot") {
    return MONTHLY_REFERENCE_DETECTION;
  }
  return MONTHLY_REFERENCE_DETECTION.map((m) => ({
    month: m.month,
    areaKm2: Math.round(m.areaKm2 * PROJECTION_RECORD_YEAR_FACTOR * 10) / 10,
    coveragePct: m.coveragePct,
  }));
}

function alertLevelFor(areaKm2: number, thresholdKm2: number): AlertLevel {
  if (areaKm2 >= thresholdKm2) return "rojo";
  if (areaKm2 >= thresholdKm2 * ALERT_YELLOW_RATIO) return "amarillo";
  return "verde";
}

/** Días hasta cruzar el umbral (en área), mirando hacia adelante desde `currentMonth` a lo
 *  largo de los próximos 12 meses (con envoltura al año siguiente). Aproximación en meses ×
 *  días/mes; `null` si no se cruza en el horizonte. */
function daysToThreshold(
  series: MonthlyDetection[],
  currentMonth: string,
  thresholdKm2: number
): number | null {
  const startIdx = ALL_MONTHS.indexOf(currentMonth as (typeof ALL_MONTHS)[number]);
  if (startIdx < 0) return null;
  for (let ahead = 0; ahead < 12; ahead++) {
    const m = series[(startIdx + ahead) % 12];
    if (m.areaKm2 >= thresholdKm2) {
      return Math.round(ahead * DAYS_PER_MONTH);
    }
  }
  return null;
}

export function computeMonitoring(input: MonitoringInput, currentMonth: string): MonitoringOutput {
  const series = monitoringMonthlySeries(input.historicalBloomDataSource);
  const startIdx = ALL_MONTHS.indexOf(currentMonth as (typeof ALL_MONTHS)[number]);
  const currentAreaKm2 = startIdx >= 0 ? series[startIdx].areaKm2 : 0;
  return {
    currentAreaKm2,
    currentEstimatedTons: Math.round(areaToEstimatedTons(currentAreaKm2)),
    dataSourceUsed: input.historicalBloomDataSource === "odatis_offline_snapshot" ? "real" : "proyectado",
    alertLevel: alertLevelFor(currentAreaKm2, input.alertThresholdAreaKm2),
    daysToThreshold: daysToThreshold(series, currentMonth, input.alertThresholdAreaKm2),
  };
}
