# MATLAB to C++ port: inventory and design (milestone M1.5)

**Historical.** Superseded by Carlo's correction of 2026-12-18: the MATLAB files are legacy (`legacy/matlab/`) and are not ported. C++ only for kernels that profiling of `plant_60` shows are hot (PLAN.md M1.5).

Checked 2026-12-18 at commit f56c54d with `git ls-files | grep -Ei '\.(m|mlx|mat)$'`: 6 files, all `.m`. No `.mlx` or `.mat` in the repo.
Status words: `pending` (to port), `no port` (no model logic inside), `superseded` (Python already does it better).

## Files in the repo

| File | Lines | Purpose | What has model logic | Status |
|---|---|---|---|---|
| `PyroCell_Completo_MATLAB.m` | 1517 | Desktop app with 8 tabs: balance, arsenic by stage, 140 routes, 2,000-draw Monte Carlo, economics, 3D views | See the function table below | pending (model functions only) |
| `sargazo.m` | 63 | Mass and energy balance of the first tower (1,500 kg/day, 82 % moisture) | All of it | superseded by `pyrocell/`; port as a small regression case |
| `constantes.m` | 55 | Constants for `sargazo.m` | Values only | superseded by `pyrocell/params/registry.yaml`; moves with `sargazo.m` |
| `rio-limpieza.m` | 111 | River interceptor: five-line plastic split, then 3D figures | Five products of constants (70 % plastic, 50/50 split, 65 % oil) | no port (out of scope: river plastic, not sargassum) |
| `plano.m` | 154 | 3D drawing of the old plant layout | None | no port (CAD v4 in `cad/` replaced it) |
| `draw_box.m` | 18 | Draws one labelled box | None | no port |

## Functions inside `PyroCell_Completo_MATLAB.m`

| Function (line) | What it computes | Python counterpart | Plan |
|---|---|---|---|
| `cadena` (1438) | One route per tonne: collection, wash, dewatering, drying, pyrolysis, margin | None for the route choice. `units/press.py`, `units/pyrolysis.py` cover parts with other equations | port, M1.5.5 |
| `pirolisis` (1469), `grado` (1487) | Char, gas and oil split by temperature, arsenic in char, heat balance, char grade | `units/pyrolysis.py` (kinetic model, different) | port, M1.5.5 |
| `planta` (1493) | Yearly tonnes, CAPEX, 10-year NPV | `steady/tea.py`, `uncertainty/montecarlo.py::npv` (different rules) | port, M1.5.5 |
| `pyrocell_modelo` (815) | Scores 4 x 7 x 5 = 140 routes, then 2,000 normal draws on 6 inputs | `uncertainty/montecarlo.py` (LHS, 60 inputs) | port the ranking; do not port the sampler |
| `parametros`, `mkC`, `mkW`, `mkD` (1411 to 1436) | All inputs, typed in code | `registry.yaml` | data file, every value marked UNVERIFIED |
| `evaluar6ModelosEconomicos` (1072) | Six business cases | None | port, M1.5.5 |
| `motorSimulacion` (1327), `calcularSubproductosPorEtapa` (958) | Moisture stages and by-products with fixed shares | `units/press.py`, `steady/flowsheet.py` | superseded |
| `obtenerMaquinariaYCostos` (1162) | Eight machines, 0.6 power cost scaling | None | data only, UNVERIFIED (no quotes) |
| The rest (tabs, 3D, radar, exports) | Screen code | CAD, React app | no port (STACK.md: no new dashboards) |

## Files found outside the repo (not copied, see NEEDS_CARLO.md N9)

In Carlo's Downloads folder: `pyrocell_sargassum_sim.m`, `pyrocell_sargassum_sim_v2.m`, `constantes.mlx`.
- The plan papers list `pyrocell_sargassum_sim.m` as not found (SRC-11). It exists. Its values match what the papers quote: 77.5 % moisture, 10 % before pyrolysis, 450 C, 2.0 t/day.
- v2 fixes a double count of burner losses in v1. Use v2 if one of them enters the repo.
- `constantes.mlx` is the original that `constantes.m` was rebuilt from. The values they share are equal.

## Findings that shape the port (measured on this machine, 2026-12-18)

1. **The MATLAB app is a different model, not an older copy.** Python cannot be its reference. Its gate is a golden run from GNU Octave 11.3.0, which is installed here (not on PATH, under `AppData/Local/Programs/GNU Octave`). Tested 2026-12-18: the model functions run unchanged when copied out of the app file (the screen code cannot run in Octave). All 140 routes and the six business cases compute.
2. **Its inputs have no tags.** Prices, yields and removal shares are typed in code. The port must not feed `out/DECISION.md` until each input is in the registry with a tag.
3. **The slow part is the drying yard.** `dryer.yard_year` takes 2.0 s per simulated year, and Phase 1 runs 720 of them. One Monte Carlo draw takes 7.5 ms, and 6.6 ms of that is the pyrolysis ODE.
4. **The Python reference is itself only good to about 1e-9.** Its ODE solver (LSODA, rtol 1e-9) differs from a 1e-13 solution by 9.2e-11 at central values, and by up to 8.9e-10 over 60 random draws. An exact C++ kernel could fail a 1e-9 test because of Python. The parity test must run the Python side at rtol 1e-12.
5. **Random numbers stay in Python.** LHS, Sobol and the supply generator use numpy and scipy generators. C++ receives the sample matrix and evaluates it, so both engines see identical draws. MATLAB `rng(7)` draws cannot be reproduced and are not a target.
6. **Yard beds leave on a threshold.** A last-digit difference in `exp` can move a bed by one hour and change a yearly total a lot. If parity fails, report the hour and the bed. Do not loosen the tolerance.

## Rule for replacing a Python kernel

Python is the reference. `PYROCELL_ENGINE=python` is the default. A kernel may switch to C++ only after `pyrocell/tests/test_engine_parity.py` passes on `unit_200`, `unit_400` and `plant_60` at 1e-9 relative error (a zero in Python must be zero in C++). The Python kernel stays in the repo as the reference.
