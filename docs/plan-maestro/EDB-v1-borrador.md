# Engineering Design Basis (EDB) v1.1 — borrador para aprobación

**Cambios v1.1 (13-dic-2026):** se aplica el "Parameter Register" v1 de Carlo y la decisión de ruta (ruta B base, torre = escenario T). Detalle y fuentes: `conciliacion/conciliacion-modelos-v0.md` §9. Parche del registro: `conciliacion/0001-parameter-register-v1.patch` (sin aplicar en ~/pyrocell).

Pyro-Cell · 12-dic-2026 · Propietario: COO (Carlo) · Revisión: CEO
Base: Plan Maestro v1.0 §4.2–4.4 y Anexo E; `registro-parametros-conciliacion.md`; ADR-001; LEDGER.md (registry.yaml).
Regla (Plan §4.2): el "default" del simulador no es base aprobada. Esta EDB elige una base y guarda las demás como escenarios.

## 1. Escenario base y escenarios alternos

| ID | Parámetro | Base propuesta | Escenarios alternos | Unidad | Etiqueta | Fuente | Cierra con |
|---|---|---|---|---|---|---|---|
| EDB-01 | Caudal por unidad | **2.0 en el edificio de 400 m²** (decisión de Carlo, 13-dic-2026). Con EDB-07 = 3 el secadero da ≈ 2.46 (E = 4.1 × 3/5); 200 m² ≈ 0.75 | 1.25 / 4.1 con 5 kg/m²/d (FreeCAD 13-dic); 20 (módulo), 60 (complejo); 1.5 retirado | t frescas/d | S (elección); E (FreeCAD) | ADR-001; params/scenarios; paper-planta v1 | Carta proveedor + curva de secado + decisión G3 |
| EDB-02 | Humedad del sargazo fresco | 80 (± 3 puntos) | 77 · 83; 57.9 descartado (muestra reposada a la sombra) | % b.h. | S (fuente V, conflicto) | Register v1; Salgado 2022 vía ADR; registry fresh_moisture_wb | Lab, 3 sitios |
| EDB-03 | Materia seca por t fresca | 200 | 180–225 | kg | E = 1000 × (1 − EDB-02) | cálculo | EDB-02 |
| EDB-04 | Humedad tras prensa de tornillo | 72 | 71–74 · falla 87 · 60 solo sensibilidad (S, sin fuente) | % b.h. | V débil; P en nuestra biomasa | Register v1; registry cake_moisture_wb (prueba de vendedor) | Prueba de prensa |
| EDB-05 | Humedad de la paca antes de pirólisis | 15 | 10 · 20 | % b.h. | S | ADR-001; LEDGER bale_moisture_wb | Ficha del reactor |
| EDB-06 | Temperatura de pirólisis | 500 | 400 · 450 · 600 | °C | S | app; MATLAB (según Plan) | Prueba de pirólisis |
| EDB-07 | Tasa de secado (para dimensionar área) | 3 | 5 solo sensibilidad (aire forzado o calor) | kg agua/m²/d | S | Register v1; ADR-001; registry drying_rate_design | Curva de secado |
| EDB-08 | Secado de referencia en el modelo | aire caliente +15 °C, 4 kg MS/m² | abierto · invernadero · forzado | — | S | params/scenarios | Curva de secado |
| EDB-09 | Días de operación | 330 | 300 · 350 | d/año | S (Register v1 lo fija) | ADR-001 (cálculo de extracción) | Plan de operación |
| EDB-10 | Arsénico total medio | 74.2 | 61.2 (moda del registro, BINGI 2026) | mg/kg | V en fuente; P en nuestra biomasa. Conflicto: el registro usa 61.2 | ADR-001; registry arsenic_total_db | Lab |
| EDB-16 | Remoción de As por lavado caliente | P en planta (0 a 88 %) | 88.4 % agua 90 °C (V lab); 97–99 % con ácido cítrico (V lab) | fracción | P; cobrar calor y agua residual | Register v1; Cisneros-Ramos 2024; registry as_removal_* | Prueba con relación líquido/sólido baja |
| EDB-17 | Agua de lavado caliente | P (2 a 40) | — | m³/t fresca | P. Calentar 25→90 °C = 272 MJ/m³ (E): 0.54 a 10.9 GJ/t fresca, contra 2.9 GJ/t de poder calorífico del sargazo | arsénico v0; registry hot_wash_water_m3_per_t | Prueba de lavado |
| EDB-18 | Rendimiento de biochar, paca entera (ruta T) | 52 | 41–68 (41 sin fuente hallada) | % de alimento seco | S | Register v1; Cheatham 2026 y Milledge 2015 (no reabiertos); registry biochar_yield_bale | Prueba de pirólisis |
| EDB-19 | Rendimiento de biochar, residuo de extracción (ruta B, base) | 30–55 (central 43) | ¿52 del Register? Por decidir | % de residuo seco | S | ADR-001; registry biochar_yield_residue | Prueba de pirólisis con residuo real |
| EDB-20 | Energía de gas + biocrudo | 2.9 | hasta 7.02 (por diferencia, fuente no hallada) | MJ/kg seco | S | Register v1; Milledge 2015 vía app; registry pyro_volatiles_energy_dry | Medición de gas en prueba de pirólisis |

## 2. Cálculo que afecta a la decisión de 200/400 m² (Estimado)

Agua por evaporar de torta (72 %) a paca (15 %), por t fresca (ADR-001): 479 kg. Con EDB-07 = 3 kg/m²/d:
- Ruta B (secar toda la torta): 479 ÷ 3 ≈ 160 m² por t/d → piloto 1.2 t/d ≈ **192 m²** solo de secado.
- Ruta C (secar solo el residuo): 65 m² por t/d (ADR-001) → piloto ≈ **78 m²**.
- Con 5 kg/m²/d (S): ruta B ≈ 96 m² por t/d → piloto ≈ **115 m²**.

**Decisión de Carlo (12-dic-2026): 200 y 400 m² son superficie construida total** (suma de todos los pisos). La huella puede ser menor.
Consecuencia: el secado cuenta dentro de esos m². Con la ruta B y 3 kg/m²/d, el secado del piloto (≈192 m²) ocupa casi toda la versión de 200 m², aunque esté en varios pisos. Para que quepan los otros nodos hay que bajar el área de secado: ruta C (≈78 m²), aire forzado (≈115 m², S) o secado con calor del propio proceso. La tasa de secado (EDB-07) pasa a ser el dato más crítico del diseño.

## 3. Condiciones del Anexo E

| Condición | Propuesta | Quién decide | Estado |
|---|---|---|---|
| Aprobar alcance, prioridades, gates y congelamientos | Aprobar como en el Plan v1.0, con las fechas nuevas de Notion (todo al 29-ene) | CEO + COO | Pendiente |
| Qué significan 200 y 400 m² | Superficie construida total (ver §2) | COO | **Decidido 12-dic** (falta firma de la CEO) |
| Capacidad objetivo del piloto | 1.2 t/d con 200 m²; 4.1 t/d con 400 m² (EDB-01, FreeCAD) | CEO + COO | Pendiente (DEC-06) |
| Ingeniero de proceso responsable de EDB, PFD y balances | Mientras no haya uno: Carlo, con revisión externa | CEO + COO | Pendiente |
| Responsables de laboratorio, térmico, estructuras, seguridad y regulación | Asignar en el tablero; Sharon: mercado y finanzas | CEO + COO | Pendiente |
| Ratificar dueños y fechas | Fechas de Notion del 12-dic | CEO + COO | Pendiente |
| Esquema de muestreo, presupuesto de pruebas y paquete de RFQ | Subtareas ya en Notion; presupuesto tras cotizaciones de laboratorio (18-dic) | COO | En curso |
| Repositorio único y control de versiones | GitHub: PYRO-CELL (app) + pyrocell (modelo, registry.yaml como única fuente de cifras) | COO | En curso (Remote Control) |

## 4. Pendiente
- `pyrocell_sargassum_sim.m` no está en el repo ni en ~/pyrocell: no pude confirmar sus valores. `PyroCell_Completo_MATLAB.m` sí está, pero sus parámetros no coinciden con el registro (ver registro-parametros-conciliacion.md).
- Energía por vapor: ver §5.

## 5. Energía por vapor del propio sargazo (escenario de servicios, 12-dic-2026)

Resultados del análisis de energía por vapor del proyecto. Son cálculos de escritorio (E) sobre supuestos (S); no revisé sus entradas una por una.

| ID | Escenario | Resultado | Etiqueta |
|---|---|---|---|
| EDB-11 | Base Milledge, 1.5 t frescas/d | ≈10.8 kWh/d eléctricos (≈0.45 kW promedio); el vapor de escape cubre ≈26 % del calor de secado | E |
| EDB-12 | Base ADR-001 | No sobra gas de pirólisis para generar | E |
| EDB-13 | Base ADR-001 quemando 30 % del sargazo seco | ≈18.1 kWh/d, pero se pierden ≈48 kg/d de biochar | E |
| EDB-14 | Turbina de vapor comercial mínima | ≈100 kW → pide ≈333 t/d de sargazo; no aplica al piloto | E |
| EDB-15 | Equipo para el piloto | Motor de vapor pequeño u ORC; costo, eficiencia y tamaño | **P** — cotizar |

Lectura: a escala piloto, el vapor sirve más como calor para el secado que como electricidad. Esto toca directamente el límite de 200/400 m² construidos (§2): cada kWh de calor de proceso que llegue al secador reduce el área de secado.
Siguiente paso: incluir motor de vapor / ORC en el paquete de cotizaciones (RFQ) de la semana del 14-18 dic.

