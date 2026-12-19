import { useMemo, useState } from "react";
import { useI18n } from "../i18n/context";
import { LangSwitch } from "./LangSwitch";
import { LineSwitch } from "./LineSwitch";
import { EconomicPanel } from "./EconomicPanel";
import { EnergyPanel } from "./EnergyPanel";
import { SteamPanel } from "./SteamPanel";
import { MonitoringPanel } from "./MonitoringPanel";
import { OperatingNarrative } from "./OperatingNarrative";
import { SeasonalityBar } from "./SeasonalityBar";
import { ValidationPanel } from "./ValidationPanel";
import {
  bufferTargetKgFor,
  computeOperatingPoint,
  DEFAULT_LINE_OPTION,
  type LineOptionId,
  type YearType,
} from "../lib/constants";
import { DEFAULT_ROUTE, modelCase, type Route } from "../lib/results";

// 2026, confirmado año récord por USF Sargassum Watch System
const YEAR_TYPE: YearType = "record";

export function Dashboard({ onBack }: { onBack: () => void }) {
  // Estado global de simulación. El mes y el colchón mandan sobre TODOS los módulos
  // (antes el mes vivía dentro de la barra de estacionalidad y no salía de ahí, y el
  // panel de monitoreo tenía un segundo selector de mes que lo contradecía).
  const { t } = useI18n();
  const [month, setMonth] = useState("Sep");
  // Opción de la línea (200 / 400 m²): fija el caudal nominal de todos los paneles.
  const [lineId, setLineId] = useState<LineOptionId>(DEFAULT_LINE_OPTION);
  // Ruta de proceso: B biorrefinería (base) o T torre. Con la opción, elige el caso del modelo.
  const [route, setRoute] = useState<Route>(DEFAULT_ROUTE);
  const mc = modelCase(lineId, route);
  // Caudal nominal del caso del modelo: en la ruta T no hay residuo que secar, así que el
  // 200 m² seca más (1.15 t/día en vez de 0.69); el 400 m² queda en 2.0 por la maquinaria.
  const nominalKgPerDay = mc.fresh_t_d * 1000;
  const [bufferLevelKg, setBufferLevelKg] = useState<number>(bufferTargetKgFor(nominalKgPerDay));
  // el colchón escala con el caudal nominal de la opción y la ruta
  const changeCase = (id: LineOptionId, r: Route) => {
    setLineId(id);
    setRoute(r);
    setBufferLevelKg(bufferTargetKgFor(modelCase(id, r).fresh_t_d * 1000));
  };
  // Punto de operación del mes: traduce el ritmo del reactor a caudal real de planta.
  const op = useMemo(
    () => computeOperatingPoint(month, bufferLevelKg, YEAR_TYPE, nominalKgPerDay),
    [month, bufferLevelKg, nominalKgPerDay]
  );

  return (
    <main className="min-h-screen bg-bg-deep text-text-primary font-body px-6 py-8 max-w-5xl mx-auto">
      <header className="mb-6 flex items-start justify-between gap-4 flex-wrap">
        <div>
          <button
            onClick={onBack}
            className="text-xs text-text-secondary hover:text-accent transition-colors mb-2"
          >
            {t.dash.back}
          </button>
          <h1 className="font-display font-semibold text-xl">{t.dash.title}</h1>
          <p className="text-sm text-text-secondary mt-1">
            {t.dash.subtitle}
          </p>
        </div>
        {/* Plano 3D de la planta: página estática en public/, se abre aparte para no
            competir con el dashboard ni cargar Three.js en el bundle principal. */}
        <div className="shrink-0 flex items-center gap-3 flex-wrap">
          <LangSwitch tone="light" />
          <a
            href="#/plataforma"
            className="border border-border font-display font-semibold text-sm rounded px-4 py-2 hover:bg-bg-raised transition-colors"
          >
            Engineering Platform · MVP
          </a>
          <a
            href="/planta-3d.html"
            target="_blank"
            rel="noopener noreferrer"
            className="bg-accent text-white font-display font-semibold text-sm rounded px-4 py-2 hover:opacity-90 transition-opacity"
          >
            {t.dash.view3d}
          </a>
        </div>
      </header>

      <LineSwitch
        value={lineId}
        onChange={(id) => changeCase(id, route)}
        route={route}
        onRouteChange={(r) => changeCase(lineId, r)}
        nominalKgPerDay={nominalKgPerDay}
        nominalTag={mc.nominal_tag}
      />

      <SeasonalityBar
        month={month}
        onMonthChange={setMonth}
        bufferLevelKg={bufferLevelKg}
        onBufferChange={setBufferLevelKg}
        op={op}
      />

      <OperatingNarrative month={month} bufferLevelKg={bufferLevelKg} mc={mc} op={op} />

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
        <EnergyPanel mc={mc} op={op} />
        <EconomicPanel mc={mc} op={op} />
      </div>

      <SteamPanel mc={mc} op={op} />

      <MonitoringPanel month={month} />

      <ValidationPanel />
    </main>
  );
}
