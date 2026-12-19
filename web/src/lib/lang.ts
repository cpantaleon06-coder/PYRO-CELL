// Idiomas de la interfaz. Sin dependencias: lo importa también la función Edge (api/).
export const LANGS = ["es", "en"] as const;
export type Lang = (typeof LANGS)[number];

/** Locale de Intl por idioma. */
export const LOCALES: Record<Lang, string> = { es: "es-MX", en: "en-US" };

export function isLang(value: unknown): value is Lang {
  return typeof value === "string" && (LANGS as readonly string[]).includes(value);
}

export const LANG_STORAGE_KEY = "pyrocell.lang";
