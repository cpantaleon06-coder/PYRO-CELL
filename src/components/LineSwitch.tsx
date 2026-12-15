import { useI18n } from "../i18n/context";
import { f } from "../i18n/format";
import { LINE_NAME, LINE_OPTIONS, lineOption, type LineOptionId } from "../lib/constants";

/** Selector de opción de la línea PyroCell: una línea, dos tamaños de edificio. */
export function LineSwitch({ value, onChange }: { value: LineOptionId; onChange: (id: LineOptionId) => void }) {
  const { t, n } = useI18n();
  const l = t.dash.line;
  const o = lineOption(value);
  return (
    <div className="bg-bg-panel border border-border rounded-lg px-5 py-3 mb-4 flex items-center gap-4 flex-wrap">
      <span className="text-xs text-text-secondary">{f(l.label, LINE_NAME)}</span>
      <div role="group" aria-label={l.groupLabel} className="inline-flex border border-border">
        {LINE_OPTIONS.map((opt) => {
          const on = opt.id === value;
          return (
            <button
              key={opt.id}
              type="button"
              aria-pressed={on}
              onClick={() => onChange(opt.id)}
              className={`px-3 py-1.5 text-xs font-display font-semibold transition-colors ${
                on ? "bg-accent text-white" : "text-text-secondary hover:bg-bg-raised"
              }`}
            >
              {f(l.option, n(opt.buildingM2))}
            </button>
          );
        })}
      </div>
      <span className="text-sm font-data" data-testid="line-summary">
        {f(l.summary, n(o.buildingM2), o.modules, n(o.nominalKgPerDay / 1000, 2))}{" "}
        <span className="text-xs text-text-secondary" title={l.tagHint}>
          [{o.tag}]
        </span>
      </span>
    </div>
  );
}
