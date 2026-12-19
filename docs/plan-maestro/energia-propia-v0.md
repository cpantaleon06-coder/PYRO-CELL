# Generación propia de electricidad, línea PyroCell (E, generado por `pyrocell/scripts/energy_options.py`)

Valores centrales del registro: 90 kWh/t fresca a 0.14 USD/kWh, combustible externo 17.5 USD/GJ, 330 días. CHP con las eficiencias de `params/biogas_plant.yaml`. Todo S (supuesto), sin cotizaciones.

| t/d | Electricidad MWh/año | Recibo eléctrico kUSD/año | Recibo de calor externo kUSD/año | A: CHP biogás kWe | A: cubre % | A: utilidad neta kUSD/año | B: FV kWp | B: m² paneles | B: CAPEX kUSD | B: utilidad neta kUSD/año |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 59 | 8.3 | 36.2 | 3 | 44 | 0.2 | 37 | 186 | 33.4 | -0.9 |
| 5 | 148 | 20.8 | 90.5 | 8 | 44 | 0.4 | 93 | 464 | 83.5 | -2.3 |
| 20 | 594 | 83.2 | 361.8 | 33 | 44 | 1.6 | 371 | 1,856 | 334.1 | -9.2 |
| 60 | 1,782 | 249.5 | 1,085.5 | 99 | 44 | 24.3 | 1114 | 5,569 | 1,002.4 | -27.7 |

Cómo leerlo:
- El calor pesa más que la electricidad: el recibo de calor externo es unas 4 veces el eléctrico. El secado se lleva 86 % del calor. Quemar gas, aceite o biogás para hacer electricidad quita calor que luego se compra.
- A (CHP de biogás): genera alrededor de 40 % de la electricidad, pero cada MJ de biogás deja de dar 0.42 MJ de calor de caldera. Gana poco y solo a escala; abajo de 50 kWe el motor cuesta el doble por kWe (S).
- B (fotovoltaica): no toca el balance de calor. Supone 1600 kWh/kWp/año, 900 USD/kWp y 60% de autoconsumo sin venta de excedentes: así pierde un poco. Se paga solo si se usa en sitio más de 71% de lo que produce, o con medición neta de CFE (VERIFICAR reglas vigentes), que daría unos 0.06 kUSD/año por kWp.
- No se cuentan: gas y aceite de pirólisis en motor (el aceite crudo es ácido y necesita mejora), ni el biochar (se vende), ni calor residual a electricidad (ORC), que no tiene escala abajo de cientos de kW.
- Lo que más baja el costo de energía no es generar electricidad sino reducir el calor de secado (patio solar, prensado más seco).
