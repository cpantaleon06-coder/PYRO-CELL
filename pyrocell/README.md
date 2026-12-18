# pyrocell

Digital twin of a modular sargassum biorefinery (Pyro-Cell). Site: Puerto Morelos, Mexican Caribbean.
Nodes: press (A), drying (S, R), extraction (X), pyrolysis (P), digestion (D), film (F), water (W).

The model is a research tool, not a design basis. Many inputs have no measured value yet (tag P). Read "Limits" before you use a number.

## Install

Python 3.11 or newer. Tested on 3.14.4.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.lock
.venv/bin/pip install -e .
```

`requirements.lock` pins every package version used for the committed results.

## Run

```bash
.venv/bin/pyrocell run params/scenarios/plant_60.yaml --years 10 --mc 2000
```

Scenarios: `unit_200.yaml` and `unit_400.yaml` (the two options of the PyroCell modular line, `params/line_pyrocell.yaml`; `_T` files are route T), `plant_20.yaml`, `plant_60.yaml`. A scenario with `line_option` gets its t/day from `pyrocell.line` (drying area from the CAD layout, drying rate from the registry).
Output goes to `out/<scenario>/`:

| file | content |
|---|---|
| REPORT.md | products, economics, energy, water, arsenic, what to measure next, what the model cannot tell you yet |
| dashboard.html | the same report with all figures, one self-contained file |
| summary.json | all numbers, with the git hash |
| mc.csv | every Monte Carlo draw (inputs and outputs), with the git hash |
| sobol_ST.csv | Sobol total indices, with the git hash |

The first run downloads 10 years of NASA POWER hourly weather (public, no key) into `data/cache/`.
The Phase 1 drying study must exist before a scenario run, because the scenario reads its area table:

```bash
.venv/bin/python scripts/phase1.py
```

Other commands:

```bash
.venv/bin/pyrocell ledger
```

Web platform data (full registry and the reference cases the TypeScript engine must match, see `../docs/PLATAFORMA_MVP.md`):

```bash
.venv/bin/python scripts/export_platform.py
```

```bash
.venv/bin/python -m pytest -q tests
```

## Reproducibility

- Seeds: the scenario file sets the Monte Carlo seed. Supply years use fixed seeds. Sobol uses seed 1.
- Every result file carries the git hash. A `-dirty` suffix means tracked files had uncommitted changes.
- Weather is cached as the raw API JSON, so a rerun uses the same data.

## Layout

```
params/registry.yaml     every parameter: value or distribution, unit, tag, source, how obtained
params/scenarios/        scenario files
src/pyrocell/balances.py streams as element dicts, closure checks (1e-6)
src/pyrocell/site/       weather (NASA POWER, FAO-56), supply generator
src/pyrocell/units/      press, dryer, extraction, pyrolysis, digestion, film
src/pyrocell/plant.py    Layer 1: dynamic plant (hourly yards, inventories, digester)
src/pyrocell/steady/     Layer 2: flowsheet, BioSTEAM units and TEA, economics
src/pyrocell/uncertainty Monte Carlo (LHS) and Sobol (SALib)
src/pyrocell/report/     ledger and report generators
scripts/                 phase1.py (drying study), adm1_check.py (QSDsan ADM1 attempt)
docs/                    MODEL.md, VALIDATION.md, LEDGER.md
```

## Parameter tags

- V verified: read in a published source that was opened.
- E estimated: computed from V values.
- S assumed: chosen with no source. Always a distribution.
- P pending: needs a lab test or a vendor quote. Always a wide distribution.

`docs/LEDGER.md` lists every parameter with its tag, source and conflicts, and the sources that could not be opened.

## Limits (read these)

- The sargassum supply module is fully assumed (S). No downloadable arrival data was found.
- No sorption isotherm exists for this biomass. It decides whether passive drying can reach 15 % moisture.
- The lumped bed drying model is optimistic when water moves slowly inside the bed.
- Arsenic partitions in extraction and pyrolysis are P. No food or fertilizer limit was verified, so no pass or fail is given.
- The methane yield of the extraction liquors is P and was never measured.
- ADM1 gives 60 % more methane than the lumped model, but it has no sodium inhibition and its influent split is P. Only the lumped digestion model is used.
- CAPEX is a scaled literature value (P). No vendor quotes exist.
- The Monte Carlo NPV leaves out start-up, working capital and the construction period. It is about 1.9 MUSD more optimistic than the BioSTEAM NPV at 60 t/day. Use it to compare cases, not as an absolute value.
- Carbon credits are not implemented.

Full details: `docs/MODEL.md` and `docs/VALIDATION.md`.
