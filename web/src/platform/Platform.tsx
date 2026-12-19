import { useEffect, useMemo, useState } from "react";
import { dryMass, mass } from "../engine/balances";
import { REGISTRY_GIT } from "../engine/params";
import { evaluate, newScenario, type Evaluation, type Scenario } from "../engine/scenario";
import { ProcessDiagram } from "./ProcessDiagram";
import { EnergyBalance, MassBalance, WaterBalance } from "./Balances";
import { Assumptions } from "./Assumptions";
import { Compare } from "./Compare";
import { Economics } from "./Economics";
import { ScenarioForm } from "./ScenarioForm";
import { Card, Kpi } from "./ui";
import { num, pct, downloadText, usd } from "./format";

// Pyro-Cell Engineering Platform, MVP (Plan Maestro §10.3): diagramas de proceso, balances de
// materia, agua y energía, registro de supuestos, comparación de escenarios y economía preliminar.
// El cálculo corre en el navegador con el motor src/engine (puerto del modelo Python pyrocell/).

const TABS = [
  ["pfd", "Diagrama de proceso"],
  ["materia", "Materia y arsénico"],
  ["agua", "Agua"],
  ["energia", "Energía"],
  ["supuestos", "Supuestos"],
  ["escenarios", "Comparar escenarios"],
  ["economia", "Economía"],
] as const;
type TabId = (typeof TABS)[number][0];

const STORE = "pyrocell.platform.v1";
const MAX_SCENARIOS = 6;

function defaults(): Scenario[] {
  return [
    newScenario({ name: "Unidad 2.0 t/d · As base" }),
    newScenario({ name: "Unidad 2.0 t/d · As alto", arsenicCase: "alto" }),
    newScenario({ name: "Torre (T) 2.0 t/d", plantRoute: "T" }),
    newScenario({ name: "Planta 20 t/d · As base", capacityTd: 20 }),
  ];
}

function load(): { scenarios: Scenario[]; activeId: string } {
  try {
    const raw = localStorage.getItem(STORE);
    if (raw) {
      const d = JSON.parse(raw);
      if (Array.isArray(d.scenarios) && d.scenarios.length) {
        const scenarios = d.scenarios.map((s: Scenario) => newScenario({ ...s, econ: { ...newScenario().econ, ...s.econ } }));
        return { scenarios, activeId: scenarios.some((s: Scenario) => s.id === d.activeId) ? d.activeId : scenarios[0].id };
      }
    }
  } catch {
    /* datos guardados ilegibles: se vuelve a los escenarios por defecto */
  }
  const scenarios = defaults();
  return { scenarios, activeId: scenarios[0].id };
}

export function Platform({ onBack }: { onBack: () => void }) {
  const [state, setState] = useState(load);
  const [tab, setTab] = useState<TabId>("pfd");
  useEffect(() => localStorage.setItem(STORE, JSON.stringify(state)), [state]);

  const evals = useMemo(() => {
    const out: (Evaluation | { sc: Scenario; error: string })[] = [];
    for (const sc of state.scenarios) {
      try {
        out.push(evaluate(sc));
      } catch (e) {
        out.push({ sc, error: String(e) });
      }
    }
    return out;
  }, [state.scenarios]);
  const ok = evals.filter((e): e is Evaluation => "r" in e);
  const active = evals.find((e) => e.sc.id === state.activeId) ?? evals[0];
  const ev = "r" in active ? active : null;

  const update = (sc: Scenario) => setState((s) => ({ ...s, scenarios: s.scenarios.map((x) => (x.id === sc.id ? sc : x)) }));
  const select = (id: string) => setState((s) => ({ ...s, activeId: id }));
  const duplicate = () =>
    setState((s) => {
      if (s.scenarios.length >= MAX_SCENARIOS) return s;
      const src = s.scenarios.find((x) => x.id === s.activeId)!;
      const copy = newScenario({ ...src, id: undefined, name: `${src.name} (copia)` } as Partial<Scenario>);
      return { scenarios: [...s.scenarios, copy], activeId: copy.id };
    });
  const remove = () =>
    setState((s) => {
      if (s.scenarios.length <= 1) return s;
      const rest = s.scenarios.filter((x) => x.id !== s.activeId);
      return { scenarios: rest, activeId: rest[0].id };
    });
  const reset = () => {
    const scenarios = defaults();
    setState({ scenarios, activeId: scenarios[0].id });
  };

  const exportJson = () => {
    if (!ev) return;
    downloadText(
      `pyrocell-${slug(ev.sc.name)}.json`,
      JSON.stringify(
        {
          _note: "Pyro-Cell Engineering Platform (MVP). Resultados calculados (E) con supuestos del registro; no son validación experimental.",
          registry_git: REGISTRY_GIT,
          scenario: ev.sc,
          products_kg_d: ev.r.products,
          energy_MJ_d: ev.r.energy,
          water_kg_d: ev.r.water,
          arsenic_g_d: ev.r.arsenic,
          mass_closure: ev.r.mass.closure,
          scale: ev.scale,
          economics_usd: ev.econ,
          streams_kg_d: Object.fromEntries(ev.r.streams.map((s) => [s.id, s.s])),
        },
        null,
        1,
      ),
    );
  };
  const exportCsv = () => {
    if (!ev) return;
    const head = "corriente,de,a,total_kg_d,agua_kg_d,materia_seca_kg_d,As_g_d";
    const lines = ev.r.streams.map((s) => [s.label, s.from, s.to, mass(s.s), s.s.H2O, dryMass(s.s), s.s.As * 1000].map((x) => (typeof x === "number" ? x.toFixed(6) : `"${x}"`)).join(","));
    downloadText(`pyrocell-${slug(ev.sc.name)}-corrientes.csv`, [head, ...lines].join("\n"), "text/csv");
  };

  return (
    <main className="min-h-screen bg-bg-deep text-text-primary font-body px-4 md:px-6 py-6 max-w-6xl mx-auto">
      <header className="mb-4 flex items-start justify-between gap-4 flex-wrap">
        <div>
          <button onClick={onBack} className="text-xs text-text-secondary hover:text-accent mb-2">
            ← Inicio
          </button>
          <h1 className="font-display font-semibold text-xl">Pyro-Cell Engineering Platform · MVP</h1>
          <p className="text-sm text-text-secondary mt-1 max-w-3xl">
            Diagramas de proceso, balances de materia, agua, energía y arsénico, registro de supuestos, comparación de escenarios y economía preliminar. Todo resultado es{" "}
            <b>calculado</b>: no es una validación experimental.
          </p>
        </div>
        <div className="flex gap-2 flex-wrap text-xs">
          <a href="#/dashboard" className="border border-border rounded px-3 py-2 hover:bg-bg-raised">
            Dashboard anterior
          </a>
          <button onClick={exportJson} className="border border-border rounded px-3 py-2 hover:bg-bg-raised">
            Exportar JSON
          </button>
          <button onClick={exportCsv} className="border border-border rounded px-3 py-2 hover:bg-bg-raised">
            Exportar corrientes (CSV)
          </button>
        </div>
      </header>

      <Card
        title="Escenarios"
        right={
          <div className="flex gap-2 text-xs">
            <button onClick={duplicate} disabled={state.scenarios.length >= MAX_SCENARIOS} className="border border-border rounded px-2.5 py-1.5 hover:bg-bg-raised disabled:opacity-40">
              Duplicar
            </button>
            <button onClick={remove} disabled={state.scenarios.length <= 1} className="border border-border rounded px-2.5 py-1.5 hover:bg-bg-raised disabled:opacity-40">
              Borrar
            </button>
            <button onClick={reset} className="border border-border rounded px-2.5 py-1.5 hover:bg-bg-raised">
              Restablecer
            </button>
          </div>
        }
      >
        <div className="flex gap-2 flex-wrap mb-4" role="tablist" aria-label="Escenarios">
          {state.scenarios.map((s) => (
            <button
              key={s.id}
              role="tab"
              aria-selected={s.id === state.activeId}
              onClick={() => select(s.id)}
              className={`text-xs rounded-full px-3 py-1.5 border ${s.id === state.activeId ? "bg-accent text-white border-accent" : "border-border hover:bg-bg-raised"}`}
            >
              {s.name}
            </button>
          ))}
        </div>
        <ScenarioForm sc={active.sc} onChange={update} />
      </Card>

      {!ev ? (
        <Card title="Error de cálculo">
          <p className="text-xs text-deficit font-data">{"error" in active ? active.error : ""}</p>
        </Card>
      ) : (
        <>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3 mb-4">
            <Kpi label="Sargazo fresco" value={`${num(ev.sc.capacityTd, 2)} t/d`} tag="S" />
            <Kpi label="Biochar" value={`${num(ev.r.products.biochar)} kg/d`} />
            <Kpi label="Alginato" value={`${num(ev.r.products.alginate)} kg/d`} />
            <Kpi label="Autosuficiencia térmica" value={pct(ev.r.energy.selfSufficiency, 0)} />
            <Kpi label="As en biochar" value={`${num(ev.r.arsenic.mgkg.biochar, 0)} mg/kg`} />
            <Kpi label="VAN preliminar" value={usd(ev.econ.npv)} />
          </div>

          <nav className="flex gap-1 flex-wrap border-b border-border mb-4" role="tablist" aria-label="Módulos">
            {TABS.map(([id, label]) => (
              <button
                key={id}
                role="tab"
                aria-selected={tab === id}
                onClick={() => setTab(id)}
                className={`text-xs font-semibold px-3 py-2 -mb-px border-b-2 ${tab === id ? "border-accent text-accent" : "border-transparent text-text-secondary hover:text-text-primary"}`}
              >
                {label}
              </button>
            ))}
          </nav>

          {tab === "pfd" && (
            <Card title={`Diagrama de proceso · ruta ${ev.sc.plantRoute} · ${num(ev.sc.capacityTd, 2)} t frescas/d`}>
              <ProcessDiagram r={ev.r} />
            </Card>
          )}
          {tab === "materia" && <MassBalance ev={ev} />}
          {tab === "agua" && <WaterBalance r={ev.r} />}
          {tab === "energia" && <EnergyBalance r={ev.r} />}
          {tab === "supuestos" && <Assumptions sc={ev.sc} />}
          {tab === "escenarios" && <Compare evals={ok} activeId={state.activeId} onSelect={select} />}
          {tab === "economia" && <Economics ev={ev} onChange={update} />}
          {ev.r.pyro.flags.length > 0 && (
            <p className="text-xs text-energy mt-2">Aviso del modelo de pirólisis: {ev.r.pyro.flags.join("; ")}</p>
          )}
        </>
      )}

      <footer className="text-[11px] text-text-muted mt-6">
        Motor: puerto a TypeScript de pyrocell/src/pyrocell/steady/flowsheet.py, comprobado contra el modelo Python (error relativo &lt; 1e-6). Registro de parámetros git{" "}
        {REGISTRY_GIT}. Los escenarios se guardan solo en este navegador.
      </footer>
    </main>
  );
}

const slug = (s: string) =>
  s
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-zA-Z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .toLowerCase();
