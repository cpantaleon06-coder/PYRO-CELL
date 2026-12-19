import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { isLang, LANG_STORAGE_KEY, LOCALES, type Lang } from "../lib/lang";
import { I18nContext, type I18n } from "./context";
import { DICTS } from "./dict";

/** Idioma inicial: el elegido antes o el del navegador. localStorage puede fallar en modo privado. */
function initialLang(): Lang {
  try {
    const saved = localStorage.getItem(LANG_STORAGE_KEY);
    if (isLang(saved)) return saved;
  } catch {
    /* sin almacenamiento: se usa el idioma del navegador */
  }
  const nav = typeof navigator !== "undefined" ? navigator.language.slice(0, 2).toLowerCase() : "es";
  return isLang(nav) ? nav : "es";
}

export function LangProvider({ children }: { children: ReactNode }) {
  const [lang, setLangState] = useState<Lang>(initialLang);

  const setLang = useCallback((next: Lang) => {
    setLangState(next);
    try {
      localStorage.setItem(LANG_STORAGE_KEY, next);
    } catch {
      /* sin persistencia: el cambio aplica en esta sesión */
    }
  }, []);

  const value = useMemo<I18n>(() => {
    const fmt = new Intl.DateTimeFormat(LOCALES[lang], { month: "short", timeZone: "UTC" });
    return { lang, setLang, t: DICTS[lang], month: (i) => fmt.format(new Date(Date.UTC(2026, i, 15))).replace(".", "") };
  }, [lang, setLang]);

  useEffect(() => {
    document.documentElement.lang = lang;
    document.title = DICTS[lang].meta.title;
  }, [lang]);

  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}
