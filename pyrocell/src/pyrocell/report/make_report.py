"""Run a scenario end to end and write markdown, figures and one self-contained HTML dashboard."""
import base64
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from scipy.optimize import brentq

from pyrocell.registry import ROOT, git_hash, params, values
from pyrocell.steady import flowsheet as fs, tea
from pyrocell.uncertainty import montecarlo as mc

LAB_PLAN = {
    "X_eq_humid_db": "Sorption isotherm (GAB) of pressed, unwashed cake at 25 to 35 C, aw 0.5 to 0.95.",
    "D_eff_ref": "Drying curve of pressed cake at real bed loading (2 to 8 kg DM/m2), with and without turning.",
    "X_critical_db": "Same drying curve test (critical moisture).",
    "cake_moisture_wb": "Press test with the real screw press on fresh Puerto Morelos sargassum.",
    "wash_water_m3_per_t": "Press and wash trial: metered wash water.",
    "bmp_lowT_liquors": "BMP of low temperature extraction liquors and of the extraction residue.",
    "as_to_alginate": "Arsenic (total and inorganic) in every stream of one extraction batch.",
    "as_to_residue": "Arsenic by stream, extraction batch.",
    "as_to_fucoidan": "Arsenic by stream, extraction batch.",
    "as_volatilized_fraction_600C": "Pyrolysis batch with As in char, condensate and gas at 450, 500, 600 C.",
    "arsenic_inorganic_fraction": "As speciation of fresh biomass.",
    "na2co3_kg_per_kgDM": "Extraction batch at several conditions, chemical consumption.",
    "ethanol_loss_kg_per_kg_alg": "Extraction batch: ethanol recovery balance.",
    "chem_acid_kg_per_tDM": "Extraction batch: acid use.",
    "residue_moisture_wb": "Extraction batch: filter cake moisture.",
    "extraction_k_per_h": "Extraction batch time series (yield vs hold time).",
    "cp_dry_solid": "DSC heat capacity of dry residue.",
    "dH_pyrolysis": "DSC or TGA-DSC of residue pyrolysis.",
    "elec_kwh_per_t_fresh": "Vendor quotes with motor ratings per node.",
    "press_kwh_per_t": "Vendor quote.",
    "salt_nacl_db": "Na and Cl in fresh biomass and in press cake.",
    "albedo_wet_sargassum": "Pyranometer pair over a drying bed.",
}


def _fig(path, fig):
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)
    return path


def _b64(p):
    return "data:image/png;base64," + base64.b64encode(Path(p).read_bytes()).decode()


def run(scenario_path, n_mc=2000, years=10, sobol_N=256):
    from pyrocell import line
    sc = line.resolve(yaml.safe_load(Path(scenario_path).read_text()))
    F, name = sc["F_t_d"], sc["name"]
    if sc.get("plant_route", "B") != "B":
        # shortcut: MC, Sobol, BioSTEAM and the dynamic layer model route B only; thread plant_route through them to report route T
        raise NotImplementedError(f"full report for plant_route {sc['plant_route']!r}; use steady.flowsheet.run(..., plant_route='T')")
    out = ROOT / "out" / name
    out.mkdir(parents=True, exist_ok=True)
    git = git_hash()
    v0 = values()
    det = fs.run(F, v0, dryer=sc["dryer"])
    base = mc.evaluate(v0, F, mc.prices_from(v0), 1.0, sc["dryer"])

    # BioSTEAM TEA at central values (full design throughput)
    from pyrocell.steady import biosteam_model as bm
    d = v0["operating_days"]
    D = det["dm_t_d"] * d
    capex = tea.CAPEX_REF * (D / tea.D_REF) ** v0["capex_scale_exponent"]
    sysm = bm.build(F, v0, dict(alginate=v0["alginate_price_usd"], fucoidan=0.0, biochar=v0["biochar_price"] / 1000,
                                opex_per_kg_fresh=tea.OPEX_T * det["dm_t_d"] / F / 1000))
    fuel = d * det["energy"]["external_fuel_MJ"] * 1e-3 * v0["external_fuel_price"]
    t = bm.tea(sysm, capex, tea.OVERHEAD + fuel, operating_days=d)
    bst_res = {"NPV_MUSD": t.NPV / 1e6, "CAPEX_MUSD": capex / 1e6}
    try:
        bst_res["IRR"] = t.solve_IRR()
    except Exception as e:  # no sign change
        bst_res["IRR"] = f"not defined ({type(e).__name__})"

    # break-even alginate price and scale at central values, full utilisation
    f_p = lambda p: mc.evaluate(v0, F, {**mc.prices_from(v0), "alginate": p}, 1.0, sc["dryer"])["NPV_MUSD"]
    p_be = brentq(f_p, 0.0, 200.0) if f_p(0) < 0 < f_p(200) else None
    f_s = lambda x: mc.evaluate(v0, x, mc.prices_from(v0), 1.0, sc["dryer"])["NPV_MUSD"]
    s_be = brentq(f_s, 0.5, 2000) if f_s(0.5) < 0 < f_s(2000) else None

    # Monte Carlo: combined, epistemic only (util fixed at its mean), aleatory only (central parameters)
    df, names = mc.run_mc(F, n=n_mc, seed=sc["seed"], dryer=sc["dryer"])
    df.assign(git=git).to_csv(out / "mc.csv", index=False)
    ale = []
    rng = np.random.default_rng(99)
    from pyrocell.site import supply as sp
    for i in range(min(n_mc, 500)):
        s = sp.daily_supply(int(rng.integers(2014, 2024)), F, np.random.default_rng(10**6 + i))
        ale.append(mc.evaluate(v0, F, mc.prices_from(v0), float(np.minimum(s, F).mean() / F), sc["dryer"])["NPV_MUSD"])
    epi = []
    for i, row in df.head(min(n_mc, 500)).iterrows():
        v = values() | {k: row[k] for k in names}
        epi.append(mc.evaluate(v, F, mc.prices_from(v), float(df.util.mean()), sc["dryer"])["NPV_MUSD"])
    conv = {k: mc.convergence(df[k].replace([np.inf, -np.inf], np.nan).dropna().to_numpy())
            for k in ("NPV_MUSD", "alginate_t", "biochar_t", "self_sufficiency")}

    S, _ = mc.sobol(F, N=sobol_N, dryer=sc["dryer"])
    st = pd.DataFrame({k: pd.Series(S[k]["ST"], index=names) for k in S}).fillna(0)
    st.assign(git=git).to_csv(out / "sobol_ST.csv")

    # dynamic layer over resampled weather years
    from pyrocell.plant import run_year
    from pyrocell.site import weather as wm
    from pyrocell.units import dryer as dr
    wx = wm.load(range(2014, 2024))
    area = mc.area_needed_m2_per_tpd(v0["X_eq_humid_db"]) * F
    dyn = []
    for y in rng.choice(range(2014, 2024), years):
        w = wx.loc[str(y)]
        supply = sp.daily_supply(int(y), F, np.random.default_rng(int(y)))
        o, info = run_year(w, supply, F, v0, dr.DryerConfig(mode="heated", heat_dT=sc["dryer_dT"], X_eq80=v0["X_eq_humid_db"]),
                           area_S=area if np.isfinite(area) else None, area_R=None, load=sc["bed_loading_kgDM_m2"])
        dyn.append({"year": int(y), "alginate_t": o.alginate_kg.sum() / 1000, "biochar_t": o.biochar_kg.sum() / 1000,
                    "overflow_t_DM": o.overflow_S_kg.sum() / 1000, "fresh_t": o.fresh_t.sum()})
    dyn = pd.DataFrame(dyn)

    # figures
    figs = {}
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.4))
    for a, k in zip(ax, ("alginate_t", "biochar_t", "NPV_MUSD")):
        a.hist(df[k], 40); a.set(title=k)
    figs["mc"] = _fig(out / "mc_hist.png", fig)
    e = det["energy"]
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.barh(["pyrolysis duty", "extraction heat", "drying heat", "supply: pyro gas+oil", "supply: biogas"],
            [e["pyro_duty_MJ"], e["extraction_MJ"], e["drying_MJ"], (e["pyrogas_MJ"] + e["oil_MJ"]) * 0.8, e["biogas_MJ"] * 0.85])
    ax.set(xlabel="MJ per day", title=f"Heat balance, external fuel {e['external_fuel_MJ']:.0f} MJ/d")
    figs["energy"] = _fig(out / "energy.png", fig)
    wtr = det["water_m3"]
    fig, ax = plt.subplots(figsize=(6, 3.4)); ax.barh(list(wtr), list(wtr.values())); ax.set(xlabel="m3 per day", title="Water")
    figs["water"] = _fig(out / "water.png", fig)
    asb = {k: 1000 * x for k, x in det["arsenic_kg"].items()}
    fig, ax = plt.subplots(figsize=(6, 3.4)); ax.barh(list(asb), list(asb.values())); ax.set(xlabel="g As per day", title="Arsenic routing (partitions are P)")
    figs["arsenic"] = _fig(out / "arsenic.png", fig)
    top = st["NPV_MUSD"].sort_values().tail(12)
    fig, ax = plt.subplots(figsize=(6, 4)); ax.barh(top.index, top.values); ax.set(xlabel="Sobol total index", title="NPV drivers")
    figs["tornado"] = _fig(out / "tornado_npv.png", fig)
    fig, ax = plt.subplots(figsize=(6, 3.4))
    ax.hist(ale, 30, alpha=0.6, label="aleatory only"); ax.hist(epi, 30, alpha=0.6, label="epistemic only")
    ax.legend(); ax.set(xlabel="NPV MUSD", title="Uncertainty split")
    figs["split"] = _fig(out / "uncertainty_split.png", fig)
    figs["area"] = ROOT / "out/phase1/area_vs_reliability.png"

    reg = params()
    rank = st.max(axis=1).sort_values(ascending=False)
    measure = [(n_, float(rank[n_]), reg[n_]["tag"], LAB_PLAN.get(n_, "Literature search or vendor quote."))
               for n_ in rank.index if reg[n_]["tag"] in ("P", "S")][:15]
    cannot = [(n_, float(rank[n_])) for n_ in rank.index if reg[n_]["tag"] == "P" and rank[n_] > 0.01]

    q = lambda k: df[k].replace([np.inf, -np.inf], np.nan).quantile([0.05, 0.5, 0.95]).round(2).tolist()
    summ = {"scenario": name, "git": git, "F_t_d": F, "deterministic_central": {k: base[k] for k in base},
            "closure_central": det["checks"], "energy_breakdown_central": det["energy_breakdown"], "water_central": det["water"], "biosteam_tea_central": bst_res, "breakeven_alginate_USD_kg": p_be, "breakeven_scale_t_d": s_be,
            "P_NPV_gt_0": float((df.NPV_MUSD > 0).mean()), "mc_n": len(df), "convergence_rel_change_last10pct": conv,
            "p5_p50_p95": {k: q(k) for k in ("alginate_t", "biochar_t", "self_sufficiency", "NPV_MUSD", "util", "As_alginate_mgkg")},
            "area_infeasible_share": float(np.isinf(df.area_m2).mean()),
            "dynamic_years": dyn.to_dict("records"), "NPV_sd_aleatory": float(np.std(ale)), "NPV_sd_epistemic": float(np.std(epi))}
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=float))

    md = [f"# Pyro-Cell scenario {name} ({F} t/day fresh)", "", f"Git {git}. Monte Carlo n = {len(df)}. Supply module is tag S (assumed) in every result.", "",
          "## Products and uncertainty (p5 / p50 / p95)", ""]
    md += [f"- {k}: {v}" for k, v in summ["p5_p50_p95"].items()]
    md += ["", "## Economics", "",
           f"- Probability NPV > 0: {summ['P_NPV_gt_0']:.2f}. No single IRR is promised.",
           f"- Central values, BioSTEAM TEA: NPV {bst_res['NPV_MUSD']:.2f} MUSD, IRR {bst_res['IRR'] if isinstance(bst_res['IRR'], str) else round(bst_res['IRR'], 3)}, CAPEX {bst_res['CAPEX_MUSD']:.2f} MUSD (P prior).",
           f"- Break-even alginate price at central values: {p_be if p_be is None else round(p_be, 2)} USD/kg crude product.",
           f"- Break-even scale at central values: {s_be if s_be is None else round(s_be, 1)} t/day fresh.",
           f"- NPV standard deviation, aleatory only: {summ['NPV_sd_aleatory']:.2f} MUSD; epistemic only: {summ['NPV_sd_epistemic']:.2f} MUSD.",
           "", "## Energy, water, arsenic (central values, per day)", "",
           f"- Self-sufficiency {e['self_sufficiency']:.2f}. External fuel {e['external_fuel_MJ']:.0f} MJ/day.",
           f"- Electricity by equipment {det['energy_breakdown']['electrical']['total_equipment_kWh']:.0f} kWh/day vs lump {det['energy_breakdown']['electrical']['lump_kWh']:.0f} kWh/day (ratio {det['energy_breakdown']['electrical']['elec_ratio_equipment_to_lump']:.2f}); thermal kept apart.",
           f"- Drying: {det['energy_breakdown']['thermal']['drying']['MJ_per_kg_water']:.2f} MJ/kg water, efficiency {det['energy_breakdown']['thermal']['drying']['efficiency']:.2f}. Gas energy available after conditioning {det['energy_breakdown']['gases']['available_heat_MJ']:.0f} of {det['energy_breakdown']['gases']['raw_chemical_MJ']:.0f} MJ/day raw.",
           f"- Press: {det['energy_breakdown']['press']['hours_needed_h_d']:.1f} h/day needed of {det['energy_breakdown']['press']['operating_h_d']:.0f} h/day ({'keeps up' if det['energy_breakdown']['press']['keeps_up'] else 'CANNOT KEEP UP'}).",
           f"- Water: {json.dumps({k: round(x, 2) for k, x in wtr.items()})} m3/day.",
           f"- Wash water: {det['water']['fresh_m3_per_t']:.2f} m3 fresh per t fresh sargassum, {det['water']['recovered_share']:.0%} recovered, recirculated Na {det['water']['na_g_L']:.1f} g/L and Cl {det['water']['cl_g_L']:.1f} g/L (limit {det['water']['na_limit_g_L']:.0f}, above: {det['water']['na_above_limit']}), purge {det['water']['purge_m3_d']:.2f} m3/day, arsenic removed at plant scale {det['water']['as_removed_kg_d']*1000:.1f} g/day ({det['water']['as_removed_share']:.0%}). Loop parameters are S or P.",
           f"- Closure (whole plant, central values): mass {det['checks'][0]['mass_rel']:.1e}, arsenic {det['checks'][0]['As_rel']:.1e} of the arsenic input (limit 1e-6).",
           f"- Arsenic mg/kg: {json.dumps({k: round(x, 1) for k, x in det['arsenic_mgkg'].items()})}. No food or fertilizer limit was verified in the sources opened, so no pass or fail is stated.",
           f"- Drying area for 95 % reliability (heated air, Phase 1 surrogate): {base['area_m2']:.0f} m2 at central X_eq. Share of draws where no area works: {summ['area_infeasible_share']:.2f}.",
           "", "## Dynamic layer over sampled weather years", "", dyn.round(2).to_markdown(index=False), "",
           "## What to measure next (ranked by largest Sobol total index over the outputs)", "",
           "| parameter | max ST | tag | test |", "|---|---|---|---|"]
    md += [f"| {a} | {b:.3f} | {c} | {d_} |" for a, b, c, d_ in measure]
    md += ["", "## What this model cannot tell you yet", "",
           "These P parameters move at least one output (Sobol total index above 0.01). Until they are measured, the outputs above are priors, not predictions:", ""]
    md += [f"- {a} (ST {b:.3f})" for a, b in cannot] or ["- none above threshold"]
    (out / "REPORT.md").write_text("\n".join(md) + "\n")

    html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
            f"<title>Pyro-Cell {name}</title><style>:root{{--bg:#fff;--fg:#1a1a1a}}@media (prefers-color-scheme:dark){{:root{{--bg:#16181c;--fg:#e8e8e8}}}}",
            "body{background:var(--bg);color:var(--fg);font:15px/1.5 system-ui;max-width:1100px;margin:auto;padding:16px}img{max-width:100%;background:#fff}table{border-collapse:collapse}td,th{border:1px solid #888;padding:2px 6px}</style></head><body>"]
    import markdown as _m  # noqa
    html.append(_m.markdown("\n".join(md), extensions=["tables"]))
    for k, p in figs.items():
        html.append(f"<h3>{k}</h3><img alt='{k}' src='{_b64(p)}'>")
    html.append("</body></html>")
    (out / "dashboard.html").write_text("\n".join(html))
    return summ
