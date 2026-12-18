import type { ReactNode } from "react";
import { dataClass, type Tag } from "../engine/params";
import { CLASS_LABEL } from "./format";

const CLASS_STYLE: Record<string, string> = {
  medido: "bg-surplus/15 text-surplus border-surplus/40",
  bibliografico: "bg-accent/10 text-accent border-accent/30",
  supuesto: "bg-energy/10 text-energy border-energy/40",
  calculado: "bg-water/10 text-water border-water/40",
};

/** Etiqueta de clase de dato (Plan §10.4). P se muestra como supuesto pendiente de medición. */
export function TagBadge({ tag }: { tag: Tag | "M" }) {
  const c = dataClass(tag);
  const title = tag === "P" ? "Supuesto pendiente: necesita laboratorio o cotización (P)" : `${CLASS_LABEL[c]} (${tag})`;
  return (
    <span title={title} className={`inline-block border rounded px-1.5 py-0.5 text-[10px] font-semibold whitespace-nowrap ${CLASS_STYLE[c]}`}>
      {CLASS_LABEL[c]}
      {tag === "P" ? " · pendiente" : ""}
    </span>
  );
}

export function Card({ title, children, right }: { title: string; children: ReactNode; right?: ReactNode }) {
  return (
    <section className="bg-bg-panel border border-border rounded-lg p-5 mb-4">
      <div className="flex items-start justify-between gap-3 mb-3 flex-wrap">
        <h2 className="font-display font-semibold text-base">{title}</h2>
        {right}
      </div>
      {children}
    </section>
  );
}

export function Kpi({ label, value, sub, tag = "E" }: { label: string; value: string; sub?: string; tag?: Tag }) {
  return (
    <div className="border border-border rounded-md px-3 py-2">
      <div className="flex items-center justify-between gap-2">
        <p className="text-[11px] text-text-secondary">{label}</p>
        <TagBadge tag={tag} />
      </div>
      <p className="font-data text-lg font-semibold mt-0.5">{value}</p>
      {sub && <p className="text-[11px] text-text-muted">{sub}</p>}
    </div>
  );
}

/** Tabla simple. Por defecto la primera columna va a la izquierda y las demás a la derecha (cifras);
 *  `text` lista columnas de texto que van a la izquierda. */
export function Table({ head, rows, foot, text = [] }: { head: ReactNode[]; rows: ReactNode[][]; foot?: ReactNode[]; text?: number[] }) {
  const cls = (j: number, base: string) => (j > 0 && !text.includes(j) ? `${base} text-right font-data` : base);
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-xs">
        <thead>
          <tr className="text-left text-text-secondary border-b border-border">
            {head.map((h, i) => (
              <th key={i} className={`py-1.5 pr-3 font-semibold ${i > 0 && !text.includes(i) ? "text-right" : ""}`}>
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i} className="border-b border-border/60">
              {r.map((c, j) => (
                <td key={j} className={cls(j, "py-1 pr-3")}>
                  {c}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
        {foot && (
          <tfoot>
            <tr className="font-semibold">
              {foot.map((c, j) => (
                <td key={j} className={cls(j, "py-1.5 pr-3")}>
                  {c}
                </td>
              ))}
            </tr>
          </tfoot>
        )}
      </table>
    </div>
  );
}

/** Estado de un cierre de balance: cierra si |error relativo| < 1e-6. */
export function Closure({ err, label = "Error de cierre" }: { err: number; label?: string }) {
  const ok = Math.abs(err) < 1e-6;
  return (
    <span className={`text-xs font-data ${ok ? "text-surplus" : "text-deficit"}`}>
      {label}: {Math.abs(err) < 1e-12 ? "0" : err.toExponential(1)} {ok ? "✓ cierra" : "✗ no cierra"}
    </span>
  );
}

