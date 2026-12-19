#  ADR-001:  Arquitectura  modular  por  nodos  para  la  planta  de  sargazo  de  Pyro-Cell

**Estado:**  Propuesto
**Fecha:**  2026-12-10
**Decisores:**  Carlo  (COO)  y  los  fundadores  de  Pyro-Cell.  Revisión  técnica  de  proceso:  pendiente.

**Leyenda  de  cifras.**  Cada  cifra  lleva  una  etiqueta.
-  **Verificado:**  aparece  en  una  fuente  publicada  que  leí.  Ninguna  se  repitió  en  laboratorio  propio.  Algunas  las  leí  por  resumen  de  una  herramienta  de  lectura  web,  no  en  el  artículo  completo.
-  **Estimado:**  cálculo  mío  a  partir  de  cifras  verificadas  y  supuestos.
-  **Supuesto:**  valor  que  elegí  yo.  No  viene  de  una  fuente  ni  de  una  cotización.
-  **Pendiente:**  falta  el  dato.  Solo  laboratorio  o  cotizaciones  lo  cierran.

##  Contexto

Pyro-Cell  procesa  sargazo  pelágico  del  Caribe  mexicano.  No  cobra  por  retirarlo.  El  valor  está  en  los  productos:  biochar  (el  más  importante),  metano,  alginato,  fucoidano,  película  de  alga,  agua  condensada  y  extracto  de  alga.

Restricciones  de  partida:
-  No  hay  pruebas  de  laboratorio  propias  ni  cotizaciones  de  equipo.
-  La  planta  debe  ser  modular:  muchas  plantas  en  un  terreno,  y  partes  de  una  planta  en  una  zona  industrial.
-  El  piloto  sería  la  planta  modular,  no  la  planta  grande.

Hechos  que  fuerzan  la  decisión:

|  Hecho  |  Cifra  |  Estado  |
|---|---|---|
|  Humedad  del  sargazo  fresco  |  80  %  (Salgado  2022  midió  80.3  %)  |  Verificado  en  la  fuente.  Otras  fuentes  dan  70  a  84  %  y  77.5  a  82  %  (conflicto,  ver  LEDGER).  En  nuestra  biomasa:  Pendiente  |
|  Materia  seca  por  tonelada  fresca  |  200  kg  |  Estimado  (1,000  kg  ×  0.20)  |
|  Humedad  de  la  torta  prensada  |  71  a  74  %  (se  usa  72  %)  |  Verificado  en  la  fuente  (prueba  de  un  vendedor,  dato  débil).  En  nuestra  biomasa:  Pendiente  |
|  Agua  por  evaporar  por  tonelada  fresca  (torta  a  paca  de  15  %)  |  479  kg  |  Estimado  |
|  Velocidad  de  secado  |  3  kg  de  agua  por  m²  por  día  |  Supuesto  |
|  Superficie  de  secado  de  toda  la  torta  |  160  m²  por  t/día  (479  ÷  3)  |  Estimado  |
|  Alginato  |  145  g  por  kg  de  seco  |  Verificado  (TNO  2026)  |
|  Fucoidano  crudo  y  puro  |  43  y  18  g  por  kg  de  seco  |  Verificado  (TNO  2026)  |
|  Residuo  sólido  tras  la  extracción  |  407  g  por  kg  de  seco  |  Verificado  (TNO  2026)  |
|  Metano  de  los  líquidos  de  extracción  a  baja  temperatura  |  sin  medir  |  Pendiente  |
|  Arsénico  medio  en  sargazo  del  Caribe  mexicano  |  74.2  mg/kg  |  Verificado  |
|  Efecto  del  lavado  con  agua  caliente  y  ácido  cítrico  sobre  el  arsénico  |  89  a  2.6  mg/kg  en  un  estudio  |  Verificado  en  la  fuente.  En  nuestra  biomasa:  Pendiente  |

El  cuello  de  botella  es  el  área  de  secado.  El  calor  de  pirólisis  y  el  metano  se  cubren  por  tonelada,  no  por  escala.  La  extracción  de  alginato  solo  da  margen  a  escala  grande.

##  Decisión

Se  adopta  una  arquitectura  de  **nueve  tipos  de  nodo**,  con  la  **paca  seca  (15  %  de  humedad)  como  interfaz**  entre  la  zona  abierta  y  la  zona  industrial.

|  Nodo  |  Función  |  Entrada  |  Salida  |  ¿Viaja?  |
|---|---|---|---|---|
|  A  |  Acopio,  lavado  y  prensa  |  Sargazo  fresco  |  Torta  a  72  %  |  No  (junto  al  puerto)  |
|  S  |  Secado  (solar  o  con  aire  forzado)  |  Torta  |  Paca  a  15  %  |  Sí  (la  paca)  |
|  L  |  Calidad  y  puerta  de  arsénico  |  Paca  |  Paca  aprobada  o  desviada  |  No  |
|  X  |  Extracción  de  alginato  y  fucoidano  |  Paca  aprobada  |  Alginato,  fucoidano,  residuo,  líquidos  |  No  |
|  R  |  Secado  del  residuo  de  extracción  |  Residuo  húmedo  de  X  |  Residuo  a  15  %  |  No  |
|  F  |  Película  de  alga  |  Alginato  |  Película  |  Sí  |
|  D  |  Digestión  anaerobia  |  Líquidos  de  X  |  Biogás,  digestato  |  No  |
|  P  |  Pirólisis  |  Residuo  seco  y  biogás  |  Biochar,  gas  |  Sí  (el  biochar)  |
|  W  |  Agua  |  Condensado  |  Agua  reutilizable  |  No  |

Reglas  de  diseño:
1.  Los  sólidos  secos  viajan.  Los  líquidos  y  el  calor  no.
2.  X,  R,  D,  P  y  W  comparten  lote  o  van  unidos  por  tubería  corta.
3.  L  va  antes  de  X.  El  arsénico  decide  qué  corrientes  se  pueden  vender.
4.  A  y  S  se  replican  en  terreno  abierto  cerca  del  puerto.  X,  R,  D,  P,  W  y  F  van  en  un  lote  industrial.  El  único  enlace  es  el  camión  de  pacas.
5.  Cada  nodo  tiene  una  entrada  y  una  salida  definidas,  para  poder  cambiarlo  o  moverlo  sin  tocar  los  demás.

Esta  decisión  queda  en  estado  Propuesto  hasta  cerrar  la  prueba  de  la  acción  3  (ver  más  abajo).

##  Alternativas  consideradas

###  Opción  A:  planta  integrada  (toda  la  cadena  en  un  edificio,  replicada  entera)

|  Dimensión  |  Evaluación  |
|---|---|
|  Complejidad  |  Baja  de  diseño,  alta  de  operación  |
|  Costo  |  Pendiente  (sin  cotizaciones)  |
|  Escalabilidad  |  Mala:  X  pierde  margen  a  escala  chica  |
|  Familiaridad  del  equipo  |  Pendiente  (no  hay  dato)  |

**Pros:**  un  solo  sitio,  sin  transporte  de  pacas.
**Contras:**  cada  planta  paga  su  propia  extracción.  Con  costos  del  estudio  y  alginato  a  8  USD/kg,  el  equilibrio  de  la  extracción  está  en  40  t/día  (Estimado).  Una  planta  de  1  a  5  t/día  queda  muy  por  debajo.  No  cumple  "partes  en  zona  industrial".

###  Opción  B:  nodos  con  paca  seca  como  interfaz  (recomendada)

|  Dimensión  |  Evaluación  |
|---|---|
|  Complejidad  |  Media:  hay  interfaces  y  transporte  |
|  Costo  |  Pendiente  (sin  cotizaciones)  |
|  Escalabilidad  |  Buena:  A  y  S  se  replican,  X  crece  por  trenes  |
|  Familiaridad  del  equipo  |  Pendiente  (no  hay  dato)  |

**Pros:**  cumple  los  dos  requisitos  de  modularidad.  X  se  concentra  donde  tiene  escala.  La  paca  pesa  235  kg  por  tonelada  fresca,  4.25  veces  menos  que  el  sargazo  fresco  (Estimado:  1,000  ÷  235.3).
**Contras:**  seca  toda  la  torta,  no  solo  el  residuo:  160  m²  por  t/día  contra  65  en  la  opción  C  (Estimado).  Supone  que  X  acepta  biomasa  seca.  Los  rendimientos  de  TNO  están  en  base  seca,  pero  no  verifiqué  si  ellos  secaron  antes  (Pendiente).

###  Opción  C:  extraer  en  húmedo  en  la  costa  y  secar  solo  el  residuo

|  Dimensión  |  Evaluación  |
|---|---|
|  Complejidad  |  Media  |
|  Costo  |  Pendiente  (sin  cotizaciones)  |
|  Escalabilidad  |  Regular:  cada  sitio  costero  necesita  escala  de  X  |
|  Familiaridad  del  equipo  |  Pendiente  (no  hay  dato)  |

**Pros:**  menos  superficie  de  secado:  65  m²  por  t/día  (Estimado,  residuo  a  72  %  de  humedad  y  3  kg/m²/día).  Se  transporta  menos  masa  seca.
**Contras:**  químicos  y  aguas  de  proceso  quedan  en  sitios  costeros.  Se  pierde  la  separación  entre  zona  abierta  y  zona  industrial.  No  hay  dato  de  extracción  sobre  biomasa  húmeda  prensada  (Pendiente).

###  Alternativa  descartada:  barco  fábrica

Mi  análisis  anterior  concluyó  que  es  posible  por  piezas,  pero  que  no  resuelve  el  cuello  de  botella.  Esa  conclusión  no  tiene  fuente  verificada.  Se  recomendó  tierra  firme  cerca  de  un  puerto.

##  Análisis  de  trade-offs

**Superficie  de  secado  frente  a  modularidad.**  La  opción  B  paga  2.5  veces  más  área  de  secado  que  la  C  (160  contra  65  m²  por  t/día;  Estimado).  A  cambio  gana  separación  física  y  escala  de  X.  Con  aire  forzado  la  superficie  baja  a  unos  96  m²  por  t/día,  pero  eso  supone  5  kg/m²/día  y  es  una  hipótesis  sin  verificar  (Supuesto).

**Escala  de  la  extracción.**  Punto  de  equilibrio  en  t/día  de  sargazo  fresco  (Estimado;  costos  de  Flores-Mendoza  2025  escalados  con  regla  0.6,  12  %  a  10  años,  150  mil  USD/año  de  costos  fijos  extra,  330  días):

|  Precio  del  alginato  |  Costos  del  estudio  |  Costos  prudentes  (opex  y  CAPEX  ×1.5)  |
|---|---|---|
|  1.65  USD/kg  (acuerdos  de  exportación  de  Chile)  |  sin  equilibrio  |  sin  equilibrio  |
|  8  USD/kg  (precio  de  TNO)  |  40  |  380  |
|  13.35  USD/kg  (mercado  de  EE.  UU.,  Q2  2026,  no  reverificado  hoy)  |  8  |  27  |
|  20  USD/kg  (el  que  usa  Flores-Mendoza)  |  3  |  7  |

El  cálculo  excluye  pirólisis,  digestor,  película,  fucoidano,  impuestos,  costo  del  sargazo  y  control  de  arsénico.  El  biochar  suma  solo  66  a  122  USD  por  tonelada  seca  (Estimado).  Por  eso  el  complejo  objetivo  es  de  unas  60  t/día.

**Biogás  para  pirólisis.**  El  residuo  de  extracción  necesita  unos  117  MJ  por  tonelada  fresca  (Estimado;  81.4  kg  ×  1.44  MJ/kg,  con  1.44  como  Supuesto  del  modelo).  Su  propio  gas  aporta  unos  83  MJ  (71  %;  Estimado).  Al  biogás  le  faltan  unos  34  MJ.  Cubre  el  calor  solo  si  los  líquidos  rinden  51  m³  de  CH4  por  tonelada  seca  o  más.  Ese  rendimiento  está  sin  medir  (Pendiente).

##  Dimensionamiento  de  referencia

Tamaños  de  módulo:  A  10  t/día,  S  5  t/día,  X  4  t  secas/día  (20  t  frescas),  P  1  t  seca/día  de  residuo.  Son  unidades  de  diseño  elegidas  por  mí  (Supuesto).

|  Sargazo  fresco  por  día  |  1.2  (piloto)  |  20  |  60  |
|---|---|---|---|
|  Líneas  A  |  1  |  2  |  6  |
|  Módulos  S  |  1  |  4  |  12  |
|  Superficie  de  secado  (m²,  base)  |  192  |  3,194  |  9,582  |
|  Superficie  con  aire  forzado  (m²)  |  115  |  1,916  |  5,748  |
|  Trenes  X  |  1  |  1  |  3  |
|  Módulos  P  |  1  |  2  |  5  |
|  Líquidos  de  extracción  (m³/día,  20  kg  de  líquido  por  kg  de  seco)  |  4.8  |  80  |  240  |
|  Alginato  (t/año,  330  días)  |  11.5  |  191  |  574  |
|  Fucoidano  crudo  (t/año)  |  3.4  |  57  |  170  |
|  Biochar  (t/día,  30  a  55  %  del  residuo)  |  0.03  a  0.05  |  0.49  a  0.90  |  1.5  a  2.7  |
|  Metano  máximo  (m³/día)  |  10  |  165  |  496  |

Todas  las  filas  son  Estimado.  Los  rangos  de  biochar  van  de  30  %  (TGA  del  residuo  de  Puerto  Morelos,  no  es  un  rendimiento  de  lote)  a  55  %  (mi  supuesto,  a  partir  de  laboratorio  con  sargazo  crudo  a  450  °C,  que  dio  49  a  62  %).  El  metano  máximo  usa  el  mejor  dato  de  TNO  (102  m³  de  CH4  por  tonelada  seca)  sobre  líquidos  que  no  se  probaron  en  digestión.

A  60  t/día,  la  superficie  de  secado  ocupa  unas  1.9  ha  si  el  secado  es  la  mitad  de  la  huella  (Supuesto),  o  unas  1.15  ha  con  aire  forzado.  No  calculé  la  huella  de  los  otros  nodos.

Estado  de  cada  producto:
-  **Biochar:**  Estimado.  La  elegibilidad  para  créditos  de  carbono  es  dudosa:  el  biochar  de  sargazo  en  laboratorio  tuvo  solo  unos  29  %  de  carbono  (Verificado,  por  la  ceniza  alta).
-  **Alginato  y  fucoidano:**  Estimado,  con  base  en  TNO  2026.
-  **Película:**  sin  dimensionar.  No  hay  rendimiento  ni  especificación  (Pendiente).
-  **Agua  destilada:**  0.48  m³  por  tonelada  fresca  si  el  secado  es  cerrado  y  con  condensador  (Estimado).  El  secado  solar  abierto  no  captura  nada.  Calidad  y  precio:  No  puedo  confirmar  esto.
-  **Extracto  de  alga:**  no  encontré  dato  para  sargazo  pelágico  (Pendiente).  En  *S.  muticum*  la  savia  de  prensa  fue  2  %  del  peso  seco,  pero  es  otra  especie.

##  Consecuencias

**Se  vuelve  más  fácil:**
-  Replicar  S  y  A  sin  repetir  X.
-  Mover  X,  D,  P  y  W  a  una  zona  industrial  sin  tocar  el  puerto.
-  Construir  un  piloto  con  un  nodo  de  cada  tipo  y  medir  cada  interfaz.

**Se  vuelve  más  difícil:**
-  Se  necesita  transporte  de  pacas  y  control  de  calidad  en  la  interfaz.
-  Hay  más  permisos  distintos:  puerto  abierto  y  lote  industrial.
-  El  secado  total  pide  2.5  veces  más  superficie  que  la  opción  C.

**Hay  que  revisar:**
-  La  opción  C,  si  la  prueba  de  la  acción  3  muestra  que  X  acepta  biomasa  húmeda.
-  El  tamaño  de  cada  módulo,  en  cuanto  haya  cotizaciones.
-  Todo  el  análisis  de  alginato  si  el  arsénico  impide  vender  extractos  o  digestato.

##  Riesgos  abiertos

-  **Arsénico:**  sin  dato  de  nuestra  biomasa.  Una  revisión  cita  3  mg/kg  como  límite  de  alimento  para  arsénico  inorgánico,  y  en  un  caso  lavado  (62.2  a  7.2  mg/kg)  el  arsénico  inorgánico  siguió  sobre  ese  límite.  No  verifiqué  la  norma  mexicana  (Pendiente).
-  **Suministro:**  el  estudio  de  Barbados  cita  la  estacionalidad  y  la  variabilidad  del  sargazo  como  el  reto  principal  del  escalado  (Verificado).
-  **Costo  del  sargazo:**  el  caso  de  combustión  de  Flores-Mendoza  solo  es  rentable  con  alimentación  de  0.03  USD/kg  o  menos  y  más  de  8,000  t/año.  Aquí  no  se  cobra  por  retirarlo,  así  que  importa  cuánto  cuesta  recibirlo  (Pendiente).
-  **Regulación  mexicana,  sin  verificar:**  Carta  Nacional  Pesquera,  lineamientos  de  Semarnat,  Podecibi  de  Puerto  Morelos,  NOM-010-STPS-2014,  LGPGIR,  MIA  y  LAU.
-  **Parte  bursátil**  (capital  de  la  empresa  en  activos  reales):  no  está  en  este  ADR.  Requiere  revisión  de  un  abogado.  Yo  no  soy  abogado.

##  Acciones

1.  [ ]  Mandar  a  analizar  arsénico  (total  e  inorgánico)  en  una  muestra  de  sargazo,  en  la  paca,  en  cada  corriente  de  extracción  y  en  el  líquido  de  lavado.
2.  [ ]  Medir  el  potencial  de  metano  (BMP)  de  los  líquidos  y  del  residuo  de  extracción  a  baja  temperatura.
3.  [ ]  Probar  la  extracción  con  biomasa  seca  y  con  biomasa  húmeda  prensada.  El  resultado  decide  entre  las  opciones  B  y  C.
4.  [ ]  Pedir  cotizaciones  de  prensa,  secador  y  reactor  de  pirólisis.
5.  [ ]  Medir  el  rendimiento  real  de  biochar  del  residuo  de  extracción.
6.  [ ]  Medir  calidad  y  precio  del  condensado,  la  película  y  el  extracto.
7.  [ ]  Confirmar  el  precio  del  fucoidano  y  la  escala  del  estudio  del  Tec  2024.
8.  [ ]  Verificar  la  regulación  mexicana  de  la  lista  de  riesgos.
9.  [ ]  Pasar  esta  arquitectura  a  las  secciones  7  a  10  del  documento  maestro  y  rehacer  la  sección  12  sin  cobro  por  retiro,  con  precios  mínimos  requeridos  en  lugar  de  una  TIR  prometida.

##  Fuentes

Leídas  antes  en  esta  sesión:  TNO  2026  (Dussan,  cascada  de  alginato,  fucoidano  y  biogás);  Flores-Mendoza  y  López-Arenas  2025  (*Processes*  13:1916);  Salgado  2022  (Caribe  mexicano,  PMC9819324);  estudio  de  residuos  de  Puerto  Morelos  (MDPI);  biochar  de  sargazo  (PMC4391317);  Cisneros-Ramos  (lavado  y  arsénico);  Tec  2024  (*Environmental  Technology  &  Innovation*,  escala  no  obtenida);  estudio  de  Barbados  (Thompson).

Las  fuentes  tienen  inconsistencias  que  ya  señalé:  unidades  de  la  tabla  8  de  TNO,  las  tablas  de  Salgado,  el  texto  y  la  tabla  del  caso  IV  de  Flores-Mendoza,  y  el  ROI  interno  de  este  último.  Los  precios  de  alginato,  biochar  y  créditos  de  carbono  vienen  de  sesiones  anteriores  y  no  se  reverificaron  hoy.
