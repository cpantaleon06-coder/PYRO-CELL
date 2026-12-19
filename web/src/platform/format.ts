// Formato de cifras y utilidades sin componentes (separadas de ui.tsx por fast refresh).
const nf = (d: number) => new Intl.NumberFormat("es-MX", { minimumFractionDigits: d, maximumFractionDigits: d });
/** Número con separadores es-MX; d decimales (por defecto, según magnitud). */
export function num(x: number | null | undefined, d?: number): string {
  if (x === null || x === undefined || !Number.isFinite(x)) return "—";
  if (x === 0) return "0";
  const dd = d ?? (Math.abs(x) >= 100 ? 0 : Math.abs(x) >= 10 ? 1 : Math.abs(x) >= 1 ? 2 : 3);
  return nf(dd).format(x);
}
export const pct = (x: number | null | undefined, d = 1) => (x === null || x === undefined ? "—" : `${num(x * 100, d)} %`);
export const usd = (x: number | null | undefined) =>
  x === null || x === undefined || !Number.isFinite(x) ? "—" : `${x < 0 ? "−" : ""}$${num(Math.abs(x), 0)}`;

export const CLASS_LABEL = { medido: "Medido", bibliografico: "Bibliográfico", supuesto: "Supuesto", calculado: "Calculado" } as const;
export function downloadText(name: string, text: string, type = "application/json") {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
