# Rentabilidad de la línea PyroCell (E, generado por `pyrocell/scripts/profitability.py`)

Precios centrales del registro (S): alginato 8.15 USD/kg, fucoidano 32.40 USD/kg, biochar 500 USD/t; combustible externo 17.5 USD/GJ; 330 días/año. CAPEX escalado de Flores 2025 (30.8 MUSD a 20,000 t MS/año, exponente 0.65), OPEX 583 USD/t MS, CRF 0.177, fijos 150,000 USD/año.

| Edificio | Ruta | t/d | Rend. char | Biochar t/año | Alginato t/año | As biochar mg/kg | Ingreso kUSD/año | OPEX | Combustible | CAPEX (kUSD) | CAPEX anual | **Utilidad kUSD/año** | Precio mínimo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M200 | B | 0.69 | 0.30 | 5.5 | 6.5 | 162 | 118 | 29 | 0 | 620 | 110 | **-174** | alginato 35.0 USD/kg |
| M200 | B | 0.69 | 0.55 | 10.0 | 6.5 | 88 | 120 | 29 | 1 | 620 | 110 | **-172** | alginato 34.7 USD/kg |
| M200 | T | 1.15 | 0.40 | 29.5 | 0.0 | 100 | 15 | 48 | 0 | 863 | 153 | **-341** | biochar 12,072 USD/t |
| M200 | T | 1.15 | 0.68 | 50.9 | 0.0 | 58 | 25 | 48 | 0 | 863 | 153 | **-330** | biochar 6,993 USD/t |
| M400 | B | 2.00 | 0.30 | 15.7 | 18.7 | 162 | 340 | 83 | 0 | 1,234 | 218 | **-120** | alginato 14.6 USD/kg |
| M400 | B | 2.00 | 0.55 | 28.9 | 18.7 | 88 | 346 | 83 | 2 | 1,234 | 218 | **-116** | alginato 14.3 USD/kg |
| M400 | T | 2.00 | 0.40 | 51.0 | 0.0 | 100 | 26 | 83 | 0 | 1,234 | 218 | **-434** | biochar 9,012 USD/t |
| M400 | T | 2.00 | 0.68 | 88.2 | 0.0 | 58 | 44 | 83 | 0 | 1,234 | 218 | **-416** | biochar 5,221 USD/t |

## Escala: utilidad contra t frescas/día (mismos precios; rendimiento B 0.425, T 0.52)

| t/d | Ruta B utilidad kUSD/año | Ruta B CAPEX kUSD | Ruta T utilidad kUSD/año | Ruta T CAPEX kUSD |
|---|---|---|---|---|
| 2 | -117 | 1,234 | -427 | 1,234 |
| 5 | 82 | 2,238 | -692 | 2,238 |
| 10 | 485 | 3,513 | -1,063 | 3,513 |
| 20 | 1,388 | 5,512 | -1,708 | 5,512 |
| 40 | 3,347 | 8,649 | -2,846 | 8,649 |
| 60 | 5,399 | 11,257 | -3,890 | 11,257 |

Secado en patio cubierto con aire calentado 15 K (el sol y el aire ponen 79 % de la evaporación, 250 m² por t/d) biogás a motor generador, calor residual de quemadores, vapores y biochar al aire del patio y colector solar de aire en el techo. Incluye electricidad (`elec_kwh_per_t_fresh` × `elec_price`, centrales 90 kWh/t y 0.14 USD/kWh). No incluye: costo de recibir el sargazo, lavado y control de arsénico, impuestos, venta de biogás o bio-oil. El CAPEX es una extrapolación de una planta 150 veces mayor (S): solo cotizaciones (RFQ) lo cierran.
