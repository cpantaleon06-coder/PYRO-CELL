# Verification and validation

Status: Phase 1. Results from `scripts/phase1.py`, stored in `out/phase1/summary.json`.

## Verification (pytest, 12 tests, all pass)

- Water ledger of every bed step and of the yard closes (relative error below 1e-6; observed about 1e-16).
- No sun and RH 100 %: no drying.
- Infinite yard area: no overflow. Zero supply: zero output.
- Moisture never falls below the isotherm value X_eq.
- Analytical: humidity ratio at 25 C and 50 % RH; latent heat conversion; Henderson anchor.
- Lumped and detailed models agree when internal diffusion is fast (D = 1e-6 m2/s).

## Validation case: RICA2026 solar drying (not used for calibration)

Paper: 57.9 % to 18.1 % moisture (as-received basis, see ledger note) in 36 h of sun over 3 days, 26 to 38 C, RH 74 to 82 %. Loading not reported.
Model: open bed, 60 random 3-day windows of 12 daytime hours from 2014 to 2023, nights stored.

| X_eq80 prior | loading kg DM/m2 | final moisture wb, p10 / p50 / p90 | reproduces 18.1 %? |
|---|---|---|---|
| low 0.15 | 0.5 | 0.090 / 0.224 / 0.797 | yes in good-weather windows |
| low 0.15 | 1 | 0.091 / 0.199 / 0.798 | yes in good-weather windows |
| low 0.15 | 2 | 0.106 / 0.215 / 0.663 | yes in good-weather windows |
| low 0.15 | 4 | 0.176 / 0.300 / 0.687 | only p10 |
| central 0.35 | 4 | 0.236 / 0.328 / 0.661 | no |
| high 0.60 | 0.5 to 4 | p10 at least 0.28 | no |

Reading: the observed endpoint is reachable only if X_eq at aw 0.8 is near the low end of the prior and the bed is thin (2 kg DM/m2 or less). The p90 values reflect rainy windows; the paper had no rain. This is evidence, not proof, that the central isotherm prior is too high for washed sargassum. The prior was NOT changed after this result. A measured isotherm (pressed, unwashed cake) closes it.

## Lumped versus detailed bed model

RMSE of mean X (kg/kg DM) over 240 h, 1 March 2019, X_eq80 low:

| loading | D_eff 1e-10 | D_eff 1e-9 |
|---|---|---|
| 2 kg DM/m2 | 1.51 | 0.72 |
| 5 kg DM/m2 | 1.59 | 1.00 |

FAILS as a surrogate in this D range: with slow internal diffusion the surface dries first and the bed then dries much slower than the lumped model says. The lumped model is optimistic unless beds are turned often or D_eff is above about 1e-8 m2/s. D_eff is P. Until it is measured, lumped results for the yard are a lower bound on area.

## Pending validation (later phases)

Pyrolysis bio-oil yields, digestion BMP curves, extraction response surface.
