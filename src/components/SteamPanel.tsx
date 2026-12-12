import { useMemo, useState } from "react";
import { useI18n } from "../i18n/context";
import { f } from "../i18n/format";
import {
  computeEnergyBalance,
  computeMassBalance,
  computeSteamPower,
  PLANT_REFERENCE,
  PYROLYSIS_BASES,
  scenarioId,
  STEAM_CONSTANTS,
  type OperatingPoint,
  type PyrolysisBasis,
  type Tag,
} from "../lib/constants";

interface SteamPanelProps {
  reactorTempC: number;
  basis: PyrolysisBasis;
  op: OperatingPoint;
}

/** Cogeneración con vapor: caldera alimentada con combustibles del mismo sargazo,
 *  turbina de contrapresión y vapor de escape hacia el secado de la Etapa 2. */
export function SteamPanel({ reactorTempC, basis, op }: SteamPanelProps) {
  const { t, n, p } = useI18n();
  const s = t.dash.steam;
  const [burnPct, setBurnPct] = useState(0);

  const mass = useMemo(
    () =>
      computeMassBalance(
        op.freshKgPerDay,
        PLANT_REFERENCE.initialMoisturePct,
        PLANT_REFERENCE.targetMoisturePctStage1,
        PLANT_REFERENCE.targetMoisturePctStage2
      ),
    [op.freshKgPerDay]
  );
  const energy = useMemo(() => computeEnergyBalance(mass, reactorTempC, basis), [mass, reactorTempC, basis]);
  const steam = useMemo(
    () =>
      computeSteamPower(mass, {
        basis,
        reactorTempC,
        burnFraction: burnPct / 100,
        fuelMoisturePct: PLANT_REFERENCE.targetMoisturePctStage2,
        dryingHeatDemandMJ: energy.stage2EnergyRequiredMJ,
      }),
    [mass, basis, reactorTempC, burnPct, energy.stage2EnergyRequiredMJ]
  );

  const gasTag = PYROLYSIS_BASES[basis].gasTag;
  const noFuel = steam.boilerFuelMJ <= 0;

  return (
    <div className="bg-bg-panel border border-border rounded-lg p-5 mb-4">
      <div className="flex items-baseline justify-between gap-2 flex-wrap mb-1">
        <p className="font-display font-semibold text-base">{s.title}</p>
        <span className="text-xs font-data text-text-secondary" title={s.scenarioHint}>
          {s.scenario} {scenarioId(basis, burnPct / 100, reactorTempC)}
        </span>
      </div>
      <p className="text-xs text-text-muted mb-4">{s.intro}</p>

      <label htmlFor="burn-frac" className="text-xs text-text-secondary block mb-1.5">
        {s.burn} <span className="text-accent font-data">{p(burnPct)}</span>
      </label>
      <input
        id="burn-frac"
        type="range"
        min={0}
        max={50}
        step={5}
        value={burnPct}
        onChange={(ev) => setBurnPct(Number(ev.target.value))}
        className="w-full mb-1 accent-accent"
      />
      <p className="text-xs text-text-muted mb-4">{s.burnHint}</p>

      <p className={`text-xs mb-4 ${noFuel ? "text-deficit" : "text-text-muted"}`}>
        {noFuel
          ? s.noFuel
          : f(s.summary, n(steam.electricityKWh, 1), n(steam.averageElectricKW, 2), p(Math.min(steam.dryingHeatCoverage, 9.99) * 100))}
      </p>

      <div className="space-y-2 text-sm border-t border-border pt-3">
        <Row label={s.rows.pyroGas} value={`${n(steam.pyroGasMJ)} MJ`} tag={gasTag} />
        <Row label={s.rows.pyroHeat} value={`${n(steam.pyroHeatDemandMJ)} MJ`} tag={PYROLYSIS_BASES[basis].heatTag} />
        <Row label={s.rows.directFuel} value={`${n(Math.max(0, steam.directFuelMJ))} MJ`} tag="S" />
        {steam.uncoveredPyroDeficitMJ > 0 && (
          <Row label={s.rows.uncovered} value={`${n(steam.uncoveredPyroDeficitMJ)} MJ`} accent="deficit" tag="E" />
        )}
        <Row label={s.rows.boilerFuel} value={`${n(steam.boilerFuelMJ)} MJ`} tag="E" />
        <Row label={s.rows.steam} value={`${n(steam.steamMJ)} MJ`} tag="E" />
        <Row
          label={s.rows.electricity}
          value={`${n(steam.electricityKWh, 1)} kWh · ${n(steam.averageElectricKW, 2)} kW`}
          accent={steam.electricityKWh > 0 ? "surplus" : undefined}
          tag="E"
        />
        <Row label={s.rows.usefulHeat} value={`${n(steam.usefulHeatMJ)} MJ`} tag="E" />
        <Row
          label={s.rows.dryingCoverage}
          value={p(Math.min(steam.dryingHeatCoverage, 9.99) * 100)}
          accent={steam.dryingHeatCoverage >= 1 ? "surplus" : "deficit"}
          tag="E"
        />
        {steam.burnedDryKg > 0 && (
          <Row label={s.rows.biocharLost} value={`${n(steam.biocharLostKg, 1)} kg`} accent="deficit" tag="E" />
        )}
      </div>

      {steam.belowCommercialScale && !noFuel && (
        <p className="text-xs text-deficit mt-3">
          {f(s.scaleWarning, n(steam.averageElectricKW, 2), n(STEAM_CONSTANTS.smallestCommercialTurbineKW))}
        </p>
      )}
      <p className="text-xs text-text-muted mt-3">{s.sources}</p>
      <p className="text-xs text-text-muted mt-1">{s.tagsLegend}</p>
    </div>
  );
}

function Row({
  label,
  value,
  accent,
  tag,
}: {
  label: string;
  value: string;
  accent?: "surplus" | "deficit";
  tag?: Tag;
}) {
  const color = accent === "surplus" ? "text-surplus" : accent === "deficit" ? "text-deficit" : "text-text-primary";
  return (
    <div className="flex justify-between items-baseline gap-4">
      <span className="text-text-secondary">
        {label}
        {tag && (
          <span className="ml-1.5 text-[10px] font-data border border-border rounded px-1 text-text-muted">{tag}</span>
        )}
      </span>
      <span className={`font-data text-right ${color}`}>{value}</span>
    </div>
  );
}
