# Rendimiento de biochar del sargazo y del residuo de alginato (v0, 15-dic-2026)

Autor: Claude, a pedido de Carlo. Estado: borrador para revisión.
Pregunta: ¿el rendimiento de biochar de 52 % (rango 41–68 %, Parameter Register) aplica también al residuo de la extracción de alginato (ruta B)?

Etiquetas: **V** = leí la cifra en el texto completo. **V-res** = la leí solo en el resumen o en una página del editor. **E** = cálculo mío con datos V. **No puedo confirmar esto** = no encontré el dato.

## 1. Respuesta corta

1. **No. El 52 % no se puede aplicar al residuo como dato medido.** No encontré ningún paper revisado por pares que pirolice en lote el residuo de alginato y reporte el rendimiento de biochar. **No puedo confirmar esto** para la ruta B.
2. **Corrección al registro:** 52 % **no** es "Cheatham 600 °C". En Cheatham et al. 2026, 600 °C da **64.45 %** y 800 °C da **51.91 %** (base seca) (V). El 68 % sí coincide con 400 °C (Cheatham 68.39 %; Milledge 67.6 %).
3. Para **sargazo entero (ruta T)**, los papers dan **39.6 a 68.4 %** en base seca (350–800 °C). Entre 450 y 600 °C: **42.8 a 64.45 %**. El 52 % cae dentro del rango, pero no es el valor de 600 °C de ningún estudio.
4. Para el **residuo (ruta B)**, la evidencia va en dos direcciones (ver §4). Recomiendo dejar `biochar_yield_residue` como parámetro aparte, etiqueta **S**, rango 0.30–0.55, y medirlo en la prueba de pirólisis.
5. **Arsénico:** el único biochar de *Sargassum* con As medido tiene **48 a 71 mg/kg** (*S. wightii*, India), de 3.7 a 5.4 veces el límite EBC de 13 mg/kg (V). No encontré As medido en biochar de sargazo pelágico ni en biochar de residuo de alginato.

## 2. Tabla A: pirólisis de sargazo entero (y comparadores)

| # | Paper | DOI | Materia prima | T (°C) | Rendimiento biochar | Base | As en biochar | Otros metales | Estado |
|---|---|---|---|---|---|---|---|---|---|
| A1 | Roberts et al. 2015, *Sci. Rep.* 5:9665 | [10.1038/srep09665](https://doi.org/10.1038/srep09665) | *Sargassum* sp. cultivado (China; Indonesia), enjuagado con agua DI | 450, 60 min | **61.9 ± 1.6 %** (China); **49.0 ± 0.5 %** (Indonesia) | % de biomasa seca (secada a 60 °C) | No medido | P, K; sin metales pesados | V (texto completo, PMC4391317) |
| A2 | Cheatham et al. 2026 (contacto: M. T. Reza), *Processes* 14(15):2403 | [10.3390/pr14152403](https://doi.org/10.3390/pr14152403) | Sargazo pelágico fresco, Melbourne (Florida), enjuagado; 82 % humedad | 400 / 600 / 800, 30 min | **68.39 ± 1.96 / 64.45 ± 1.00 / 51.91 ± 1.06 %** | "dry wt%" | No medido | No medido | V-res (página MDPI; leí las frases textuales) |
| A3 | Milledge, Staple, Harvey 2015, *Environ. Nat. Resour. Res.* 5(1):28–37 | [10.5539/enrr.v5n1p28](https://doi.org/10.5539/enrr.v5n1p28) | *S. muticum*, Kent (Reino Unido) | ≈400 | **67.6 %** | % del peso seco original | No medido. Ceniza: alga 34.7 %, biochar 52.4 % | — | V (PDF completo) |
| A4 | Raj et al. 2026, *Sci. Rep.* 16 | [10.1038/s41598-026-40165-7](https://doi.org/10.1038/s41598-026-40165-7) | *S. wightii*, Tamil Nadu (India), lavada con agua dulce | 350 / 500 / 600 (la tabla dice 650), 2 h | **49.1 / 42.8 / 39.6 %** | peso seco biochar ÷ peso seco biomasa | **48.03 / 53.56 / 70.62 mg/kg** ("ppm", ICP-OES) | Cd 2.72/1.20/0.59; Pb 2.5/2.0/2.5; Cr 13.0/14.0/13.7; Cu 8.0/8.8/9.9; Ni 5.0/5.6/6.0; Zn 18.1/21.7/22.2 mg/kg | V (texto completo, PMC13230620) |
| A5 | Farobie et al. 2022, *RSC Adv.* 12:9567 | [10.1039/d2ra00702a](https://doi.org/10.1039/d2ra00702a) | *Sargassum* sp. (Indonesia), seco | 400–600, 10–50 min | Baja con T y tiempo; **cifras solo en la Fig. 2: no las pude leer** | seco | No medido | — | V para la tendencia; **No puedo confirmar** las cifras |
| A6 | Kim & Shin 2025, *J. Mar. Sci. Eng.* 13(10):1870 | [10.3390/jmse13101870](https://doi.org/10.3390/jmse13101870) | *S. horneri* (Corea), lavado | 300/400/500/600/700, 30 min | ≈69 / ≈45 / ≈47 / 45 / ≈40 % | después de **lavar el biochar** (incluye la pérdida por lavado) | "Evaluado", sin cifras | — | V-res |
| A7 | Lou, Parker, Roumeli 2025, *BioResources* 20(2):4152 | [10.15376/biores.20.2.4152-4173](https://doi.org/10.15376/biores.20.2.4152-4173) | *Sargassum* sp. (Santa Lucía) | preoxidación en aire 200–300, luego N₂ 500–900 | **26.4 a 39 %** | no declarada | No medido | — | V-res. No comparable (preoxidación) |
| A8 | Li et al. 2026, *Biochar X* 2:e021 | [10.48130/bchax-0026-0019](https://doi.org/10.48130/bchax-0026-0019) | *S. tenerrimum* (China) | 400 | ≈50 % (por TGA) | masa | No medido | — | V-res |
| A9 | Aboulkas et al. 2017, *Bioresour. Technol.* 243:400 | [10.1016/j.biortech.2017.06.098](https://doi.org/10.1016/j.biortech.2017.06.098) | "Residuo de algas" (Marruecos); especie no confirmada | 400–600 | máx. **44.01 %** a 500 °C, 10 °C/min | wt% | No medido | — | V-res (PubMed). Farobie lo cita como 52.09→40.36 % (400→600 °C): **no lo verifiqué** en el original |
| A10 | Mallouhi et al. 2024, *Polymers* 16(20):2914 | [10.3390/polym16202914](https://doi.org/10.3390/polym16202914) | *S. natans*/*fluitans*, Guadalupe; microondas ≈650 °C, 15 min; biochar lavado con HCl 5 M | ≈650 | No reportado | — | **No medido** | Pb y Cd < 0.001 % m/m (< 10 mg/kg) | V (texto completo) |
| C1 | Suh, Choi, Woo 2014, *Chem. Eng. Trans.* 37:121 | [10.3303/CET1437021](https://doi.org/10.3303/CET1437021) | *Saccharina japonica*: cruda y con H₂SO₄ 5 % | 450 | cruda **33.2 %**; con ácido **32.0 %** (ceniza 22.99 → 1.46 %) | seco | — | — | V (PDF). Comparador clave para el efecto de la ceniza |
| C2 | Mondal et al. 2024, *RSC Sustain.* 2:1828 | [10.1039/d4su00008k](https://doi.org/10.1039/d4su00008k) | Algas rojas y verdes (no *Sargassum*) | 600, 40 min | 28.2 a 46.96 % | masa | **0.05 a 0.99 mg/kg** | "despreciables" | V-res. Solo comparador |

## 3. Tabla B: residuo de la extracción de alginato

| # | Paper | DOI | Qué midió | Dato | Estado |
|---|---|---|---|---|---|
| B1 | Caldera et al. 2025, *Chemistry* 7(5):144 | [10.3390/chemistry7050144](https://doi.org/10.3390/chemistry7050144) | Residuo sin alginato de *Sargassum* spp. de **Puerto Morelos** (RBWA) y alga cruda (SP). TGA en N₂, 10 °C/min hasta 800 °C. También pirólisis en horno a 700 °C, 2 h | TGA: "rendimiento ≈30 %" a ≈800 °C **para las dos muestras** (residuo y alga cruda). Del horno a 700 °C **no reporta rendimiento**. Sin As ni metales | V-res (frases textuales de la página MDPI) |
| B2 | Yuan & Macquarrie 2015, *Bioresour. Technol.* 198:819 | [10.1016/j.biortech.2015.09.090](https://doi.org/10.1016/j.biortech.2015.09.090) | Cascada en *Ascophyllum nodosum*: fucoidano → alginato → azúcares → "biochar" | "Biochar" **21.44 %** del alga original. Es carbón **hidrotérmico por microondas**, no pirólisis seca | V-res (PubMed) |
| B3 | Dussan et al. 2026, *Algal Res.* 93:104488 (TNO) | [10.1016/j.algal.2025.104488](https://doi.org/10.1016/j.algal.2025.104488) | Residuo tras fucoidano y alginato de sargazo pelágico | Residuo **407 ± 12 g/kg MS** (baja T); 421.1 (2 L) y 385.1 g/kg (20 L, alta T). Ceniza: alga **36.4 %**, residuo **10.0 %** (2 L) y **15.5 %** (20 L). La mayoría de los metales (incluido As) **quedó en el residuo**; cifras en el material suplementario (no lo leí). **No pirolizó el residuo** | V (PDF TNO) |
| B4 | Rajendran et al. 2026, *Appl. Biochem. Biotechnol.* 198(12):10845 | [10.1007/s12010-026-05933-1](https://doi.org/10.1007/s12010-026-05933-1) | *S. siliquosum* (Taiwán) | Alginato **39.00 %**, residuo **33.80 %** (base seca). Residuo con menos ceniza y más celulosa. Sin pirólisis | V-res (PubMed) |
| B5 | Costa et al. 2016, *Chem. Eng. Trans.* 52:133 | [10.3303/CET1652023](https://doi.org/10.3303/CET1652023) | *S. filipendula* (Brasil), doble extracción | Residuo **52 ± 2.51 %** de la MS tras la 1.ª extracción. Solo EDX de superficie. Sin pirólisis | V (PDF) |
| B6 | Azcorra-May et al. 2026, *Mar. Drugs* 24(8):292 | [10.3390/md24080292](https://doi.org/10.3390/md24080292) | Sargazo del Caribe mexicano: alginato y luego biometano del residuo | Alginato **35.00 %** (sin tratar) y 27.90 % (tratado). Fracción de residuo **no reportada**. "Los metales quedan en el residuo". As "bajo y bajo la norma mexicana", sin cifra. Sin pirólisis | V (PMC13514276) |

**Hueco:** no encontré ningún paper revisado por pares con rendimiento de pirólisis en lote del residuo de alginato, ni con As en ese biochar. Busqué en PubMed, MDPI, RSC, PMC y la web general (inglés, español y portugués).

## 4. Por qué no se puede transferir el 52 % al residuo

Evidencia que sugiere **menor** rendimiento en el residuo:
- El residuo tiene mucha menos ceniza: 36.4 % → 10.0–15.5 % (B3, V); B4 dice lo mismo.
- En el alga, casi toda la ceniza queda en el biochar. Cálculo (E, con A3): 67.6 % × 52.4 % = 35.4 kg de ceniza en el biochar por 100 kg de alga seca, contra 34.7 kg de ceniza en el alga. Si el residuo tiene menos ceniza, la parte mineral del biochar baja.

Evidencia que sugiere **poco cambio**:
- En *S. japonica*, quitar casi toda la ceniza con ácido (23 → 1.5 %) no cambió el rendimiento: 33.2 → 32.0 % (C1, V).
- La TGA de Caldera (B1) dio ≈30 % a 800 °C **para el residuo y para el alga cruda**, es decir, sin diferencia.

Problema con el 30 % de la TGA: la TGA de B1 llega a 800 °C. En lote a 800 °C el sargazo entero dio 51.91 % (A2). Las muestras son distintas, pero esto indica que **la TGA no equivale al rendimiento de lote**. No usar 30 % como rendimiento de diseño sin esa nota.

Conclusión: la dirección del efecto **no está establecida**. El rango actual 0.30–0.55 cubre la evidencia, pero su valor central (0.43) no tiene fuente.

## 5. Efecto en el modelo (E)

Por tonelada fresca (200 kg MS):
- Ruta B con residuo 0.385–0.421 (B3) × rendimiento 0.30–0.55: **23 a 46 kg** de biochar.
- Si se usara 0.52 sobre el residuo (sin base): 200 × 0.407 × 0.52 = **42.3 kg**.
- Ruta T (sargazo entero): 200 × 0.428 a 0.6445 = **86 a 129 kg** (rango de A2 y A4 entre 500 y 600 °C).

## 6. Arsénico y EBC (13 mg/kg)

- Único biochar de *Sargassum* con As medido: **48.03, 53.56 y 70.62 mg/kg** a 350, 500 y 600 °C (A4, V). Todos pasan el límite EBC-Agro de 13 mg/kg.
- As por kg de alga seca (E = As × rendimiento): 48.03 × 0.491 = 23.6; 53.56 × 0.428 = 22.9; 70.62 × 0.396 = 28.0 mg/kg. El valor casi no cambia, así que en ese estudio el As **quedó en el biochar** entre 350 y 600 °C. No midieron el As del alga cruda, así que no puedo calcular el % retenido.
- Sargazo mexicano crudo: **55.91 y 53.89 mg/kg MS** (Tonon et al. 2022, *Phycology* 2(1):204, [10.3390/phycology2010011](https://doi.org/10.3390/phycology2010011), V-res).
- Si todo el As queda en el biochar (E): As_biochar = As_alga ÷ rendimiento. Con 55.91 y 0.52 → **≈108 mg/kg**. Para cumplir 13 mg/kg con rendimiento 0.52, el alga debe tener **≤ 6.8 mg/kg** (13 × 0.52). El lavado con agua caliente + cítrico dio 0.8–2.6 mg/kg (Cisneros-Ramos 2024, ver `arsenico/`).
- Revisión de Devault et al. 2020 (*J. Appl. Phycol.*, [10.1007/s10811-020-02250-w](https://doi.org/10.1007/s10811-020-02250-w)): en combustión, el As queda bien en la ceniza hasta 600 °C u 800 °C, según la fuente que cita; dicen que el destino del As en pirólisis de sargazo "no se ha estudiado de forma significativa".
- Ruta B: B3 dice que la mayoría de los metales, incluido el As, se quedan en el residuo. Si es así, el residuo concentra As (menos masa, mismo As). **No puedo confirmar** las cifras sin el suplemento de B3.

## 7. Recomendaciones
1. Corregir la nota del registro: 52 % = Cheatham 800 °C, no 600 °C. A 600 °C, 64.45 %.
2. Ruta T: si el diseño es a 500–600 °C, el rango con fuente es 42.8–64.45 % (A2, A4). Ojo: A4 es *S. wightii* de India, no sargazo pelágico.
3. Ruta B: dejar `biochar_yield_residue` en **S**, 0.30–0.55, sin valor central con fuente. No usar el 52 %.
4. Prueba de pirólisis (PC): pirolizar en lote **el mismo lote** como alga entera y como residuo, a 500 y 600 °C. Reportar rendimiento en base seca, ceniza, As total e inorgánico en alga, residuo, biochar y condensado.
5. Pedir el material suplementario de Dussan 2026 (SI tablas 7 y 8) para tener As en el residuo.

## 8. Lo que no pude leer
- Cifras de la Fig. 2 de Farobie 2022.
- Rendimientos de *S. fusiforme* (Poo et al. 2018, [10.1016/j.jenvman.2017.10.056](https://doi.org/10.1016/j.jenvman.2017.10.056)), *S. muticum* para mercurio ([10.1007/s13762-024-05765-8](https://doi.org/10.1007/s13762-024-05765-8)) y sargazo de Guadalupe para clordecona (*J. Environ. Chem. Eng.* 2021): los sitios bloquearon el acceso.
- *S. tenerrimum* (Biswas et al. 2017, [10.1016/j.biortech.2017.03.044](https://doi.org/10.1016/j.biortech.2017.03.044)): el resumen solo da bio-aceite.
