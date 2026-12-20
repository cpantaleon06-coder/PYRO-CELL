// Escenario de impacto del sitio (sección "Impacto"). Salidas del modelo de proceso, no cifras propias:
// pyrocell steady flowsheet + tea.annual_profit, ruta B, rendimiento de biochar 0.425 (punto medio),
// precios centrales del registro (S, sin cotizar), 330 días/año, F = 20 t frescas/día (corrida 2026-12-19,
// misma configuración que pyrocell/scripts/profitability.py; a esta escala la utilidad sale positiva).
//   sargazo: 20 t/d × 330 d = 6,600 t frescas/año
//   ventas: revenue = 3.11 MUSD/año
//   derrama: OPEX 0.77 + combustible 0.12 + electricidad 0.08 + fijos 0.15 = 1.13 MUSD/año
// Empleos: plantilla del equipo, no sale del modelo: 3 turnos × 6 personas + 7 de día
// (laboratorio, mantenimiento, logística, administración) = 25. Confirmada por Carlo 2026-12-19.
export const IMPACT = { sargassum: 6600, sales: 3.11e6, spend: 1.13e6, jobs: 25 };
