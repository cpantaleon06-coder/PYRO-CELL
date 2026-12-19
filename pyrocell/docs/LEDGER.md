# Parameter ledger

Generated from params/registry.yaml. Do not edit by hand.

Counts: V 56, E 1, S 60, P 44 (total 161).

Order: by tag (P, S, E, V). Ranking by influence comes after the Phase 5 sensitivity run.

| name | value or distribution | unit | tag | source | notes |
|---|---|---|---|---|---|
| arsenic_inorganic_fraction | {'type': 'uniform', 'low': 0.1, 'high': 0.9} | - | P | none |  |
| press_kwh_per_t | {'type': 'uniform', 'low': 2, 'high': 20} | kWh/t fresh | P | none |  |
| wash_water_m3_per_t | {'type': 'uniform', 'low': 0.5, 'high': 5} | m3/t fresh | P | none |  |
| wash_salt_pickup | {'type': 'uniform', 'low': 0.2, 'high': 0.8} | share of fresh Na and Cl | P | none | share of the sea salt on the fresh biomass dissolved by the wash, at any recycle_fraction; needs a wash test |
| as_to_wash_effluent | {'type': 'uniform', 'low': 0.0, 'high': 0.3} | share of total As | P | none | share of fresh As dissolved into the wash water at plant liquid/solid ratio, at any recycle_fraction; lab value as_removal_hotwater_90C is 90 C lab scale, not this |
| water_na_limit_g_L | {'type': 'uniform', 'low': 5, 'high': 40} | g Na/L | P | none | Na in recirculated wash water above which wash efficiency or equipment is at risk; needs a test, no source read |
| as_removal_in_plant | {'type': 'uniform', 'low': 0.0, 'high': 0.884} | share of total As | P | PARAMREG_20261213 | removal at plant liquid/solid ratio is not measured; Parameter Register v1 says charge the heat and wastewater of any hot wash |
| hot_wash_water_m3_per_t | {'type': 'uniform', 'low': 2, 'high': 40} | m3/t fresh | P | none | 40 is the lab ratio scaled (arsenic report, E); low value needs a test with low liquid/solid ratio and liquor reuse |
| hot_wash_heat_recovery | {'type': 'uniform', 'low': 0.0, 'high': 0.7} | - | P | none | heat exchanger on wash liquor; no quote |
| albedo_wet_sargassum | {'type': 'uniform', 'low': 0.05, 'high': 0.25} | - | P | none |  |
| X_critical_db | {'type': 'uniform', 'low': 1.0, 'high': 3.0} | kg/kg DM | P | none |  |
| page_n | {'type': 'uniform', 'low': 0.8, 'high': 1.4} | - | P | none |  |
| X_eq_humid_db | {'type': 'uniform', 'low': 0.15, 'high': 0.6} | kg/kg DM | P | none | no seaweed isotherm found for this biomass; salts make high values plausible. GAB/Henderson coefficients pending lab. |
| D_eff_ref | {'type': 'lognormal', 'median': 1e-10, 'gsd': 5} | m2/s | P | none | Le Loeuff diffusivities not accessible |
| chem_acid_kg_per_tDM | {'type': 'uniform', 'low': 5, 'high': 100} | kg/t DM | P | none |  |
| as_partition_alginate | {'type': 'uniform', 'low': 0.0, 'high': 0.3} | - | P | none |  |
| cp_dry_solid | {'type': 'uniform', 'low': 1.2, 'high': 2.0} | kJ/kg/K | P | none |  |
| dH_pyrolysis | {'type': 'uniform', 'low': -0.5, 'high': 1.5} | MJ/kg | P | none |  |
| as_volatilized_fraction_600C | {'type': 'uniform', 'low': 0.1, 'high': 0.9} | - | P | HE2018 | HE2018 (mangrove) shows metals retained in char at 623-723 K and released at 823 K; not sargassum |
| bmp_lowT_liquors | {'type': 'uniform', 'low': 20, 'high': 250} | L CH4/kg VS | P | none | TNO did not digest low temperature liquors |
| salt_nacl_db | {'type': 'uniform', 'low': 0.02, 'high': 0.12} | kg/kg DM | P | none | TNO reports K, Na, Ca, Mg as main ash cations; NaCl share of DM not reported |
| wash_sand_removal | {'type': 'uniform', 'low': 0.5, 'high': 0.95} | - | P | none |  |
| press_salt_to_liquor | {'type': 'uniform', 'low': 0.2, 'high': 0.6} | - | P | none | dissolved salt follows water removed in press; this is the share beyond water-proportional removal set to 0 in base |
| press_as_to_liquor | {'type': 'uniform', 'low': 0.0, 'high': 0.2} | - | P | none |  |
| press_dm_loss | {'type': 'uniform', 'low': 0.0, 'high': 0.05} | kg/kg DM | P | none | VINCENT: liquor 0 to 0.5 Brix |
| press_throughput_t_h | {'type': 'uniform', 'low': 0.2, 'high': 1.0} | t fresh/h per press | P | none | range requested from vendors in docs/plan-maestro/RFQ-paquete-cotizaciones.md (RFQ-01); a spec we ask for, not a quote; closes with the RFQ-01 20 kg trial |
| extraction_k_per_h | {'type': 'uniform', 'low': 0.5, 'high': 3} | 1/h | P | none | no time series found; Y_inf reached within the stated hold |
| na2co3_kg_per_kgDM | {'type': 'uniform', 'low': 0.1, 'high': 0.6} | kg/kg DM | P | none |  |
| ethanol_loss_kg_per_kg_alg | {'type': 'uniform', 'low': 0.5, 'high': 5} | kg/kg alginate | P | none |  |
| as_to_alginate | {'type': 'uniform', 'low': 0.0, 'high': 0.3} | share of As in | P | none |  |
| as_to_fucoidan | {'type': 'uniform', 'low': 0.0, 'high': 0.2} | share of As in | P | none |  |
| as_to_residue | {'type': 'uniform', 'low': 0.2, 'high': 0.8} | share of As in | P | none |  |
| residue_moisture_wb | {'type': 'uniform', 'low': 0.7, 'high': 0.85} | kg/kg wet | P | none | wet residue after filtration |
| gate_as_limit_food_mgkg | 3.0 | mg/kg | P | none | limit for total As in food additives NOT FOUND in sources opened; placeholder only, do not cite |
| elec_kwh_per_t_fresh | {'type': 'uniform', 'low': 30, 'high': 150} | kWh/t fresh | P | none | all nodes together |
| pump_wash_kwh_per_t | {'type': 'uniform', 'low': 0.2, 'high': 2} | kWh/t wash water | P | none | needs pump quote with head and flow |
| pump_extraction_kwh_per_t | {'type': 'uniform', 'low': 0.2, 'high': 2} | kWh/t extraction liquid | P | none | slurry pumps; needs quote |
| pump_digester_kwh_per_t | {'type': 'uniform', 'low': 0.3, 'high': 3} | kWh/t digester feed | P | none | feed and recirculation pumps; needs quote |
| mixer_kwh_per_t | {'type': 'uniform', 'low': 0.5, 'high': 5} | kWh/t extraction liquid | P | none | extraction agitators; needs quote with motor rating |
| conveyor_kwh_per_t | {'type': 'uniform', 'low': 0.5, 'high': 5} | kWh/t fresh | P | none | conveyors and augers; needs quote |
| dryer_fan_kwh_per_t_evap | {'type': 'uniform', 'low': 10, 'high': 60} | kWh/t water evaporated | P | none | air fans of the heated-air dryer; needs quote |
| digester_wall_loss_frac | {'type': 'uniform', 'low': 0.05, 'high': 0.4} | share of warm-up heat | P | none | tank wall loss, needs insulation design |
| pyrogas_conditioning_loss | {'type': 'uniform', 'low': 0.02, 'high': 0.15} | share of pyrolysis gas and oil chemical energy | P | none | tar and condensate removal; needs pilot |
| biogas_conditioning_loss | {'type': 'uniform', 'low': 0.01, 'high': 0.08} | share of CH4 energy | P | none | H2S and moisture removal (flare of purge, slip); needs quote |
| site_lat | 20.85 | deg | S | user | user stated, Puerto Morelos area, NOT VERIFIED against a map |
| site_lon | -86.88 | deg | S | user | user stated; 20.85N 86.88W is near Puerto Morelos coast, NOT VERIFIED |
| operating_days | {'type': 'triangular', 'low': 300, 'mode': 330, 'high': 350} | d/yr | S | user |  |
| fresh_moisture_wb | {'type': 'triangular', 'low': 0.77, 'mode': 0.8, 'high': 0.83} | kg/kg wet | S | PARAMREG_20261213; VINCENT | CONFLICT. Parameter Register v1: 80 % +/- 3 points. Vendor range 78-84 %, basis not stated; lab confirmation not found. 57.9 % shade-rested sample (RICA2026) excluded as a fresh-design value RICA2026 cites ~70 % (Davis 2021) and measured 57.9 % after shade rest; morphotype tissue 56.6-72.9 % (RICA2026) |
| ash_db | {'type': 'uniform', 'low': 0.18, 'high': 0.375} | kg/kg DM | S | RICA2026; TNO2026; CHIKANI2022 | CONFLICT. RICA 17.9 % (control) and 21.9 % (wash-dry); CHIKANI 22.22 %; TNO 36.4 % / 37.5 % DW TNO reports 36-37.5 % ash with no sand; RICA ~18-22 %. Factor 2 spread kept as uniform prior. |
| arsenic_total_db | {'type': 'triangular', 'low': 40, 'mode': 61.2, 'high': 90} | mg/kg DM | S | BINGI2026 | CONFLICT. BINGI cites 61.2 mg/kg total As (literature, Table 1). User value 74.2 mg/kg NOT VERIFIED. Cisneros-Ramos 89 mg/kg NOT VERIFIED. 74.2 (user) vs 61.2 (BINGI literature); inorganic fraction unknown, P |
| cake_moisture_centrifuge_case | 0.6 | kg/kg wet | S | user | sensitivity case only (old app 'centrifuge' stage); no measured source; NOT VERIFIED |
| press_fail_cake_moisture_wb | 0.87 | kg/kg wet | S | user | user recalls old vendor page with 13 % solids; NOT VERIFIED |
| recycle_fraction | {'type': 'triangular', 'low': 0.0, 'mode': 0.0, 'high': 0.8} | share of wash effluent water | S | none | mode 0 = one pass wash, today's base case; recycle above 0 is only sampled in the Monte Carlo. Purge fraction is derived: purge = 1 - recycle (water leaves only by purge, so no separate purge param) |
| falling_rate_model | page | - | S | none | Le Loeuff and Lopez Callejas not opened; no thin-layer data in hand to choose by held-out error |
| Ea_drying | {'type': 'triangular', 'low': 20, 'mode': 35.8, 'high': 50} | kJ/mol | S | user | user quotes Lopez Callejas 2024 = 35.8, source blocked (403), NOT VERIFIED |
| bed_loading_kgDM_m2 | {'type': 'uniform', 'low': 1, 'high': 8} | kg DM/m2 | S | none |  |
| old_drying_rate | 3 | kg water/m2/d | S | user | old model, NOT VERIFIED, replaced |
| drying_rate_design | {'type': 'triangular', 'low': 3, 'mode': 3, 'high': 5} | kg water/m2/d | S | PARAMREG_20261213 | area sizing only: base 3 (conservative), 5 only as forced-air or heated sensitivity. The Penman-Monteith yard model stays the reference for hourly runs. Closes with a drying curve on real cake |
| biochar_yield_bale | {'type': 'triangular', 'low': 0.396, 'mode': 0.52, 'high': 0.684} | kg char/kg dry feed | S | PARAMREG_20261213; CHEATHAM2026 | whole dried sargassum to node P (route T). Range 39.6-68.4 % dry basis from papers at 350-800 C (Raj 2026 S. wightii 600 C = 39.6 %; Cheatham 2026 400 C = 68.39 %). 450-600 C range 42.8-64.45 %. Mode 52 % = Parameter Register v1 working value; it equals Cheatham at 800 C, NOT 600 C (600 C = 64.45 %). Source file biochar/rendimiento-biochar-sargazo-v0.md |
| biochar_yield_residue | {'type': 'uniform', 'low': 0.3, 'high': 0.55} | kg char/kg dry feed | S | ADR-001 | extraction residue to node P (routes B, C). No peer-reviewed batch yield for alginate-extraction residue found (biochar/rendimiento-biochar-sargazo-v0.md, 2026-12-15). 30 % = TGA to 800 C (Caldera 2025), not a batch yield. No central value approved: report runs at 0.30 and 0.55 |
| pyro_volatiles_energy_dry | {'type': 'triangular', 'low': 2.9, 'mode': 2.9, 'high': 7.02} | MJ/kg dry feed | S | PARAMREG_20261213; MILLEDGE2015 | syngas + biocrude energy available to the burner. Base 2.9 = Milledge 400 C as cited in the app (not reopened), conservative. 7.02 = by difference in an earlier simulation, source NOT FOUND in project files |
| biochar_yield_450_pmc4391317 | {'type': 'uniform', 'low': 0.49, 'high': 0.62} | kg/kg | S | user | PMC4391317 blocked, NOT VERIFIED |
| gas_energy_per_kg_residue | {'type': 'uniform', 'low': 0.5, 'high': 3.0} | MJ/kg | S | user | old model 1.02, NOT VERIFIED |
| alginate_price_usd | {'type': 'triangular', 'low': 1.65, 'mode': 8.15, 'high': 13.35} | USD/kg | S | user | earlier work, NOT VERIFIED |
| biochar_price | {'type': 'uniform', 'low': 200, 'high': 800} | USD/t | S | user | 543 earlier, NOT VERIFIED |
| capex_ref | 30.772 | MUSD at 20000 t DM/yr | S | FLORES2025 | NOT VERIFIED this session |
| opex_ref | 11.662 | MUSD/yr | S | FLORES2025 | NOT VERIFIED this session |
| capex_scale_exponent | {'type': 'uniform', 'low': 0.5, 'high': 0.8} | - | S | TNO2026 | TNO uses 0.6 |
| crf | 0.177 | 1/yr | S | user |  |
| fixed_overhead | 150000 | USD/yr | S | user |  |
| supply_monthly_shape | [0.3, 0.4, 0.6, 0.8, 1.0, 1.3, 1.4, 1.3, 1.1, 0.7, 0.4, 0.3] | relative | S | URIBE2022; CHAVEZ2020 | shape chosen to follow peak Jun-Sep (URIBE2022 summary), decline from October; no monthly numbers in any source |
| supply_monthly_autocorr_lag1 | {'type': 'uniform', 'low': 0.2, 'high': 0.8} | - | S | URIBE2022 | significant autocorrelation lags 1-4 months, coefficient > 0.2 |
| supply_zero_year_prob | {'type': 'uniform', 'low': 0.1, 'high': 0.3} | - | S | URIBE2022 | low years 2016-2017 in 2014-2020 series |
| sand_db | {'type': 'uniform', 'low': 0.0, 'high': 0.15} | kg/kg DM | S | none | beach collection contamination; no data |
| extraction_alkali_T_C | {'type': 'uniform', 'low': 25, 'high': 60} | C | S | none | TNO alkaline step temperature read as room temperature, NOT VERIFIED |
| extraction_heat_recovery | {'type': 'uniform', 'low': 0.0, 'high': 0.7} | - | S | none |  |
| residue_ash_frac | {'type': 'uniform', 'low': 0.1, 'high': 0.4} | kg/kg product | S | TNO2026 | high-T residue 10.0 %, 15.5 % at scale; low-T residue not read |
| bale_moisture_wb | 0.15 | kg/kg wet | S | user |  |
| pyro_T_C | 500 | C | S | none | design choice |
| pyro_tau_min | {'type': 'uniform', 'low': 30, 'high': 90} | min | S | none | design variable; time constant 54 min at 500 C (E from FAROBIE2022) |
| pyro_Ea_shift | {'type': 'triangular', 'low': -5, 'mode': 0, 'high': 20} | kJ/mol | S | FAROBIE2022; LOPEZSOSA2020; MONG2020 | TGA Ea 19 to 186 kJ/mol conflict; shift on batch-fit Ea for sensitivity only |
| digestion_hrt_d | {'type': 'uniform', 'low': 15, 'high': 30} | d | S | none |  |
| dryer_heat_eff | {'type': 'uniform', 'low': 0.3, 'high': 0.7} | - | S | none | share of supplied heat that evaporates water in heated-air dryer |
| digester_capex_usd_m3 | 600 | USD/m3 working | S | params/biogas_plant.yaml (250 to 600 for 2000 m3 tanks) | top of the range: small tanks cost more per m3; concrete tank, double-membrane holder, heating, flare. Flores 2025 CAPEX is alginate only (Case I), so the digesters are added apart, NOT VERIFIED |
| pyro_capex_ref_musd | 2.6 | MUSD at pyro_capex_ref_t_dm_y | S | DESNZ 2025, Biowaste to biochar, Invica (assets.publishing.service.gov.uk ... biowaste-to-biochar-cpl.pdf, p. 46) | GBP 1 M off-the-shelf equipment (rotary kiln, dryer, oxidiser, feed handling) + GBP 1 M installation at 10,000 t DM/yr, x 1.30 USD/GBP; their GBP 2 M groundworks and building left out (the PyroCell building is in the scaled CAPEX). Scaled down with capex_scale_exponent, NOT VERIFIED below about 1,000 t/yr |
| pyro_capex_ref_t_dm_y | 10000 | t DM feed/yr | S | DESNZ 2025, Biowaste to biochar, Invica | commercial plant design basis |
| hp_smer | 2.0 | kg water/kWh e | S | seaweed heat pump dryer 2.61 kg/kWh at 46 C, 40 % RH (Seaweed Heat Pump Dryer with Latent Heat and Cooling Energy Recovery); kelp knots 1.63 kg/kWh | closed-loop heat pump dryer in the existing cart chambers; 2.0 central between the two, NOT VERIFIED for sargassum |
| hp_capex_usd_kw | 1500 | USD/kW e | S | none | heat pump dryer package per kW of compressor, NOT VERIFIED |
| flue_heat_recovery | 0.6 | - | S | none | share of burner flue loss recovered as hot water by an economizer (flue cooled to about 60 C), NOT VERIFIED |
| recovery_capex_usd_kw | 150 | USD/kW | S | none | gas-air and water-air exchangers, NOT VERIFIED |
| chp_eff_el | 0.38 | - | S | none | biogas engine, small unit, NOT VERIFIED |
| chp_eff_th | 0.43 | - | S | none | jacket and exhaust heat to hot water, NOT VERIFIED |
| chp_capex_usd_kwe | 2000 | USD/kWe | S | none | engines under 100 kWe, about twice the 250 kWe price, NOT VERIFIED |
| chp_om_usd_kwh | 0.015 | USD/kWh e | S | none |  |
| press_operating_h_per_d | 20 | h/d | S | none | hours per day the press line can run (cleaning, shift changes); one press |
| T_ambient_C | {'type': 'triangular', 'low': 24, 'mode': 27, 'high': 31} | C | S | none | Puerto Morelos feed temperature, NOT VERIFIED; 27 C is an assumed mean |
| T_digester_C | {'type': 'uniform', 'low': 35, 'high': 40} | C | S | none | mesophilic range, design choice |
| extraction_loss_frac | {'type': 'uniform', 'low': 0.05, 'high': 0.25} | share of extraction heat | S | none | tank and piping loss, NOT VERIFIED |
| biogas_burner_eff | 0.85 | - | S | none | same as the boiler 0.85 hardcoded in flowsheet.py, NOT VERIFIED |
| elec_price | {'type': 'uniform', 'low': 0.08, 'high': 0.2} | USD/kWh | S | none |  |
| external_fuel_price | {'type': 'uniform', 'low': 10, 'high': 25} | USD/GJ | S | none | LPG or diesel heat, NOT VERIFIED |
| eur_usd | 1.08 | USD/EUR | S | none | conversion for TNO prices, NOT VERIFIED for 2026 |
| carbon_credit_price | {'type': 'uniform', 'low': 0, 'high': 150} | USD/t CO2e | S | none | optional scenario only |
| pyro_T_onset_C | {'type': 'uniform', 'low': 150, 'high': 250} | C | S | none | rates set to zero below onset; FAROBIE2022 kinetics alone convert 4.5 % in 10 h at 25 C (fails limiting case) |
| cake_dried_share | 0.22 | - | E | supply_monthly_shape | share of the year's supply above the constant feed rate, stored as dry bales for the off-season; the rest goes wet from the press to extraction |
| power_hourly_start_year | 2001 | yr | V | POWERDOCS |  |
| hhv_feed | {'type': 'triangular', 'low': 13.5, 'mode': 14.4, 'high': 14.8} | MJ/kg | V | RICA2026; FAROBIE2022; LOPEZSOSA2020 | RICA 14.8/14.2, FAROBIE 14.46, LOPEZSOSA 13.5-13.8; basis not stated in any of them |
| ult_C_daf | 42.4 | wt% daf | V | FAROBIE2022 | Table 1 |
| ult_H_daf | 5.86 | wt% daf | V | FAROBIE2022 |  |
| ult_N_daf | 2.72 | wt% daf | V | FAROBIE2022 |  |
| ult_S_daf | 2.78 | wt% daf | V | FAROBIE2022 |  |
| ult_O_daf | 46.24 | wt% daf | V | FAROBIE2022 |  |
| bulk_density_dry | 136 | kg/m3 | V | LOPEZSOSA2020 | after sun drying to 20 % moisture |
| cake_moisture_wb | {'type': 'triangular', 'low': 0.71, 'mode': 0.72, 'high': 0.74} | kg/kg wet | V | VINCENT; PARAMREG_20261213 | vendor trial, weak; working value 72 % (Parameter Register v1). P for our biomass |
| as_removal_hotwater_90C | 0.884 | share of total As | V | CISNEROS2024 | 90 C, 15 min: 62.2 -> 7.2 mg/kg DM (1 - 7.2/62.2). Lab scale |
| as_removal_hotwater_citric | {'type': 'uniform', 'low': 0.971, 'high': 0.987} | share of total As | V | CISNEROS2024 | 90 C 15 min + citric acid 0.4 % 60 C 2 h: 89.0 -> 2.6 and 62.2 -> 0.8 mg/kg DM. Lab scale |
| drying_validation_case | {'X0_pct': 57.9, 'X1_pct': 18.1, 'hours': 36, 'days': 3, 'T_C': [26, 38], 'RH_pct': [74, 82]} | mixed | V | RICA2026 | Table I and Table III Table III titled % dry weight but MS+ASH+VM+FC sums to 100 so values are as-received (wet basis). Loading, thickness and irradiance not reported. |
| Y_alginate_lowT | 0.145 | kg/kg DM | V | TNO2026 | Table 3, 145 +/- 3 g/kg |
| Y_crude_fucoidan_lowT | 0.043 | kg/kg DM | V | TNO2026 |  |
| Y_actual_fucoidan_lowT | 0.018 | kg/kg DM | V | TNO2026 | text: actual yield 18 g/kg |
| Y_residue_lowT | 0.407 | kg/kg DM | V | TNO2026 |  |
| Y_crude_fucoidan_highT | 0.027 | kg/kg DM | V | TNO2026 |  |
| Y_alginate_highT | 0.024 | kg/kg DM | V | TNO2026 | high temperature route alginate yield 24 g/kg |
| LS_extraction | [10, 20] | g/g DM | V | TNO2026 | LS 10 and LS 20 used in different steps |
| crude_alginate_rsm_max | 0.454 | kg/kg DM | V | BINGI2026 | CONFLICT. RSM predicted 45.4 %, confirmed 44.2 %, CRUDE before purification crude 44 % (BINGI) vs 14.5 % (TNO) vs 12-19 % (MOHAMMED2018): crude vs purified basis differs |
| alginate_purity_3stage | {'type': 'uniform', 'low': 0.71, 'high': 0.74} | - | V | MOHAMMED2018 |  |
| alginate_yield_3stage | {'type': 'uniform', 'low': 0.12, 'high': 0.16} | kg/kg DM | V | MOHAMMED2018 |  |
| pyro_Ea1 | 21.83 | kJ/mol | V | FAROBIE2022 |  |
| pyro_Ea2 | 26.77 | kJ/mol | V | FAROBIE2022 |  |
| pyro_Ea3 | 26.31 | kJ/mol | V | FAROBIE2022 |  |
| pyro_A1 | 0.00822 | 1/s (disputed) | V | FAROBIE2022 | CONFLICT. Table 2 says s-1, Eq 7 text says min-1 |
| pyro_A2 | 0.00197 | 1/s (disputed) | V | FAROBIE2022 |  |
| pyro_A3 | 0.023 | 1/s (disputed) | V | FAROBIE2022 |  |
| biooil_yield_data | {'400_10': 11.05, '400_30': 20.57, '400_50': 28.28, '500_10': 18.46, '500_30': 29.86, '500_50': 30.42} | wt% | V | FAROBIE2022 |  |
| Ea_tga_lopezsosa | 186.03 | kJ/mol | V | LOPEZSOSA2020 | Horowitz-Metzger, Z = 5.76e5 min-1 at 1173 K while Ea at 550 K (inconsistent) |
| Ea_tga_mong | 19.09 | kJ/mol | V | MONG2020 | A = 0.537 s-1 |
| char_C_daf_500 | 52.58 | wt% daf | V | FAROBIE2022 |  |
| char_hhv | {'type': 'uniform', 'low': 23.12, 'high': 25.89} | MJ/kg | V | FAROBIE2022 |  |
| char_BET | {'type': 'uniform', 'low': 4.28, 'high': 5.68} | m2/g | V | FAROBIE2022 |  |
| biochar_yield_cheatham_400 | 0.6839 | kg char/kg dry feed | V | CHEATHAM2026 | 30 min, dry wt% |
| biochar_yield_cheatham_600 | 0.6445 | kg char/kg dry feed | V | CHEATHAM2026 | 30 min, dry wt% |
| biochar_yield_cheatham_800 | 0.5191 | kg char/kg dry feed | V | CHEATHAM2026 | 30 min, dry wt% |
| bmp_raw_TNO | 23.5 | m3 CH4/t VS | V | TNO2026 |  |
| bmp_hydrolysate_highT_TNO | 153.3 | m3 CH4/t VS | V | TNO2026 |  |
| bmp_residue_TNO | 79.7 | m3 CH4/t VS | V | TNO2026 |  |
| bmp_raw_salgado | 83.45 | L CH4/kg VS | V | SALGADO2022 | CONFLICT. Table 7 swaps RB and SF values |
| bmp_liquid_salgado | 159.7 | L CH4/kg VS | V | SALGADO2022 |  |
| k_hydrolysis_salgado | 0.115 | 1/d | V | SALGADO2022 | raw biomass |
| bmp_control_chikani | 224.19 | L CH4/kg VS | V | CHIKANI2022 | CONFLICT. 3 to 10 times TNO raw (23.5) |
| alginate_price_TNO | 8 | EUR/kg | V | TNO2026 |  |
| fucoidan_price_TNO | 30 | EUR/kg | V | TNO2026 |  |
| qroo_collected_2025 | 96000 | t | V | NMAS2026 | news, weak |
| qroo_expected_2026 | 119000 | t | V | NMAS2026 |  |
| removal_2015_cancun_pmorelos | 2360 | m3/km | V | URIBE2022 | cited Rodriguez-Martinez 2016 |
| beach_collection_2018_peak | 4500 | m3/km/month | V | CHAVEZ2020 | Mar-Aug 2018 mean, range 700-31500 |
| extraction_acid_T_C | 50 | C | V | TNO2026 | fucoidan step 50 C, 3 h, pH 4.5 |
| extraction_acid_time_h | 3 | h | V | TNO2026 |  |
| extraction_LS_acid | 10 | g/g DM | V | TNO2026 |  |
| extraction_LS_alkali | 20 | g/g DM | V | TNO2026 |  |
| alginate_ash_frac | 0.243 | kg/kg product | V | TNO2026 | high-T alginate ash 24.31 % DW; low-T alginate ash not read, used as proxy (S use) |
| fucoidan_ash_frac | 0.238 | kg/kg product | V | TNO2026 | crude fucoidan high-T 23.8 % DW, proxy |

## Sources not opened

- LELOEUFF2023: https://hal.univ-brest.fr/hal-04319989v1 (Anubis bot protection)
- LOPEZCALLEJAS2024: https://doi.org/10.34117/bjdv10n6-090 (HTTP 403)
- CASTRO2022: https://link.springer.com/article/10.1007/s40243-022-00224-1 (redirect to login)
- PMC4391317: https://pmc.ncbi.nlm.nih.gov/articles/PMC4391317/ (reCAPTCHA interstitial)
- LOPEZAGUILAR2021: https://investigacion.unirioja.es/documentos/60d69c0e93a5ba1687c95fa9/f/6220b2b55fa07802f2a54ad3.pdf (not attempted yet (Phase 4))
- MND2026: Mexico News Daily, October 2026 (no URL given)
- INDONESIA_ULVA: unknown (no citation given)
