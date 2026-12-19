# Rentabilidad de la línea PyroCell (E, generado por `pyrocell/scripts/profitability.py`)

Precios centrales del registro (S): alginato 8.15 USD/kg, fucoidano 32.40 USD/kg, biochar 500 USD/t; combustible externo 17.5 USD/GJ; 330 días/año. CAPEX escalado de Flores 2025 (30.8 MUSD a 20,000 t MS/año, exponente 0.65), OPEX 583 USD/t MS, CRF 0.177, fijos 150,000 USD/año.

| Edificio | Ruta | t/d | Rend. char | Biochar t/año | Alginato t/año | As biochar mg/kg | Ingreso kUSD/año | OPEX | Combustible | CAPEX (kUSD) | CAPEX anual | **Utilidad kUSD/año** | Precio mínimo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M200 | B | 0.69 | 0.30 | 5.5 | 6.5 | 162 | 118 | 29 | 12 | 620 | 110 | **-185** | alginato 36.8 USD/kg |
| M200 | B | 0.69 | 0.55 | 10.0 | 6.5 | 88 | 120 | 29 | 13 | 620 | 110 | **-184** | alginato 36.6 USD/kg |
| M200 | T | 1.15 | 0.40 | 29.5 | 0.0 | 100 | 15 | 48 | 6 | 863 | 153 | **-347** | biochar 12,264 USD/t |
| M200 | T | 1.15 | 0.68 | 50.9 | 0.0 | 58 | 25 | 48 | 12 | 863 | 153 | **-342** | biochar 7,211 USD/t |
| M400 | B | 2.00 | 0.30 | 15.7 | 18.7 | 162 | 340 | 83 | 34 | 1,234 | 218 | **-154** | alginato 16.4 USD/kg |
| M400 | B | 2.00 | 0.55 | 28.9 | 18.7 | 88 | 346 | 83 | 38 | 1,234 | 218 | **-151** | alginato 16.2 USD/kg |
| M400 | T | 2.00 | 0.40 | 51.0 | 0.0 | 100 | 26 | 83 | 10 | 1,234 | 218 | **-444** | biochar 9,204 USD/t |
| M400 | T | 2.00 | 0.68 | 88.2 | 0.0 | 58 | 44 | 83 | 20 | 1,234 | 218 | **-436** | biochar 5,439 USD/t |

## Escala: utilidad contra t frescas/día (mismos precios; rendimiento B 0.425, T 0.52)

| t/d | Ruta B utilidad kUSD/año | Ruta B CAPEX kUSD | Ruta T utilidad kUSD/año | Ruta T CAPEX kUSD |
|---|---|---|---|---|
| 2 | -153 | 1,234 | -441 | 1,234 |
| 5 | -7 | 2,238 | -727 | 2,238 |
| 10 | 308 | 3,513 | -1,132 | 3,513 |
| 20 | 1,033 | 5,512 | -1,847 | 5,512 |
| 40 | 2,637 | 8,649 | -3,124 | 8,649 |
| 60 | 4,334 | 11,257 | -4,307 | 11,257 |

Incluye electricidad (`elec_kwh_per_t_fresh` × `elec_price`, centrales 90 kWh/t y 0.14 USD/kWh). No incluye: costo de recibir el sargazo, lavado y control de arsénico, impuestos, venta de biogás o bio-oil. El CAPEX es una extrapolación de una planta 150 veces mayor (S): solo cotizaciones (RFQ) lo cierran.
