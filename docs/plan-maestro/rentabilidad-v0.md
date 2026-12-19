# Rentabilidad de la línea PyroCell (E, generado por `pyrocell/scripts/profitability.py`)

Precios centrales del registro (S): alginato 8.15 USD/kg, fucoidano 32.40 USD/kg, biochar 500 USD/t; combustible externo 17.5 USD/GJ; 330 días/año. CAPEX escalado de Flores 2025 (30.8 MUSD a 20,000 t MS/año, exponente 0.65; es solo la planta de alginato, Caso I), más digestores aparte a 600 USD/m³ (S) y pirólisis aparte: horno, oxidador y alimentación escalados de un diseño de 10,000 t MS/año a 2.6 MUSD sin obra civil (DESNZ 2025, S; extrapolado muy abajo de su escala, falta cotización). OPEX 583 USD/t MS, CRF 0.177, fijos 150,000 USD/año.

| Edificio | Ruta | t/d | Rend. char | Biochar t/año | Alginato t/año | As biochar mg/kg | Ingreso kUSD/año | OPEX | Combustible | CAPEX (kUSD) | CAPEX anual | **Utilidad kUSD/año** | Precio mínimo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M200 | B | 0.69 | 0.30 | 5.5 | 6.5 | 162 | 118 | 29 | 4 | 719 | 127 | **-195** | alginato 38.3 USD/kg |
| M200 | B | 0.69 | 0.55 | 10.0 | 6.5 | 88 | 120 | 29 | 5 | 719 | 127 | **-194** | alginato 38.2 USD/kg |
| M200 | T | 1.15 | 0.40 | 29.5 | 0.0 | 100 | 15 | 48 | 3 | 976 | 173 | **-364** | biochar 12,858 USD/t |
| M200 | T | 1.15 | 0.68 | 50.9 | 0.0 | 58 | 25 | 48 | 10 | 976 | 173 | **-360** | biochar 7,567 USD/t |
| M400 | B | 2.00 | 0.30 | 15.7 | 18.7 | 162 | 340 | 83 | 12 | 1,483 | 262 | **-176** | alginato 17.5 USD/kg |
| M400 | B | 2.00 | 0.55 | 28.9 | 18.7 | 88 | 346 | 83 | 16 | 1,483 | 262 | **-173** | alginato 17.4 USD/kg |
| M400 | T | 2.00 | 0.40 | 51.0 | 0.0 | 100 | 26 | 83 | 6 | 1,396 | 247 | **-469** | biochar 9,685 USD/t |
| M400 | T | 2.00 | 0.68 | 88.2 | 0.0 | 58 | 44 | 83 | 17 | 1,396 | 247 | **-461** | biochar 5,730 USD/t |

## Escala: utilidad contra t frescas/día (mismos precios; rendimiento B 0.425, T 0.52)

| t/d | Ruta B utilidad kUSD/año | Ruta B CAPEX kUSD | Ruta T utilidad kUSD/año | Ruta T CAPEX kUSD |
|---|---|---|---|---|
| 2 | -174 | 1,483 | -466 | 1,396 |
| 5 | -51 | 2,802 | -770 | 2,538 |
| 10 | 231 | 4,573 | -1,199 | 3,991 |
| 20 | 899 | 7,528 | -1,947 | 6,281 |
| 40 | 2,398 | 12,516 | -3,271 | 9,892 |
| 60 | 3,997 | 16,939 | -4,489 | 12,907 |

Sin patio de secado: extracción en húmedo (solo se seca el excedente de temporada), calor residual de quemadores, vapores y biochar a agua caliente; el resto del secado con combustible en el secador de carros. Incluye electricidad (`elec_kwh_per_t_fresh` × `elec_price`, centrales 90 kWh/t y 0.14 USD/kWh). No incluye: costo de recibir el sargazo, lavado y control de arsénico, impuestos, venta de biogás o bio-oil. El CAPEX es una extrapolación de una planta 150 veces mayor (S): solo cotizaciones (RFQ) lo cierran.
