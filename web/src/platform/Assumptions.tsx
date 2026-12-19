import { useMemo, useState } from "react";
import { dataClass, PARAMS, SOURCES, type DataClass, type Param } from "../engine/params";
import { ARSENIC_CASES, CODE_ASSUMPTIONS, usedParams, YIELD_LABEL, YIELD_PARAM, type Scenario } from "../engine/scenario";
import { Card, Table, TagBadge } from "./ui";
import { CLASS_LABEL, num } from "./format";
import { inpBase } from "./ScenarioForm";

function valueText(p: Param): string {
  const b = p.base;
  if (typeof b === "number") return num(b, Math.abs(b) < 1 ? 3 : undefined);
  if (typeof b === "string") return b;
  return JSON.stringify(b);
}
function rangeText(p: Param): string {
  const d = p.dist;
  if (!d) return "";
  if (d.type === "triangular") return `tri ${num(d.low!, 3)} / ${num(d.mode!, 3)} / ${num(d.high!, 3)}`;
  if (d.type === "uniform") return `uni ${num(d.low!, 3)}–${num(d.high!, 3)}`;
  return `lognormal, mediana ${d.median}, gsd ${d.gsd}`;
}

/** Registro de supuestos (Plan §6.3 y §10.4): distingue medido, bibliográfico, supuesto y calculado. */
export function Assumptions({ sc }: { sc: Scenario }) {
  const [cls, setCls] = useState<DataClass | "todos">("todos");
  const [onlyUsed, setOnlyUsed] = useState(true);
  const [q, setQ] = useState("");
  const used = useMemo(() => usedParams(sc), [sc]);
  const overridden = new Set(["arsenic_total_db", "pyro_T_C", YIELD_PARAM[sc.plantRoute], "operating_days"]);

  const counts = useMemo(() => {
    const c: Record<DataClass, number> = { medido: 0, bibliografico: 0, supuesto: 0, calculado: 0 };
    PARAMS.forEach((p) => c[dataClass(p.tag)]++);
    return c;
  }, []);
  const usedCounts = useMemo(() => {
    const c: Record<DataClass, number> = { medido: 0, bibliografico: 0, supuesto: 0, calculado: 0 };
    PARAMS.filter((p) => used.has(p.name)).forEach((p) => c[dataClass(p.tag)]++);
    return c;
  }, [used]);
  const pending = PARAMS.filter((p) => used.has(p.name) && p.tag === "P").length;

  const rows = PARAMS.filter((p) => (cls === "todos" || dataClass(p.tag) === cls) && (!onlyUsed || used.has(p.name)))
    .filter((p) => !q || `${p.name} ${p.source} ${p.how ?? ""}`.toLowerCase().includes(q.toLowerCase()));

  return (
    <>
      <Card title="Registro de supuestos">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-3 text-xs">
          {(Object.keys(counts) as DataClass[]).map((k) => (
            <div key={k} className="border border-border rounded-md px-3 py-2">
              <TagBadge tag={k === "medido" ? "M" : k === "bibliografico" ? "V" : k === "supuesto" ? "S" : "E"} />
              {k === "calculado" ? (
                <>
                  <p className="font-data text-lg font-semibold mt-1">todas las salidas</p>
                  <p className="text-[11px] text-text-muted">cada resultado de la plataforma</p>
                </>
              ) : (
                <>
                  <p className="font-data text-lg font-semibold mt-1">
                    {usedCounts[k]} <span className="text-xs text-text-muted font-body">de {counts[k]} en el registro</span>
                  </p>
                  <p className="text-[11px] text-text-muted">usados por este escenario</p>
                </>
              )}
            </div>
          ))}
        </div>
        <ul className="text-xs text-text-secondary list-disc pl-5 space-y-1 mb-3">
          <li>
            <b>Medido</b>: datos de laboratorio propios de Pyro-Cell. Hoy no hay ninguno; entran con la integración de laboratorio (versión 2).
          </li>
          <li>
            <b>Bibliográfico</b> (V): leído en una fuente publicada que se abrió. No es dato de nuestra biomasa.
          </li>
          <li>
            <b>Supuesto</b> (S) y supuesto <b>pendiente</b> (P, necesita laboratorio o cotización). Este escenario usa {pending} parámetros P.
          </li>
          <li>
            <b>Calculado</b> (E): todo resultado de la plataforma. Un resultado calculado no es una validación experimental (Plan §10.4).
          </li>
        </ul>
        <div className="flex flex-wrap items-center gap-3 text-xs">
          <select className={`${inpBase} w-auto`} value={cls} onChange={(e) => setCls(e.target.value as DataClass | "todos")}>
            <option value="todos">Todas las clases</option>
            {(Object.keys(CLASS_LABEL) as DataClass[]).map((k) => (
              <option key={k} value={k}>
                {CLASS_LABEL[k]}
              </option>
            ))}
          </select>
          <label className="flex items-center gap-1.5">
            <input type="checkbox" checked={onlyUsed} onChange={(e) => setOnlyUsed(e.target.checked)} /> Solo los que usa el escenario ({used.size})
          </label>
          <input className={`${inpBase} w-56`} placeholder="Buscar nombre o fuente" value={q} onChange={(e) => setQ(e.target.value)} />
          <span className="text-text-muted">{rows.length} parámetros</span>
        </div>
      </Card>

      <Card title="Entradas del escenario">
        <Table
          head={["Entrada", "Valor", "Clase", "Nota"]}
          text={[2, 3]}
          rows={[
            ["Capacidad", `${num(sc.capacityTd, 2)} t frescas/d`, <TagBadge key="t" tag="S" />, "Variable de diseño; la capacidad nominal sigue abierta (Plan §15.1)."],
            ["Arsénico total", ARSENIC_CASES[sc.arsenicCase].label, <TagBadge key="t" tag="S" />, ARSENIC_CASES[sc.arsenicCase].detail],
            ["Ruta", sc.plantRoute === "B" ? "B · biorrefinería" : "T · torre", <TagBadge key="t" tag="S" />, "Decisión de diseño."],
            ["Temperatura de pirólisis", `${sc.pyroT} °C`, <TagBadge key="t" tag="S" />, "Decisión de diseño."],
            ["Rendimiento de biochar", YIELD_LABEL[sc.biocharYield], <TagBadge key="t" tag="S" />, YIELD_PARAM[sc.plantRoute]],
          ]}
        />
      </Card>

      <Card title={`Parámetros del registro (${rows.length})`}>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="text-left text-text-secondary border-b border-border">
                <th className="py-1.5 pr-3">Parámetro</th>
                <th className="py-1.5 pr-3">Clase</th>
                <th className="py-1.5 pr-3 text-right">Valor central</th>
                <th className="py-1.5 pr-3">Distribución</th>
                <th className="py-1.5 pr-3">Unidad</th>
                <th className="py-1.5 pr-3">Fuente y cómo se obtuvo</th>
              </tr>
            </thead>
            <tbody>
              {rows.map((p) => (
                <tr key={p.name} className="border-b border-border/60 align-top">
                  <td className="py-1 pr-3 font-data">
                    {p.name}
                    {overridden.has(p.name) && <span className="block text-[10px] text-accent">el escenario lo cambia</span>}
                  </td>
                  <td className="py-1 pr-3">
                    <TagBadge tag={p.tag} />
                  </td>
                  <td className="py-1 pr-3 text-right font-data">{valueText(p)}</td>
                  <td className="py-1 pr-3 font-data text-[11px]">{rangeText(p)}</td>
                  <td className="py-1 pr-3 text-[11px]">{p.unit}</td>
                  <td className="py-1 pr-3 text-[11px] max-w-md">
                    {p.source
                      .split(/;\s*/)
                      .map((k) => SOURCES[k]?.cite ?? k)
                      .join("; ")}
                    {p.how && <span className="block text-text-muted">{p.how}</span>}
                    {p.conflict && <span className="block text-deficit">Conflicto: {p.conflict}</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      <Card title="Supuestos dentro del código del modelo">
        <Table head={["Supuesto", "Valor", "Dónde"]} text={[2]} rows={CODE_ASSUMPTIONS.map((a) => [a.what, a.value, a.where])} />
        <p className="text-[11px] text-text-muted mt-2">Todos son supuestos (S) heredados del modelo Python (pyrocell/src/pyrocell). Deben pasar al registro con fuente o medición.</p>
      </Card>
    </>
  );
}
