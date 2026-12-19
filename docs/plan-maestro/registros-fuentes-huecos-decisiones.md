# Registros del sprint: fuentes, huecos técnicos y decisiones (v0.1)

Pyro-Cell · 13-dic-2026 · Plan Maestro §13 (días 1 y 5), Anexo A.

## 1. Registro de fuentes (Source Register)

| ID | Fuente | Tipo | Dónde está | Uso |
|---|---|---|---|---|
| SRC-01 | Plan Maestro de Ingeniería Industrial v1.0 (12-dic-2026) | Plan interno | Word de Carlo | Mandato, gates, fases |
| SRC-02 | ADR-001 Arquitectura modular (10-dic-2026, etiquetas corregidas 12-dic) | Decisión interna | project-files | Nodos A/S/L/X/R/F/D/P/W, rutas B/C |
| SRC-03 | registry.yaml → LEDGER.md (118 parámetros) | Modelo | ~/pyrocell/pyrocell | Fuente única de cifras |
| SRC-04 | MODEL.md, VALIDATION.md (54→55 tests) | Modelo | project-files / ~/pyrocell | Secado, suministro, validación |
| SRC-05 | App PYRO-CELL (constants.ts → params.generated.json) | Simulador | GitHub + rama local | Visualización |
| SRC-06 | EDB v1 | Base de diseño | plan-maestro/ | Base y escenarios |
| SRC-07 | Paper de planta v1 y modelos FreeCAD 200/400 m² (13-dic) | Diseño | paper-planta/, *.FCStd | Capacidad 1.2 y 4.1 t/d |
| SRC-08 | Análisis de energía por vapor (12-dic) | Cálculo | vapor-sargazo/ | EDB-11..15 |
| SRC-09 | Tablero Notion "PyroCell: tablero de etapas" | Ejecución | Notion | Fechas y responsables |
| SRC-10 | Excel 14 etapas; dossier ejecutivo; auditoría; manual simple; documento maestro (Sharon) | Internos | ZIP del 12-dic (no en project-files) | Ver Plan §3 |
| SRC-11 | pyrocell_sargassum_sim.m | Modelo MATLAB | **No encontrado** | Pendiente |
| SRC-12 | PyroCell_Completo_MATLAB.m (app de 8 pestañas) y su port `legacy/matlab/cpp_port/` (legacy, sin mantenimiento) | Modelo MATLAB / C++ | Repo | Parámetros no conciliados: ver registro-parametros-conciliacion.md |

## 2. Registro de huecos técnicos (Technical Gap Log)

| ID | Hueco | Impacto | Cierra con | Fecha Notion |
|---|---|---|---|---|
| GAP-01 | Humedad real de nuestro sargazo (70–84 % en fuentes) | Todo el balance | Lab M-1..3 | 22-ene |
| GAP-02 | Humedad de torta con prensa real | Área de secado | RFQ-01 + PC-01 | 15-ene |
| GAP-03 | Velocidad de secado (3 vs 5 kg/m²/d) | Cabe o no en 200/400 m² | PC-01 | 22-ene |
| GAP-04 | Arsénico total e inorgánico en nuestro sargazo y productos | Puerta L, venta del biochar | PC-03 | 22-ene |
| GAP-05 | Extracción con biomasa húmeda | Ruta B vs C | PC-02 | 27-ene |
| GAP-06 | Rendimiento de biochar y calor de pirólisis con residuo real | Energía, ingresos | PC-04 + RFQ-03 | 22-ene |
| GAP-07 | BMP de licores (Na ≈6 g/L puede inhibir) | Biogás | PC-04 | 27-ene (riesgo) |
| GAP-08 | Costo y eficiencia de motor de vapor / ORC | Energía | RFQ-04 | 22-ene |
| GAP-09 | Ruta de permisos | Todo | Consulta escrita | 22-ene |
| GAP-10 | Abasto y demanda con carta | G1, G2 | Cartas | 15-ene |
| GAP-11 | Cifras económicas: Cheatham (app) vs FLORES2025 (registro, no verificado) | Modelo financiero | Rehacer modelo de costos | 22-ene |
| GAP-12 | Tipo de secador en la app (invernadero) vs modelo (aire caliente) | Coherencia | Decisión de Carlo | — |
| GAP-13 | pyrocell_sargassum_sim.m no encontrado | Trazabilidad | Carlo lo comparte | — |
| GAP-14 | Arsénico en biochar estimado 7–490 mg/kg vs límite EBC-Agro 13 mg/kg (fichas-producto-v0) | Venta del biochar, producto ancla | PC-03 + pirólisis con residuo real | 22-ene |
| GAP-15 | Prensa: Vincent reporta 13 % sólidos (≈87 % humedad) con algas sin vapor, contra 72 % de la base | Área de secado, capacidad | Prueba de prensa (RFQ-01) | 15-ene |

## 3. Decision Log

| ID | Fecha | Decisión | Quién | Evidencia |
|---|---|---|---|---|
| DEC-01 | 12-dic-2026 | Todo el plan y las 20 tareas de Notion deben quedar al 29/30-ene-2027 | Carlo | Mensaje en el proyecto |
| DEC-02 | 12-dic-2026 | 200 y 400 m² = superficie construida total | Carlo | Tarjeta de decisión |
| DEC-03 | 12-dic-2026 | Cartas y correos a externos: se revisan antes de enviar | Carlo (vía coordinación) | Mensaje en el proyecto |
| DEC-04 | 12-dic-2026 | La app lee sus cifras de registry.yaml; commits locales, sin push por ahora | Carlo | Tarjeta de decisión |
| DEC-05 | 12-dic-2026 | Energía por vapor: en piloto, motor de vapor / ORC a cotizar; turbina comercial descartada a esta escala | Análisis de energía | SRC-08 |
| DEC-06 | Pendiente | Capacidad del piloto 1.2 t/d (200 m²) y 4.1 t/d (400 m²) | CEO + COO | EDB v1, paper |
