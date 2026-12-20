// Estacionalidad del sargazo: forma mensual de llegada del registro del modelo, nada propio.
import REGISTRY from "../data/registry.generated.json";

export const SHAPE = REGISTRY.params.find((p) => p.name === "supply_monthly_shape")!.base as number[];
export const MEAN = SHAPE.reduce((a, b) => a + b, 0) / SHAPE.length;
export const ARRIVE_MAX = Math.max(...SHAPE);
/** Llegada de cada mes respecto al mes más alto (0 a 1). */
export const ARRIVAL = SHAPE.map((s) => s / ARRIVE_MAX);

// Pacas guardadas: balance corrido llegada menos proceso (proceso = media anual, la planta
// trabaja parejo), sin bajar de cero. Tres vueltas al año para que arranque en estado estable.
export const RESERVE = (() => {
  let r = 0;
  let out: number[] = [];
  for (let pass = 0; pass < 3; pass++) out = SHAPE.map((s) => (r = Math.max(0, r + s - MEAN)));
  const top = Math.max(...out);
  return out.map((v) => v / top);
})();

/** Temporada del mes: alta, media o baja según la llegada contra la media del año. */
export const season = (m: number) => {
  const ratio = SHAPE[m] / MEAN;
  return ratio > 1.15 ? "high" : ratio < 0.85 ? "low" : "mid";
};
