# Cómo quitar el arsénico del sargazo — revisión v0 (13-dic-2026)

Pregunta de Carlo: ¿cómo se puede filtrar/quitar el arsénico (As)? Se aceptan métodos experimentales.
Etiquetas: **V** = verificado en la fuente; **E** = estimado por mí (cálculo mostrado); **P** = pendiente / no puedo confirmar.

## 0. Por qué importa (contexto del proyecto)
- Sargazo del Caribe mexicano: As total 9.5–255 mg/kg MS; As inorgánico (iAs) 12.7–62.9 mg/kg MS; fracción inorgánica 14–82 %, más baja en temporada de lluvias (14–32 %) y más alta en secas (56–80 %). **V** — Ortega-Flores et al. 2023, *Aquatic Botany* 188:103674, [doi:10.1016/j.aquabot.2023.103674](https://doi.org/10.1016/j.aquabot.2023.103674) ([PDF](https://archimer.ifremer.fr/doc/00842/95400/103189.pdf)).
- El sargazo toma arsenato como si fuera fosfato. Si el agua tiene poco fosfato, el alga acumula más As. **V** — McGillicuddy et al. 2023, *Nature Communications* 14:6205, [doi:10.1038/s41467-023-41904-4](https://doi.org/10.1038/s41467-023-41904-4).
- Nuestra estimación previa: biochar 7–490 mg/kg As vs. límite EBC-Agro 13 mg/kg ([fichas-producto-v0](../plan-maestro/fichas-producto-v0.md)).

## 1. Opciones, de más probada a más experimental

| # | Método | Dónde actúa | Resultado medido | Evidencia | Madurez |
|---|---|---|---|---|---|
| 1 | **Agua caliente 90 °C, 15 min + ácido cítrico 0.4 % a 60 °C, 2 h** | Antes de todo (biomasa) | As total 62.2 → 0.8 mg/kg y 89.0 → 2.6 mg/kg | **V**, sargazo pelágico de Puerto Morelos | Laboratorio (20 g) |
| 2 | Solo agua caliente 90 °C, 15 min | Biomasa | 62.2 → 7.2 mg/kg | **V**, mismo estudio | Laboratorio |
| 3 | Solo ácido cítrico 0.4 %, 60 °C, 2 h | Biomasa | 89.0 → 8.0 mg/kg | **V**, mismo estudio | Laboratorio |
| 4 | **Agua de mar caliente** 90 °C, 15 min | Biomasa | 89.0 → 10.1 mg/kg | **V**, pero 1 sola muestra | Muy preliminar |
| 5 | Remojo en NaCl 2 % + calor 90 °C | Biomasa | 178 → 36.9 mg/kg (≈79 %) | **V**, en hijiki (*S. fusiforme*), no en sargazo pelágico | Laboratorio |
| 6 | Agua caliente + cítrico + fermentación con *L. rhamnosus* | Biomasa | 76.2 → 9.1 → 1.6 mg/kg | **V**, en *S. fusiforme* | Laboratorio |
| 7 | Cosechar en lluvias / sargazo lavado por lluvia | Logística | iAs más bajo en temporada de lluvias | **V** (correlación, no ensayo) | Operativo |
| 8 | Capturar el As que se volatiliza en la pirólisis con CaO | Gas | En combustión a 850 °C, el As en ceniza subió de ~12 % a ~76 % con 10 % CaO | **V** para combustión de helecho; **P** para pirólisis de sargazo | Piloto (otra biomasa) |
| 9 | Lavado ácido del biochar después de pirolizar | Producto | No encontré datos de As | **P — No puedo confirmar** | — |

Fuentes:
- #1–#4: Cisneros-Ramos et al. 2024, *Phycology* 4(3):384–393, [doi:10.3390/phycology4030021](https://doi.org/10.3390/phycology4030021). Ojo: el artículo dice 88.5 % y 97.9 % de remoción, pero sus propios valores dan 88.4 % y 98.7 %. Y el iAs calculado tras el tratamiento (hasta 2.1 mg/kg) puede quedar sobre el límite de alimento de 2 mg/kg que cita el mismo artículo.
- #5: Park et al. 2019, *Food Sci. Biotechnol.* 28(2):615–622, [doi:10.1007/s10068-018-0501-3](https://doi.org/10.1007/s10068-018-0501-3). El calor quitó sobre todo arsenato (inorgánico); la arsenobetaína (orgánica) casi no se movió.
- #6: Wang et al. 2022, *Chemosphere* 292:133409, [doi:10.1016/j.chemosphere.2021.133409](https://doi.org/10.1016/j.chemosphere.2021.133409) (corrección: [doi:10.1016/j.chemosphere.2022.134205](https://doi.org/10.1016/j.chemosphere.2022.134205)). Óptimo: 60 °C, 120 min y luego cítrico 0.4 %. Fuente vía PubMed.
- #7: Ortega-Flores et al. 2023 (arriba). Los autores lo atribuyen a lixiviación por lluvia; es hipótesis de ellos.
- #8: Lei et al. 2019, *Front. Environ. Sci. Eng.* 13(2) ([PDF](https://core.ac.uk/download/199199361.pdf)); y Duan et al. 2017, *J. Anal. Appl. Pyrolysis* 124:584–591, [doi:10.1016/j.jaap.2017.01.013](https://doi.org/10.1016/j.jaap.2017.01.013): el As que pasa a gas sube de 400 a 600 °C y baja de 600 a 800 °C (posible retención por CaO). No vi los porcentajes (solo leí el resumen).

## 2. El agua de lavado: a dónde va el arsénico
Quitar el As del alga lo pasa al agua. Hay que tratarla. Dos opciones con datos, y ambas usan sargazo:
- **Biochar de sargazo con óxido de hierro** (pirólisis a 400 °C + Fe₂O₃): 96.7 % de remoción de As a pH 6, 0.25 mg/L, 90 min; probado en columna. **V** — Devrajani et al. 2024, *Sci. Rep.* 14:18102, [doi:10.1038/s41598-024-69117-9](https://doi.org/10.1038/s41598-024-69117-9). Fuente vía PubMed.
- **Sargazo (*S. muticum*) recubierto con hierro**: 4.2 mg/g (arsenito) y 7.3 mg/g (arsenato); con precipitación dejó 12.9 µg/L en agua de mina. Desventaja: se suelta hierro al agua. **V** — Vieira et al. 2017, *J. Environ. Manage.* 192:224–233, [doi:10.1016/j.jenvman.2017.01.054](https://doi.org/10.1016/j.jenvman.2017.01.054). Fuente vía PubMed.

Idea experimental (mía, sin probar): usar una parte de **nuestro propio biochar, modificado con hierro**, para limpiar el agua de lavado. El adsorbente gastado concentra el As y será un residuo; hay que clasificarlo (CRETI, matriz de permisos P-11).

## 3. Cálculos a escala planta (E, a partir de las relaciones del laboratorio)
Cisneros-Ramos usó ~20 g húmedos con 300 mL de agua caliente y 500 mL de cítrico.
- Agua: 300/20 = 15 mL/g + 500/20 = 25 mL/g → **40 m³ por t fresca**.
- Ácido cítrico: 25 m³ × 4 g/L = **100 kg por t fresca**.
- As que entra: 74.2 mg/kg MS × 200 kg MS/t = 14.8 g/t fresca. Si sale 97 % en 40 m³ → **≈0.36 mg/L** en el licor.
- **Lectura:** a la relación de laboratorio, el consumo de agua y de cítrico es muy alto. La prueba clave es bajar la relación líquido/sólido (p. ej. 3–5 L/kg) y reciclar el licor. No encontré estudios con relación baja (**P**).

As en biochar si se lava antes (E; supuestos: 200 kg MS → 24–45 kg de biochar, todo el As queda en el biochar, sin contar la pérdida de masa por extracción):

| As tras lavado (mg/kg MS) | As en biochar (mg/kg) | ¿Pasa EBC-Agro 13? |
|---|---|---|
| 0.8 (agua caliente + cítrico, exp. 1) | 3.6–6.7 | Sí |
| 2.6 (agua caliente + cítrico, exp. 2) | 11.6–21.7 | En el límite |
| 7.2 (solo agua caliente) | 32–60 | No |
| 10.1 (agua de mar caliente) | 45–84 | No |

Cálculo: As_biochar = As_lavado × 200 / (24 a 45).

## 4. Riesgos y huecos
- El agua caliente también saca polisacáridos solubles (fucoidano, laminarina). Esto se reportó al hervir *S. horneri* (Tamura et al. 2022, [doi:10.1007/s00210-022-02288-2](https://doi.org/10.1007/s00210-022-02288-2), vía PubMed). Puede chocar con la cascada de fucoidano del ADR-001. **P:** medir fucoidano en el agua de lavado.
- No sé si el cítrico a 60 °C baja el rendimiento de alginato. **P — No puedo confirmar.**
- No encontré datos de reparto de As en la pirólisis de sargazo (biochar / bio-aceite / gas). **P — No puedo confirmar.**
- No verifiqué el límite mexicano de descarga de As en agua (NOM-001-SEMARNAT-2021). **P.**
- Todos los resultados son de laboratorio con 20 g o menos.

## 5. Propuesta para PC-03 (prueba de arsénico)
1. Comparar en la misma muestra: (a) sin lavar, (b) agua dulce caliente, (c) agua de mar caliente, (d) agua caliente + cítrico 0.4 %, (e) igual que (d) con relación 5 L/kg.
2. Medir As total e inorgánico en: alga lavada, agua de lavado, alginato, fucoidano, residuo, biochar, condensado de pirólisis.
3. Probar biochar propio con Fe sobre el agua de lavado.
4. Pirolizar residuo lavado y no lavado a 500 y 600 °C y cerrar el balance de As.

## 6. ¿Qué corrientes llevan arsénico? (añadido 13-dic-2026)
Regla base: el arsénico es un elemento; no se destruye. Los 14.8 g de As que entran por t fresca (74.2 mg/kg MS × 200 kg MS, **E**) salen todos por alguna corriente.
Los repartos son supuestos del proyecto (LEDGER, todos **P**), no datos medidos. Ruta B, sin lavado previo.

| Corriente (PFD v0.1) | g As por t fresca | Concentración | Base |
|---|---|---|---|
| S-04 Licor de prensa (286 L) | 0–3.0 | 0–10 mg/L | P (press_as_to_liquor 0–20 %) |
| S-05 Vapor del secado | desconocido | — | **P — No puedo confirmar.** En playa, el sargazo pierde As por volatilización (ver abajo); en un secador no hay datos |
| S-09 Alginato (29 kg) | 0–4.5 | 0–154 mg/kg | P (as_to_alginate 0–30 %) |
| S-10 Fucoidano (8.6 kg) | 0–3.0 | 0–345 mg/kg | P (as_to_fucoidan 0–20 %) |
| S-11 Residuo → biochar | 3.0–11.9 | biochar 7–490 mg/kg (fichas-producto-v0) | P |
| S-12 Licor de extracción | el resto | — | P |
| S-15/S-16 Gas y condensables de pirólisis | 10–90 % del As del residuo | — | P (as_volatilized_fraction_600C) |
| S-17/S-18 Biogás y digestato | casi todo el As de S-04 + S-12 + agua de lavado | — | ver abajo |

Cálculo: g = 14.84 × fracción; mg/L = g × 1000 / 286 L; mg/kg = g × 1000 / kg de producto.

Datos medidos que sí encontré:
- **Lixiviado de sargazo en la playa:** hasta 322 µg/L de As (lluvia: 2.2 µg/L). Del As que perdió el sargazo en 70 días, ~54 % se volatilizó, ~41 % salió en el lixiviado y ~5 % quedó en la arena. Especie dominante: As(V) inorgánico, luego ácido dimetilarsínico. **V** — Abdool-Ghany et al. 2026, *Sci. Total Environ.* 1014:181389, [doi:10.1016/j.scitotenv.2026.181389](https://doi.org/10.1016/j.scitotenv.2026.181389) (leí solo el resumen).
- **Digestato de sargazo:** 18.96–30.13 mg/kg As, mezclado con residuos orgánicos. Los autores dicen que hay que quitar el As antes de uso agrícola. **V** — López-Aguilar et al. 2025, *Resources* 14(10):160, [doi:10.3390/resources14100160](https://doi.org/10.3390/resources14100160).
- **Sargazo que se descompone en la playa** (Turks y Caicos): 125 → 49 mg/kg en 54 días, y 85 mg/kg al día 147. **V** — Nielsen et al. 2021, *Phycology* 1(2), [doi:10.3390/phycology1020011](https://doi.org/10.3390/phycology1020011).
- **Alginato:** no encontré mediciones de As en alginato de sargazo. **P — No puedo confirmar.** En otras algas pardas, parte del As está en forma de arsenoazúcares (orgánicos), y no está claro si el As inorgánico se une al alginato.

Consecuencia: si el As se quita con un lavado al inicio (sección 1), casi todo el As pasa a **una sola corriente de agua**, que se puede tratar (sección 2). Sin lavado, el As se reparte en todos los productos y en el digestato.

## 7. ¿Funciona el lavado con sargazo descompuesto o con arena? (añadido 13-dic-2026)
**Respuesta corta: No puedo confirmarlo. Ningún estudio que encontré lavó sargazo descompuesto o con arena para quitar el arsénico.** El estudio de lavado (Cisneros-Ramos 2024) usó solo sargazo *recién varado*, llevado al laboratorio en menos de 20 min, sin restos grandes y enjuagado (**V**, sección de métodos).

Evidencia indirecta (**V** en cada fuente):
- **El As baja solo en la playa, sobre todo por lixiviación.** Sargazo flotante ≈92 contra ≈53 en sargazo varado y medio seco (unidades confusas en el texto). Las proporciones entre especies de As casi no cambiaron. Los autores lo explican por lixiviación (lluvia, marea), no por transformación. — Devault et al. 2022, preprint, [doi:10.21203/rs.3.rs-1210563/v1](https://doi.org/10.21203/rs.3.rs-1210563/v1).
- **Varado < mar abierto.** Martinica, varado: 31–43 µg/g; mar abierto: 60–130 µg/g. Hipótesis de los autores: metales de la costa desplazan al As. — Gobert et al. 2022, *Chemosphere* 308:136186, [doi:10.1016/j.chemosphere.2022.136186](https://doi.org/10.1016/j.chemosphere.2022.136186).
- **Pero no siempre baja.** Florida: fresco 48.2 (n=1), senescente 30.7, en descomposición 42.8 mg/kg; sin diferencia significativa (p=0.88). — Abdool-Ghany et al. 2026, *Environ. Monit. Assess.* 198(2):126, [doi:10.1007/s10661-025-14888-5](https://doi.org/10.1007/s10661-025-14888-5).
- **Al secarse se concentra.** Mesocosmos: 34 → 66.7 mg/kg al secarse → 7.7 mg/kg al día 70 (Abdool-Ghany 2026, sección 6). Turks y Caicos: 125 → 49 (día 54) → 85 mg/kg (día 147) (Nielsen 2021).
- **Arena:** la arena bajo el sargazo tiene poco As: ≈2.2 mg/kg en promedio, contra 30–48 mg/kg en el alga (Abdool-Ghany 2026, Florida). La arena no es una fuente fuerte de As, pero sube la ceniza del biochar.

Lo que infiero (**no verificado**, razonamiento químico):
1. Sargazo descompuesto: es probable que llegue con menos As, porque ya perdió parte por lixiviación. Pero varía mucho, y en el alga seca el As puede estar más concentrado. Hay que medir el As en cada lote.
2. En la descomposición hay zonas sin oxígeno. Ahí el As(V) puede pasar a As(III) (Devault 2022 lo menciona como posibilidad). No sé si el As(III) sale igual con agua caliente y cítrico.
3. Si la arena es carbonatada, va a gastar ácido cítrico. Entonces hay que quitar la arena **antes** del paso con cítrico. No verifiqué la composición de la arena de Q. Roo.

Propuesta para PC-03: lavar el mismo día lotes en 3 estados (recién varado < 24 h, 3–7 días, descompuesto) y dos niveles de arena (tal cual llega / tamizado). Medir As total e inorgánico antes y después, el pH del baño cítrico y el consumo de ácido.

## 8. ¿Se puede vender el arsénico? (añadido 13-dic-2026)
**Respuesta corta: no tiene sentido económico. Hay que manejarlo como residuo.**

Cantidad (**E**; 14.84 g As/t fresca; supone operación 365 días, que es un máximo porque el sargazo es estacional):
| Planta | g As/día | kg As/año | Valor si fuera As metálico 99 % |
|---|---|---|---|
| Piloto 1.2 t/d | 17.8 | 6.5 | ≈27 USD/año |
| Complejo 60 t/d | 890 | 325 | ≈1,330 USD/año |
Cálculo: kg/año = 14.84 g × t/d × 365 / 1000; USD = kg × 1.85 USD/lb ÷ 0.4536 kg/lb.

Precio y mercado (**V** — USGS, *Mineral Commodity Summaries 2026: Arsenic*, [PDF](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-arsenic.pdf)):
- As metálico (mín. 99 %), almacén en EE. UU.: 1.85 USD/lb en 2025 (1.97 en 2024).
- Más del 80 % se usa en plaguicidas y conservadores de madera (CCA). Perú, China y Marruecos producen más del 95 % del trióxido de arsénico mundial.
- En EE. UU. el As solo se recupera de chatarra de GaAs y del agua de las plantas de madera. No se recupera de lodos ni de polvos de fundición.

Lo que tendríamos no es As metálico, sino As en un lodo de hierro o en un adsorbente gastado. Para venderlo habría que refinarlo, y eso cuesta mucho más que los ≈27–1,330 USD/año (inferencia mía; no encontré costos de refinación).

Clasificación en México (**V** — NOM-052-SEMARNAT-2005, [DOF](https://dof.gob.mx/normasOficiales/1055/SEMARNA/SEMARNA.htm)):
- Un residuo es peligroso por toxicidad ambiental si su extracto PECT pasa de **5.0 mg/L de As** (Tabla 2).
- El trióxido de arsénico (H012), el ácido arsénico (H010) y el pentóxido (H011) están en el Listado 3. Si purificáramos As₂O₃, sería residuo peligroso por lista.
- Nuestro lodo o adsorbente gastado no aparece en los listados que leí (la página se cortó antes del Listado 4). Su clasificación depende de la prueba PECT. **P:** mandarlo a analizar (Intertek tiene acreditación EMA para As lixiviable en residuos (NOM-141, NOM-147), ver contactos-candidatos; confirmar si incluye PECT de NOM-052).

Mejor opción: concentrar el As en el menor volumen posible (lodo de Fe o biochar-Fe gastado), probar si pasa la PECT y mandarlo a disposición autorizada. Así sale de los productos, sin venderlo.

## 9. Estrategia por producto: cómo dejar cada uno bajo su límite (añadido 13-dic-2026)
Idea central: **un lavado al inicio quita el As de todos los productos a la vez** (sección 1). Los tratamientos por producto son una segunda barrera. El agua con As se trata aparte y **no se manda al digestor** (así el digestato no la recibe).

| Producto | Límite de venta | Barrera 1 (inicio) | Barrera 2 (al final) | Evidencia | Si no se logra |
|---|---|---|---|---|---|
| **Paca / alga lavada** | Pienso: 40 mg/kg As total (UE, citado por Cisneros-Ramos); iAs ≈1–3 mg/kg (Ortega-Flores 2023) | Agua caliente + cítrico: 0.8–2.6 mg/kg | — | **V** (laboratorio) | Usarla solo como materia prima interna |
| **Alginato** | Alimento: As ≤ 3 mg/kg (JECFA); técnico: lo que pida el comprador | Lavado inicial + el paso ácido que ya tiene la ruta TNO (50 °C, 3 h, MODEL.md) | Precipitar y lavar varias veces (el As inorgánico es anión y no se une bien al alginato). No usar sales de hierro en el proceso: el alginato con Fe atrapa arsenato | **P** para el As en alginato. Lavado ácido a pH 2–3.6 quitó As total e inorgánico en kelp (Nøkling-Eide et al., SINTEF, póster 2025, [PDF](https://www.sintef.no/globalassets/sintef-industri/prosjekter/bilder/poster_v4_katharina-nokling-eide_nordic-seaweed-conference-2025.pdf); cifras no legibles). Alginato con Fe adsorbe 90–96 % de As (Odonchimeg 2012, [PDF](https://miyazaki-u.repo.nii.ac.jp/record/4323/files/arsenic_pp.81-84.pdf)) | Vender solo **grado técnico** (película, textil), no alimentario |
| **Fucoidano** | Sin norma encontrada; depende del uso | Lavado inicial (ojo: el agua caliente también saca fucoidano, sección 4) | Quelante (EDTA, DMSA o resina iminodiacetato) + precipitación con etanol 40–50 % + filtro 0.2 µm | **V débil:** patente de Baxter, US8748595B2 (2014), [Google Patents](https://patents.google.com/patent/US8748595B2): dice As "no detectable" tras purificar, sin cifras | Es el producto más chico (8.6 kg/t). Si la purificación cuesta más de lo que vale, **dejar de venderlo** primero |
| **Biochar** | EBC-Agro, Urban y Materials: 13 mg/kg; FeedPlus: 2; **EBC-Basic: sin límite, solo declarar** (EBC v10.5E, 14-ago-2025, [PDF](https://www.european-biochar.org/media/doc/7/ebc_en_10_5_red.pdf)) | Lavado inicial: con 0.8 mg/kg en el alga → 3.6–6.7 mg/kg en el biochar (E, sección 1) | Experimental: pirolizar más caliente para volatilizar As (se acelera a 900 °C en helecho, Duan 2017) y capturarlo en el gas con CaO o Fe. **El As queda en el gas: hay que tratarlo.** Fijar el As (Fe) no sirve, porque el límite EBC es de As **total** | Lavado: **V**. Lavado ácido del biochar: **P**, sin datos | **EBC-Basic**: concreto o asfalto, solo venta entre empresas, sin uso en suelo |
| **Digestato** | NOM-004-SEMARNAT-2002 (lodos y biosólidos): As 41 mg/kg (excelentes), 75 (buenos) ([texto](https://faolex.fao.org/docs/pdf/mex50681.pdf)). **P:** confirmar si aplica a digestato de sargazo | No mandar al digestor el agua de lavado con As | — | Digestato de sargazo medido: 19–30 mg/kg (López-Aguilar 2025) | Usarlo dentro de la planta o disponerlo; no venderlo como fertilizante sin análisis |
| **Agua de prensa / lavado** | Descarga: NOM-001-SEMARNAT-2021 (**P**, no verificado) | — | Adsorción con biochar-Fe propio (96.7 %, Devrajani 2024) o coagulación con Fe | **V** (laboratorio) | No se vende; se trata y se reutiliza |

### Qué dejaría de vender primero (recomendación, basada en lo anterior)
1. **Alginato grado alimentario:** el límite (3 mg/kg) es muy bajo y no hay datos de As en alginato de sargazo. Mejor apuntar a grado técnico.
2. **Fucoidano:** el volumen es chico, la purificación es cara y el agua caliente le quita rendimiento.
3. **Digestato como fertilizante:** recibe el As de todos los líquidos. Venderlo solo si un análisis lo pone bajo 41 mg/kg.
4. **Biochar:** **no hay que dejarlo**. Si no pasa 13 mg/kg, sale como EBC-Basic para construcción.

Nota: las fichas de producto ya citan EBC v10.5E (antes v10.3). La v10.5E (agosto 2025) cambia las clases: aparecen EBC-Basic y EBC-FeedPlus, y EBC-Feed termina el 31-dic-2026.
