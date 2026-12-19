import { lazy, Suspense, useEffect, useMemo, useState } from "react";
import { useI18n } from "../i18n/context";
import { LangSwitch } from "./LangSwitch";
import type { PlantSize } from "./PlantViewer";
import REGISTRY from "../data/registry.generated.json";
import RESULTS from "../data/results.generated.json";

// three.js solo baja cuando se muestra el visor.
const PlantViewer = lazy(() => import("./PlantViewer"));

// Local para que PlantViewer (three.js) siga en su propio chunk.
const PLANT_SIZES: PlantSize[] = [200, 400, 800];

// ---- Datos: todo sale del registro y de los resultados del modelo, nada propio ----
const SHAPE = REGISTRY.params.find((p) => p.name === "supply_monthly_shape")!.base as number[];
const MEAN = SHAPE.reduce((a, b) => a + b, 0) / SHAPE.length;
const ARRIVE_MAX = Math.max(...SHAPE);

// Pacas guardadas: balance corrido llegada menos proceso (proceso = media anual, la planta
// trabaja parejo), sin bajar de cero. Tres vueltas al año para que arranque en estado estable.
const RESERVE = (() => {
  let r = 0;
  let out: number[] = [];
  for (let pass = 0; pass < 3; pass++) out = SHAPE.map((s) => (r = Math.max(0, r + s - MEAN)));
  const top = Math.max(...out);
  return out.map((v) => v / top);
})();

const mean2 = (run: { low: Record<string, unknown>; high: Record<string, unknown> }, f: (r: never) => number) =>
  (f(run.low as never) + f(run.high as never)) / 2;
const m200 = RESULTS.cases.M200_B;
const m400 = RESULTS.cases.M400_B;
const PRODUCTS: ((r: typeof m400.runs.low) => number)[] = [
  (r) => r.alginate_kg,
  (r) => r.biochar_kg,
  (r) => r.biogas_MJ + r.pyrogas_MJ,
  (r) => r.water_evap_S_kg + r.water_evap_R_kg,
];
// 800 no tiene caso propio en el modelo: la química es lineal en masa, así que escala con el caudal
// fresco (opción vertical de energy_options.py SITE: 5 t/d contra las 2 t/d de M400).
const SCALE: Record<PlantSize, number> = { 200: 1, 400: 1, 800: 5 / 2 };
const amount = (p: number, size: PlantSize) =>
  mean2(size === 200 ? m200.runs : m400.runs, PRODUCTS[p] as never) * SCALE[size];
const BAR_COLOR = ["bg-accent", "bg-text-muted", "bg-energy", "bg-water"];

// ---- Gráfica del año ----
const W = 600, H = 220, PAD = 16, TOP = 12, BOT = 28;
const X = (i: number) => PAD + ((W - 2 * PAD) * (i + 0.5)) / 12;
const Y = (v: number) => TOP + (H - TOP - BOT) * (1 - v);
const smooth = (vals: number[]) => vals.map((v, i) => `${i ? "L" : "M"}${X(i)},${Y(v)}`).join(" ");
const area = (vals: number[]) => `${smooth(vals)} L${X(11)},${Y(0)} L${X(0)},${Y(0)} Z`;

function YearChart({ m }: { m: number }) {
  const { t, month } = useI18n();
  const arr = SHAPE.map((s) => s / ARRIVE_MAX);
  const cap = MEAN / ARRIVE_MAX;
  const ease = "transition-transform duration-500 ease-out motion-reduce:transition-none";
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label={`${t.sim.arrivals}, ${t.sim.processed}, ${t.sim.reserve}`}>
      <path d={area(RESERVE.map((v) => v * 0.7))} className="fill-accent-dim/60" />
      <path d={area(arr)} className="fill-accent/20" />
      <path d={smooth(arr)} className="fill-none stroke-accent" strokeWidth={3} strokeLinejoin="round" />
      <line x1={PAD} x2={W - PAD} y1={Y(cap)} y2={Y(cap)} className="stroke-text-primary" strokeWidth={2.5} strokeDasharray="2 7" strokeLinecap="round" />
      <g className={ease} style={{ transform: `translateX(${X(m)}px)` }}>
        <line y1={TOP} y2={Y(0)} className="stroke-text-primary" strokeWidth={2} />
        <circle cy={Y(arr[m])} r={7} className="fill-bg-deep stroke-text-primary" strokeWidth={3} />
      </g>
      {SHAPE.map((_, i) => (
        <text key={i} x={X(i)} y={H - 8} textAnchor="middle" className={`font-display text-[15px] ${i === m ? "fill-text-primary font-bold" : "fill-text-muted"}`}>
          {month(i).charAt(0).toUpperCase()}
        </text>
      ))}
    </svg>
  );
}

const Legend = ({ swatch, label }: { swatch: string; label: string }) => (
  <span className="inline-flex items-center gap-2 text-sm text-text-secondary">
    <span className={`inline-block h-2.5 w-5 rounded-full ${swatch}`} />
    {label}
  </span>
);

export function Simulator() {
  const { t, month } = useI18n();
  const [size, setSize] = useState<PlantSize>(400);
  const [m, setM] = useState(0);
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    if (!playing) return;
    const id = setInterval(() => setM((x) => (x + 1) % 12), 1000);
    return () => clearInterval(id);
  }, [playing]);

  const ratio = SHAPE[m] / MEAN;
  const season = ratio > 1.15 ? t.sim.season.high : ratio < 0.85 ? t.sim.season.low : t.sim.season.mid;
  const bars = useMemo(
    () => PRODUCTS.map((_, p) => PLANT_SIZES.map((s) => amount(p, s) / amount(p, 800))),
    [],
  );
  const pill = (on: boolean) =>
    `rounded-full px-5 py-3 text-left transition-colors duration-300 ease-out ${on ? "bg-accent text-on-accent" : "bg-bg-panel text-text-primary hover:bg-bg-raised"}`;

  return (
    <main className="min-h-screen pb-24">
      <div className="mx-auto max-w-6xl space-y-16 px-5 pt-6 sm:px-8">
        <header className="space-y-6">
          <div className="flex items-center justify-between gap-4">
            <a href="#/" className="rounded-full bg-bg-panel px-5 py-2.5 text-sm font-medium transition-colors duration-200 hover:bg-bg-raised">
              {t.sim.back}
            </a>
            <LangSwitch />
          </div>
          <h1 className="font-display text-4xl font-bold sm:text-6xl">{t.sim.title}</h1>
          <p className="max-w-2xl text-lg text-text-secondary">{t.sim.lead}</p>
        </header>

        <section className="space-y-6" aria-labelledby="s1">
          <h2 id="s1" className="font-display text-2xl font-semibold">{t.sim.step1}</h2>
          <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,2fr)]">
            <div role="group" aria-labelledby="s1" className="flex flex-col gap-3">
              {PLANT_SIZES.map((s) => (
                <button key={s} type="button" aria-pressed={s === size} onClick={() => setSize(s)} className={pill(s === size)}>
                  <span className="block font-display text-xl font-semibold">{t.plant.sizes[s][0]}</span>
                  <span className={`block text-sm ${s === size ? "text-on-accent/75" : "text-text-secondary"}`}>{t.plant.sizes[s][1]}</span>
                </button>
              ))}
            </div>
            <Suspense fallback={<div className="grid aspect-[4/3] w-full place-items-center rounded-3xl bg-carbon text-paper-ink/70">{t.plant.loading}</div>}>
              <PlantViewer size={size} onSizeChange={setSize} hideSizePicker />
            </Suspense>
          </div>
        </section>

        <section className="space-y-6" aria-labelledby="s2">
          <h2 id="s2" className="font-display text-2xl font-semibold">{t.sim.step2}</h2>
          <div className="space-y-5 rounded-3xl bg-bg-panel p-5 sm:p-8">
            <div className="flex flex-wrap gap-x-6 gap-y-2">
              <Legend swatch="bg-accent" label={t.sim.arrivals} />
              <Legend swatch="border-2 border-dotted border-text-primary" label={t.sim.processed} />
              <Legend swatch="bg-accent-dim" label={t.sim.reserve} />
            </div>
            <YearChart m={m} />
            <div className="flex items-center gap-4">
              <button
                type="button"
                onClick={() => setPlaying((p) => !p)}
                className="shrink-0 rounded-full bg-accent px-6 py-3 font-semibold text-on-accent transition-colors duration-200 hover:bg-accent-dim"
              >
                {playing ? t.sim.pause : t.sim.play}
              </button>
              <input
                type="range"
                min={0}
                max={11}
                step={1}
                value={m}
                onChange={(e) => setM(Number(e.target.value))}
                aria-label={t.sim.step2}
                aria-valuetext={month(m)}
                className="h-2 w-full cursor-pointer accent-accent"
              />
            </div>
            <p className="min-h-[3.5rem] text-lg" aria-live="polite">{season}</p>
          </div>
        </section>

        <section className="space-y-6" aria-labelledby="s3">
          <h2 id="s3" className="font-display text-2xl font-semibold">{t.sim.step3}</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            {t.products.items.map((item, p) => (
              <div key={item.title} className="space-y-4 rounded-3xl bg-bg-panel p-6">
                <h3 className="font-display text-xl font-semibold">{item.title}</h3>
                <div className="h-4 w-full overflow-hidden rounded-full bg-bg-raised" role="img" aria-label={item.title}>
                  <div
                    className={`h-full rounded-full ${BAR_COLOR[p]} transition-[width] duration-500 ease-out motion-reduce:transition-none`}
                    style={{ width: `${bars[p][PLANT_SIZES.indexOf(size)] * 100}%` }}
                  />
                </div>
                <p className="text-sm text-text-secondary">{item.body}</p>
              </div>
            ))}
          </div>
          <p className="text-sm text-text-muted">{t.sim.outputsNote}</p>
        </section>
      </div>
    </main>
  );
}
