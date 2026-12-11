"""Phase 1 study: weather, supply, drying validation, lumped vs detailed, yard area vs reliability."""
import json
import subprocess
from dataclasses import replace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from pyrocell.registry import ROOT
from pyrocell.site import supply as sp, weather as wm
from pyrocell.units import dryer as d

OUT = ROOT / "out/phase1"
OUT.mkdir(parents=True, exist_ok=True)
YEARS = range(2014, 2024)
df = wm.load(YEARS)
res = {"git": subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()}
XEQ = {"low": 0.15, "central": 0.35, "high": 0.60}   # X_eq80 prior range from registry (P)

# 1. weather summary and FAO-56 cross-check
et0 = wm.fao56_et0_hourly(df)
ep = d.e_pot(df, d.DryerConfig())[0].clip(lower=0)
m = pd.DataFrame({"ET0_mm_d": et0, "Epot_open_kg_m2_d": ep, "rain_mm_d": df.rain_mm, "RH": df.RH_pct / 24})
mon = m.groupby(df.index.month).sum() / (len(df) / 24 / 12)
res["monthly_weather"] = mon.round(2).to_dict()

# 2. validation: RICA2026, 57.9 % -> 18.1 % wb in 36 sunlit hours (3 days x 12 h), nights stored
X0v, X1v = d.wb_to_db(0.579), d.wb_to_db(0.181)
day = df[(df.index.hour >= 13) & (df.index.hour < 25)]  # 8 to 19 h local (UTC-5)
dates = sorted(set(day.index.normalize()))
rng = np.random.default_rng(7)
val = {}
for tag, xe in XEQ.items():
    cfg = d.DryerConfig(X_eq80=xe)
    for load in [0.5, 1, 2, 4]:
        finals = []
        for i in rng.choice(len(dates) - 3, 60, replace=False):
            w = day[(day.index >= dates[i]) & (day.index < dates[i] + pd.Timedelta(days=3))].iloc[:36]
            X = np.array([X0v])
            for r in w.to_dict("records"):
                X, _, _ = d.step_lumped(X, load, r, cfg)
            finals.append(d.db_to_wb(X[0]))
        val[f"Xeq80={xe} load={load}"] = [round(float(np.percentile(finals, q)), 3) for q in (10, 50, 90)]
res["validation_RICA_final_wb_p10_p50_p90"] = val

# 3. lumped vs detailed, open bed, 10 days from 1 March 2019, cake to target
cfg = d.DryerConfig(X_eq80=XEQ["low"])
w = df.loc["2019-03-01":"2019-03-10"]
X0, Xt = d.wb_to_db(0.725), d.wb_to_db(0.15)
cmp = {}
fig, ax = plt.subplots(figsize=(7, 4))
for load in [2, 5]:
    xl = d.run_lumped(w, X0, load, cfg, -1, max_hours=240)
    for D in [1e-10, 1e-9]:
        xd = d.run_detailed(w, X0, load, cfg, D_ref=D, hours=240)
        n = min(len(xl), len(xd))
        cmp[f"load={load} D={D}"] = round(float(np.sqrt(np.mean((xl[:n] - xd[:n]) ** 2))), 3)
        ax.plot(d.db_to_wb(xd), "--", label=f"detailed L={load} D={D:g}")
    ax.plot(d.db_to_wb(xl), label=f"lumped L={load}")
ax.axhline(0.15, c="k", lw=0.5)
ax.set(xlabel="hour from 1 Mar 2019", ylabel="moisture, wet basis", title="Lumped vs detailed bed (X_eq80 low)")
ax.legend(fontsize=7); fig.tight_layout(); fig.savefig(OUT / "lumped_vs_detailed.png", dpi=120)
res["lumped_vs_detailed_rmse_Xdb"] = cmp

# 4. yard area vs reliability, pilot 1.2 t/d fresh, stochastic supply, 10 weather years
areas = [100, 200, 300, 400, 600, 800, 1200, 1600]
modes = {"open": dict(mode="open"), "greenhouse": dict(mode="greenhouse"), "heated15": dict(mode="heated", heat_dT=15)}
cap = 1.2
rows = []
for y in YEARS:
    s = np.minimum(sp.daily_supply(y, cap, np.random.default_rng(y)), cap)
    dm = s * 1000 * 0.20   # E: 200 kg DM per t fresh at 80 % moisture
    for mname, kw in modes.items():
        for tag, xe in XEQ.items():
            c = d.DryerConfig(X_eq80=xe, **kw)
            for A in areas:
                r, led = d.yard_year(df.loc[str(y)], dm, A, 4.0, c, X0, Xt)
                assert led["rel_closure"] < 1e-6
                op = r[dm.reindex(r.index).fillna(0) > 0]
                rows.append(dict(year=y, mode=mname, xeq=tag, area=A,
                                 reliability=float((op.overflow_kg <= 1e-9).mean()),
                                 baled_frac=float(r.baled_kg.sum() / max(dm.sum(), 1)),
                                 offspec_frac=float(r.offspec_kg.sum() / max(dm.sum(), 1))))
Y = pd.DataFrame(rows)
Y.to_csv(OUT / "yard_area_reliability.csv", index=False)
g = Y.groupby(["mode", "xeq", "area"])[["reliability", "baled_frac", "offspec_frac"]].mean().reset_index()
need = {}
for (mname, tag), h in g.groupby(["mode", "xeq"]):
    ok = h[(h.reliability >= 0.95) & (h.baled_frac >= 0.9)]
    need[f"{mname}/{tag}"] = (int(ok.area.min()) / cap) if len(ok) else None
res["area_m2_per_tpd_for_95pct_and_90pct_baled"] = need
fig, axs = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
for ax, (mname, _) in zip(axs, modes.items()):
    for tag in XEQ:
        h = g[(g["mode"] == mname) & (g.xeq == tag)]
        ax.plot(h.area / cap, h.reliability, "o-", label=f"rel., Xeq {tag}")
        ax.plot(h.area / cap, h.baled_frac, "x:", label=f"baled, Xeq {tag}")
    ax.axhline(0.95, c="k", lw=0.5); ax.set(title=mname, xlabel="m2 per t/d fresh")
axs[0].set_ylabel("share"); axs[0].legend(fontsize=6); fig.tight_layout(); fig.savefig(OUT / "area_vs_reliability.png", dpi=120)

# 5. supply and weather plots
fig, ax = plt.subplots(2, 1, figsize=(8, 5))
for y in [2015, 2018, 2020]:
    ax[0].plot(sp.daily_supply(y, cap, np.random.default_rng(y)).values, lw=0.8, label=str(y))
ax[0].axhline(cap, c="k", lw=0.5); ax[0].set(ylabel="t fresh/d available", title="Supply generator (tag S)"); ax[0].legend()
mon[["ET0_mm_d", "Epot_open_kg_m2_d", "rain_mm_d"]].plot.bar(ax=ax[1]); ax[1].set(xlabel="month", ylabel="mm/d")
fig.tight_layout(); fig.savefig(OUT / "supply_weather.png", dpi=120)

(OUT / "summary.json").write_text(json.dumps(res, indent=1, default=str))
print(json.dumps({k: v for k, v in res.items() if k != "monthly_weather"}, indent=1))
print(mon.round(2))
