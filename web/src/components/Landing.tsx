import { lazy, Suspense, useEffect, useRef, useState, type ReactNode } from "react";
import { useI18n } from "../i18n/context";
import AlgaFlame from "./AlgaFlame";
import { LangSwitch } from "./LangSwitch";

const PlantViewer = lazy(() => import("./PlantViewer"));

const btn =
  "inline-flex items-center justify-center rounded-full px-6 py-3 font-display text-base font-semibold transition-colors duration-200 focus-visible:outline-2";
const btnPrimary = `${btn} bg-accent text-on-accent hover:bg-accent-dim`;
const btnGhost = `${btn} border border-paper-ink/40 text-paper-ink hover:bg-white/10`;

const icon = { width: 28, height: 28, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.8, strokeLinecap: "round", strokeLinejoin: "round", "aria-hidden": true } as const;

const WHAT_ICONS: ReactNode[] = [
  <svg key="a" {...icon}><path d="M3 12c3-4 6-4 9 0s6 4 9 0" /><path d="M3 18c3-4 6-4 9 0s6 4 9 0" /></svg>,
  <svg key="b" {...icon}><path d="M12 3v7" /><path d="M12 10 6 20" /><path d="M12 10l6 10" /></svg>,
  <svg key="c" {...icon}><path d="M20 12a8 8 0 1 1-3-6.2" /><path d="M20 4v5h-5" /></svg>,
];
const PRODUCT_ICONS: ReactNode[] = [
  <svg key="a" {...icon}><path d="M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11Z" /></svg>,
  <svg key="b" {...icon}><rect x="4" y="9" width="16" height="10" rx="3" /><path d="M8 9V6h8v3" /></svg>,
  <svg key="c" {...icon}><path d="M13 3 5 14h6l-1 7 8-11h-6l1-7Z" /></svg>,
  <svg key="d" {...icon}><path d="M12 3c3 4 5 7 5 10a5 5 0 0 1-10 0c0-3 2-6 5-10Z" /><path d="M3 20c3-2 6-2 9 0s6 2 9 0" /></svg>,
];
const Check = () => <svg {...icon} width={22} height={22}><path d="m5 12 5 5 9-10" /></svg>;
const Arrow = () => <svg {...icon} width={22} height={22}><path d="M5 12h14" /><path d="m13 6 6 6-6 6" /></svg>;

function Kicker({ children }: { children: ReactNode }) {
  return <p className="mb-3 font-display text-sm font-semibold uppercase tracking-widest text-accent">{children}</p>;
}

function Card({ icon: ic, title, body, dark }: { icon?: ReactNode; title: string; body: string; dark?: boolean }) {
  return (
    <li className={`lp-reveal rounded-3xl p-7 ${dark ? "bg-carbon-soft text-paper-ink" : "border border-border bg-bg-panel"}`}>
      {ic && <div className="mb-5 grid h-12 w-12 place-items-center rounded-2xl bg-accent text-on-accent">{ic}</div>}
      <h3 className="font-display text-xl font-semibold">{title}</h3>
      <p className={`mt-2 ${dark ? "text-paper-ink/75" : "text-text-secondary"}`}>{body}</p>
    </li>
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

  const go = () => plantRef.current?.scrollIntoView({ behavior: "smooth" });
  const section = "px-5 py-20 sm:py-28";
  const wrap = "mx-auto max-w-6xl";
  const h2 = "font-display text-3xl font-bold sm:text-4xl";

  return (
    <div ref={root} className="scroll-smooth bg-paper font-body text-text-primary">
      <header className="sticky top-0 z-30 bg-carbon/95 text-paper-ink backdrop-blur">
        <div className="mx-auto flex h-14 max-w-6xl items-center gap-3 px-5">
          <a href="#top" className="font-display text-lg font-bold tracking-wide">PYRO-CELL</a>
          <nav aria-label="PYRO-CELL" className="ml-auto hidden items-center gap-6 text-sm sm:flex">
            {[["plant", t.nav.plant], ["business", t.nav.business], ["progress", t.nav.progress]].map(([id, label]) => (
              <a key={id} href={`#${id}`} onClick={(e) => { e.preventDefault(); document.getElementById(id)?.scrollIntoView({ behavior: "smooth" }); }} className="text-paper-ink/80 transition-colors hover:text-white">{label}</a>
            ))}
          </nav>
          <a href="#/simulador" className="ml-auto rounded-full bg-accent px-4 py-1.5 text-sm font-semibold text-on-accent transition-colors hover:bg-accent-dim sm:ml-0">{t.nav.sim}</a>
          <LangSwitch tone="dark" />
        </div>
      </header>

      <main id="top">
        <section className={`${section} relative overflow-hidden bg-carbon text-paper-ink`}>
          <div className={`${wrap} grid items-center gap-6 md:grid-cols-[1.05fr_0.95fr]`}>
            <div className="relative order-first h-72 sm:h-96 md:order-last md:h-[34rem]">
              <div className="absolute inset-x-[10%] bottom-0 top-1/4 rounded-full bg-[radial-gradient(closest-side,rgba(102,154,227,0.22),transparent)] blur-2xl" />
              <AlgaFlame className="relative" />
            </div>
            <div>
            <p className="lp-rise mb-4 font-display text-sm font-semibold uppercase tracking-widest text-accent-bright">{t.hero.kicker}</p>
            <h1 className="lp-rise max-w-3xl font-display text-4xl font-bold sm:text-6xl">{t.hero.title}</h1>
            <p className="lp-rise mt-6 max-w-2xl text-lg text-paper-ink/80">{t.hero.lead}</p>
            <div className="lp-rise mt-10 flex flex-wrap gap-3">
              <button type="button" onClick={go} className={btnPrimary}>{t.hero.cta}</button>
              <a href="#/simulador" className={btnGhost}>{t.hero.sim}</a>
            </div>
            </div>
          </div>
        </section>

        <section className={section}>
          <div className={`${wrap} max-w-3xl`}>
            <div className="lp-reveal">
              <Kicker>{t.problem.kicker}</Kicker>
              <h2 className={h2}>{t.problem.title}</h2>
              <p className="mt-5 text-lg text-text-secondary">{t.problem.body}</p>
            </div>
          </div>
        </section>

        <section className={`${section} pt-0 sm:pt-0`}>
          <div className={wrap}>
            <h2 className={`${h2} lp-reveal mb-10`}>{t.what.title}</h2>
            <ul className="grid gap-5 md:grid-cols-3">
              {t.what.items.map((it, i) => <Card key={it.title} icon={WHAT_ICONS[i]} {...it} />)}
            </ul>
          </div>
        </section>

        <section id="plant" ref={plantRef} className={`${section} scroll-mt-14 bg-carbon text-paper-ink`}>
          <div className={wrap}>
            <div className="lp-reveal mb-10 max-w-2xl">
              <p className="mb-3 font-display text-sm font-semibold uppercase tracking-widest text-accent-bright">{t.plant.kicker}</p>
              <h2 className={h2}>{t.plant.title}</h2>
              <p className="mt-5 text-lg text-paper-ink/80">{t.plant.body}</p>
            </div>
            <div className="lp-reveal min-h-[24rem] overflow-hidden rounded-3xl bg-carbon-soft">
              {showPlant ? (
                <Suspense fallback={<p className="p-8 text-paper-ink/70">{t.plant.loading}</p>}><PlantViewer tone="dark" /></Suspense>
              ) : (
                <p className="p-8 text-paper-ink/70">{t.plant.loading}</p>
              )}
            </div>
          </div>
        </section>

        <section className={section}>
          <div className={wrap}>
            <h2 className={`${h2} lp-reveal mb-10`}>{t.products.title}</h2>
            <ul className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
              {t.products.items.map((it, i) => <Card key={it.title} icon={PRODUCT_ICONS[i]} {...it} />)}
            </ul>
          </div>
        </section>

        <section id="business" className={`${section} scroll-mt-14 bg-carbon text-paper-ink`}>
          <div className={wrap}>
            <div className="lp-reveal mb-10 max-w-2xl">
              <p className="mb-3 font-display text-sm font-semibold uppercase tracking-widest text-accent-bright">{t.business.kicker}</p>
              <h2 className={h2}>{t.business.title}</h2>
            </div>
            <ul className="grid gap-5 sm:grid-cols-2">
              {t.business.items.map((it) => <Card key={it.title} dark {...it} />)}
            </ul>
          </div>
        </section>

        <section id="progress" className={`${section} scroll-mt-14`}>
          <div className={wrap}>
            <div className="lp-reveal mb-10 max-w-3xl">
              <Kicker>{t.progress.kicker}</Kicker>
              <h2 className={h2}>{t.progress.title}</h2>
              <p className="mt-5 text-lg text-text-secondary">{t.progress.body}</p>
            </div>
            <div className="grid gap-5 md:grid-cols-2">
              {([[t.progress.done, t.progress.doneItems, <Check key="c" />], [t.progress.next, t.progress.nextItems, <Arrow key="a" />]] as const).map(([title, items, ic]) => (
                <div key={title} className="lp-reveal rounded-3xl border border-border bg-bg-panel p-7">
                  <h3 className="mb-4 font-display text-xl font-semibold">{title}</h3>
                  <ul className="space-y-3">
                    {items.map((s) => (
                      <li key={s} className="flex gap-3 text-text-secondary"><span className="mt-0.5 shrink-0 text-accent">{ic}</span>{s}</li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className={`${section} bg-carbon text-center text-paper-ink`}>
          <div className="lp-reveal mx-auto max-w-2xl">
            <h2 className={h2}>{t.cta.title}</h2>
            <p className="mt-4 text-lg text-paper-ink/80">{t.cta.body}</p>
            <a href="#/simulador" className={`${btnPrimary} mt-8`}>{t.cta.button}</a>
          </div>
        </section>
      </main>

      <footer className="bg-carbon px-5 py-8 text-center text-sm text-paper-ink/60">{t.footer}</footer>
    </div>
  );
}
