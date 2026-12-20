import { lazy, Suspense, useEffect, useRef, useState, type ReactNode } from "react";
import { useI18n } from "../i18n/context";
import { IMPACT } from "../data/impact";
import AlgaFlame from "./AlgaFlame";
import { LangSwitch } from "./LangSwitch";
import SargassumMap from "./SargassumMap";

const PlantViewer = lazy(() => import("./PlantViewer"));

// Ritmo común: mismo ancho, mismo relleno vertical y encabezados centrados en todas las secciones.
const wrap = "mx-auto w-full max-w-6xl px-6";
const section = "py-24 sm:py-32";
const btn =
  "inline-flex items-center justify-center rounded-full px-7 py-3.5 font-display text-[15px] font-semibold transition-colors duration-200";
const btnPrimary = `${btn} bg-accent text-on-accent hover:bg-accent-dim`;
const btnGhost = `${btn} border border-paper-ink/30 text-paper-ink hover:border-paper-ink/60 hover:bg-white/5`;

const icon = { width: 26, height: 26, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.7, strokeLinecap: "round", strokeLinejoin: "round", "aria-hidden": true } as const;
const PRODUCT_ICONS: ReactNode[] = [
  <svg key="a" {...icon}><path d="M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11Z" /></svg>,
  <svg key="b" {...icon}><rect x="4" y="9" width="16" height="10" rx="3" /><path d="M8 9V6h8v3" /></svg>,
  <svg key="c" {...icon}><path d="M13 3 5 14h6l-1 7 8-11h-6l1-7Z" /></svg>,
  <svg key="d" {...icon}><path d="M12 3c3 4 5 7 5 10a5 5 0 0 1-10 0c0-3 2-6 5-10Z" /><path d="M3 20c3-2 6-2 9 0s6 2 9 0" /></svg>,
];

// Borde de sección: degradado en OKLCH desde el color del borde hasta el color propio de la sección.
// Cubre solo el relleno vertical, así nunca queda texto encima; sobresale 1 px para tapar la junta.
const C = { carbon: "var(--color-carbon)", soft: "var(--color-carbon-soft)", deep: "var(--color-bg-deep)", panel: "var(--color-bg-panel)" };
const mid = (a: string, b: string) => `color-mix(in oklch, ${a}, ${b})`;
function Edge({ at, from, to }: { at: "top" | "bottom"; from: string; to: string }) {
  return (
    <div
      aria-hidden="true"
      className={`pointer-events-none absolute inset-x-0 h-24 sm:h-32 ${at === "top" ? "-top-px" : "-bottom-px"}`}
      style={{ backgroundImage: `linear-gradient(to ${at === "top" ? "bottom" : "top"} in oklch, ${from}, ${to})` }}
    />
  );
}

function Head({ kicker, title, body, dark }: { kicker: string; title: string; body?: string; dark?: boolean }) {
  return (
    <div className="lp-reveal mx-auto mb-14 max-w-3xl text-center sm:mb-16">
      <p className={`mb-4 font-display text-xs font-semibold uppercase tracking-[0.22em] ${dark ? "text-aqua" : "text-accent"}`}>{kicker}</p>
      <h2 className="font-display text-4xl font-extrabold sm:text-5xl">{title}</h2>
      {body && <p className={`mx-auto mt-6 max-w-2xl text-lg font-medium sm:text-xl ${dark ? "text-paper-ink/70" : "text-text-secondary"}`}>{body}</p>}
    </div>
  );
}

const SEASON_MONTH = [0, 3, 6, 9]; // mes que muestra el mapa en cada estación: enero, abril, julio, octubre

function SeasonMap() {
  const { t } = useI18n();
  const [k, setK] = useState(2);
  return (
    <div className="lp-reveal">
      <div className="relative aspect-[4/3] overflow-hidden rounded-3xl bg-carbon ring-1 ring-white/5 sm:aspect-[2/1]">
        <SargassumMap month={SEASON_MONTH[k]} label={t.map.label} markerLabel={t.map.marker} />
      </div>
      <div role="radiogroup" aria-label={t.map.pick} className="mx-auto mt-8 grid max-w-xl grid-cols-4 gap-1 rounded-full bg-white/5 p-1">
        {t.map.seasons.map(([name], i) => (
          <button
            key={name}
            type="button"
            role="radio"
            aria-checked={k === i}
            onClick={() => setK(i)}
            className={`rounded-full px-2 py-2.5 font-display text-sm font-semibold transition-colors duration-200 ${k === i ? "bg-aqua text-carbon" : "text-paper-ink/70 hover:text-paper-ink"}`}
          >
            {name}
          </button>
        ))}
      </div>
      <p className="mx-auto mt-6 min-h-[3.5rem] max-w-2xl text-center text-lg font-medium text-paper-ink/80" aria-live="polite">{t.map.seasons[k][1]}</p>
    </div>
  );
}

function Impact() {
  const { t, lang } = useI18n();
  const loc = lang === "es" ? "es-MX" : "en-US";
  const plain = new Intl.NumberFormat(loc);
  const money = new Intl.NumberFormat(loc, { notation: "compact", maximumFractionDigits: 1 });
  const values = [plain.format(IMPACT.sargassum), money.format(IMPACT.sales), money.format(IMPACT.spend), `~${IMPACT.jobs}`];
  return (
    <>
      <dl className="lp-reveal grid gap-y-12 sm:grid-cols-2 lg:grid-cols-4 lg:divide-x lg:divide-border">
        {t.impact.stats.map(([key, label], i) => (
          <div key={key} className="px-6 text-center">
            <dt className="sr-only">{label}</dt>
            <dd className="font-display text-5xl font-extrabold tracking-tight text-accent">{values[i]}</dd>
            <dd className="mx-auto mt-3 max-w-[15rem] font-medium text-text-secondary">{label}</dd>
          </div>
        ))}
      </dl>
      <p className="lp-reveal mx-auto mt-14 max-w-2xl text-center text-sm text-text-muted">{t.impact.note}</p>
    </>
  );
}

export function Landing() {
  const { t } = useI18n();
  const root = useRef<HTMLDivElement>(null);
  const plantRef = useRef<HTMLElement>(null);
  const [showPlant, setShowPlant] = useState(false);

  useEffect(() => {
    const els = root.current?.querySelectorAll(".lp-reveal") ?? [];
    const io = new IntersectionObserver(
      (es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("lp-in"); io.unobserve(e.target); } }),
      { threshold: 0.12 },
    );
    els.forEach((el) => io.observe(el));
    return () => io.disconnect();
  }, []);

  useEffect(() => {
    const el = plantRef.current;
    if (!el) return;
    const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { setShowPlant(true); io.disconnect(); } }, { rootMargin: "400px" });
    io.observe(el);
    return () => io.disconnect();
  }, []);

  const jump = (id: string) => document.getElementById(id)?.scrollIntoView({ behavior: "smooth" });

  return (
    <div ref={root} className="bg-bg-deep font-body text-text-primary">
      <header className="sticky top-0 z-30 border-b border-white/5 bg-carbon/90 text-paper-ink backdrop-blur">
        <div className={`${wrap} grid h-16 grid-cols-[1fr_auto] items-center gap-4 md:grid-cols-[1fr_auto_1fr]`}>
          <a href="#top" className="font-display text-xl font-extrabold tracking-tight">
            Pyro<span className="text-aqua">Cell</span>
          </a>
          <nav aria-label="PyroCell" className="hidden items-center gap-8 text-sm font-medium md:flex">
            {(["map", "plant", "impact", "about"] as const).map((id) => (
              <a key={id} href={`#${id}`} onClick={(e) => { e.preventDefault(); jump(id); }} className="text-paper-ink/70 transition-colors hover:text-white">
                {t.nav[id]}
              </a>
            ))}
          </nav>
          <div className="flex items-center justify-end gap-3">
            <a href="#/simulador" className="hidden rounded-full bg-accent px-4 py-2 text-sm font-semibold text-on-accent transition-colors hover:bg-accent-dim sm:inline-flex">{t.nav.sim}</a>
            <LangSwitch tone="dark" />
          </div>
        </div>
      </header>

      <main id="top">
        {/* Hero: texto a la izquierda, alga-llama a la derecha; mismo peso a cada lado */}
        <section className="relative overflow-hidden bg-carbon text-paper-ink">
          <div className="tex-dots pointer-events-none absolute inset-0" aria-hidden="true" />
          <div className={`${wrap} relative grid min-h-[calc(100svh-4rem)] items-center gap-10 py-16 md:grid-cols-2`}>
            <div className="order-last md:order-first">
              <p className="lp-rise mb-6 font-display text-xs font-semibold uppercase tracking-[0.22em] text-aqua">{t.hero.kicker}</p>
              <h1 className="lp-rise font-display text-5xl font-extrabold sm:text-6xl lg:text-7xl">{t.hero.title}</h1>
              <p className="lp-rise mt-7 max-w-xl text-lg font-medium text-paper-ink/70 sm:text-xl">{t.hero.lead}</p>
              <div className="lp-rise mt-10 flex flex-wrap gap-3">
                <button type="button" onClick={() => jump("plant")} className={btnPrimary}>{t.hero.cta}</button>
                <a href="#/simulador" className={btnGhost}>{t.hero.sim}</a>
              </div>
            </div>
            <div className="relative h-80 sm:h-[26rem] md:h-[36rem]">
              <div className="absolute inset-x-[15%] bottom-[5%] top-[20%] rounded-full bg-[radial-gradient(closest-side,rgba(52,209,191,0.16),transparent)] blur-2xl" aria-hidden="true" />
              <AlgaFlame className="relative" />
            </div>
          </div>
        </section>

        <section id="map" className={`${section} relative scroll-mt-16 bg-carbon-soft text-paper-ink`}>
          <Edge at="top" from={C.carbon} to={C.soft} />
          <Edge at="bottom" from={mid(C.soft, C.deep)} to={C.soft} />
          <div className={wrap}>
            <Head dark kicker={t.map.kicker} title={t.map.title} />
            <div className="lp-reveal mb-16 grid gap-10 md:grid-cols-2 md:gap-16">
              {[t.map.problem, t.map.potential].map(([label, text], i) => (
                <div key={label} className={`border-t-2 pt-6 ${i ? "border-aqua" : "border-accent-bright"}`}>
                  <h3 className="font-display text-2xl font-bold">{label}</h3>
                  <p className="mt-3 text-lg text-paper-ink/75">{text}</p>
                </div>
              ))}
            </div>
            <SeasonMap />
          </div>
        </section>

        <section id="plant" ref={plantRef} className={`${section} relative scroll-mt-16`}>
          <Edge at="top" from={mid(C.soft, C.deep)} to={C.deep} />
          <div className="tex-waves pointer-events-none absolute inset-x-0 top-0 h-64" aria-hidden="true" />
          <div className={`${wrap} relative`}>
            <Head kicker={t.plant.kicker} title={t.plant.title} body={t.plant.body} />
            <div className="lp-reveal min-h-[28rem]">
              {showPlant ? (
                <Suspense fallback={<p className="p-8 text-center text-text-muted">{t.plant.loading}</p>}><PlantViewer tone="light" /></Suspense>
              ) : (
                <p className="p-8 text-center text-text-muted">{t.plant.loading}</p>
              )}
            </div>
          </div>
        </section>

        <section className={`${section} relative bg-bg-panel`}>
          <Edge at="top" from={C.deep} to={C.panel} />
          <div className={wrap}>
            <Head kicker={t.products.kicker} title={t.products.title} body={t.products.body} />
            <ul className="lp-reveal grid gap-y-12 sm:grid-cols-2 lg:grid-cols-4 lg:divide-x lg:divide-border">
              {t.products.items.map((it, i) => (
                <li key={it.title} className="px-6 text-center">
                  <span className="mx-auto mb-5 grid h-14 w-14 place-items-center rounded-full bg-accent/10 text-accent">{PRODUCT_ICONS[i]}</span>
                  <h3 className="font-display text-xl font-bold">{it.title}</h3>
                  <p className="mx-auto mt-2 max-w-[16rem] text-text-secondary">{it.body}</p>
                </li>
              ))}
            </ul>
          </div>
        </section>

        <section id="impact" className={`${section} relative scroll-mt-16`}>
          <Edge at="top" from={C.panel} to={C.deep} />
          <Edge at="bottom" from={mid(C.deep, C.carbon)} to={C.deep} />
          <div className="tex-waves pointer-events-none absolute inset-x-0 top-0 h-64" aria-hidden="true" />
          <div className={`${wrap} relative`}>
            <Head kicker={t.impact.kicker} title={t.impact.title} body={t.impact.body} />
            <Impact />
          </div>
        </section>

        <section id="about" className={`${section} relative scroll-mt-16 bg-carbon text-paper-ink`}>
          <Edge at="top" from={mid(C.deep, C.carbon)} to={C.carbon} />
          <Edge at="bottom" from={mid(C.carbon, C.deep)} to={C.carbon} />
          <div className="tex-dots pointer-events-none absolute inset-0 opacity-70" aria-hidden="true" />
          <div className={`${wrap} relative`}>
            <Head dark kicker={t.about.kicker} title={t.about.title} />
            <div className="lp-reveal grid gap-6 md:grid-cols-2">
              {[t.about.mission, t.about.vision].map(([label, text]) => (
                <div key={label} className="rounded-3xl bg-white/[0.04] p-8 ring-1 ring-white/10 sm:p-10">
                  <p className="font-display text-xs font-semibold uppercase tracking-[0.22em] text-aqua">{label}</p>
                  <p className="mt-4 font-display text-2xl font-semibold leading-snug sm:text-[1.7rem]">{text}</p>
                </div>
              ))}
            </div>

            <h3 className="lp-reveal mb-10 mt-20 text-center font-display text-xs font-semibold uppercase tracking-[0.22em] text-aqua">{t.about.history}</h3>
            <ol className="lp-reveal relative grid gap-10 md:grid-cols-4 md:gap-8">
              <span className="absolute left-0 right-0 top-[7px] hidden h-px bg-gradient-to-r from-accent via-accent-bright to-aqua md:block" aria-hidden="true" />
              {t.about.steps.map(([when, text], i) => (
                <li key={when} className="relative pl-8 md:pl-0">
                  <span className={`absolute left-0 top-0.5 h-3.5 w-3.5 rounded-full ring-4 ring-carbon md:relative md:mb-6 md:block ${i === t.about.steps.length - 1 ? "bg-aqua" : "bg-accent-bright"}`} aria-hidden="true" />
                  <p className="font-display text-lg font-bold">{when}</p>
                  <p className="mt-2 text-paper-ink/70">{text}</p>
                </li>
              ))}
            </ol>
          </div>
        </section>

        <section className={`${section} relative text-center`}>
          <Edge at="top" from={mid(C.carbon, C.deep)} to={C.deep} />
          <Edge at="bottom" from={C.carbon} to={C.deep} />
          <div className="tex-waves pointer-events-none absolute inset-x-0 top-0 h-64" aria-hidden="true" />
          <div className={`${wrap} lp-reveal relative max-w-2xl`}>
            <h2 className="font-display text-4xl font-extrabold sm:text-5xl">{t.cta.title}</h2>
            <p className="mt-5 text-lg font-medium text-text-secondary sm:text-xl">{t.cta.body}</p>
            <a href="#/simulador" className={`${btnPrimary} mt-10`}>{t.cta.button}</a>
          </div>
        </section>
      </main>

      <footer className="bg-carbon py-10 text-center text-sm text-paper-ink/50">{t.footer}</footer>
    </div>
  );
}
