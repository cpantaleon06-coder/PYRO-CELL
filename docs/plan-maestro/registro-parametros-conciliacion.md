# Conciliación de parámetros clave (borrador v0.1, 12-dic-2026)

Tarea Notion: "Revisar las cifras del modelo" (vence 23-dic). Plan Maestro §4.1–4.2.
Fuentes comparadas (archivos leídos hoy):
- **App**: `src/lib/constants.ts` del repo PYRO-CELL (rama main).
- **Modelo Python**: `LEDGER.md` (generado de `params/registry.yaml`; 118 parámetros: V 51, E 0, S 38, P 29).
- **ADR-001**: `ADR-001-arquitectura-modular-pyrocell.md`.
- **MATLAB**: valores tal como los cita el Plan Maestro §4.2. El archivo `pyrocell_sargassum_sim.m` no está en el repo ni en ~/pyrocell; no pude confirmarlos.
- **Escenarios del modelo Python** (`params/scenarios/`): pilot_1p2 (1.2 t/d), plant_20 (20 t/d), plant_60 (60 t/d); los tres con secado con aire caliente (+15 °C) y 4 kg MS/m².

Etiquetas: V verificado en fuente · E estimado · S supuesto · P pendiente.

| Variable | App | Modelo Python (LEDGER) | ADR-001 | MATLAB (según Plan §4.2) | Propuesta de escenario | Etiqueta propuesta | Qué lo cierra |
|---|---|---|---|---|---|---|---|
| Humedad del sargazo fresco | 82 % (cita Cheatham 2026) | 78–84 %, moda 80 %, **S** con nota "CONFLICT": base no declarada; RICA2026 midió 57.9 % tras reposo a la sombra | 80 % (Salgado 2022: 80.3 %), marcado **Verificado** | 77.5 % | Base 80 %; sensibilidad 77.5 / 82 % | **S** hasta laboratorio | Etapa 1: humedad de 3 sitios, mismo método |
| Humedad tras prensa | 60 % (centrífuga, no prensa) | 71–74 %, moda 72.5 %, V "vendor trial, weak"; caso de falla 87 % (S, no verificado) | 72 % (71–74 %), **Verificado** | Igual a la inicial (77.5 %); alterno 60 % | Base 72 %; quitar 60 % de la app o marcarlo como otra tecnología | **V débil** → **P** para nuestro sargazo | Prueba de prensa de tornillo (vence 15-ene) |
| Humedad antes de pirólisis | 20 % (salida de invernadero); 10 % para estabilidad del buffer | 15 % paca (S, del usuario) | 15 % paca | 10 % | Base 15 %; definir por tipo de reactor | **S** | Ficha técnica del reactor cotizado |
| Temperatura de pirólisis | 500 °C (decisión propia, rango 400–600) | dH_pyrolysis P; partición de arsénico a 600 °C P | Sin valor único | 450 °C | Barrer 400 / 450 / 500 / 600 °C | **S** | Prueba de pirólisis con residuo real |
| Capacidad de referencia | 1,500 kg/día fresco | Escenarios 1.2 / 20 / 60 t/d (params/scenarios) | 1.2 t/d piloto; 20 y 60 t/d módulos | 2.0 t/d por torre | Separar: piloto 1.2 t/d · módulo 20 t/d · planta 60 t/d | **S** | Carta del proveedor (volumen por mes) + decisión de ruta |
| Secado | Invernadero 35 m² + colectores, eficiencia 0.5 | Modelo Penman-Monteith; base aire caliente; isoterma X_eq P | 3 kg agua/m²/día (S); 5 con aire forzado (S) | Balance simplificado | Usar el modelo Python como referencia | **S/P** | Curva de secado con torta real |

## Hallazgos que hay que corregir
1. **ADR-001 marca 80 % y 72 % como "Verificado"**, pero el registro del modelo Python marca la humedad inicial como **S con conflicto** y la de la prensa como **V débil (prueba de un vendedor)**. Propuesta: cambiar el ADR a esas etiquetas.
2. **La app usa 60 % de salida de "centrifugado"**, no de prensa de tornillo. Ninguna otra fuente usa 60 % como base. Propuesta: la app debe leer las cifras del registro del modelo Python, no tener las suyas.
3. **Tres capacidades distintas** (1.2, 1.5 y 2.0 t/d) se usan como "la planta". Propuesta: nombrar cada una como escenario (piloto, app, torre MATLAB) y elegir una para el piloto en la decisión del 22-ene.
4. El ajuste `breakevenPrice()` de la app baja de precio al subir el costo entre −25 y −21.6 USD/t (hallazgo anterior, sin corregir).

## Pendiente para cerrar la tarea
- Conseguir `pyrocell_sargassum_sim.m` (no lo encontré) y confirmar sus valores.
- Que la app lea el registro (trabajo de código, OpenCode/Hermes).
- Revisión de Carlo.
