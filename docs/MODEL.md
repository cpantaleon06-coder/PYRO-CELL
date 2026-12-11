# Pyro-Cell model description

Status: Phase 1 (site, supply, drying). Later phases add sections here.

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
