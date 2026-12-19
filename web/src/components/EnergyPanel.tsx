import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useI18n } from "../i18n/context";
import { f } from "../i18n/format";
import type { OperatingPoint } from "../lib/constants";
import { fmtRange, range, type ModelCase, type Run } from "../lib/results";
import { Row } from "./Row";

/** Masa y secado del día según el modelo (caso de la opción y la ruta elegidas, al caudal del mes). */
export function EnergyPanel({ mc, op }: { mc: ModelCase; op: OperatingPoint }) {
  const { t, n, p } = useI18n();
  const e = t.dash.energy;
  const F = op.freshKgPerDay;
  const R = (pick: (r: Run) => number, d = 0) => fmtRange(range(mc, pick, F), n, d);
  const k = F / (mc.fresh_t_d * 1000);
  const area = mc.runs.low.drying_area_m2; // agua y área no dependen del rendimiento de biochar
  const need = (rate: "3" | "5", s: "S" | "R") => area[`needed_at_${rate}`][s] * k;
  const chartData = (["S", "R"] as const).map((s) => ({
    stage: e.chart[s],
    available: area.available[s],
    needed3: Math.round(need("3", s)),
    needed5: Math.round(need("5", s)),
  }));
  const short = (["S", "R"] as const).filter((s) => need("3", s) > area.available[s] + 1e-6);
  const yp = mc.yield_points;

  return (
    <div className="bg-bg-panel border border-border rounded-lg p-5">
      <div className="flex items-baseline justify-between gap-2 flex-wrap mb-1">
        <p className="font-display font-semibold text-base">{e.title}</p>
        <span className="text-xs font-data text-text-secondary">
          {n(F)} {t.dash.kgDay}
        </span>
      </div>
      <p className="text-xs text-text-muted mb-4">
        {op.reactorRatePct >= 100 ? e.nominal : f(e.scaled, p(op.reactorRatePct))}
      </p>

      <p className="text-xs text-text-secondary mb-1">{e.areaTitle}</p>
      <div className="h-44 -mx-2 mb-2">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} margin={{ top: 4, right: 8, bottom: 4, left: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e4e0d4" vertical={false} />
            <XAxis dataKey="stage" tick={{ fontSize: 10, fill: "#55606b" }} />
            <YAxis tick={{ fontSize: 10, fill: "#55606b" }} width={34} tickFormatter={(v) => n(Number(v))} />
            <Tooltip
              contentStyle={{ background: "#ffffff", border: "1px solid #e4e0d4", fontSize: 12 }}
              formatter={(v, name) => [`${n(Number(v))} m²`, String(name)]}
            />
            <Legend wrapperStyle={{ fontSize: 10 }} />
            <Bar dataKey="available" name={e.chart.available} fill="#4fb8ae" />
            <Bar dataKey="needed3" name={e.chart.needed3} fill="#e3a03c" />
            <Bar dataKey="needed5" name={e.chart.needed5} fill="#f0c987" />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <p className={`text-xs mb-4 ${short.length ? "text-deficit" : "text-surplus"}`}>
        {short.length
          ? short.map((s) => f(e.areaShort, e.chart[s], n(need("3", s)), n(area.available[s]))).join(" ")
          : e.areaOk}
      </p>

      <div className="space-y-2 text-sm border-t border-border pt-3">
        <Row label={e.rows.dm} value={`${R((r) => r.dry_matter_kg)} kg`} tag="E" />
        <Row label={e.rows.water1} value={`${R((r) => r.fresh_kg - r.cake_kg)} kg`} tag="E" />
        <Row label={e.rows.waterS} value={`${R((r) => r.water_evap_S_kg)} kg`} tag="E" />
        {mc.plant_route === "B" && <Row label={e.rows.waterR} value={`${R((r) => r.water_evap_R_kg)} kg`} tag="E" />}
        <Row label={e.rows.bale} value={`${R((r) => r.bale_kg)} kg`} tag="E" />
        {mc.plant_route === "B" && (
          <>
            <Row label={e.rows.alginate} value={`${R((r) => r.alginate_kg, 1)} kg`} tag="E" />
            <Row label={e.rows.fucoidan} value={`${R((r) => r.fucoidan_kg, 1)} kg`} tag="E" />
          </>
        )}
        <Row label={e.rows.biochar} value={`${R((r) => r.biochar_kg, 1)} kg`} accent="surplus" tag="E" />
        <Row label={e.rows.biooil} value={`${R((r) => r.biooil_kg, 1)} kg`} tag="E" />
        <Row label={e.rows.ch4} value={`${R((r) => r.CH4_kg, 1)} kg`} tag="E" />
        <Row label={e.rows.asBiochar} value={`${fmtRange(range(mc, (r) => r.As_mgkg.biochar), n)} mg/kg`} accent="deficit" tag="E" />
      </div>
      <p className="text-xs text-text-muted mt-3">
        {f(e.rangeNote, mc.yield_param, n(yp.low, 3), n(yp.high, 3))}
      </p>
    </div>
  );
}
