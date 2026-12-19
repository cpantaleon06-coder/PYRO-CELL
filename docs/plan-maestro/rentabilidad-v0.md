# Rentabilidad de la línea PyroCell (E, generado por `pyrocell/scripts/profitability.py`)

Precios centrales del registro (S): alginato 8.15 USD/kg, fucoidano 32.40 USD/kg, biochar 500 USD/t; combustible externo 17.5 USD/GJ; 330 días/año. CAPEX escalado de Flores 2025 (30.8 MUSD a 20,000 t MS/año, exponente 0.65; es solo la planta de alginato, Caso I), más digestores aparte a 600 USD/m³ (S). La pirólisis tampoco está en Flores 2025 y aún no tiene costo propio (P). OPEX 583 USD/t MS, CRF 0.177, fijos 150,000 USD/año.

| Edificio | Ruta | t/d | Rend. char | Biochar t/año | Alginato t/año | As biochar mg/kg | Ingreso kUSD/año | OPEX | Combustible | CAPEX (kUSD) | CAPEX anual | **Utilidad kUSD/año** | Precio mínimo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M200 | B | 0.69 | 0.30 | 5.5 | 6.5 | 162 | 118 | 29 | 4 | 676 | 120 | **-188** | alginato 37.1 USD/kg |
| M200 | B | 0.69 | 0.55 | 10.0 | 6.5 | 88 | 120 | 29 | 5 | 676 | 120 | **-187** | alginato 37.0 USD/kg |
| M200 | T | 1.15 | 0.40 | 29.5 | 0.0 | 100 | 15 | 48 | 3 | 868 | 154 | **-345** | biochar 12,212 USD/t |
| M200 | T | 1.15 | 0.68 | 50.9 | 0.0 | 58 | 25 | 48 | 10 | 868 | 154 | **-341** | biochar 7,193 USD/t |
| M400 | B | 2.00 | 0.30 | 15.7 | 18.7 | 162 | 340 | 83 | 12 | 1,397 | 247 | **-161** | alginato 16.7 USD/kg |
| M400 | B | 2.00 | 0.55 | 28.9 | 18.7 | 88 | 346 | 83 | 16 | 1,397 | 247 | **-158** | alginato 16.6 USD/kg |
| M400 | T | 2.00 | 0.40 | 51.0 | 0.0 | 100 | 26 | 83 | 6 | 1,242 | 220 | **-442** | biochar 9,152 USD/t |
| M400 | T | 2.00 | 0.68 | 88.2 | 0.0 | 58 | 44 | 83 | 17 | 1,242 | 220 | **-434** | biochar 5,422 USD/t |

## Escala: utilidad contra t frescas/día (mismos precios; rendimiento B 0.425, T 0.52)

| t/d | Ruta B utilidad kUSD/año | Ruta B CAPEX kUSD | Ruta T utilidad kUSD/año | Ruta T CAPEX kUSD |
|---|---|---|---|---|
| 2 | -159 | 1,397 | -438 | 1,242 |
| 5 | -23 | 2,647 | -721 | 2,259 |
| 10 | 275 | 4,329 | -1,122 | 3,554 |
| 20 | 967 | 7,145 | -1,825 | 5,595 |
| 40 | 2,504 | 11,916 | -3,080 | 8,814 |
| 60 | 4,135 | 16,157 | -4,241 | 11,505 |

Sin patio de secado: extracción en húmedo (solo se seca el excedente de temporada), calor residual de quemadores, vapores y biochar a agua caliente; el resto del secado con combustible en el secador de carros. Incluye electricidad (`elec_kwh_per_t_fresh` × `elec_price`, centrales 90 kWh/t y 0.14 USD/kWh). No incluye: costo de recibir el sargazo, lavado y control de arsénico, impuestos, venta de biogás o bio-oil. El CAPEX es una extrapolación de una planta 150 veces mayor (S): solo cotizaciones (RFQ) lo cierran.
