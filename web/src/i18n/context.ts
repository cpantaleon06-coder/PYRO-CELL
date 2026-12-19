import { createContext, useContext } from "react";
import type { Lang } from "../lib/lang";
import type { Dict } from "./dict";

export interface I18n {
  lang: Lang;
  setLang: (lang: Lang) => void;
  t: Dict;
  /** Nombre corto del mes, 0 = enero. */
  month: (i: number) => string;
}

export const I18nContext = createContext<I18n | null>(null);

export function useI18n(): I18n {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n debe usarse dentro de <LangProvider>");
  return ctx;
}
