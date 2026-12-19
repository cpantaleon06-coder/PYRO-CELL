# Calor de secado y energía propia, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)

Sin patio de secado: todo cabe dentro del edificio que ya existe. Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días, eficiencia del secador 0.5.

| t/d | Configuración | Agua a evaporar kg/día | Autosuficiencia térmica | Bomba de calor kW | Recuperadores kW | Motor kWe | Calor comprado kUSD/año | Electricidad kUSD/año | Equipos (CAPEX anual + O&M) kUSD/año | **Energía total kUSD/año** |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | Secador con combustible | 1,455 | 0.24 | 0.0 | 0 | 0.0 | 36.2 | 8.3 | 0.0 | **44.5** |
| 2 | + extracción en húmedo | 725 | 0.43 | 0.0 | 0 | 0.0 | 15.5 | 8.3 | 0.0 | **23.9** |
| 2 | + calor residual | 725 | 0.46 | 0.0 | 3 | 0.0 | 13.8 | 8.3 | 0.1 | **22.2** |
| 2 | + bomba de calor (híbrido) | 725 | 1.00 | 10.2 | 3 | 0.0 | 0.0 | 19.6 | 2.8 | **22.4** |
| 2 | + motor de biogás | 725 | 1.00 | 11.5 | 3 | 3.3 | 0.0 | 17.4 | 4.7 | **22.1** |
| 5 | Secador con combustible | 3,638 | 0.24 | 0.0 | 0 | 0.0 | 90.5 | 20.8 | 0.0 | **111.2** |
| 5 | + extracción en húmedo | 1,814 | 0.43 | 0.0 | 0 | 0.0 | 38.8 | 20.8 | 0.0 | **59.6** |
| 5 | + calor residual | 1,814 | 0.46 | 0.0 | 9 | 0.0 | 34.5 | 20.8 | 0.2 | **55.5** |
| 5 | + bomba de calor (híbrido) | 1,814 | 1.00 | 25.4 | 9 | 0.0 | 0.0 | 49.0 | 7.0 | **55.9** |
| 5 | + motor de biogás | 1,814 | 1.00 | 28.7 | 9 | 8.2 | 0.0 | 43.6 | 11.7 | **55.3** |
| 20 | Secador con combustible | 14,551 | 0.24 | 0.0 | 0 | 0.0 | 361.8 | 83.2 | 0.0 | **445.0** |
| 20 | + extracción en húmedo | 7,254 | 0.43 | 0.0 | 0 | 0.0 | 155.3 | 83.2 | 0.0 | **238.5** |
| 20 | + calor residual | 7,254 | 0.46 | 0.0 | 35 | 0.0 | 138.1 | 83.2 | 0.9 | **222.2** |
| 20 | + bomba de calor (híbrido) | 7,254 | 1.00 | 101.7 | 35 | 0.0 | 0.0 | 195.9 | 27.9 | **223.8** |
| 20 | + motor de biogás | 7,254 | 1.00 | 114.9 | 35 | 32.7 | 0.0 | 174.4 | 46.9 | **221.2** |
| 60 | Secador con combustible | 43,654 | 0.24 | 0.0 | 0 | 0.0 | 1,085.5 | 249.5 | 0.0 | **1,335.0** |
| 60 | + extracción en húmedo | 21,762 | 0.43 | 0.0 | 0 | 0.0 | 466.0 | 249.5 | 0.0 | **715.5** |
| 60 | + calor residual | 21,762 | 0.46 | 0.0 | 104 | 0.0 | 414.3 | 249.5 | 2.8 | **666.5** |
| 60 | + bomba de calor (híbrido) | 21,762 | 1.00 | 305.0 | 104 | 0.0 | 0.0 | 587.7 | 83.7 | **671.4** |
| 60 | + motor de biogás | 21,762 | 1.00 | 344.8 | 104 | 98.0 | 0.0 | 523.1 | 140.6 | **663.7** |

## Las tres plantas (configuración de la rentabilidad: extracción en húmedo y calor residual)

| Planta | t/d | Agua a evaporar kg/día (antes) | Recuperadores kW | Calor comprado kUSD/año | Energía total kUSD/año (antes) | Digestor necesario m³ |
|---|---|---|---|---|---|---|
| M200 | 0.69 | 250 (502) | 1 | 4.8 | 7.7 (15.4) | 94 |
| M400 | 2.0 | 725 (1,455) | 3 | 13.8 | 22.2 (44.5) | 272 |
| M800 | 5.0 | 1,814 (3,638) | 9 | 34.5 | 55.5 (111.2) | 681 |

Cómo leerlo:
- **Extracción en húmedo** (S, falta prueba de laboratorio): en temporada la torta de la prensa va directo a la extracción, que de todos modos la moja (su agua cuenta para la relación líquido a sólido). Solo se seca y se guarda como paca el excedente de temporada alta, 22% del año según `supply_monthly_shape`, para trabajar parejo en temporada baja. Es lo que más ahorra: el agua a evaporar baja a la mitad y no ocupa espacio.
- Los carros de secado de torta se dimensionan para el mes pico: llegan 1.75 veces la media y se seca el excedente, 75% de la torta media contra 100 % hoy. Los carros que ya tiene cada edificio alcanzan con margen (P: liberar carros).
- **Calor residual**: economizador en los gases de los quemadores (60% de su pérdida), condensador de los vapores de pirólisis y enfriador de biochar de 500 a 50 °C hacen agua caliente para la extracción (50 °C) y el secado. Son intercambiadores de catálogo junto a las chimeneas.
- **Secador híbrido**: primero se usa el calor sobrante de la planta (gas y aceite de pirólisis, biogás en caldera); lo que falta lo evapora una bomba de calor de circuito cerrado en las cámaras de carros, que recupera el calor latente del aire húmedo: 2.0 kg de agua por kWh eléctrico (S, medido 1.6 a 2.6 en algas). Con esto la planta no compra combustible para secar, pero cuesta lo mismo que comprarlo y suma un equipo con compresor. Por kaizen la rentabilidad usa el secador que ya existe con combustible; el híbrido queda para un sitio sin gas o con electricidad barata.
- **Motor de biogás**: a esta escala son 1 a 8 kWe; casi no hay motores de ese tamaño y el ahorro es menor que su costo de mantenimiento real. El biogás va a la caldera. Se reconsidera arriba de ~20 t/d.
- **Digestor**: volumen con el tiempo de retención del registro (22.5 días) para los licores de prensa y extracción.
- Fotovoltaica: 1600 kWh/kWp/año, 900 USD/kWp, 60% de autoconsumo sin venta de excedentes; se paga si se usa en sitio más de 71% de lo que produce, o con medición neta de CFE (VERIFICAR). No entra en la rentabilidad.

| t/d | kWp para cubrir el consumo | m² de paneles | Utilidad neta kUSD/año |
|---|---|---|---|
| 2 | 37 | 186 | -0.9 |
| 5 | 93 | 464 | -2.3 |
| 20 | 371 | 1,856 | -9.2 |
| 60 | 1,114 | 5,569 | -27.7 |

Descartado por no realista: patio de secado (al norte o en azotea), colector solar en fachada o pérgola sobre el patio de maniobras. Ocupan terreno o carga sobre la losa que una planta en espacio limitado no tiene.
