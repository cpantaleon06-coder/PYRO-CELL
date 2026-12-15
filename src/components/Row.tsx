import type { ReactNode } from "react";
import type { SourceTag } from "../lib/constants";

/** Fila etiqueta / valor de los paneles, con etiqueta V/E/S/P opcional. */
export function Row({ label, value, accent, tag }: { label: ReactNode; value: string; accent?: "surplus" | "deficit"; tag?: SourceTag }) {
  const color = accent === "surplus" ? "text-surplus" : accent === "deficit" ? "text-deficit" : "text-text-primary";
  return (
    <div className="flex justify-between items-baseline gap-4">
      <span className="text-text-secondary">
        {label}
        {tag && <span className="ml-1.5 text-[10px] font-data border border-border rounded px-1 text-text-muted">{tag}</span>}
      </span>
      <span className={`font-data text-right ${color}`}>{value}</span>
    </div>
  );
}
