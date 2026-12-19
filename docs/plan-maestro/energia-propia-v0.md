# Calor de secado y energía propia, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)

Sin patio de secado: todo cabe dentro del edificio que ya existe. Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días, eficiencia del secador 0.5.

| t/d | Configuración | Agua a evaporar kg/día | Autosuficiencia térmica | Bomba de calor kW | Recuperadores kW | Motor kWe | Calor comprado kUSD/año | Electricidad kUSD/año | Equipos (CAPEX anual + O&M) kUSD/año | **Energía total kUSD/año** |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | Secador con combustible | 1,320 | 0.24 | 0.0 | 0 | 0.0 | 32.7 | 8.3 | 0.0 | **41.0** |
| 2 | + extracción en húmedo | 658 | 0.43 | 0.0 | 0 | 0.0 | 14.0 | 8.3 | 0.0 | **22.3** |
| 2 | + calor residual | 658 | 0.46 | 0.0 | 3 | 0.0 | 12.4 | 8.3 | 0.1 | **20.8** |
| 2 | + bomba de calor (híbrido) | 658 | 1.00 | 9.1 | 3 | 0.0 | 0.0 | 18.4 | 2.5 | **20.9** |
| 2 | + motor de biogás | 658 | 1.00 | 10.4 | 3 | 3.1 | 0.0 | 16.4 | 4.3 | **20.7** |
| 5 | Secador con combustible | 3,301 | 0.24 | 0.0 | 0 | 0.0 | 81.8 | 20.8 | 0.0 | **102.5** |
| 5 | + extracción en húmedo | 1,645 | 0.43 | 0.0 | 0 | 0.0 | 34.9 | 20.8 | 0.0 | **55.7** |
| 5 | + calor residual | 1,645 | 0.46 | 0.0 | 8 | 0.0 | 31.0 | 20.8 | 0.2 | **52.0** |
| 5 | + bomba de calor (híbrido) | 1,645 | 1.00 | 22.8 | 8 | 0.0 | 0.0 | 46.1 | 6.3 | **52.4** |
| 5 | + motor de biogás | 1,645 | 1.00 | 26.0 | 8 | 7.7 | 0.0 | 41.0 | 10.7 | **51.8** |
| 20 | Secador con combustible | 13,202 | 0.24 | 0.0 | 0 | 0.0 | 327.0 | 83.2 | 0.0 | **410.2** |
| 20 | + extracción en húmedo | 6,582 | 0.43 | 0.0 | 0 | 0.0 | 139.7 | 83.2 | 0.0 | **222.8** |
| 20 | + calor residual | 6,582 | 0.46 | 0.0 | 31 | 0.0 | 124.0 | 83.2 | 0.8 | **208.0** |
| 20 | + bomba de calor (híbrido) | 6,582 | 1.00 | 91.3 | 31 | 0.0 | 0.0 | 184.4 | 25.1 | **209.5** |
| 20 | + motor de biogás | 6,582 | 1.00 | 103.8 | 31 | 30.8 | 0.0 | 164.1 | 42.9 | **207.1** |
| 60 | Secador con combustible | 39,607 | 0.24 | 0.0 | 0 | 0.0 | 981.1 | 249.5 | 0.0 | **1,230.6** |
| 60 | + extracción en húmedo | 19,745 | 0.43 | 0.0 | 0 | 0.0 | 419.1 | 249.5 | 0.0 | **668.5** |
| 60 | + calor residual | 19,745 | 0.46 | 0.0 | 94 | 0.0 | 372.1 | 249.5 | 2.5 | **624.1** |
| 60 | + bomba de calor (híbrido) | 19,745 | 1.00 | 273.9 | 94 | 0.0 | 0.0 | 553.2 | 75.2 | **628.5** |
| 60 | + motor de biogás | 19,745 | 1.00 | 311.4 | 94 | 92.3 | 0.0 | 492.4 | 128.8 | **621.3** |

## Las tres plantas (configuración de la rentabilidad: extracción en húmedo y calor residual)

| Planta | t/d | Agua a evaporar kg/día (antes) | Recuperadores kW | Calor comprado kUSD/año | Energía total kUSD/año (antes) | Digestor necesario m³ |
|---|---|---|---|---|---|---|
| M200 | 0.69 | 227 (455) | 1 | 4.3 | 7.2 (14.2) | 86 |
| M400 | 2.0 | 658 (1,320) | 3 | 12.4 | 20.8 (41.0) | 250 |
| M800 | 5.0 | 1,645 (3,301) | 8 | 31.0 | 52.0 (102.5) | 626 |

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
