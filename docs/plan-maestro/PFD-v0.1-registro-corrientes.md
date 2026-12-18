# PFD v0.1 y registro de corrientes (borrador, 13-dic-2026)

Tarea Notion: "Diseñar la planta" (subtarea PFD v0.1). Plan Maestro §5 y §13 (día 3). Base: EDB v1 (EDB-02 = 80 %, EDB-04 = 72 %, EDB-05 = 15 %), ADR-001 (nodos), TNO 2026 vía ADR (rendimientos de extracción).
Todas las corrientes son **E** (cálculo) sobre entradas **S** o **V débil**. Ninguna es medida. Ruta dibujada: **B** (secar paca, luego extraer). La ruta C se describe al final.

## Diagrama (ruta B)

```mermaid
flowchart LR
  IN[S-01 Sargazo fresco] --> A[A · Acopio, lavado y prensa]
  WW[S-02 Agua de lavado] --> A
  A -->|S-03 Torta 72 %| S[S · Secado]
  A -->|S-04 Licor de prensa + agua de lavado| D[D · Digestión anaerobia]
  S -->|S-05 Vapor de agua| W[W · Agua recuperada]
  S -->|S-06 Paca 15 %| L{L · Puerta de calidad / arsénico}
  L -->|S-07 Fuera de especificación| OFF[Rechazo / tratamiento]
  L -->|S-08 Paca aprobada| X[X · Extracción]
  X -->|S-09 Alginato| F[F · Película de alga]
  X -->|S-10 Fucoidano crudo| PROD1[Producto]
  X -->|S-11 Residuo húmedo| R[R · Secado de residuo]
  X -->|S-12 Licor de extracción| D
  R -->|S-13 Residuo seco 15 %| P[P · Pirólisis]
  P -->|S-14 Biochar| PROD2[Producto]
  P -->|S-15 Gas de pirólisis| HEAT[Calor: secado S/R, vapor/ORC]
  P -->|S-16 Condensables| W
  D -->|S-17 Biogás| HEAT
  D -->|S-18 Digestato| OFF2[Destino por definir]
  HEAT -.->|S-19 Calor de proceso| S
  HEAT -.-> R
```

## Registro de corrientes (ruta B)

| ID | Corriente | De → A | kg por t fresca | kg/día (piloto 1.2 t/d) | Etiqueta | Cálculo |
|---|---|---|---|---|---|---|
| S-01 | Sargazo fresco (80 % humedad) | — → A | 1,000 | 1,200 | S | EDB-01, EDB-02 |
| — | Materia seca contenida | | 200 | 240 | E | 1,000 × (1 − 0.80) |
| S-02 | Agua de lavado | — → A | 500–5,000 L | 600–6,000 L | P | LEDGER wash_water_m3_per_t |
| S-03 | Torta prensada (72 %) | A → S | 714 | 857 | E | 200 ÷ (1 − 0.72) |
| S-04 | Licor de prensa (sin agua de lavado) | A → D | 286 | 343 | E | 1,000 − 714; supone 0 % pérdida de MS |
| S-05 | Agua evaporada en secado | S → W | 479 | 575 | E | 714 − 235 |
| S-06 | Paca (15 %) | S → L | 235 | 282 | E | 200 ÷ (1 − 0.15) |
| S-08 | Paca aprobada | L → X | ≤235 | ≤282 | P | depende de la puerta de arsénico |
| S-09 | Alginato | X → F | 29 | 35 | E (V en TNO) | 0.145 × 200 |
| S-10 | Fucoidano crudo | X → producto | 8.6 | 10.3 | E (V en TNO) | 0.043 × 200 |
| S-11 | Residuo sólido (base seca) | X → R | 81.4 secos | 97.7 secos | E (V en TNO) | 0.407 × 200 |
| S-13 | Residuo seco (15 %) | R → P | 95.8 | 115 | E | 81.4 ÷ 0.85 |
| S-14 | Biochar | P → producto | 24–45 | 29–54 | E/S | 30–55 % de S-11 |
| S-12, S-15–S-18 | Licor de extracción, gas, condensables, biogás, digestato | | sin cifra | | P | Pruebas PC-02 y PC-04 |

Cierre de masa: la materia seca que no aparece en S-09, S-10 y S-11 (≈81 kg/t, 40 %) va al licor de extracción y a pérdidas. Falta medirla (P).
Las cifras de S-09, S-10 y S-14 a 1.2 t/d coinciden con el paper de planta v1 (≈35 kg de alginato, 29–54 kg de biochar).

## Ruta C (alternativa)
Torta húmeda (S-03) → X directo; solo el residuo pasa por secado (R). Área de secado ≈65 m² por t/d contra ≈160 en la ruta B (ADR-001, con 3 kg/m²/d, S). Requiere probar que la extracción con biomasa húmeda da el mismo rendimiento (PC-02).

## Huecos que cierra el laboratorio
S-02, S-04 (sólidos y sales del licor), S-08 (rechazo por arsénico), S-12, S-15–S-18, y si la extracción es en paca o en torta.
