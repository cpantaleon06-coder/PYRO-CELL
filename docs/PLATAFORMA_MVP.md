# Pyro-Cell Engineering Platform: MVP

Ruta en la app: `#/plataforma` (enlace en la landing y en el dashboard).
Alcance: Plan Maestro v1.0, §10.3 "MVP". Fecha: 18-dic-2026.

## Qué cubre

| Requisito del MVP (§10.3) | Dónde está | Cómo funciona |
|---|---|---|
| Diagramas de proceso | pestaña "Diagrama de proceso" | PFD generado del resultado: nodos A, S, X, R, P, D, F y corrientes en kg/día. Cambia con la ruta (B o T) y con la película. |
| Balances de materia | "Materia y arsénico" | Tabla de todas las corrientes (total, agua, materia seca, As). Cierre global por masa y por elemento. |
| Balances de agua | "Agua" | Entradas (agua del sargazo, lavado, proceso) y salidas (efluente, evaporación, vapor, digestato, agua que consume la digestión). Cierre. |
| Balances energéticos | "Energía" | Demanda térmica (pirólisis, extracción, secado, película), oferta interna (gas y aceite de pirólisis, biogás), combustible externo, electricidad. |
| Registro de supuestos | "Supuestos" | Los 131 parámetros del registro con clase de dato, valor, distribución, fuente, cómo se obtuvo y conflictos. Marca cuáles usa el escenario. Lista los supuestos que viven en el código. |
| Comparación de escenarios | "Comparar escenarios" | Hasta 6 escenarios lado a lado: productos, agua, energía, arsénico, dimensionamiento y economía. |
| Evaluación económica preliminar | "Economía" | Ingresos, costos, CAPEX escalado, flujo de caja, VAN, TIR, recuperación y costo por t fresca. Precios y tasas editables. |

Además (pedido por Carlo):

- **Capacidad variable.** La capacidad (t frescas/día) es una entrada libre, no 1.2 t/d fijo. El motor es lineal en la capacidad. La plataforma calcula el área de secado, los carros de 20 m², las líneas de 2.0 t/d y si cabe en el edificio de 200 m² o de 400 m².
- **Arsénico como escenario.** Base 74.2 mg/kg seco (valor de Carlo, el registro lo marca como no verificado). Alto 74.07 mg/kg fresco (dato verbal: 20 g en 270 kg, Plan §4.1), que a 80 % de humedad son 370 mg/kg seco. También está el valor central del registro, 61.2 mg/kg (BINGI2026). El balance de arsénico reporta el error de cierre (Plan §5.7) y compara el As del biochar con el límite de EBC-Agro (13 mg/kg).
- **Exportación.** JSON del escenario con sus resultados y CSV de corrientes.

## Clases de dato (Plan §6.3 y §10.4)

| Etiqueta del registro | Clase en la plataforma |
|---|---|
| (ninguna hoy) | **Medido**: laboratorio propio. El registro no tiene ningún dato medido; entran con la integración de laboratorio (versión 2). |
| V | **Bibliográfico**: leído en una fuente publicada. |
| S | **Supuesto**. |
| P | **Supuesto pendiente**: necesita laboratorio o cotización. |
| E y toda salida | **Calculado**. Un resultado calculado no es una validación. |

## Motor de cálculo

`web/src/engine/` es un puerto a TypeScript del flowsheet estacionario del modelo Python (`pyrocell/src/pyrocell/steady/flowsheet.py` y `units/`). Corre en el navegador, así que la app sigue siendo estática en Vercel.

- `npm --prefix web test` compara el motor con 9 casos del modelo Python (`web/src/engine/reference.generated.json`): cada elemento de cada corriente coincide a 1e-6.
- La pirólisis integra la misma cinética (FAROBIE2022) con RK4 por tramos; la referencia Python usa LSODA.
- Lo que el puerto no incluye: Monte Carlo, Sobol, la capa dinámica horaria y BioSTEAM. Siguen en Python.

## Regenerar los datos

Cuando cambie `pyrocell/params/registry.yaml` o el modelo Python:

```bash
cd pyrocell
.venv/bin/python scripts/export_platform.py   # registry.generated.json y reference.generated.json
npm --prefix ../web test                            # el motor TS debe seguir igual al Python
```

## Corrección en el modelo Python

`flowsheet.run(..., film_share > 0)` fallaba su propio control de cierre: calculaba los reactivos de extracción después de quitar el alginato que va a película. Corregido en `pyrocell/src/pyrocell/steady/flowsheet.py`, con test `test_film_share_closes`.

## Límites conocidos

- Todo número de salida depende de supuestos S y P. Este escenario base usa 17 parámetros P.
- Economía: CAPEX y OPEX se escalan desde una planta de 20 000 t MS/año (FLORES2025, no verificado). El fucoidano crudo se valora al precio de fucoidano de TNO (optimista).
- Agua: no hay recirculación, desalinización ni tratamiento de efluentes (versión 1).
- Energía: no hay CHP, turbinas ni solar (versión 1). El aceite y el gas de pirólisis se valoran por PCS (supuestos); el registro tiene 2.9 MJ/kg MS como valor conservador y la diferencia sigue abierta.
- El área de secado usa la tasa de diseño (3 kg/m²/d) sobre el agua total; `pyrocell/line.py` hace el reparto exacto por carros enteros.
- El texto de la plataforma está solo en español.
