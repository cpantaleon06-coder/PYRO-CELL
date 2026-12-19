# Conciliación de los tres modelos de PyroCell y propuesta de modelo único (v0, 13-dic-2026)

Autor: Claude, a pedido de Carlo. Estado: **borrador para revisión**. **Decisión de Carlo (13-dic-2026): ruta B base, torre como escenario T.** No cambié código ni repositorios.
Etiquetas: **V** verificado en fuente · **E** estimado (cálculo) · **S** supuesto · **P** pendiente.
"No reverificado" = la cifra viene con cita en un archivo del proyecto, pero hoy no abrí la fuente original.

## 0. Resumen

1. **Los tres modelos no se contradicen en la física. Usan bases distintas y no lo declaran.** El caso más grande es el biochar: la torre aplica el rendimiento al sargazo seco entero; la biorrefinería lo aplica al residuo de extracción (40.7 % de la materia seca). Por tonelada fresca, eso da unos **120 kg de biochar (torre)** contra **24 a 45 kg (biorrefinería)** (E).
2. **El salto de 40 a 380 t/día no viene del dashboard.** Viene del cálculo antiguo de equilibrio de la *extracción de alginato* (ADR-001, hallazgos, `tea.py`). Es una propiedad de la fórmula: con economía de escala de exponente 0.6, el equilibrio crece con la potencia 2.5 de (costo ÷ margen). Un factor de 1.1 ya lo lleva a 60 t/día (E, recalculado hoy).
3. **El dashboard tiene su propio modelo económico** (Cheatham et al. 2026, solo pirólisis). No usa ni el ADR ni el modelo Python.
4. **No encontré 40.7 % como rendimiento de biochar** en ningún archivo. 0.407 es el *residuo sólido* tras la extracción (TNO 2026). Si el 40.7 % viene del MATLAB, **no puedo confirmar esto**: `pyrocell_sargassum_sim.m` no está en el repo ni en ~/pyrocell.
5. **Propuesta:** un solo grafo de 9 nodos (A, S, L, X, R, F, D, P, W). La torre termoquímica pasa a ser la **ruta T** del mismo grafo (X y R apagados, la paca va directo a P). El submodelo de pirólisis es uno solo y recibe "tipo de alimento" como entrada. Todas las cifras salen de `registry.yaml`; la EDB es una vista aprobada de ese registro; el dashboard solo lee archivos generados.

## 1. Fuentes leídas hoy

| Archivo | Dónde | Versión |
|---|---|---|
| `web/src/lib/constants.ts`, `README.md`, `docs/PYRO_CELL.md`, `esquema_datos.md` | Repo PYRO-CELL, rama `main` (clon en la nube, commit 9ddf85c) | main |
| `web/src/lib/constants.ts`, `web/src/data/params.generated.json` | ~/pyrocell/PYRO-CELL en el equipo de Carlo (rama local `claude/params-from-registry`, sin push) | local |
| `params/registry.yaml`, `params/scenarios/*.yaml`, `steady/tea.py`, `units/pyrolysis.py`, `scripts/export_app_params.py` | ~/pyrocell/pyrocell (solo lectura) | registry_git 706c5e1 |
| ADR-001, MODEL.md, VALIDATION.md, LEDGER.md | /mnt/project-files/ | 10–11 dic |
| EDB-v1-borrador, PFD-v0.1, registro-parametros-conciliacion | /mnt/project-files/plan-maestro/ | 12–13 dic |
| Plan Maestro v1.0 (§3.1, §4.2, §8) | docx subido por Carlo | 12 dic |
| Hallazgos y diseño de planta (PDF), paper-planta v1 | /mnt/project-files/ | 10 y 13 dic |

No leí: `pyrocell_sargassum_sim.m` (no existe en los lugares que revisé). Los valores MATLAB de abajo son **tal como los transcribe el Plan Maestro §4.2**.

## 2. Contradicción 1: rendimiento de biochar

### 2.1 Dónde aparece cada valor

| Valor | Archivo y línea | Fuente que cita | Base del porcentaje | Etiqueta |
|---|---|---|---|---|
| 67.6 % a 400 °C | PYRO-CELL `src/lib/constants.ts:136` (main); `:163` (rama local); `esquema_datos.md:44` | Milledge et al. 2015 | sargazo seco entero (la torre) | V en fuente según el comentario; **no reverificado** |
| 51.91 % (la app dice 600 °C; en Cheatham 2026 es a 800 °C; a 600 °C da 64.45 %, V, corrección 15-dic) | `constants.ts:137` (main); `:164` (local) | Cheatham et al. 2026 | sargazo seco entero | V en fuente según el comentario; **no reverificado** |
| 59.76 % a 500 °C | `esquema_datos.md:267`; `README.md:40` (161.3 kg/día) | interpolación lineal del proyecto | sargazo seco entero | **E** (el código lo dice: "estimación propia") |
| 49 a 62 % a 450 °C | `registry.yaml:106` (`biochar_yield_450_pmc4391317`); ADR-001:142 | PMC4391317 (bloqueado por CAPTCHA) | sargazo crudo | **S** (registro: "NOT VERIFIED") |
| 61 % (30 min) y 39 % (60 min) a 450 °C | VALIDATION.md:89 | salida del modelo cinético FAROBIE2022 | materia orgánica libre de ceniza | **E**; el modelo no tiene piso de char (MODEL.md, sección Pyrolysis) |
| 30 % | ADR-001:142; paper-planta `paper.html:116` | TGA del residuo de Puerto Morelos | residuo de extracción | V, pero **no es un rendimiento de lote** |
| 55 % | ADR-001:142; PFD-v0.1:48 | elección propia a partir de 49–62 % | residuo de extracción | **S** |
| 40.7 % | no aparece como rendimiento de biochar | — | — | **No puedo confirmar esto** (ver nota) |

Nota sobre 40.7 %: el único 0.407 que encontré es `Y_residue_lowT = 0.407 kg/kg MS` (`registry.yaml:83`, ADR-001:34, TNO 2026), que es residuo sólido tras extraer alginato y fucoidano, no biochar.

### 2.2 Por qué parecen contradictorios

El porcentaje se aplica a corrientes distintas. Por tonelada fresca al 80 % (200 kg de materia seca):

- Torre (ruta T): 200 × 0.5976 = **119.5 kg de biochar** (E).
- Biorrefinería (ruta B): 200 × 0.407 × (0.30 a 0.55) = **24 a 45 kg de biochar** (E), más 29 kg de alginato y 8.6 kg de fucoidano crudo.
- Dashboard en main: 1,500 kg × (1 − 0.82) = 270 kg MS × 0.5976 = **161.3 kg/día** (`README.md:40`).

### 2.3 Propuesta

- Un parámetro por tipo de alimento, en base seca y con la base declarada:
  - `biochar_yield_bale` (paca de sargazo entero): S, uniforme 0.52–0.68, central 0.60 a 500 °C. Cierra con la prueba de pirólisis (ADR acción 5, Plan §5).
  - `biochar_yield_residue` (residuo de extracción): S, uniforme 0.30–0.55, central 0.43. Cierra con la misma prueba sobre residuo real.
- Reverificar Milledge 2015 y Cheatham 2026 (abrir el texto y anotar la base: seco, libre de ceniza o tal como se recibe). Hasta entonces: S, no V.
- El modelo cinético (FAROBIE) se queda como prueba de sensibilidad a temperatura y tiempo, no como rendimiento de diseño, porque sin piso de char da 39 % a 60 min y tiende a cero.

## 3. Contradicción 2: humedad tras la prensa (60 % contra 71–74 %)

| Valor | Archivo y línea | Fuente | Etiqueta |
|---|---|---|---|
| 60 % ("salida de centrifugado") | `constants.ts:80` (main); `docs/PYRO_CELL.md:15-16, 25` | ninguna medición citada; tecnología distinta (centrífuga) | **S** |
| 60 % (escenario alterno) | MATLAB, según Plan Maestro §4.2 | no confirmado | **No puedo confirmar esto** |
| 77.5 % (= humedad inicial, sin prensado) | MATLAB por defecto, según Plan §4.2 | no confirmado | **No puedo confirmar esto** |
| 71–74 %, moda 72.5 % | `registry.yaml:62` (`cake_moisture_wb`); ADR-001:28 | VINCENT, prueba de un vendedor | V débil; P en nuestra biomasa |
| 72 % | ADR-001:28,47; EDB-v1 EDB-04 (línea 14); PFD S-03 | redondeo del rango anterior | V débil |
| 87 % (falla) | `registry.yaml:63` | recuerdo de una página antigua | S |
| 72.5 % (ya en la app local) | `constants.ts:74` (rama local) lee `params.generated.json` | registro | V débil |

Efecto (E, por t fresca, paca al 15 %, 3 kg/m²/día): con torta al 72 % hay que evaporar **479 kg** de agua → 160 m² de secado por t/día. Con torta al 60 % son **265 kg** → 88 m². La cifra de prensado cambia casi al doble el área de secado, que es el límite de los 200/400 m².

Propuesta: base **72.5 %** (el central del registro; cambiar EDB-04 de 72 a 72.5 para no tener un cuarto valor). 60 % queda solo como escenario "centrífuga", con etiqueta S, hasta que exista una prueba. La rama local ya hace este cambio en la app (sin push).

## 4. Contradicción 3: tamaño de la unidad (1.2, 1.5 o 2.0 t/día)

| Valor | Archivo y línea | Qué es | Etiqueta |
|---|---|---|---|
| 1.2 t/día | ADR-001:128; `scenarios/pilot_1p2.yaml`; EDB-01 (línea 11); paper-planta (200 m²) | piloto de 200 m² | S (elección), E (FreeCAD) |
| 4.1 t/día | EDB-01; paper-planta (400 m², limitado por secado) | piloto de 400 m² | E sobre secado a 5 kg/m²/día (S) |
| 1.5 t/día | `constants.ts:78` (main); `docs/PYRO_CELL.md:15, 27`; análisis de vapor (EDB-11) | punto de la app antigua | S, sin justificación escrita |
| 2.0 t/día por torre | MATLAB por defecto, según Plan §4.2 | una torre | **No puedo confirmar esto** (archivo no hallado) |
| 20 y 60 t/día | `scenarios/plant_20.yaml`, `plant_60.yaml`; ADR-001:128 | módulo y complejo | S |

Propuesta: nombrar escenarios, no "la planta": `PIL-200` (1.2), `PIL-400` (4.1), `MOD-20`, `PLT-60`. Retirar 1.5 t/día. Rehacer el análisis de vapor (EDB-11 a 13) a 1.2 t/día. Mantener 2.0 t/día solo si aparece el MATLAB.

## 5. Contradicción 4: costos incompletos y el factor 1.5

### 5.1 Hay dos modelos económicos, no uno

| Modelo | Archivo y línea | Qué calcula | Fuente | Etiqueta |
|---|---|---|---|---|
| Dashboard | `constants.ts:53-60` (CAPEX 250,015 USD; costo anual 4.83 MUSD; VPN 9.62 MUSD) y `:181` `breakevenPrice()` | precio de equilibrio del biochar según costo del sargazo | Cheatham et al. 2026; ajuste cuadrático propio a 3 puntos | V en fuente según comentario, **no reverificado**; el ajuste es E y tiene un mínimo en −21.64 USD/t (falla conocida) |
| Extracción antigua | ADR-001:111-120; hallazgos PDF p. 1 y "Economía"; `tea.py:5, 12-17`; VALIDATION.md:71-84 | t/día de equilibrio de la extracción de alginato | Flores-Mendoza 2025 (CAPEX 30.772 MUSD, opex 583 USD/t MS), `registry.yaml:125-129` | S ("NOT VERIFIED this session") |
| Modelo Python nuevo | `tea.py` `annual_profit`; BioSTEAM TEA (MODEL.md) | VPN de toda la planta con combustible externo | igual que la fila anterior | E sobre S |

Nota: en el dashboard, un CAPEX de 0.25 MUSD con un costo anual de 4.83 MUSD es una relación poco común. No puedo confirmar si es un error de transcripción sin abrir Cheatham 2026.

### 5.2 Por qué 1.5× lleva de 40 a 380 t/día (recalculado hoy con `tea.py`)

Fórmula (`tea.py:5`): utilidad = D × (145 × p_alg + c − 583 × k_opex) − 0.177 × k_capex × 30.772 MUSD × (D/20,000)^0.6 − 150,000, con D = F × 0.2 × 330 t MS/año y c = 93.5 USD/t MS (ajustado, VALIDATION.md:71).

- Margen por t MS a 8 USD/kg: 1,160 + 93.5 − 583 = **670.5 USD** (×1) contra 1,160 + 93.5 − 874.5 = **379 USD** (×1.5).
- Sin el costo fijo, el equilibrio cumple D^0.4 ∝ k_capex ÷ margen, o sea D ∝ (k_capex ÷ margen)^2.5. Con ×1.5: (1.5 × 670.5 ÷ 379)^2.5 = **11.5 veces**. El costo fijo baja esto a 9.6 veces (39.8 → 380.3 t/día).

| Factor de costo (opex y CAPEX) | Equilibrio a 8 USD/kg (t/día) |
|---|---|
| 1.00 | 39.8 |
| 1.10 | 59.6 |
| 1.25 | 113.2 |
| 1.50 | 380.3 |
| solo opex × 1.5 | 147.2 |
| solo CAPEX × 1.5 | 96.0 |

Lectura: el resultado no es estable. La causa principal es el margen pequeño frente al opex, no el CAPEX. Una sola cifra de equilibrio no se debe publicar.

### 5.3 Qué falta en el costo (según ADR-001:120 y hallazgos)

Pirólisis, secado, digestor, película, ingreso por fucoidano, impuestos, costo de recibir el sargazo, control de arsénico, mano de obra del piloto. Además, el precio TNO es 8 **EUR**/kg y se usó como 8 USD/kg (hallazgos, S); con `eur_usd` = 1.08 (S) serían 8.64 USD/kg.

### 5.4 Propuesta

- Retirar el modelo económico del dashboard (Cheatham) como base. Dejarlo como "referencia externa" con su etiqueta.
- Usar solo `annual_profit` / BioSTEAM TEA del modelo Python, con renglones de costo por nodo (aunque sean P) para que falten de forma visible.
- Publicar el equilibrio como **curva** (t/día contra factor de costo y precio del alginato), no como número.
- Por la Plan §4 y el ADR acción 9: en vez de TIR, publicar **precios mínimos requeridos** por escenario.

## 6. Otras diferencias menores encontradas

| Tema | Valores | Dónde | Propuesta |
|---|---|---|---|
| Humedad inicial | 82 % (`constants.ts:79` main, cita Cheatham) contra 80 % (registry:43 moda, ADR-001:26) | | 80 % base S con conflicto; 82 % y 77.5 % como sensibilidad (ya en EDB-02) |
| Humedad antes de pirólisis | 20 % (app main `:81`), 15 % (registry:163, ADR), 10 % (MATLAB según Plan) | | 15 % base S; definir por ficha del reactor |
| Número de nodos | ADR-001:43 dice "ocho tipos"; el paper y el Plan dicen nueve (R añadido) | | Corregir el ADR a 9 nodos |
| Nombres de rutas | ADR usa opciones A/B/C; Plan §604 usa "Ruta A (pretratamiento + biochar)" y "Ruta B (alginato por maquila)" | | Renombrar: rutas **B**, **C**, **T** (ver §7) y no reutilizar letras de nodo |
| Superficie de secado por t/día | 160 m² (solo torta, ADR) contra 225 m² (torta + residuo, hallazgos) | | 225 m² para ruta B completa; 160 solo si el residuo se seca en otro lado |

## 7. Propuesta de modelo único

### 7.1 Estructura

Un solo grafo de nodos con entradas y salidas definidas (ADR-001, reglas 1–5):

| Nodo | Función | Modelo en Python |
|---|---|---|
| A | Acopio, lavado, prensa | `units/press.py` |
| S | Secado a paca 15 % | `units/dryer.py` |
| L | Puerta de calidad y arsénico | regla en `flowsheet.py` |
| X | Extracción alginato y fucoidano | `units/extraction.py` |
| R | Secado del residuo | `units/dryer.py` |
| F | Película | `units/film.py` (S, baja confianza) |
| D | Digestión | `units/digestion.py` |
| P | Pirólisis (submodelo, ver 7.2) | `units/pyrolysis.py` + submodelo de torre |
| W | Agua | balance en `flowsheet.py` |

Rutas = interruptores del mismo grafo, definidos en `params/scenarios/*.yaml`:

| Ruta | Nodos activos | Qué representa |
|---|---|---|
| **B** (base ADR) | A → S → L → X → R → P; X → D; F opcional | biorrefinería, secar paca y extraer |
| **C** | A → X (húmedo) → R → P | extraer en húmedo; espera la prueba PC-02 |
| **T** (torre) | A → S → L → P; X, R, D, F apagados | pirólisis directa de la paca; es el modelo actual del dashboard |

Así la torre no es un modelo aparte. Es la ruta T, y se compara con B y C con las mismas cifras de humedad, secado y costo.

### 7.2 Submodelo de pirólisis (nodo P)

Entradas: masa y composición del alimento (paca o residuo), temperatura, tiempo.
Salidas: biochar, gas, aceite, calor requerido, calor disponible, arsénico por corriente.
Contenido:
- Rendimiento: `biochar_yield_bale` o `biochar_yield_residue` según el alimento (§2.3).
- Energía: lo que hoy está en la app (Milledge: 0.5 MJ/kg a 400 °C, 2.9 MJ/kg de syngas + biocrudo, cp 1.3 kJ/kg·K) pasa al registro con su etiqueta.
- Vapor/ORC: el panel de vapor (EDB-11 a 15) se vuelve una salida de P, no un cálculo aparte.
- La cinética FAROBIE queda como opción de sensibilidad.

### 7.3 Una sola fuente de cifras

```
registry.yaml  ──► LEDGER.md (generado, ya existe)
      │        ──► EDB.md (generado: solo filas con "edb_id" y base aprobada)
      │        ──► params.generated.json ──► dashboard (lee, no calcula física)
scenarios/*.yaml ─► flowsheet.run ──► results.generated.json ──► dashboard
```

Reglas:
1. Ninguna cifra de proceso o costo vive en `constants.ts`. Un test lo comprueba (busca literales numéricos en `PLANT_REFERENCE`, `ENERGY_CONSTANTS`, `ECONOMIC_CONSTANTS`).
2. La EDB no es un archivo aparte que se edita a mano. Es una columna `edb_id` + `base_aprobada` en el registro; el texto se genera.
3. El dashboard muestra resultados del flowsheet por escenario (`results.generated.json`). Los deslizadores pueden interpolar entre escenarios ya calculados, pero no rehacer balances con otra física.
4. Cada número que muestra la app lleva su etiqueta V/E/S/P y el ID del escenario.

### 7.4 Cifras que hay que pasar de `constants.ts` al registro

| Constante en la app | Valor | Etiqueta propuesta |
|---|---|---|
| `pyrolysisHeatPerKgDry400C` | 0.5 MJ/kg | V en fuente (Milledge), no reverificado |
| `syngasBiocrudeYield` | 2.9 MJ/kg | ídem |
| `sargassumSpecificHeatKJPerKgK` | 1.3 | ídem (el registro ya tiene `cp_dry_solid` P 1.2–2.0: conciliar) |
| `centrifugeEnergyPerKgWater` | 0.2 MJ/kg | S (patentes, no sargazo); el registro tiene `press_kwh_per_t` P |
| `greenhouseEfficiency` | 0.5 | S |
| `biocharYieldInterpolated` (Y400, Y600) | 0.676, 0.5191 | §2.3 |
| `HHV_DERIVED` | 15.68, 23.0, 1.82 MJ/kg | E; el registro tiene `char_hhv` V 23.1–25.9 (conflicto a anotar) |
| `ECONOMIC_CONSTANTS` | Cheatham 2026 | referencia externa, fuera de la base |
| `GREENHOUSE_AREA_M2`, irradiancia 5.5 | 35 m², 5.5 kWh/m²/día | S; el modelo Python usa NASA POWER |

### 7.5 Pasos (estado al 18-dic-2026)

1. Hecho (13-dic-2026): Carlo eligió la ruta B como base y T como escenario de comparación.
2. Corregir documentos: ADR a 9 nodos (hecho 18-dic); EDB-04 a 72.5 %; retirar 1.5 t/día; rehacer vapor a 1.2 t/día.
3. Hecho: registro con `biochar_yield_bale`, `biochar_yield_residue` y las constantes de §7.4, con etiqueta.
4. Hecho: modelo Python con la ruta T como escenario; el submodelo P recibe tipo de alimento.
5. Hecho: `results.generated.json` exportado; la app lo lee. Esto se monta sobre las dos ramas locales que otro hilo tiene listas (sin push).
6. Hecho (18-dic): test "cero literales de proceso" en `src/lib/constants.test.ts` (bloque `PLANT_REFERENCE`).
7. Pruebas de laboratorio que cierran la base: prensa (EDB-04), curva de secado (EDB-07), pirólisis de paca y de residuo (§2.3), BMP de licores.

## 8. Qué no pude verificar

- `pyrocell_sargassum_sim.m`: no encontrado; valores MATLAB solo por el Plan §4.2. El repo sí tiene `PyroCell_Completo_MATLAB.m`; su comparación con el registro está en `plan-maestro/registro-parametros-conciliacion.md`.
- Origen del 40.7 % como rendimiento de biochar.
- Textos de Milledge 2015, Cheatham 2026, Flores-Mendoza 2025 y PMC4391317: no los abrí hoy.
- Si la relación CAPEX/opex de Cheatham en la app es correcta.

## 9. Contraste con el Parameter Register v1 de Carlo (13-dic-2026)

Aplicado a la EDB v1.1 (`plan-maestro/EDB-v1-borrador.md`, filas EDB-01 a EDB-20) y como parche de `registry.yaml` (`conciliacion/0001-parameter-register-v1.patch`: 2 parámetros cambiados, 10 nuevos, 4 fuentes nuevas). El parche no está aplicado en ~/pyrocell (allí hay ramas locales de otro hilo; tengo solo lectura). Se aplica con `git apply` dentro de ~/pyrocell/pyrocell; después hay que regenerar LEDGER.md y correr los tests.

| Punto del Register | ¿Lo respaldan las fuentes? | Cómo quedó |
|---|---|---|
| Humedad inicial 80 % ± 3, sin el 57.9 % | Sí. 80 % es la moda del registro; 57.9 % es muestra reposada a la sombra (RICA 2026). Sigue siendo S con conflicto | `fresh_moisture_wb` 0.77 / 0.80 / 0.83; EDB-02 |
| Prensa 72 % (71–74), 60 % solo sensibilidad | Sí. 71–74 % es V débil (un vendedor). 60 % sin fuente medida | `cake_moisture_wb` moda 0.725 → 0.72; nuevo `cake_moisture_centrifuge_case` 0.60 (S); EDB-04 |
| Lavado y arsénico: P y cobrar el calor | Sí. 88 % con agua a 90 °C es V: 62.2 → 7.2 mg/kg (Cisneros-Ramos 2024, laboratorio). Con ácido cítrico 97–99 %. En planta no hay dato | Remoción en planta P (0–88 %); agua caliente P 2–40 m³/t; EDB-16, 17 |
| Secado 3 base, 5 sensibilidad | Sí, las dos S. Pero los caudales de los edificios (1.25 y 4.1 t/d) se calcularon con 5 | `drying_rate_design` 3/3/5; EDB-07. Con 3: 200 m² ≈ 0.75 t/d, 400 m² ≈ 2.46 t/d (E) |
| Biochar 52 % central, 41–68 % | En parte. 52 % ≈ Cheatham 800 °C (no 600 °C; corrección 15-dic), 68 % ≈ Milledge 400 °C (sin reabrir). Sin fuente para 41 %. 52 % es sobre sargazo entero (ruta T); en la ruta B el biochar sale del residuo (30–55 %, ADR) | `biochar_yield_bale` 0.41/0.52/0.68 (T); `biochar_yield_residue` 0.30–0.55 (B); EDB-18, 19 |
| Energía del gas 2.9 MJ/kg seco, no 7.02 | 2.9 de Milledge vía la app (sin reabrir). 7.02 no aparece en ningún archivo | `pyro_volatiles_energy_dry` 2.9/2.9/7.02 (S); EDB-20 |
| Unidad 1.2 o 2.0 t/d; 330 días | 330 ya estaba (EDB-09). 2.0 viene del MATLAB, no encontrado | **Decidido 13-dic: 2.0 t/d en el edificio de 400 m²**; EDB-01; escenario `unit_2p0` (parche 0002) |

Hallazgos nuevos:
- Secado a 3 kg/m²/d: la capacidad del secadero es lineal con la tasa (paper-planta: 8 carros × 20 m² × 5). Con 3: 200 m² ≈ 0.75 t/d y 400 m² ≈ 2.46 t/d (E = capacidad × 3/5). Volver a correr FreeCAD.
- Lavado caliente: 25 → 90 °C = 272 MJ/m³ (E = 4.186 × 65). A ≈40 m³/t (relación de laboratorio) ≈ 10.9 GJ/t fresca; a 2 m³/t, 0.54 GJ. Una t fresca tiene ≈ 2.9 GJ (200 kg × 14.4 MJ/kg).
- Arsénico medio: EDB usa 74.2 mg/kg (ADR), el registro 61.2 (BINGI 2026).
- Pendiente: ¿el 52 % se aplica también al residuo (ruta B)?
