import { Fragment, type ReactNode } from "react";
import { LINE } from "../engine/params";
import { ARSENIC_CASES, YIELD_LABEL, type Evaluation } from "../engine/scenario";
import { Card } from "./ui";
import { num, pct, usd } from "./format";

type Row = [string, (e: Evaluation) => ReactNode];
const GROUPS: [string, Row[]][] = [
  [
    "Escenario",
    [
      ["Capacidad (t frescas/d)", (e) => num(e.sc.capacityTd, 2)],
      ["Ruta", (e) => (e.sc.plantRoute === "B" ? "B · biorrefinería" : "T · torre")],
      ["Arsénico", (e) => ARSENIC_CASES[e.sc.arsenicCase].label],
      ["Rendimiento de biochar", (e) => YIELD_LABEL[e.sc.biocharYield]],
      ["Pirólisis (°C)", (e) => e.sc.pyroT],
      ["Secador", (e) => (e.sc.dryer === "heated" ? "aire caliente" : "pasivo")],
    ],
  ],
  [
    "Productos (kg/d)",
    [
      ["Biochar", (e) => num(e.r.products.biochar)],
      ["Alginato", (e) => num(e.r.products.alginate)],
      ["Fucoidano crudo", (e) => num(e.r.products.fucoidan)],
      ["Película", (e) => num(e.r.products.film)],
      ["Metano (a caldera)", (e) => num(e.r.products.CH4)],
    ],
  ],
  [
    "Agua y energía",
    [
      ["Agua nueva (m³/d)", (e) => num((e.r.water.in.wash + e.r.water.in.extraction + e.r.water.in.film) / 1000, 2)],
      ["Agua evaporada (m³/d)", (e) => num(e.r.evapKg / 1000, 2)],
      ["Demanda térmica (GJ/d)", (e) => num(e.r.energy.demandMJ / 1000, 2)],
      ["Autosuficiencia térmica", (e) => pct(e.r.energy.selfSufficiency)],
      ["Combustible externo (GJ/d)", (e) => num(e.r.energy.externalFuelMJ / 1000, 2)],
      ["Electricidad (kWh/d)", (e) => num(e.r.energy.elecKWh, 0)],
    ],
  ],
  [
    "Arsénico",
    [
      ["As en biochar (mg/kg MS)", (e) => num(e.r.arsenic.mgkg.biochar, 1)],
      ["As volatilizado (g/d)", (e) => num(e.r.arsenic.outG.pyrogas, 2)],
      ["Cierre del balance de As", (e) => (Math.abs(e.r.arsenic.closure) < 1e-6 ? "✓" : "✗")],
    ],
  ],
  [
    "Dimensionamiento preliminar",
    [
      ["Área de secado (m² de cama)", (e) => num(e.scale.bedM2, 0)],
      ["Carros de secado (20 m²)", (e) => e.scale.carts],
      [`Líneas de ${LINE.machinery_t_d} t/d`, (e) => e.scale.lines],
      ...Object.entries(LINE.options).map(([k, o]) => [`Cabe en ${o.label} (${o.carts} carros)`, (e: Evaluation) => (e.scale.fits[k] ? "sí" : "no")] as Row),
    ],
  ],
  [
    "Economía preliminar (USD)",
    [
      ["Ingresos/año", (e) => usd(e.econ.revenue.total)],
      ["Costos/año", (e) => usd(e.econ.costs.total)],
      ["CAPEX", (e) => usd(e.econ.capex)],
      ["VAN", (e) => usd(e.econ.npv)],
      ["TIR", (e) => (e.econ.irr === null ? "no recupera" : pct(e.econ.irr))],
      ["Costo por t fresca", (e) => usd(e.econ.costPerTFresh)],
    ],
  ],
];

export function Compare({ evals, activeId, onSelect }: { evals: Evaluation[]; activeId: string; onSelect: (id: string) => void }) {
  return (
    <Card title="Comparación de escenarios">
      <div className="overflow-x-auto">
        <table className="w-full text-xs">
          <thead>
            <tr className="border-b border-border">
              <th className="text-left py-1.5 pr-3 text-text-secondary">Indicador</th>
              {evals.map((e) => (
                <th key={e.sc.id} className={`text-right py-1.5 pr-3 ${e.sc.id === activeId ? "text-accent" : ""}`}>
                  <button type="button" onClick={() => onSelect(e.sc.id)} className="hover:underline">
                    {e.sc.name}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {GROUPS.map(([g, rows]) => (
              <Fragment key={g}>
                <tr>
                  <td colSpan={evals.length + 1} className="pt-3 pb-1 font-semibold text-text-secondary">
                    {g}
                  </td>
                </tr>
                {rows.map(([label, f]) => (
                  <tr key={`${g}-${label}`} className="border-b border-border/60">
                    <td className="py-1 pr-3">{label}</td>
                    {evals.map((e) => (
                      <td key={e.sc.id} className="py-1 pr-3 text-right font-data">
                        {f(e)}
                      </td>
                    ))}
                  </tr>
                ))}
              </Fragment>
            ))}
          </tbody>
        </table>
      </div>
      <p className="text-[11px] text-text-muted mt-2">
        Todos los resultados son calculados (E) con los supuestos del registro. Las diferencias entre escenarios dicen qué variable pesa más; los valores absolutos no están
        validados con laboratorio.
      </p>
    </Card>
  );
}
