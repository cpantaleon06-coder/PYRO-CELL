# Pyro-Cell model description

Status: Phases 1 to 5.

## Site and weather (`site/weather.py`)

- Source: NASA POWER hourly point API, community RE, time standard UTC, years 2014 to 2023.
- Codes (checked on a live response, 2026-12-10): T2M, RH2M, WS10M, PS, ALLSKY_SFC_SW_DWN, ALLSKY_SFC_LW_DWN, PRECTOTCORR.
- With community RE, radiation is Wh/m2 per hour. This equals the mean W/m2 in that hour.
- Missing values (-999) are filled by linear interpolation up to 6 hours. None occurred in 2014 to 2023.
- POWER is satellite and reanalysis data. Its published bias for this site is NOT VERIFIED.
- FAO-56 hourly Penman-Monteith (eq. 53) gives reference ET as a cross-check. Net longwave uses the POWER downward longwave, not the FAO empirical form.
- Weather generator: resample whole calendar years. Wet and dry stress years come from the top or bottom third by annual rain.

## Supply (`site/supply.py`), whole module tag S

No downloadable arrival series exists in the sources opened. The generator is:

s(d) = C * shape(month) * I_year * exp(z_d)

- shape: relative monthly pattern, peak June to September, decline from October (registry `supply_monthly_shape`, S).
- I_year: lognormal year intensity. A low year (I about 0.15) occurs with probability `supply_zero_year_prob` (S).
- z: AR(1) in log space, 21 day memory, log standard deviation 0.6 (S).
- Zero-arrival spells of 3 to 10 days start with 2 % daily probability (S).
- Composition (moisture, ash, arsenic) is sampled from registry distributions.

## Drying (`units/dryer.py`)

State per bed: dry mass m_d, moisture X (kg water/kg DM, dry basis), loading (kg DM/m2), age.

Lumped model:

dX/dt = -E_pot(t) * beta(X) * A / m_d

- E_pot: Penman-Monteith with zero surface resistance, kg/m2/h. Rn = (1 - albedo) SW + 0.97 LW - 0.97 sigma T_air^4. Aerodynamic resistance ra = 208 / u2 s/m (FAO form, S for a bed).
- beta(X) = 1 for X >= X_c. Below X_c: ((X - X_eq)/(X_c - X_eq))^n times an Arrhenius factor (Ea, T_ref 30 C), capped at 1.
- X_eq: Henderson isotherm, X_eq = (-ln(1 - aw)/c)^(1/n), anchored so X_eq(aw 0.8) = X_eq80. No isotherm for sargassum was found: X_eq80 is P with range 0.15 to 0.60.
- Drying stops at X_eq. Below X_eq, dew can rewet up to X_eq.
- Rain: an open bed takes all hourly rain up to a cap X_max = 4 (S). Covered options take no rain.
- Integration: explicit, 4 substeps per hour, with the flux limited so X never crosses X_eq.

Detailed model: 1D Fick diffusion in a slab of thickness L = loading / rho_dm (rho_dm 150 kg DM/m3, S). No flux at the bottom. The top cell loses E_pot * beta(X_surface). D_eff is P (1e-10 to 1e-9 m2/s tested). Solved hourly with scipy BDF.

Dryer options:

| mode | change to the air and surface |
|---|---|
| open | ambient air, full sun, rain |
| greenhouse | SW x 0.75, wind x 0.5, no rain (S) |
| forced | SW x 0.75, air speed at least 2 m/s, no rain (S) |
| heated | as forced, air heated by dT at constant humidity ratio (flue heat, Phase 3 links the energy) |

Yard: FIFO beds on a fixed area. A new bed is laid at 08:00 local if free area exists. Cake that does not fit overflows. A bed leaves at X <= X_target (15 % wet basis) or after 30 days as off-spec. The water ledger (in, evaporated, baled, off-spec, inventory) closes to below 1e-6 every run.

Limits:
- The falling-rate form and its exponent are not fitted. The thin-layer papers that hold the data could not be opened (see LEDGER).
- No bed turning model. Turning is implicit in the lumped model (well mixed bed).
- Fan power and heat duty of forced and heated modes are not yet computed (Phase 3).
- Salt crust effects on evaporation are not modelled.

## Streams and closure (`balances.py`)

Every stream is a dict of kg for H2O, C, H, O, N, S, Na, Cl, ASH, As. Each unit calls `check(ins, outs)`. It fails if total mass or any element (H and O inside water included) differs by more than 1e-6 of the input mass. The whole plant is checked the same way on every run, including every Monte Carlo draw used in the tests.

## Feed and press, node A (`units/press.py`)

- Fresh feed: moisture, ash, NaCl, sand and arsenic from registry distributions. Organic matter has the FAROBIE2022 ultimate analysis (daf).
- Wash removes a share of the sand (P). Wash water passes to effluent unchanged.
- Press: cake moisture is a random variable (71 to 74 %, VINCENT, weak). Dissolved Na and Cl leave in the same share as water. A small organic loss and an As share go to the liquor (P).
- Switch `fail=True`: cake moisture 87 % (NOT VERIFIED recollection of an older vendor page).
- No pressure to moisture curve (P).

## Extraction, node X (`units/extraction.py`)

- Route: TNO2026 low temperature acidic step (50 C, 3 h, LS 10) then alkaline step (LS 20).
- Yields: Y(t) = Y_inf (1 - exp(-k t)), scaled so the TNO hold times give TNO yields (alginate 0.145, crude fucoidan 0.043, residue 0.407 kg/kg DM). k is P.
- The response surface was NOT fitted (see VALIDATION.md).
- Product organic matter carries the feed ultimate analysis (S). Ash share of products from TNO high temperature data used as a proxy.
- Chemicals: Na2CO3, HCl and ethanol make-up (all P amounts) enter with their elements. Na2CO3 and HCl leave in the liquor.
- Heat: Q = sum over steps (LS m_DM cp_w dT) (1 - heat recovery) plus 1 kg water per kg product evaporated in product drying (S).
- Arsenic partitions to alginate, fucoidan and residue are P. The rest goes to the liquor.

## Pyrolysis, node P (`units/pyrolysis.py`)

- Kinetics: solid to liquid (k1), solid to gas (k2), liquid to gas (k3), Arrhenius, FAROBIE2022 Table 2. A is read in 1/s (the 1/min reading fails, see VALIDATION.md).
- Onset temperature (S, 150 to 250 C): rates are zero below it, because the batch-fit law converts solid at 25 C.
- Ea shift (S, -5 to +20 kJ/mol) covers the conflict with TGA values (19 to 186 kJ/mol).
- Reactor: plug flow with a linear 10 min solid heat-up to wall temperature, then hold.
- Char is the solid left at the end. The scheme has no char floor, so long residence drives char to zero. This is a known limit of the published model.
- Char elements from FAROBIE2022 Table 1 (interpolated, daf). Gas mass split is S (CO2 55 %, CO 25 %, CH4 12 %, H2 2 %, H2S 6 %). Oil is the element difference. Where the difference is negative, gas is reduced (flagged).
- Ash, Na, Cl stay in char (S). As volatilization rises linearly from 0 at 350 C to the P share at 600 C.
- Heat duty: sensible heat of dry solid (cp P) + heating and evaporating feed water + reaction heat (P) + 15 % losses (S). Burner efficiency 0.8 (S). Bio-oil HHV 25 MJ/kg (S, NOT VERIFIED).

## Digestion, node D (`units/digestion.py`)

- Lumped CSTR: conversion X = k HRT / (1 + k HRT). Methane = BMP VS X. BMP of low temperature liquors is P (20 to 250 L/kg VS).
- Elements close through Buswell stoichiometry on the feed's own C, H, O, N, S. Degraded share D is set to match the BMP methane.
- All degraded S becomes H2S (upper bound). NH3 stays in the digestate.
- Limit: carbonate carbon from Na2CO3 is counted as organic carbon in Buswell. This overstates VS.
- ADM1 (QSDsan 1.5.5): `scripts/adm1_check.py` gives 10.3 kg CH4 per tonne fresh per day, 60 % above the lumped model. It is a cross-check only: no sodium inhibition, and the influent split is P (see VALIDATION.md). The report uses the lumped model.

## Film, node F (`units/film.py`)

Placeholder, LOW CONFIDENCE. Glycerol 0.3, CaCl2 0.02 kg/kg alginate, 10 % loss, casting water evaporated at 60 % efficiency. All S.

## Water, node W

The flowsheet reports water in (fresh, wash, extraction) and out (drying vapour, pyrolysis vapour, digestate, wash effluent). Condensate is not a product: no quality data (P).

## Layer 2: steady flowsheet and BioSTEAM (`steady/`)

- `flowsheet.run(F, v)` connects A, S, X, R, P, D (and F if asked) for one day.
- `biosteam_model.py` builds the same units as BioSTEAM units. Each element key is a pseudo chemical. Each unit's `_run` calls the same function as the flowsheet. Stream flows match the flowsheet to round-off.
- Library cost correlations do not exist for these units, so CAPEX is the Flores-Mendoza value scaled with the exponent prior (all CAPEX is P). The BioSTEAM TEA engine computes NPV and IRR (MACRS7, 30 % tax, 20 years, 10 % discount).
- Heat demand includes heated-air drying (evaporated water x 2.45 MJ/kg / dryer efficiency). External fuel = demand minus supply (pyro gas and oil at 0.8, biogas at 0.85).

## Layer 1: dynamic plant (`plant.py`)

Hourly yards for S and R (Phase 1 model), daily bale inventory with an extraction capacity limit, residue yard, and a CSTR digester with an hourly volatile-solids pool. Chemistry after drying is linear in mass, so per-kg factors come from the flowsheet.

## Economics (`steady/tea.py`, `uncertainty/montecarlo.py`)

- Revenue: crude alginate x price (S, 1.65 to 13.35 USD/kg) + biochar x price (S). Fucoidan price 0 in the base case. No tipping fee.
- Opex: 583 USD per t DM (Flores-Mendoza, NOT VERIFIED) + external fuel + 150,000 USD/yr overhead.
- Monte Carlo NPV: after-tax constant cash flow, straight-line depreciation over 10 years, 20 years, 10 %.
- Carbon credits: price parameter exists (S). The scenario is NOT implemented yet.

## Uncertainty

- Epistemic: all S and P parameters with distributions (LHS, scipy qmc).
- Aleatory: supply utilization from the supply generator with a random year and seed.
- The report gives the NPV spread for each source alone, and the combined distribution.
- Sobol total indices (SALib, Saltelli sampling, N = 256, first and total order) for NPV, alginate, biochar and self-sufficiency.
