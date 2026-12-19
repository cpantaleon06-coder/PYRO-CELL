# Rentabilidad de la línea PyroCell (E, generado por `pyrocell/scripts/profitability.py`)

Precios centrales del registro (S): alginato 8.15 USD/kg, fucoidano 32.40 USD/kg, biochar 500 USD/t; combustible externo 17.5 USD/GJ; 330 días/año. CAPEX escalado de Flores 2025 (30.8 MUSD a 20,000 t MS/año, exponente 0.65; es solo la planta de alginato, Caso I), más digestores aparte a 600 USD/m³ (S) y pirólisis aparte: horno, oxidador y alimentación escalados de un diseño de 10,000 t MS/año a 2.6 MUSD sin obra civil (DESNZ 2025, S; extrapolado muy abajo de su escala, falta cotización). OPEX 583 USD/t MS, CRF 0.177, fijos 150,000 USD/año.

| Edificio | Ruta | t/d | Rend. char | Biochar t/año | Alginato t/año | As biochar mg/kg | Ingreso kUSD/año | OPEX | Combustible | CAPEX (kUSD) | CAPEX anual | **Utilidad kUSD/año** | Precio mínimo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M200 | B | 0.76 | 0.30 | 5.5 | 6.5 | 141 | 118 | 29 | 4 | 730 | 129 | **-198** | alginato 38.8 USD/kg |
| M200 | B | 0.76 | 0.55 | 10.0 | 6.5 | 77 | 120 | 29 | 5 | 730 | 129 | **-197** | alginato 38.6 USD/kg |
| M200 | T | 1.27 | 0.40 | 29.5 | 0.0 | 87 | 15 | 49 | 4 | 991 | 175 | **-369** | biochar 13,008 USD/t |
| M200 | T | 1.27 | 0.68 | 50.9 | 0.0 | 50 | 25 | 49 | 10 | 991 | 175 | **-364** | biochar 7,654 USD/t |
| M400 | B | 2.00 | 0.30 | 14.3 | 17.0 | 141 | 308 | 77 | 11 | 1,408 | 249 | **-187** | alginato 19.2 USD/kg |
| M400 | B | 2.00 | 0.55 | 26.2 | 17.0 | 77 | 314 | 77 | 14 | 1,408 | 249 | **-184** | alginato 19.0 USD/kg |
| M400 | T | 2.00 | 0.40 | 46.3 | 0.0 | 87 | 23 | 77 | 6 | 1,331 | 236 | **-453** | biochar 10,290 USD/t |
| M400 | T | 2.00 | 0.68 | 80.0 | 0.0 | 50 | 40 | 77 | 15 | 1,331 | 236 | **-446** | biochar 6,080 USD/t |

## Escala: utilidad contra t frescas/día (mismos precios; rendimiento B 0.425, T 0.52)

| t/d | Ruta B utilidad kUSD/año | Ruta B CAPEX kUSD | Ruta T utilidad kUSD/año | Ruta T CAPEX kUSD |
|---|---|---|---|---|
| 2 | -186 | 1,408 | -450 | 1,331 |
| 5 | -86 | 2,657 | -741 | 2,421 |
| 10 | 151 | 4,331 | -1,148 | 3,809 |
| 20 | 725 | 7,119 | -1,860 | 5,998 |
| 40 | 2,029 | 11,818 | -3,120 | 9,452 |
| 60 | 3,428 | 15,978 | -4,279 | 12,340 |

Sin patio de secado: extracción en húmedo (solo se seca el excedente de temporada), calor residual de quemadores, vapores y biochar a agua caliente; el resto del secado con combustible en el secador de carros. Incluye electricidad (`elec_kwh_per_t_fresh` × `elec_price`, centrales 90 kWh/t y 0.14 USD/kWh). No incluye: costo de recibir el sargazo, lavado y control de arsénico, impuestos, venta de biogás o bio-oil. El CAPEX es una extrapolación de una planta 150 veces mayor (S): solo cotizaciones (RFQ) lo cierran.
