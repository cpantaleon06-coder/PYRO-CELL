import { useMemo, useState } from "react";
import { Line, LineChart, ReferenceDot, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { useI18n } from "../i18n/context";
import { f, fill } from "../i18n/format";
import { BREAKEVEN_VERTEX_X, breakevenPrice, ECONOMIC_CONSTANTS, type OperatingPoint } from "../lib/constants";
import { fmtRange, range, type ModelCase } from "../lib/results";
import { Row } from "./Row";

// El precio solo es no decreciente a partir del vértice de la parábola (≈ −21.64).
// El slider (paso 1) y la curva arrancan en el entero inmediatamente superior.
const MIN_ACQUISITION_COST = Math.ceil(BREAKEVEN_VERTEX_X);

const CURVE_DATA = Array.from({ length: 25 - MIN_ACQUISITION_COST + 1 }, (_, i) => {
  const x = MIN_ACQUISITION_COST + i;
  return { x, price: Number(breakevenPrice(x).toFixed(2)) };
});

/** Precio de equilibrio y cifras de Cheatham et al. 2026 como referencia externa (otra planta),
 *  y el biochar de ESTA planta según el modelo, con su ingreso indicativo a $100/t. */
export function EconomicPanel({ mc, op }: { mc: ModelCase; op: OperatingPoint }) {
  const { t, n } = useI18n();
  const ec = t.dash.econ;
  const kgDay = t.dash.kgDay;
  const [acquisitionCost, setAcquisitionCost] = useState(2);
  const price = useMemo(() => breakevenPrice(acquisitionCost), [acquisitionCost]);

  const biochar = range(mc, (r) => r.biochar_kg, op.freshKgPerDay);
  const biocharNominal = range(mc, (r) => r.biochar_kg);
  const price100 = ECONOMIC_CONSTANTS.baselineBiocharPriceUSDPerTon;
  const revenue = { lo: (biochar.lo / 1000) * price100, hi: (biochar.hi / 1000) * price100 };

  // Signo delante del símbolo (−$23, no $-23), con el separador decimal del idioma.
  const usd = (v: number, d = 0) => `${v < 0 ? "−" : ""}$${n(Math.abs(v), d)}`;
  const acqLabel = `${usd(acquisitionCost)}/t`;

  return (
    <div className="bg-bg-panel border border-border rounded-lg p-5">
      <p className="font-display font-semibold text-base mb-1">{ec.title}</p>
      <p className="text-xs text-deficit mb-4">{ec.extRef}</p>

      <label htmlFor="acq-cost" className="text-xs text-text-secondary block mb-1.5">
        {ec.acq} <span className="text-accent font-data">{acqLabel}</span>
        <span className="text-text-muted"> {acquisitionCost < 0 ? ec.feeCharged : ec.costPaid}</span>
      </label>
      <input
        id="acq-cost"
        type="range"
        min={MIN_ACQUISITION_COST}
        max={25}
        step={1}
        value={acquisitionCost}
        onChange={(e) => setAcquisitionCost(Number(e.target.value))}
        className="w-full mb-4 accent-accent"
      />

      <div className="h-36 -mx-2 mb-4">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={CURVE_DATA} margin={{ top: 4, right: 8, bottom: 4, left: 0 }}>
            <XAxis dataKey="x" tick={{ fontSize: 10, fill: "#55606b" }} tickFormatter={(v) => usd(Number(v))} />
            <YAxis tick={{ fontSize: 10, fill: "#55606b" }} width={36} tickFormatter={(v) => n(Number(v))} />
            <Tooltip
              contentStyle={{ background: "#ffffff", border: "1px solid #e4e0d4", fontSize: 12 }}
              labelStyle={{ color: "#17202b" }}
              formatter={(v) => [`${usd(Number(v), 2)}/t`, ec.tooltipPrice]}
              labelFormatter={(l) => f(ec.tooltipAcq, `${usd(Number(l))}/t`)}
            />
            <Line type="monotone" dataKey="price" stroke="#4fb8ae" strokeWidth={2} dot={false} />
            <ReferenceDot x={acquisitionCost} y={price} r={5} fill="#e3a03c" stroke="#ffffff" strokeWidth={2} />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="space-y-2 text-sm border-t border-border pt-3">
        <Row label={ec.rows.breakeven} value={`${usd(price, 2)}/t`} />
        <Row label={ec.rows.npv} value={`+${usd(ECONOMIC_CONSTANTS.npv12yrUSD / 1e6, 2)}M`} accent="surplus" />
        <Row label={ec.rows.capital} value={usd(ECONOMIC_CONSTANTS.capitalCostUSD)} />
        <Row label={ec.rows.breakevenYear} value={f(ec.rows.year, ECONOMIC_CONSTANTS.breakevenYear)} />
      </div>

      <div className="space-y-2 text-sm border-t border-border pt-3 mt-3">
        <p className="text-xs text-text-secondary mb-1">
          {fill(ec.product,
            <span className="text-accent font-data">{t.dash.line.routes[mc.plant_route as "B" | "T"]}</span>,
            <span className="text-accent font-data">{`${n(op.freshKgPerDay)} ${kgDay}`}</span>
          )}
        </p>
        <Row
          label={ec.produced}
          value={`${fmtRange(biochar, n, 1)} ${kgDay}`}
          accent={op.reactorRatePct < 100 ? "deficit" : undefined}
          tag="E"
        />
        {op.reactorRatePct < 100 && (
          <Row
            label={ec.loss}
            value={`−${fmtRange({ lo: biocharNominal.lo - biochar.lo, hi: biocharNominal.hi - biochar.hi }, n, 1)} ${kgDay}`}
            accent="deficit"
            tag="E"
          />
        )}
        <Row
          label={f(ec.revenue, usd(price100))}
          value={`${usd(revenue.lo, 2)}–${usd(revenue.hi, 2)}/${kgDay.split("/")[1]}`}
          tag="S"
        />
      </div>

      <p className="text-xs text-text-muted mt-3">{ec.note}</p>
    </div>
  );
}
