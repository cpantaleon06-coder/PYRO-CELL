# DECISIONS (max 4 lines each; newest last; max 120 lines)
Format: date | decision | reason | source

2026-12-18 | One product: Pyro-Cell Engine (digital twin plus lab loop plus decision page) | Carlo wants one useful executable thing, not many dashboards | chat 2026-12-18
2026-12-18 | Stack locked in STACK.md; React app and Vercel site frozen | Avoid rebuild, follow Master Plan section 13 | Master Plan v1.0
2026-12-18 | Local AI only for summaries, quote-checked extraction, Spanish first drafts | Small GPU, accuracy risk | STACK.md
2026-12-18 | Windows install: `numpoly` has no cp314 wheel, so it is compiled. Run pip inside `vcvars64.bat` with `DISTUTILS_USE_SDK=1` | Plain pip did not find the compiler. Pinned versions unchanged, 78 of 78 tests pass on Python 3.14.0 | M0.1
2026-12-18 | MATLAB removed, C++17 in `engine/` replaces it for numeric kernels. Python stays the reference and the default | Approved by Carlo in chat | STACK.md, PLAN.md M1.5
2026-12-18 | Port order: drying yard, then pyrolysis ODE and sampling loop, then the MATLAB route model | Measured cost: 2.0 s per yard year, 6.6 of 7.5 ms per Monte Carlo draw in the ODE | docs/engine/MATLAB_PORT.md
2026-12-18 | Parity test runs the Python ODE at rtol 1e-12 | At the current rtol 1e-9 Python itself is off by up to 8.9e-10, so a correct kernel could fail | docs/engine/MATLAB_PORT.md
2026-12-18 | Sampling (LHS, Sobol, supply) stays in Python; C++ evaluates the sample matrix | Same draws in both engines, no extra random library | docs/engine/MATLAB_PORT.md
2026-12-18 | The Master Plan file is confidential: local only, in `.gitignore`. Secrets go in `.env` (already ignored) | The GitHub repo is public. Other machines need a copy of the file by hand | Carlo in chat
2026-12-19 | MATLAB is legacy (`legacy/matlab/`, with the old `cpp/` port), not ported. C++ not needed yet; CMake step removed from verify until a kernel is ported | plant_60 with mc 5000 and Sobol 1024 runs in 5.2 min (< 10 min rule); hot spot is the pyrolysis ODE | Carlo correction 2026-12-18, STATE.md
2026-12-19 | No drying yard (not on the ground, not on the roof) and no solar air collector. Wet extraction in season (only the seasonal surplus, 22 % of the year, is dried and stored as bales) plus flue, vapour and biochar heat recovery to hot water; fuel-heated cart dryer for the rest. Hybrid heat pump dryer costs the same and stays as an option. Digesters sized by the model: 1 (M200, 94 m3), 2 (M400, 272 m3), 3 (M800, 681 m3) | The yard needed more land than the building; a 1-8 kWe engine is not a real product; wet extraction halves the water to evaporate without space | Carlo 2026-12-19; docs/plan-maestro/energia-propia-v0.md
2026-12-19 | Digesters added to CAPEX apart at 600 USD/m3 (S); roof solar thermal collectors removed from M800 | Flores 2025 CAPEX is the alginate plant only (Case I, no digestion, no pyrolysis); the collectors were never sized or modelled | Flores-Mendoza and Lopez-Arenas 2025, Processes 13:1916
