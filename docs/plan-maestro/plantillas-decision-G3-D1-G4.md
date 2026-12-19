# Plantillas de decisión: G3, D1 y G4 (v0.1, 13-dic-2026)

Plan Maestro §9.1, §9.3, §10.2. Fechas de Notion: G3 22-ene, D1 27-ene, G4 29-ene.
Regla del plan: cada compuerta se aprueba en reunión de dirección con acta, evidencia y decisión Go / Adjust / No-Go.

---

## A. Acta G3 — Seguir / ajustar / parar

**Fecha:** ____ · **Asistentes:** CEO ____, COO Carlo ____, Sharon ____ · **Versión EDB:** ____

| Evidencia | Requisito (Plan §9.1) | Estado | Documento |
|---|---|---|---|
| G1 Abasto | Carta con sitio, volumen por mes alta/baja, costo de entrega, ruta de permiso | Cumple / Parcial / No | |
| G2 Demanda | 2 cartas con producto, especificación, volumen mensual, precio indicativo | Cumple / Parcial / No | |
| Etapa 1 laboratorio | Humedad, sales, arena, arsénico total e inorgánico, 3 sitios | Cumple / Parcial / No | |
| Arsénico vs especificación | As medido vs límite del comprador (ver fichas de producto) | Cumple / Parcial / No | |
| Permisos | Consultas enviadas con acuse; matriz revisada por asesor | Cumple / Parcial / No | |
| Riesgos | Registro de riesgos actualizado | Cumple / Parcial / No | |

**Regla:** sin G1 y G2 no se compra equipo ni se fija terreno (regla 2.3.2).
**Decisión:** ☐ Seguir ☐ Ajustar (qué: ____) ☐ Parar
**Gastos irreversibles que se autorizan:** ____ (monto máximo: ____)
**Firmas:** ____

---

## B. Comparación D1 — Ruta del piloto

| Criterio | Ruta A: pretratamiento + biochar | Ruta B: alginato/fucoidano por maquila | Planta integrada |
|---|---|---|---|
| Producto ancla | Biochar | Alginato | Varios |
| Rendimiento medido por t fresca | | | |
| As en producto vs límite | | | |
| Área de secado (m²) en 200/400 m² construidos | | | |
| Energía neta (E1/E2/E3) | | | |
| CAPEX cotizado | | | |
| OPEX por t | | | |
| Ingreso con precio de carta G2 | | | |
| Permisos que requiere | | | |
| Riesgo principal | | | |
| Etiqueta de cada cifra (V/E/S/P) | | | |

### Estimación del modelo mientras no haya mediciones (E, 18-dic-2026)

Sale de `web/src/data/results.generated.json` (modelo Python, línea de 2.0 t/d en 400 m²). Ruta T ≈ "Ruta A" (paca directa a pirólisis); ruta B del modelo ≈ "Planta integrada" (extracción + pirólisis del residuo). La maquila de alginato sola no está modelada. Rangos = extremos del rendimiento de biochar en el registro. **No sustituye las filas "medido" de arriba.**

| Cifra (E) | Ruta T (paca → biochar) | Ruta B (alginato + biochar del residuo) |
|---|---|---|
| Biochar por t fresca | 76–132 kg | 23–43 kg |
| Alginato por t fresca | 0 | ≈28 kg |
| As en biochar (límite EBC-Agro 13 mg/kg) | 58–100 mg/kg | 88–162 mg/kg |
| Agua a evaporar por t fresca | ≈461 kg | ≈717 kg |
| Área de secado necesaria a 3 kg/m²/día, 2.0 t/d | ≈312 m² (cabe en 500 disponibles) | ≈485 m² (S + R; hay 500) |
| Capacidad con 200 m² construidos | ≈1.15 t/d | ≈0.69 t/d |
| Autosuficiencia térmica | 35–66 % | 21–28 % |
| Combustible externo por t fresca | ≈0.9–1.7 GJ | ≈2.9–3.2 GJ |

Lectura: con estos supuestos, **ninguna ruta deja el biochar bajo 13 mg/kg sin quitar arsénico antes** (PC-03 decide), y la ruta B necesita ≈2–3 veces más combustible externo por t.

**Regla:** la ruta con menos área no gana sola si empeora calidad, rendimiento o tratamiento (Plan §5.2).
**Decisión:** ____ · **Por qué:** ____

---

## C. Propuesta de umbrales G4 — Go / No-Go (para ratificar)

Los umbrales concretos no están aprobados en el plan (§9.3: "aún requieren ratificación"). Esta es una propuesta de cómo fijarlos; **los números los ponen la CEO y el COO**, no yo.

| Criterio | Cómo medir | Umbral propuesto (por fijar) |
|---|---|---|
| Abasto | Carta o contrato de suministro | ≥ caudal de la línea (2.0 t/d en 400 m²; ≈0.7–1.15 t/d si se elige 200 m²) los meses de temporada alta; plan para temporada baja |
| Demanda | Carta vinculante (tramo 2) | ≥ 1 carta con precio y volumen |
| Calidad | Arsénico y metales en producto ancla, laboratorio acreditado | ≤ límite del comprador o de la norma (EBC-Agro As 13 mg/kg si es suelo) |
| Secado | Curva de secado medida | Área de secado cabe en los m² construidos aprobados |
| Energía | Balance medido | Déficit cubierto por fuente identificada y con costo |
| Permisos | Matriz con respuestas escritas | Ruta completa con plazos; ningún permiso "imposible" |
| Economía | Modelo con cifras medidas/cotizadas | Margen operativo ≥ ____ % con precio de carta |
| Seguridad | Análisis de riesgos (pirólisis, gas, polvo) | Sin riesgo alto sin control |

**Decisión:** ☐ Go ☐ Adjust ☐ No-Go · **Firmas:** ____
