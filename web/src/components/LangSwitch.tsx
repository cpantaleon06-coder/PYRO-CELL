import { useI18n } from "../i18n/context";
import { LANGS } from "../lib/lang";

/** Selector de idioma en píldora. `tone` adapta el contraste al fondo. */
export function LangSwitch({ tone = "light" }: { tone?: "dark" | "light" }) {
  const { lang, setLang, t } = useI18n();
  const frame = tone === "dark" ? "bg-white/10" : "bg-black/5";
  const idle = tone === "dark" ? "text-paper-ink/75 hover:text-white" : "text-text-secondary hover:text-text-primary";
  return (
    <div role="group" aria-label={t.switcher.label} className={`inline-flex rounded-full p-1 ${frame}`}>
      {LANGS.map((code) => {
        const on = code === lang;
        return (
          <button
            key={code}
            type="button"
            lang={code}
            aria-label={t.switcher.names[code]}
            aria-pressed={on}
            onClick={() => setLang(code)}
            className={`rounded-full px-3 py-1 text-xs font-display font-semibold uppercase tracking-wider transition-colors duration-200 ${
              on ? "bg-accent text-on-accent" : idle
            }`}
          >
            {code}
          </button>
        );
      })}
    </div>
  );
}
