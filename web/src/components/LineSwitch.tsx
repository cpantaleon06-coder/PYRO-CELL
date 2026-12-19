import { useI18n } from "../i18n/context";
import { f } from "../i18n/format";
import { LINE_NAME, LINE_OPTIONS, lineOption, type LineOptionId } from "../lib/constants";
import { RESULTS_GIT, ROUTES, type Route } from "../lib/results";

interface Props {
  value: LineOptionId;
  onChange: (id: LineOptionId) => void;
  route: Route;
  onRouteChange: (r: Route) => void;
  nominalKgPerDay: number;
  nominalTag: string;
}

/** Selector de la planta: opción de la línea (200 / 400 m²) y ruta de proceso (B / T). */
export function LineSwitch({ value, onChange, route, onRouteChange, nominalKgPerDay, nominalTag }: Props) {
  const { t, n } = useI18n();
  const l = t.dash.line;
  const o = lineOption(value);
  return (
    <div className="bg-bg-panel border border-border rounded-lg px-5 py-3 mb-4 flex items-center gap-4 flex-wrap">
      <span className="text-xs text-text-secondary">{f(l.label, LINE_NAME)}</span>
      <Group label={l.groupLabel} items={LINE_OPTIONS.map((x) => [x.id, f(l.option, n(x.buildingM2))])} value={value} onChange={onChange} />
      <Group label={l.routeLabel} items={ROUTES.map((r) => [r, l.routes[r]])} value={route} onChange={onRouteChange} />
      <span className="text-sm font-data" data-testid="line-summary">
        {f(l.summary, n(o.buildingM2), o.modules, n(nominalKgPerDay / 1000, 2))}{" "}
        <span className="text-xs text-text-secondary" title={l.tagHint}>
          [{nominalTag}]
        </span>
      </span>
      <span className="text-xs text-text-muted w-full" data-testid="model-source">
        {f(l.modelSource, RESULTS_GIT)}
      </span>
    </div>
  );
}

function Group<T extends string>({ label, items, value, onChange }: { label: string; items: [T, string][]; value: T; onChange: (v: T) => void }) {
  return (
    <div role="group" aria-label={label} className="inline-flex border border-border">
      {items.map(([id, text]) => {
        const on = id === value;
        return (
          <button
            key={id}
            type="button"
            aria-pressed={on}
            onClick={() => onChange(id)}
            className={`px-3 py-1.5 text-xs font-display font-semibold transition-colors ${
              on ? "bg-accent text-white" : "text-text-secondary hover:bg-bg-raised"
            }`}
          >
            {text}
          </button>
        );
      })}
    </div>
  );
}
