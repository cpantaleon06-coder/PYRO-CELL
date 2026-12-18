# Fichas de producto v0.1: especificación y límites de contaminantes (13-dic-2026)

Tarea Notion: "Hacer una lista de compradores" (subtarea: ficha por producto). Plan Maestro §2.3 regla 5, §5.3, §11.2.
Sirve para dos cosas: (1) saber qué pedirle a cada comprador en la carta G2; (2) saber qué tiene que cumplir el laboratorio.

## 1. Biochar (producto ancla propuesto)

Referencia de mercado: European Biochar Certificate (EBC) v10.5E, 14-ago-2025 ([PDF](https://www.european-biochar.org/media/doc/7/ebc_en_10_5_red.pdf)). Antes citábamos la v10.3.

Cambios de la v10.5 que afectan esta ficha (ver `docs/arsenico/remocion-arsenico-sargazo-v0.md`):
- Nuevas clases **EBC-Basic** (sin límite de As, solo declarar; venta entre empresas, sin uso en suelo) y **EBC-FeedPlus** (As 2 mg/kg).
- **EBC-Feed termina el 31-dic-2026.**
- As: 13 mg/kg para EBC-Agro, Urban y Materials (sin cambio).
- **P:** los demás límites de la tabla (Pb, Cd, Hg, Cu/Ni/Zn/Cr, H/Corg, HAP) vienen de la v10.3; falta compararlos con la tabla de la v10.5.

En México no encontré una norma propia de biochar; hay que preguntar a Cofepris/Senasica (matriz de permisos P-09).

| Parámetro | EBC-Agro / Urban | EBC-AgroOrganic | EBC-FeedPlus (v10.5; reemplaza a Feed) |
|---|---|---|---|
| Arsénico (mg/kg MS) | 13 | 13 | 2 (88 % MS) |
| Plomo | 120 | 45 | 5 (88 % MS) |
| Cadmio | 1.5 | 0.7 | 0.5 (88 % MS) |
| Mercurio | 1 | 0.4 | 0.1 (88 % MS) |
| Cu / Ni / Zn / Cr | 100 / 50 / 400 / 90 | 70 / 25 / 200 / 70 | 70 / 25 / 200 / 70 |
| H/Corg (molar) | < 0.7 | < 0.7 | < 0.4 |
| HAP (16 EPA / 8 EFSA) | Agro ≤ 6 (±2.4) / ≤ 1; Urban: declarar / ≤ 1 | ≤ 6 (±2.4) / ≤ 1 | ≤ 6 (±2.4) / ≤ 1 |

Límites de la tabla: EBC v10.5E, Tab. 1 (§6.2), Tab. 2 (§7.5) y §7.11 (HAP). Revisado 18-dic-2026. Cambios contra la v10.3: en FeedPlus, plomo 10 → 5 y cadmio 0.8 → 0.5; HAP 16 EPA en FeedPlus pasa de "declarar" a ≤ 6. Cu y Zn de Agro y AgroOrganic pueden no aplicar si el biochar se vende como fertilizante de micronutrientes (nota de Tab. 1). EBC-Basic: §7.5 dice que solo se declaran los metales; Tab. 1 muestra valores. El texto no es claro; hay que preguntar a EBC si se usa esa clase.

### Estimación de arsénico en nuestro biochar (E sobre supuestos P) — hallazgo importante
- Arsénico en sargazo: 74.2 mg/kg MS (ADR-001, V en fuente) → 14.8 g por t fresca (× 200 kg MS).
- Fracción que llega al residuo de extracción: 20–80 % (LEDGER as_to_residue, P).
- Biochar: 24–45 kg por t fresca (PFD v0.1).
- Fracción que se volatiliza en la pirólisis: 0–90 % (LEDGER as_volatilized_fraction_600C, P).

| Escenario | As en biochar (mg/kg) |
|---|---|
| Mejor caso (20 % al residuo, 45 kg de biochar, 90 % volatiliza) | ≈7 |
| Sin volatilización, 20 % al residuo | 66–122 |
| Peor caso (80 % al residuo, 24 kg, 0 % volatiliza) | ≈490 |

Lectura: solo en el mejor caso el biochar queda bajo el límite de 13 mg/kg de EBC-Agro. **Sin lavado o remoción de arsénico, el biochar probablemente no sirve para uso agrícola.** Si el arsénico se volatiliza, pasa al gas y hay que tratarlo (emisiones). Esto hace de PC-03 (arsénico) la prueba más importante antes de G3. Usos sin contacto con suelo pueden ser la salida: en la v10.5, **EBC-Basic** (concreto, asfalto) no tiene límite de As, solo hay que declararlo.

## 2. Alginato de sodio

Referencia: JECFA 49 (1997), INS 401 ([FAO](https://fao.org/fileadmin/user_upload/jecfa_additives/docs/Monograph1/Additive-388.pdf)): **arsénico ≤ 3 mg/kg, plomo ≤ 5 mg/kg** (grado alimentario).
Estimación: si hasta 30 % del arsénico va al alginato (LEDGER as_to_alginate 0–30 %, P), con 29 kg por t fresca, el alginato tendría 0–150 mg/kg. Grado alimentario solo es posible si el arsénico casi no pasa al alginato o si hay purificación. Grado técnico/industrial (película, textiles) tiene requisitos distintos: hay que pedirlos al comprador.

## 3. Fucoidano, película de alga, agua condensada, biogás
Sin especificación encontrada todavía (P). Preguntar al comprador: uso, pureza, contaminantes, norma.

## 4. Qué pedir en cada carta de comprador (G2)
- Uso final (suelo agrícola, jardinería, construcción, filtración, alimento, cosmético, industrial).
- Norma o certificado que exige (EBC, IBI, NOM, Cofepris, ninguno).
- Límite de arsénico y metales que acepta.
- Volumen y precio.

## 5. Recomendación para la carta G2
Pedir primero cartas de compradores de **usos sin contacto con suelo o alimento** (construcción, material, filtración industrial), o condicionar la carta a que el producto cumpla el límite. Esto reduce el riesgo de que la carta no sirva si el arsénico sale alto.
