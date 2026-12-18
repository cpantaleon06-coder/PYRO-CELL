import type { EconInputs } from "../engine/economics";
import { bounds } from "../engine/params";
import type { Evaluation, Scenario } from "../engine/scenario";
import { Field, inp } from "./ScenarioForm";
import { Card, Kpi, Table } from "./ui";
import { num, pct, usd } from "./format";

export function Economics({ ev, onChange }: { ev: Evaluation; onChange: (sc: Scenario) => void }) {
  const e = ev.econ;
  const sc = ev.sc;
  const setE = <K extends keyof EconInputs>(k: K, v: number) => onChange({ ...sc, econ: { ...sc.econ, [k]: v } });
  const b = (n: string) => {
    const x = bounds(n);
    return `${num(x.low, 2)}–${num(x.high, 2)}`;
  };
  return (
    <>
      <div className="mb-4 rounded border border-energy/40 bg-energy/5 px-4 py-3 text-xs">
        <b>Evaluación preliminar.</b> Todas las entradas económicas son supuestos (S). CAPEX y OPEX se escalan desde una planta de 20 000 t MS/año (FLORES2025, no verificado). Sirve
        para comparar escenarios entre sí, no para decidir una inversión (Plan §9 y §13.2).
      </div>
      <Card title="Indicadores">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <Kpi label="Ingresos por ventas" value={`${usd(e.revenue.total)}/año`} />
          <Kpi label="Costos de operación" value={`${usd(e.costs.total)}/año`} />
          <Kpi label="Flujo de caja anual" value={`${usd(e.cashFlow)}/año`} sub="antes de impuestos" />
          <Kpi label="CAPEX escalado" value={usd(e.capex)} sub={`${num(e.dmTyr, 0)} t MS/año`} />
          <Kpi label={`VAN (${pct(sc.econ.discountRate, 0)}, ${sc.econ.years} años)`} value={usd(e.npv)} />
          <Kpi label="TIR" value={e.irr === null ? "no recupera" : pct(e.irr)} />
          <Kpi label="Recuperación simple" value={e.paybackYears === null ? "no recupera" : `${num(e.paybackYears, 1)} años`} />
          <Kpi label="Costo por t fresca" value={usd(e.costPerTFresh)} sub="OPEX + CRF × CAPEX" />
        </div>
      </Card>
      <div className="grid md:grid-cols-2 gap-4">
        <Card title="Ingresos (USD/año)">
          <Table
            head={["Producto", "USD/año"]}
            rows={[
              ["Alginato", usd(e.revenue.alginate)],
              ["Fucoidano crudo", usd(e.revenue.fucoidan)],
              ["Biochar", usd(e.revenue.biochar)],
            ]}
            foot={["Total", usd(e.revenue.total)]}
          />
        </Card>
        <Card title="Costos (USD/año)">
          <Table
            head={["Concepto", "USD/año"]}
            rows={[
              ["OPEX por t de MS (FLORES2025 escalado)", usd(e.costs.opex)],
              ["Combustible externo", usd(e.costs.fuel)],
              ["Electricidad", usd(e.costs.elec)],
              ["Gasto fijo", usd(e.costs.overhead)],
            ]}
            foot={["Total", usd(e.costs.total)]}
          />
        </Card>
      </div>
      <Card title="Supuestos económicos (editables)">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3 text-xs">
          <Field label="Alginato (USD/kg)" tag="S" hint={`registro ${b("alginate_price_usd")}`}>
            <input type="number" step={0.1} className={inp} value={sc.econ.alginateUsdKg} onChange={(x) => setE("alginateUsdKg", Number(x.target.value))} />
          </Field>
          <Field label="Fucoidano crudo (USD/kg)" tag="S" hint="TNO2026 30 EUR/kg (precio de fucoidano) × 1.08">
            <input type="number" step={0.5} className={inp} value={Math.round(sc.econ.fucoidanUsdKg * 100) / 100} onChange={(x) => setE("fucoidanUsdKg", Number(x.target.value))} />
          </Field>
          <Field label="Biochar (USD/t)" tag="S" hint={`registro ${b("biochar_price")}`}>
            <input type="number" step={10} className={inp} value={sc.econ.biocharUsdT} onChange={(x) => setE("biocharUsdT", Number(x.target.value))} />
          </Field>
          <Field label="Electricidad (USD/kWh)" tag="S" hint={`registro ${b("elec_price")}`}>
            <input type="number" step={0.01} className={inp} value={sc.econ.elecUsdKWh} onChange={(x) => setE("elecUsdKWh", Number(x.target.value))} />
          </Field>
          <Field label="Combustible (USD/GJ)" tag="S" hint={`registro ${b("external_fuel_price")}`}>
            <input type="number" step={0.5} className={inp} value={sc.econ.fuelUsdGJ} onChange={(x) => setE("fuelUsdGJ", Number(x.target.value))} />
          </Field>
          <Field label="Factor de CAPEX" tag="S" hint="Sensibilidad: 1 = CAPEX escalado sin cambios">
            <input type="number" step={0.1} min={0.1} className={inp} value={sc.econ.capexFactor} onChange={(x) => setE("capexFactor", Number(x.target.value))} />
          </Field>
          <Field label="Tasa de descuento" tag="S">
            <input type="number" step={0.01} min={0} className={inp} value={sc.econ.discountRate} onChange={(x) => setE("discountRate", Number(x.target.value))} />
          </Field>
          <Field label="Horizonte (años)" tag="S">
            <input type="number" step={1} min={1} max={30} className={inp} value={sc.econ.years} onChange={(x) => setE("years", Math.max(1, Math.round(Number(x.target.value))))} />
          </Field>
        </div>
        <ul className="text-[11px] text-text-muted mt-3 list-disc pl-5 space-y-0.5">
          {e.notes.map((n) => (
            <li key={n}>{n}</li>
          ))}
        </ul>
      </Card>
    </>
  );
}
