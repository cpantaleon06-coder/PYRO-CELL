# Calor de secado y energía propia, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)

Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días, eficiencia del secador 0.5. Motor de biogás: 38 % eléctrico, 43 % térmico, 2,000 USD/kWe (S).

| t/d | Configuración | Calor de secado GJ/año | Autosuficiencia térmica | Electricidad propia | Motor kWe | Calor comprado kUSD/año | Electricidad comprada kUSD/año | Equipos: motor, intercambiadores, colector (CAPEX anual + O&M) kUSD/año | **Energía total kUSD/año** |
|---|---|---|---|---|---|---|---|---|---|
| 2 | Secador con combustible | 2,353 | 0.24 | 0% | 0 | 36.2 | 8.3 | 0.0 | **44.5** |
| 2 | Patio cubierto +15 K | 494 | 0.76 | 0% | 0 | 3.7 | 8.3 | 0.0 | **12.0** |
| 2 | Patio + motor de biogás | 494 | 0.64 | 44% | 3 | 5.5 | 4.7 | 1.5 | **11.7** |
| 2 | + calor residual | 395 | 0.72 | 44% | 3 | 3.7 | 4.7 | 1.6 | **10.1** |
| 2 | + colector solar de aire | 198 | 0.97 | 44% | 3 | 0.3 | 4.7 | 4.0 | **9.0** |
| 5 | Secador con combustible | 5,882 | 0.24 | 0% | 0 | 90.5 | 20.8 | 0.0 | **111.2** |
| 5 | Patio cubierto +15 K | 1,235 | 0.76 | 0% | 0 | 9.1 | 20.8 | 0.0 | **29.9** |
| 5 | Patio + motor de biogás | 1,235 | 0.64 | 44% | 8 | 13.6 | 11.7 | 3.9 | **29.2** |
| 5 | + calor residual | 989 | 0.72 | 44% | 8 | 9.3 | 11.7 | 4.1 | **25.2** |
| 5 | + colector solar de aire | 494 | 0.97 | 44% | 8 | 0.7 | 11.7 | 10.0 | **22.5** |
| 20 | Secador con combustible | 23,529 | 0.24 | 0% | 0 | 361.8 | 83.2 | 0.0 | **445.0** |
| 20 | Patio cubierto +15 K | 4,941 | 0.76 | 0% | 0 | 36.5 | 83.2 | 0.0 | **119.7** |
| 20 | Patio + motor de biogás | 4,941 | 0.64 | 44% | 33 | 54.6 | 46.9 | 15.4 | **116.9** |
| 20 | + calor residual | 3,955 | 0.72 | 44% | 33 | 37.3 | 46.9 | 16.4 | **100.6** |
| 20 | + colector solar de aire | 1,977 | 0.97 | 44% | 33 | 2.7 | 46.9 | 40.2 | **89.8** |
| 60 | Secador con combustible | 70,588 | 0.24 | 0% | 0 | 1,085.5 | 249.5 | 0.0 | **1,335.0** |
| 60 | Patio cubierto +15 K | 14,823 | 0.76 | 0% | 0 | 109.6 | 249.5 | 0.0 | **359.1** |
| 60 | Patio + motor de biogás | 14,823 | 0.64 | 44% | 98 | 163.7 | 140.8 | 46.3 | **350.8** |
| 60 | + calor residual | 11,865 | 0.72 | 44% | 98 | 111.9 | 140.8 | 49.1 | **301.8** |
| 60 | + colector solar de aire | 5,932 | 0.97 | 44% | 98 | 8.1 | 140.8 | 120.5 | **269.4** |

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

## ¿El patio ahorra espacio, genera energía o da ingresos? (modelo de patio, clima 2014 a 2023)

| Luz que deja pasar el techo | Evaporación kg/m²/día | Parte que pone el sol y el aire | Área de patio contra hoy |
|---|---|---|---|
| 0.75 | 5.43 | 79% | x1.00 |
| 0.60 | 4.53 | 78% | x1.20 |
| 0.47 | 3.75 | 75% | x1.45 |
| 0.30 | 2.73 | 71% | x1.99 |
| 0.00 | 0.98 | 38% | x5.56 |

A 5 t/d el patio ocupa 1,250 m². Opciones:
- **Espacio, camas en 3 niveles**: abajo no llega el sol, así que esas camas secan solo con aire caliente. El terreno baja a 74% del actual, pero la parte que pone el sol cae de 79% a 68%: el combustible de secado sube 53%. Conviene solo donde el terreno sea caro.
- **Energía, paneles fotovoltaicos en el techo del patio**: para cubrir el consumo hacen falta 93 kWp, unos 464 m² de panel opaco, 37% del techo. La luz baja y el patio tiene que crecer casi lo mismo que ocuparían los paneles en otro lado: casi no ahorra terreno, y la fotovoltaica sigue sin pagarse (tabla de arriba). No conviene.
- **Circular, calor residual al aire del patio** (ya en la rentabilidad): el patio solo necesita +15 K, así que sirve calor que hoy se tira: gases de los quemadores (60% de su pérdida), vapor de agua de la pirólisis que se condensa y biochar que se enfría de 500 a 50 °C. A 5 t/d son 747 MJ/día, de día y de noche, con intercambiadores de unos 9 kW y sin ocupar terreno.
- **Colector solar de aire en el techo del edificio** (ya en la rentabilidad; no en el techo del patio, para no quitarle sol): da de día el resto del calor del patio, 1,498 MJ/día con 168 m². Con las dos, la autosuficiencia térmica sube a 97%.
- **Ingresos**: el patio no vende nada por sí solo. Su valor es de amortiguador: las pacas secas se guardan meses, así que en temporada alta la planta puede recibir más sargazo del que procesa ese día. Si hoteles o municipios pagan por recibirlo (cuota de recepción, P, sin confirmar), ese es el ingreso que el patio habilita. Falta el dato de la cuota y modelar la temporada con `plant.run_year`.
