import { useI18n } from "../i18n/context";
import { f } from "../i18n/format";
import type { OperatingPoint } from "../lib/constants";
import { fmtRange, range, type ModelCase, type Run } from "../lib/results";
import { Row } from "./Row";

/** Balance de energía del día según el modelo: calor que pide la planta contra el que dan
 *  los combustibles del propio sargazo (biogás, gas y bio-aceite de pirólisis). */
export function SteamPanel({ mc, op }: { mc: ModelCase; op: OperatingPoint }) {
  const { t, n } = useI18n();
  const s = t.dash.steam;
  const F = op.freshKgPerDay;
  const R = (pick: (r: Run) => number) => fmtRange(range(mc, pick, F), n);
  const self = range(mc, (r) => r.self_sufficiency * 100, F, true);

  return (
    <div className="bg-bg-panel border border-border rounded-lg p-5 mb-4">
      <p className="font-display font-semibold text-base mb-1">{s.title}</p>
      <p className="text-xs text-text-muted mb-4">{s.intro}</p>

      <p className={`text-sm mb-4 ${self.hi < 100 ? "text-deficit" : "text-surplus"}`}>
        {f(s.summary, `${fmtRange(self, n)} %`, R((r) => r.external_fuel_MJ))}
      </p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-x-8 gap-y-2 text-sm border-t border-border pt-3">
        <div className="space-y-2">
          <p className="text-xs text-text-muted">{s.demandTitle}</p>
          <Row label={s.rows.drying} value={`${R((r) => r.drying_MJ)} MJ`} tag="E" />
          {mc.plant_route === "B" && <Row label={s.rows.extraction} value={`${R((r) => r.extraction_MJ)} MJ`} tag="E" />}
          <Row label={s.rows.pyroDuty} value={`${R((r) => r.pyro_duty_MJ)} MJ`} tag="E" />
          <Row label={s.rows.demand} value={`${R((r) => r.demand_MJ)} MJ`} tag="E" />
        </div>
        <div className="space-y-2">
          <p className="text-xs text-text-muted">{s.supplyTitle}</p>
          <Row label={s.rows.biogas} value={`${R((r) => r.biogas_MJ)} MJ`} tag="E" />
          <Row label={s.rows.pyrogas} value={`${R((r) => r.pyrogas_MJ)} MJ`} tag="E" />
          <Row label={s.rows.oil} value={`${R((r) => r.oil_MJ)} MJ`} tag="E" />
          <Row label={s.rows.supply} value={`${R((r) => r.supply_MJ)} MJ`} accent="surplus" tag="E" />
        </div>
      </div>
      <div className="space-y-2 text-sm border-t border-border pt-3 mt-3">
        <Row label={s.rows.external} value={`${R((r) => r.external_fuel_MJ)} MJ`} accent="deficit" tag="E" />
        <Row label={s.rows.self} value={`${fmtRange(self, n)} %`} accent={self.hi < 100 ? "deficit" : "surplus"} tag="E" />
        <Row label={s.rows.elec} value={`${R((r) => r.elec_kWh)} kWh`} tag="E" />
      </div>
      <p className="text-xs text-text-muted mt-3">
        {f(s.volNote, R((r) => r.volatiles_MJ_at_2p9), R((r) => r.pyrogas_MJ + r.oil_MJ))}
      </p>
      <p className="text-xs text-text-muted mt-1">{s.tagsLegend}</p>
    </div>
  );
}
