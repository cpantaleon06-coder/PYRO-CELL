# Test Plan v0.1: programas PC-01 a PC-04 y muestreo (borrador)

Pyro-Cell · 13-dic-2026 · Responsable: COO (Carlo) · Base: Plan Maestro §5.1–5.4 y §13 (día 4); EDB v1.
Regla común (Plan §5): cada prueba tiene protocolo, lote, variable controlada, método, equipo, datos originales, incertidumbre, resultado, revisión y decisión registrada.
Estado: borrador. Los métodos analíticos los confirma el laboratorio que se contrate.

## 0. Muestreo (base de todas las pruebas)

| Punto | Qué | Cuánto (propuesta, S) | Cuándo | Conservación |
|---|---|---|---|---|
| M-1, M-2, M-3 | Sargazo fresco de 3 sitios distintos (playa/recolector) | 20 kg por sitio: 2 kg para laboratorio, 18 kg para prensa y secado | Antes del 8-ene | Bolsa cerrada, frío (4 °C), llega al laboratorio en < 48 h; registrar hora de recolección |
| M-4 | Torta de la prensa (de la prueba PC-01) | 2 kg por sitio | Durante PC-01 | Igual |
| M-5 | Licor de la prensa | 2 L por sitio | Durante PC-01 | Frasco, frío |
| M-6 | Paca seca (de PC-01) | 1 kg | Fin de PC-01 | Bolsa seca |
| M-7 | Biochar (de PC-04) | 0.5 kg | Fin de PC-04 | Frasco seco |

Hoja de campo por muestra: ID, sitio y coordenadas, fecha y hora, tiempo desde que llegó a la playa (si se sabe), presencia de arena, quién la tomó, fotos.
Cantidades por confirmar con el laboratorio (P).

## PC-01 · Prensa y secado (decide EDB-04 y EDB-07)

| Paso | Qué medir | Instrumento | Resultado que cierra |
|---|---|---|---|
| 1. Prensa de tornillo con M-1..3 (prueba en fábrica o renta) | Masa entrada/salida, humedad de torta, volumen y sólidos del licor, kWh, t/h | Balanza, estufa 105 °C (humedad), medidor de energía | EDB-04 humedad tras prensa; press_kwh_per_t |
| 2. Secado de la torta en bandejas, 3 cargas (2, 4, 6 kg MS/m²) | Masa cada hora, T y HR del aire, velocidad del aire, T del material | Balanza, termohigrómetro, anemómetro | Curva de secado; kg agua/m²/día (EDB-07) |
| 3. Mismo secado con aire forzado y con aire caliente (+15 °C) | Igual + kWh del ventilador y calor | Igual + medidor de energía | Área por t/d para 200/400 m² |
| 4. Isoterma de la torta | Humedad de equilibrio a HR 60–90 % | Laboratorio | X_eq (P en LEDGER) |

Decisión: tecnología de secado y si se seca antes o después de la extracción. No usar 3 o 5 kg/m²/día como garantía.

## PC-02 · Extracción seca vs húmeda (decide ruta B vs C)

Dos lotes del mismo sargazo: (a) paca seca, (b) torta húmeda prensada. Mismo protocolo (alcalino, temperatura, pH, sólido/líquido, tiempo).
Medir: alginato y fucoidano (masa y pureza), residuo (masa y humedad), licor (volumen, salinidad), agua y reactivos usados, arsénico en cada fracción.
Normalizar por materia seca real. Quién: laboratorio universitario o especialista de extracción (por definir, P).
Decisión: ruta B o C con rendimiento neto, costo y área de secado; la ruta con menos área no gana sola.

## PC-03 · Arsénico y corrientes (decide puerta L)

Análisis: arsénico total en M-1..7; arsénico inorgánico en M-1..3 y M-7; Na, K, Ca, Mg, Cl, cenizas, arena.
Prueba de lavado: agua dulce vs agua caliente vs ácido cítrico, con control; medir arsénico antes y después, pH, sólidos disueltos del agua.
Lixiviación del biochar (M-7) antes de proponer uso agrícola.
Decisión: límites de la puerta L con norma o cliente; destino de lotes fuera de especificación.

## PC-04 · Pirólisis y energía (decide EDB-05, EDB-06, EDB-11..15)

Alimentación: humedad, cenizas, sales, tamaño de partícula, densidad.
Pirólisis a 400, 500 y 600 °C (o el rango del equipo): rendimiento de biochar, gas y condensables; poder calorífico del gas; carbono fijo, cenizas y metales del biochar; calor de arranque y de régimen.
BMP del licor de prensa (M-5) y del licor de extracción. Nota: una prueba BMP suele durar varias semanas (riesgo para la fecha de Notion).
Energía: escenarios E1 externa, E2 gas de pirólisis + externa, E3 gas + biogás + calor recuperado; vapor para secado (EDB-11).
Decisión: balance de energía por modo de operación; motor de vapor / ORC sí o no.

## Calendario (fechas de Notion)
- 18-dic: cotizaciones de laboratorio y de prueba de prensa pedidas.
- 8-ene: muestras M-1..3 en laboratorio.
- 15-ene: prueba de prensa (PC-01 paso 1).
- 22-ene: secado, arsénico y pirólisis con resultados; decisión G3.
- 27-ene: gas/BMP; decisión de ruta D1.
