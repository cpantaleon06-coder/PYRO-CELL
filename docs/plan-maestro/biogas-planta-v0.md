# Planta de biogás independiente: cálculo v0

Generado por `pyrocell/scripts/biogas_plant.py`. Sargazo fresco entero, digestor húmedo de mezcla completa (CSTR) mesofílico, motor-generador (CHP). Parámetros de la planta: `pyrocell/params/biogas_plant.yaml`; composición, BMP y precios: `params/registry.yaml`. Todo es E (estimado) sobre entradas S/P. Valores centrales.

## 1. ¿Cuánto biogás da una tonelada?

Por tonelada fresca: 215 kg de sólidos totales, 144 kg de sólidos volátiles (SV). Techo físico (Buswell, 100 % de los SV a gas): **54 m³ CH4/t ≈ 99 m³ de biogás/t** al 55 % de CH4. Se reporta el CH4; el biogás es CH4 / 0.55 para todos los casos.

| Caso | Fuente | m³ CH4/t | m³ biogás/t | % del techo | kWh eléctricos netos/t |
|---|---|---:|---:|---:|---:|
| TNO 2026 (BMP 23.5) | registry BMP x CSTR conversion 0.78 | 2.6 | 5 | 5 % | 9 |
| Salgado 2022 (BMP 83.5) | registry BMP x CSTR conversion 0.78 | 9.3 | 17 | 17 % | 32 |
| Chikani 2022 (BMP 224) | registry BMP x CSTR conversion 0.78 | 25.1 | 46 | 46 % | 85 |
| Usuario 40 m3/t | user, NOT VERIFIED | 22.0 | 40 | 41 % | 75 |
| Usuario 70 m3/t | user, NOT VERIFIED | 38.5 | 70 | 71 % | 131 |
| Usuario 100 m3/t | user, NOT VERIFIED | 55.0 | 100 | 101 % | 187 |

Lectura: tus 40–100 m³/t equivalen a degradar entre 41 y 101 % de los sólidos volátiles. Solo Chikani 2022 (Puerto Morelos) llega a ese rango; TNO 2026 y Salgado 2022, medidos también en sargazo crudo, dan 3–9 veces menos que 40–100. 100 m³/t es el techo físico con esta composición: no se puede superar, tómalo como cota superior inalcanzable. **Lo primero es un ensayo BMP con sargazo de la costa donde irá la planta (P).**

## 2. Balance de la planta de diseño (100 t/d frescas, media anual)

| Partida | Valor |
|---|---|
| Alimentación al digestor | 215 m³/d (sargazo + 1.14 m³ de agua de dilución por t, para 10 % de sólidos) |
| Volumen útil de digestión | 6450 m³ a 30 d de retención → 4 digestores de 1613 m³ (Ø 17.1 m × 7.0 m de líquido) |
| Carga orgánica | 2.2 kg SV/m³/d |
| Almacén estacional (ensilado) | 80 días de alimentación = 9393 m³, 2348 m² de búnker a 4 m de muro |
| Motores (caso usuario 70 m³/t) | 616 kWe → 3 módulos de 250 kWe |
| Motores (caso Salgado) | 150 kWe → 1 módulo(s) |
| Electricidad neta (usuario 70) | 4222 MWh/año |
| Digestato | 41 t/d de torta al 25 % + 163 m³/d de filtrado (50 % vuelve como agua de dilución) |
| Calor del digestor | necesita 117 MJ/t; el motor da 587 MJ/t (usuario 70) o 143 MJ/t (Salgado) |
| Sodio en el digestor | 4.0 g/L sin enjuague previo; inhibición desde 3.5–5.5 g/L (S) |
| H2S (cota superior) | 23975 ppmv: el sargazo trae 2.8 % de S en base seca libre de cenizas; desulfuración biológica + carbón activado |
| Arsénico en la torta | sargazo 57 mg/kg base seca → torta 65 (Salgado) a 120 (usuario 70) mg/kg si todo el As queda en sólidos (cota superior; P reparto con el filtrado) vs NOM-004 41 / 75 mg/kg (S, verificar): **no sirve como abono → relleno sanitario** |

## 3. Rentabilidad: tarifa de recepción para no perder dinero

La venta de electricidad sola no paga la planta en ningún caso. La planta es, de hecho, un **servicio de disposición de sargazo** que además produce energía. La tabla da la tarifa por tonelada fresca recibida (USD/t) que hace la utilidad anual = 0 (CAPEX anualizado con CRF 0.177, electricidad a 0.14 USD/kWh, 330 días/año).

| Caso | 25 t/d | 50 t/d | 100 t/d | 200 t/d | 400 t/d | 100 t/d al 60 % de uso |
|---|---:|---:|---:|---:|---:|---:|
| TNO 2026 (BMP 23.5) | 80.6 | 69.7 | 64.3 | 61.5 | 60.2 | 92.8 |
| Salgado 2022 (BMP 83.5) | 76.0 | 65.1 | 59.7 | 58.6 | 57.2 | 88.1 |
| Chikani 2022 (BMP 224) | 65.1 | 54.3 | 52.1 | 51.0 | 49.6 | 82.7 |
| Usuario 40 m3/t | 67.3 | 56.4 | 54.2 | 51.5 | 51.0 | 84.9 |
| Usuario 70 m3/t | 56.0 | 51.6 | 46.2 | 43.4 | 42.9 | 79.0 |
| Usuario 100 m3/t | 44.6 | 40.3 | 38.1 | 37.0 | 35.6 | 73.1 |

Referencia: el modelo MATLAB usaba 22 USD/t de tarifa (S, contradice el ADR). Sin tarifa la planta pierde a cualquier escala.

### Desglose a 100 t/d, caso usuario 70 m³/t

| Concepto | kUSD/año |
|---|---:|
| Electricidad vendida | 591 |
| CAPEX 6.94 MUSD anualizado | −1228 |
| Personal | −120 |
| Mantenimiento | −277 |
| Mantenimiento de motores | −72 |
| Torta a relleno sanitario | −337 |
| Tratamiento de filtrado | −61 |
| Agua dulce | −19 |
| Utilidad sin tarifa | -1523 |

## 4. Riesgos y pendientes

- **Rendimiento (P):** la energía cambia hasta 20× según qué BMP sea el real. Ensayo BMP y digestor piloto antes de dimensionar motores; los motores son modulares y se instalan por fases.
- **Suministro:** el sargazo llega por temporada (pico junio–septiembre) y hay años casi sin arribazón (10–30 %, S). El ensilado de sargazo no está probado (P). La columna "60 % de uso" muestra el costo de un año flojo.
- **Sal y azufre:** sodio cerca o arriba del umbral de inhibición sin enjuague; H2S alto. Enjuague con agua dulce y desulfuración son obligatorios.
- **Arsénico:** el arsénico no se va con el gas; se queda en el digestato. La torta va a relleno sanitario y el filtrado necesita tratamiento.
- **Precios y CAPEX:** todos S sin cotizar. La tarifa de recepción real (municipio, hoteles, ZOFEMAT) es el dato que decide el proyecto (P).

## 5. Diseño en FreeCAD

`cad/planta_biogas.py` lee `cad/biogas/diseno_biogas.json` (lo escribe este script) y arma la planta de conjunto en un terreno compacto de 134 × 114 m (1.5 ha; la primera versión ocupaba 170 × 140 m = 2.4 ha). Tres franjas de oeste a este (sólidos | digestión | gas y energía) y una sola calle en U. Oeste: portón, báscula, nave cerrada de recepción de 32 × 22 m (descarga, trommel de enjuague, desarenador, trituradora, premezcla) y, frente a su puerta norte, el patio del cargador y los búnkers de ensilado de 4 m de muro; oficinas, tanque de agua y estacionamiento entre la nave y el dique; tubería de alimentación enterrada. Centro: 4 digestores con cubierta de doble membrana alrededor del cuarto de bombas y el post-digestor, todo dentro de un dique de contención de 1.2 m. Este: desulfuración, motores (1 en fase 1 con el caso Salgado, 3 con el caso usuario 70), transformador y antorcha. Norte: nave de deshidratación y bodega de torta sobre la calle norte, tanque de filtrado y laguna de lixiviados junto a los silos. Revisión automática: todo dentro de la cerca, 3 m entre equipos y 15 m de la antorcha. Modelo `cad/biogas/PyroCell_biogas_100td.FCStd` e imágenes `cad/biogas/biogas_100td_*.png`.
