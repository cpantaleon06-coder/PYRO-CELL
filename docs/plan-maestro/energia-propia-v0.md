# Calor de secado y energía propia, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)

Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días, eficiencia del secador 0.5. Motor de biogás: 38 % eléctrico, 43 % térmico, 2,000 USD/kWe (S).

| t/d | Configuración | Calor de secado GJ/año | Autosuficiencia térmica | Electricidad propia | Motor kWe | Calor comprado kUSD/año | Electricidad comprada kUSD/año | Motor (CAPEX anual + O&M) kUSD/año | **Energía total kUSD/año** |
|---|---|---|---|---|---|---|---|---|---|
| 2 | Secador con combustible | 2,353 | 0.24 | 0% | 0 | 36.2 | 8.3 | 0.0 | **44.5** |
| 2 | Patio cubierto +15 K | 494 | 0.76 | 0% | 0 | 3.7 | 8.3 | 0.0 | **12.0** |
| 2 | Patio + motor de biogás | 494 | 0.64 | 44% | 3 | 5.5 | 4.7 | 1.5 | **11.7** |
| 5 | Secador con combustible | 5,882 | 0.24 | 0% | 0 | 90.5 | 20.8 | 0.0 | **111.2** |
| 5 | Patio cubierto +15 K | 1,235 | 0.76 | 0% | 0 | 9.1 | 20.8 | 0.0 | **29.9** |
| 5 | Patio + motor de biogás | 1,235 | 0.64 | 44% | 8 | 13.6 | 11.7 | 3.9 | **29.2** |
| 20 | Secador con combustible | 23,529 | 0.24 | 0% | 0 | 361.8 | 83.2 | 0.0 | **445.0** |
| 20 | Patio cubierto +15 K | 4,941 | 0.76 | 0% | 0 | 36.5 | 83.2 | 0.0 | **119.7** |
| 20 | Patio + motor de biogás | 4,941 | 0.64 | 44% | 33 | 54.6 | 46.9 | 15.4 | **116.9** |
| 60 | Secador con combustible | 70,588 | 0.24 | 0% | 0 | 1,085.5 | 249.5 | 0.0 | **1,335.0** |
| 60 | Patio cubierto +15 K | 14,823 | 0.76 | 0% | 0 | 109.6 | 249.5 | 0.0 | **359.1** |
| 60 | Patio + motor de biogás | 14,823 | 0.64 | 44% | 98 | 163.7 | 140.8 | 46.3 | **350.8** |

Fotovoltaica en techo, además del motor (no toca el balance de calor):

| t/d | kWp para cubrir el consumo | m² de paneles | Utilidad neta kUSD/año |
|---|---|---|---|
| 2 | 37 | 186 | -0.9 |
| 5 | 93 | 464 | -2.3 |
| 20 | 371 | 1,856 | -9.2 |
| 60 | 1,114 | 5,569 | -27.7 |

Cómo leerlo:
- Patio cubierto con aire calentado 15 K (modelo de patio de Fase 1, clima 2014 a 2023): el sol y el aire ambiente ponen 79% de la evaporación, el combustible solo el resto. Al aire libre o en invernadero sin calor no se llega a la humedad de paca en este clima. Necesita 250 m² de patio por t/d fresca. El costo del patio cubierto con ventiladores no está aparte: va dentro del CAPEX escalado (S).
- Motor de biogás: el calor de camisa y escape va al aire del patio (solo necesita +15 K). Gana poco porque cada MJ de biogás que va al motor deja de dar 0.42 MJ de calor de caldera, que se compra. Sin venta de excedentes.
- Fotovoltaica: supone 1600 kWh/kWp/año, 900 USD/kWp y 60% de autoconsumo sin venta de excedentes. Se paga si se usa en sitio más de 71% de lo que produce, o con medición neta de CFE (VERIFICAR). Por eso no entra en la rentabilidad.
- No se cuentan: gas y aceite de pirólisis en motor (el aceite crudo es ácido), el biochar (se vende), ni calor residual a electricidad (ORC), sin escala abajo de cientos de kW.
- Los escenarios del Monte Carlo (`params/scenarios/*.yaml`) siguen con `dryer: heated`; la rentabilidad usa patio + motor.
