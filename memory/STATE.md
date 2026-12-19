# STATE (rewrite, do not append; max 80 lines)
updated: 2026-12-18, end of run 1 (6 tasks: M0.1, M0.2, M0.3, M0.4, M1.1, M1.5.1)
branch: engine/loop (from f56c54d, never pushed)
gate M0: passed. Simulated numbers below come from git a5800df (stamped 712cb2a in the files, same code, history rewritten later), files `pyrocell/out/*/summary.json` (not in git).

## Environment
- Windows 11, Python 3.14.0, venv in `pyrocell/.venv`, 78 of 78 tests pass. numpoly must be compiled (see DECISIONS.md).
- C++: Visual Studio Build Tools 2022 (MSVC 19.44) with its own CMake. Not on PATH, `tools/verify.py` finds both.
- Local AI: `local_llm.py ping` exit 2 (no Ollama at localhost:11434). Use a haiku subagent. N1 open.
- The kit agents in `.claude/agents/` load only when the session starts inside this folder.

## Key numbers (simulated, 500 Monte Carlo draws, Sobol N 256)
| Scenario | t/day fresh | P(NPV>0) | NPV p5 / p50 / p95 (MUSD) | Central NPV, 100 % supply (MUSD) | Break-even alginate price (USD/kg) |
|---|---|---|---|---|---|
| unit_200 | 0.69 | 0.000 | -2.65 / -1.84 / -1.46 | -1.77 | 42.0 |
| unit_400 | 2.0 | 0.000 | -3.64 / -2.36 / -1.62 | -2.13 | 22.8 |
| plant_60 | 60 | 0.088 (44 of 500) | -18.89 / -9.42 / 1.72 | -2.11 | 8.8 |

- Break-even scale: 108 t/day fresh (central values, alginate 8.15 USD/kg, full supply all year).
- Top 5 Sobol total index on NPV:
  - unit_200: capex_scale_exponent 0.846, alginate_price_usd 0.112, dryer_heat_eff 0.007, external_fuel_price 0.005, sand_db 0.004
  - unit_400: capex_scale_exponent 0.634, alginate_price_usd 0.277, dryer_heat_eff 0.018, external_fuel_price 0.013, sand_db 0.005
  - plant_60: alginate_price_usd 0.808, dryer_heat_eff 0.050, external_fuel_price 0.036, capex_scale_exponent 0.017, residue_moisture_wb 0.008
- Tags in the registry: V 56, E 0, S 43, P 32, M 0 (total 131).
- Heat self-sufficiency 0.24. No drying area reaches the reliability target in 55 % of the draws.
- Time (Linux, 12 cores, 2026-12-19): Phase 1 861 s (14.4 min). `pyrocell run plant_60 --mc 5000 --sobol-n 1024` 314 s (5.2 min, one core), 1.1 GB peak.
- Profile of that run (cProfile, 450 s with overhead): Sobol 358 s, Monte Carlo 35 s, drying yard 30 s. 92 % is the pyrolysis ODE (`units/pyrolysis.batch` via scipy `solve_ivp` LSODA, 69,527 solves); `rhs` + `rates` 174 s. Under 10 min, so no C++ (DECISIONS.md).

## How to read them
- Every number is simulated. Alginate price and the CAPEX exponent are S (assumed), and they decide the result.
- Alginate yield is one fixed value (V, 0.145), so its uncertainty is not in P(NPV>0) or in Sobol.
- The small units use CAPEX scaled down from a 20,000 t DM/year reference. That is a very long extrapolation, a vendor quote is needed.

## Open findings
- Arsenic: `balances.check` compares the arsenic error with total mass. The auditor ran it: 31.1 % of the arsenic can be removed from the press outputs and the check still passes. Fix first in M1.2(a). See GAP.md.
- `balances.check` also accepts NaN as closed (`nan > tol` is False). The C++ kernel does not. Fix in Python with M1.2(a).
- Arsenic base: registry mode 61.2 mg/kg dry. Carlo's verbal figure is 74.07 mg/kg fresh (370 to 494 dry), high scenario only, no lab report.
- GAP.md: 1 done, 17 partial, 27 missing. W0 to W3 have no definition in any document (N8).
- MATLAB app is a different model with untagged prices. Octave 11.3.0 is installed and runs its model functions, so the port has a reference. See MATLAB_PORT.md.

## Next
1. M1.2(a) arsenic closure error in every report, then (b), (c), (d)
2. If runs grow past 10 min: vectorize or port `pyrolysis.rhs` first (the measured hot spot)
3. M1.3 tag M, M1.4 owners of P parameters

## Blocked (see NEEDS_CARLO.md)
- M1.2(e) wash W0 to W3: N8. N9 blocks nothing. Local AI: N1. Gates: N2 to N7.
