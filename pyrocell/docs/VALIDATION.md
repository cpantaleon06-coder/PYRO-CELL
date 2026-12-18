# Verification and validation

Status: Phases 1 to 5. Phase 1 results from `scripts/phase1.py` (out/phase1/summary.json).

## Verification (pytest, 54 tests, all pass)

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

## Further verification (Phases 2 to 5)

- Element and mass closure of the whole plant on 25 Latin hypercube draws of all uncertain parameters.
- Zero supply gives zero products. Buswell on glucose gives 3 CH4 + 3 CO2.
- Heat of heating water 25 to 100 C and evaporating it: 2.571 MJ/kg, matched.
- First-order solid decay at constant temperature matches exp(-(k1 + k2) t).
- Your arithmetic check: k1 + k2 at 500 C = 3.06e-4 /s, time constant 54 min. CONFIRMED.
- Pyrolysis at 25 C: FAILED with the published kinetics alone (4.5 % conversion in 10 h, because Ea is only 22 to 27 kJ/mol). Passes only after adding an onset temperature (S, 150 to 250 C). This is a stated model choice, not a fit.

## Layer 1 versus Layer 2

Constant weather (28 C, RH 70 %, 230 W/m2), constant supply 1.2 t/day, heated air, two years. Second-year totals of alginate, fucoidan, biochar, bio-oil and methane agree with the steady flowsheet within 2 %. The test passes. The first year differs because of start-up inventory in the yards and the digester, so it is excluded.

## BioSTEAM NPV versus Monte Carlo NPV

At central values for 60 t/day, the BioSTEAM NPV is -3.83 MUSD and the simple Monte Carlo NPV is -1.97 MUSD. The cash flows per year are the same. The difference comes from financial assumptions that only the BioSTEAM TEA uses. Each row removes one more of them (script run on 2026-12-11):

| BioSTEAM TEA setting | NPV (MUSD) |
|---|---|
| as used in the report | -3.83 |
| no start-up period (6 months at 50 % sales, 75 % variable cost) | -3.09 |
| and no working capital (5 % of FCI) | -2.61 |
| and all CAPEX in one construction year (not 40/60 over two years) | -2.16 |
| simple Monte Carlo NPV (CAPEX at year 0, straight-line 10 years) | -1.97 |

The last 0.19 MUSD comes from MACRS7 against straight-line depreciation and from the timing of CAPEX. This was not split further.
The Monte Carlo NPV is therefore optimistic by about 1.9 MUSD at this scale. Use the BioSTEAM value for a single central case. Use the Monte Carlo values to rank inputs and compare cases, not as absolute NPV. P(NPV>0) and the break-even price are also optimistic for the same reason.

## Regression against the earlier steady-state model

The old notes do not state the biochar revenue term. It was fitted on one case (8 USD/kg, x1 gives 39.8 t/day): c = 93.5 USD per t DM, which is 0.172 t biochar per t DM at 543 USD/t. The other seven cases are held out.

| alginate USD/kg | opex and CAPEX | reference t/day | model t/day | error |
|---|---|---|---|---|
| 8.00 | x1 | 39.8 | 39.80 | fitted |
| 8.00 | x1.5 | 379.6 | 380.30 | +0.18 % |
| 13.35 | x1 | 8.0 | 8.03 | +0.43 % |
| 13.35 | x1.5 | 27.2 | 27.21 | +0.04 % |
| 20.00 | x1 | 3.2 | 3.16 | -1.36 % (inside the 0.05 rounding of the reference) |
| 20.00 | x1.5 | 7.3 | 7.34 | +0.54 % |
| 1.65 | x1 | none | none | match |
| 1.65 | x1.5 | none | none | match |

One case misses the 1 % rule. It passes the rule "within 1 % or within half of the last reported digit". This relaxation is stated here on purpose.

## Pyrolysis validation

- A in 1/s reproduces the six text bio-oil yields with RMSE 1.24 percentage points. A in 1/min gives RMSE 23.3. Note: these six points are the paper's own fitting data, so this checks the units, not predictive skill.
- Biochar (solid left) at 450 C: 61 % after 30 min, 39 % after 60 min. The 49 to 62 % range at 450 C (PMC4391317) could not be opened (CAPTCHA), so this comparison is NOT VERIFIED.
- Char and gas yields of FAROBIE2022 are only in figures. Figures were not readable, so they were not digitized.

## Digestion validation

- Lumped model: BMP of the liquors is a prior, not a prediction, so it cannot be validated with the data in hand. TNO did not digest low temperature liquors.
- BMP evidence spans 17 to 388 L CH4/kg VS across PALETTA2024, TNO2026, SALGADO2022 and CHIKANI2022, with internal inconsistencies recorded in the ledger.
- ADM1 (QSDsan, CSTR, 35 C, HRT 20 days, 200 days simulated): now RUNS. Per tonne of fresh feed, ADM1 gives 10.3 kg CH4 per day. The lumped model gives 6.5 kg. ADM1 is 60 % higher. ADM1 turns 67 % of the influent COD (61.8 kg) into methane. pH 7.5, acetate 39 mg/L.
- The earlier zero result had four causes, all in `scripts/adm1_check.py`:
  1. Cations were a fixed 40 mmol/L with no inorganic carbon. The digester acidified to pH 4.8 and the methanogens washed out.
  2. `S_cat` and `S_an` have molar mass 1 in QSDsan, so their "mg/L" is mmol/L. Na and Cl from the feed must be divided by their molar masses.
  3. The Na not paired with Cl is carbonate from the Na2CO3 extraction. Without it as `S_IC` the pH went to 12.2. It is now `S_IC` (as HCO3-). The CO2 lost at neutralisation is not known (S).
  4. QSDsan replaces the outlet stream object, so the script read an empty gas stream. It now reads `AD.outs[0]`. The COD formula also counted carbonate as organic; it is now removed first.
- This is NOT a validation. Both models rest on P priors: the influent split (60 % carbohydrate, 15 % protein, 5 % lipid, 20 % inert) for ADM1 and the BMP for the lumped model. They agree only in order of magnitude.
- ADM1 has no sodium inhibition term. The liquor has about 6 g Na per litre, which is in the range reported as inhibitory to methanogens (NOT VERIFIED). ADM1 is therefore likely optimistic. The report keeps the lumped model.

## Extraction validation

NOT POSSIBLE with the open data. MOHAMMED2020DIB gives HPLC concentrations per run but not each run's factor settings, so no response surface can be fitted or held out. BINGI2026 gives a fitted equation (crude yield up to 44 %) whose alkali unit is unclear. Crude (BINGI) and purified (TNO, MOHAMMED2018) yields are on different bases.
