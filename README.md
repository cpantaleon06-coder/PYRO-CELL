# PyroCell

**Convertimos el sargazo en productos.** PyroCell es una startup de economía circular del Caribe mexicano. Diseñamos plantas modulares que reciben el sargazo cerca de la costa y lo transforman en alginato, biochar y la energía que la propia planta usa.

Sitio: https://pyro-cell-gamma.vercel.app

> *English:* PyroCell is a circular-economy startup from the Mexican Caribbean. We design modular plants that take in sargassum near the coast and turn it into alginate, biochar and the energy the plant runs on. This repository holds the process model, the plant designs and the website.

## El problema

Cada año el sargazo cruza el Atlántico y llega a las costas del Caribe, sobre todo de primavera a otoño. En la playa se pudre en pocos días: suelta gases de mal olor, enturbia el agua, ahoga pastos marinos y arrecifes, y aleja al turismo y a la pesca. Trae sal y metales, así que no sirve usarlo tal cual. Hoy casi todo se recoge y se entierra. Nosotros lo vemos como materia prima.

## Qué hacemos

- **Una planta modular.** Un mismo proceso y las mismas máquinas en tres tamaños; donde no hay terreno, la planta crece hacia arriba.
- **Una planta de biogás independiente** para convertir sargazo solo en energía.
- **Pacas para todo el año.** Lo que sobra en temporada alta se seca y se guarda, y la planta produce parejo.
- **Energía propia.** La planta usa sus residuos para producir su calor y su gas.

## Impacto: un escenario

Con el modelo de proceso, una operación que recibe 20 toneladas de sargazo fresco al día da:

| | Por año |
| --- | --- |
| Sargazo que deja de pudrirse en la playa | ~6,600 t |
| Ventas de alginato y biochar | ~3.1 M USD |
| Gasto de operación en la región (sueldos, insumos, servicios) | ~1.1 M USD |
| Empleos directos (plantilla prevista: 24 h en tres turnos) | ~25 |

Es un escenario ilustrativo, no una proyección financiera: los precios son de referencia y aún no están cotizados, y la plantilla es la que prevé el equipo (tres turnos de 6 personas y 7 de día). Las plantas de un solo módulo (2 t/d) no son rentables por sí solas en el modelo; la escala manda. El cálculo está en [`web/src/data/impact.ts`](web/src/data/impact.ts) y en [`docs/plan-maestro/rentabilidad-v0.md`](docs/plan-maestro/rentabilidad-v0.md).

## Dónde estamos

PyroCell nació en el OneAquaHealth IEEE Global Hackathon 2026 como una simulación digital del proceso. Desde entonces tiene un modelo de proceso completo, el diseño 3D de cada planta y análisis de energía, costos y temporadas. Lo que sigue: pruebas de laboratorio con sargazo real, cotizaciones con fabricantes y la primera planta piloto en el Caribe mexicano.

## El repositorio

| Carpeta | Qué hay |
| --- | --- |
| [`pyrocell/`](pyrocell/README.md) | Modelo de proceso en Python: balances de masa, agua y energía, arsénico, temporadas, costos e incertidumbre. Es la referencia de todas las cifras. |
| [`engine/`](engine/) | Núcleos numéricos en C++17 (CMake) con paridad contra el modelo de Python. |
| [`cad/`](cad/) | Plantas en FreeCAD y el script que las exporta al visor web (`exportar_web.py`). |
| [`web/`](web/) | Sitio: hero con el alga-llama en ASCII, mapa de la deriva del sargazo por estación, visor 3D de las plantas, impacto, misión, visión e historia, y el simulador. Vite, React 19, Tailwind 4 y three.js. ES/EN. |
| [`docs/`](docs/README.md) | Documentos de diseño, revisiones y decisiones de arquitectura. |
| [`data/`](data/) | Datos de laboratorio y compuertas de validación. |
| [`tools/`](tools/) | `verify.py`, la revisión única del repositorio. |
| [`legacy/`](legacy/matlab/README.md) | Modelos MATLAB del diseño de la hackathon. Solo referencia, no se mantienen. |

El modelo es una herramienta de investigación, no una base de diseño: muchas entradas aún no tienen valor medido. Lee la sección de límites de [`pyrocell/README.md`](pyrocell/README.md) antes de usar una cifra.

## Correrlo

Sitio:

```bash
cd web && npm ci && npm run dev
```

Modelo de proceso (Python 3.11 o más nuevo):

```bash
cd pyrocell && python3 -m venv .venv && .venv/bin/pip install -r requirements.lock && .venv/bin/pip install -e .
```

Motor en C++:

```bash
cmake -S engine -B engine/build && cmake --build engine/build && ctest --test-dir engine/build
```

Revisión completa antes de cada commit:

```bash
python3 tools/verify.py
```
