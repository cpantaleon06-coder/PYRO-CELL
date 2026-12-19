import type { ReactNode } from "react";
import { bounds, LINE } from "../engine/params";
import { ARSENIC_CASES, YIELD_LABEL, YIELD_PARAM, type ArsenicCase, type Scenario, type YieldCase } from "../engine/scenario";
import type { EconInputs } from "../engine/economics";
import { TagBadge } from "./ui";
import { num } from "./format";

interface Props {
  sc: Scenario;
  onChange: (sc: Scenario) => void;
}

/** Entradas del escenario. Cada una lleva su clase de dato: todas son supuestos (S) o decisiones. */
export function ScenarioForm({ sc, onChange }: Props) {
  const set = <K extends keyof Scenario>(k: K, v: Scenario[K]) => onChange({ ...sc, [k]: v });
  const setE = <K extends keyof EconInputs>(k: K, v: EconInputs[K]) => onChange({ ...sc, econ: { ...sc.econ, [k]: v } });
  const yb = bounds(YIELD_PARAM[sc.plantRoute]);
  const lines = Math.ceil(sc.capacityTd / LINE.machinery_t_d - 1e-9);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-x-5 gap-y-3 text-xs">
      <Field label="Nombre del escenario">
        <input className={inp} value={sc.name} onChange={(e) => set("name", e.target.value)} />
      </Field>
      <Field
        label="Capacidad (t frescas/día)"
        tag="S"
        hint={`Variable de diseño (Plan §15.1). Una línea de maquinaria = ${num(LINE.machinery_t_d, 1)} t/d; esta capacidad pide ${lines} línea(s).`}
      >
        <div className="flex items-center gap-2">
          <input
            type="range"
            min={0.1}
            max={60}
            step={0.1}
            value={Math.min(sc.capacityTd, 60)}
            onChange={(e) => set("capacityTd", Number(e.target.value))}
            className="flex-1 accent-accent"
            aria-label="Capacidad, deslizador"
          />
          <input
            type="number"
            min={0.01}
            step={0.1}
            value={sc.capacityTd}
            onChange={(e) => set("capacityTd", Math.max(0.01, Number(e.target.value) || 0.01))}
            className={`${inpBase} w-24`}
            aria-label="Capacidad, t frescas por día"
          />
        </div>
      </Field>
      <Field label="Ruta de planta" tag="S" hint="B: biorrefinería (base, decisión 13-dic). T: torre, el sargazo seco va directo a pirólisis.">
        <Seg
          value={sc.plantRoute}
          items={[
            ["B", "B · biorrefinería"],
            ["T", "T · torre"],
          ]}
          onChange={(v) => onChange({ ...sc, plantRoute: v, filmShare: v === "T" ? 0 : sc.filmShare })}
        />
      </Field>
      <Field label="Arsénico total del sargazo" tag="S" hint={ARSENIC_CASES[sc.arsenicCase].detail}>
        <select className={inp} value={sc.arsenicCase} onChange={(e) => set("arsenicCase", e.target.value as ArsenicCase)}>
          {(Object.keys(ARSENIC_CASES) as ArsenicCase[]).map((k) => (
            <option key={k} value={k}>
              {ARSENIC_CASES[k].label}
            </option>
          ))}
        </select>
      </Field>
      <Field
        label={`Rendimiento de biochar (${sc.plantRoute === "B" ? "residuo de extracción" : "sargazo entero"})`}
        tag="S"
        hint={
          sc.plantRoute === "B"
            ? "Residuo de alginato: ningún paper lo mide; sin valor central aprobado (0.30–0.55). 'Central' es el punto medio."
            : "Sargazo entero: 39.6–68.4 % (papers 350–800 °C); moda 52 % del Parameter Register v1."
        }
      >
        <Seg
          value={sc.biocharYield}
          items={(["low", "base", "high"] as YieldCase[]).map((k) => [k, `${YIELD_LABEL[k]} ${num(yb[k] * 100, 1)} %`])}
          onChange={(v) => set("biocharYield", v)}
        />
      </Field>
      <Field label="Temperatura de pirólisis (°C)" tag="S" hint="Cambia la composición del biochar, el reparto aceite/gas y el As que se volatiliza. Cinética válida 400–600 °C.">
        <input type="number" min={400} max={600} step={25} className={inp} value={sc.pyroT} onChange={(e) => set("pyroT", Math.min(600, Math.max(400, Number(e.target.value))))} />
      </Field>
      <Field label="Secador" tag="S" hint="Con aire caliente se cobra el calor de evaporar el agua; pasivo (solar) no consume combustible pero necesita área.">
        <Seg
          value={sc.dryer}
          items={[
            ["heated", "Aire caliente"],
            ["passive", "Pasivo (solar)"],
          ]}
          onChange={(v) => set("dryer", v)}
        />
      </Field>
      {sc.plantRoute === "B" && (
        <>
          <Field label="Extracción" tag="V" hint="TNO2026: baja temperatura da más alginato (14.5 %); alta da 2.4 % de alginato.">
            <Seg
              value={sc.extractionRoute}
              items={[
                ["lowT", "Baja T"],
                ["highT", "Alta T"],
              ]}
              onChange={(v) => set("extractionRoute", v)}
            />
          </Field>
          <Field label="Alginato a película (fracción)" tag="S" hint="Módulo de película de baja confianza: plastificante, reticulante y mermas son supuestos.">
            <input type="number" min={0} max={1} step={0.1} className={inp} value={sc.filmShare} onChange={(e) => set("filmShare", Math.min(1, Math.max(0, Number(e.target.value))))} />
          </Field>
        </>
      )}
      <Field label="Días de operación al año" tag="S">
        <input type="number" min={1} max={365} className={inp} value={sc.econ.operatingDays} onChange={(e) => setE("operatingDays", Math.min(365, Math.max(1, Number(e.target.value))))} />
      </Field>
    </div>
  );
}

export const inpBase = "bg-bg-raised border border-border rounded px-2 py-1.5 text-xs font-data";
export const inp = `w-full ${inpBase}`;

export function Field({ label, tag, hint, children }: { label: string; tag?: "V" | "S" | "P" | "E"; hint?: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="flex items-center gap-2 mb-1 text-text-secondary">
        {label} {tag && <TagBadge tag={tag} />}
      </span>
      {children}
      {hint && <span className="block mt-1 text-[11px] text-text-muted leading-snug">{hint}</span>}
    </label>
  );
}

export function Seg<T extends string>({ value, items, onChange }: { value: T; items: [T, string][]; onChange: (v: T) => void }) {
  return (
    <div role="group" className="inline-flex flex-wrap border border-border rounded overflow-hidden">
      {items.map(([id, text]) => (
        <button
          key={id}
          type="button"
          aria-pressed={id === value}
          onClick={() => onChange(id)}
          className={`px-2.5 py-1.5 text-xs font-semibold ${id === value ? "bg-accent text-white" : "text-text-secondary hover:bg-bg-raised"}`}
        >
          {text}
        </button>
      ))}
    </div>
  );
}
