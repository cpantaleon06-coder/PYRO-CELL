"""ADM1 (QSDsan) CSTR versus the lumped digestion model, steady state at the same HRT.

Influent: the liquor COD is split into carbohydrate/protein/lipid/inert fractions (P priors, central
values below). COD of the organic matter comes from its elements (COD = 8*(4C/12 + H - 2O/16 - 3N/14 ... ) per kg).
"""
import json
import qsdsan as qs
from qsdsan import processes as pc, sanunits as su
from pyrocell.registry import values, ROOT
from pyrocell.units import press as pr, extraction as ex, digestion as dg
from pyrocell import balances as B

v = values()
c, l, _, _ = pr.press(pr.fresh(1, v), v)
dm = B.mass(c) - c["H2O"]; bale = dict(c); bale["H2O"] = 0.15 / 0.85 * dm
p, _ = ex.extract(bale, v)
feed = B.add(p["liquor"], l)
M = dg.M
# theoretical oxygen demand of the organic elements, kg O2
cod = 32 * (feed["C"] / M["C"] + feed["H"] / M["H"] / 4 - feed["O"] / M["O"] / 2 - 3 * feed["N"] / M["N"] / 4) / 1
Q_m3_d = feed["H2O"] / 1000                     # per tonne fresh per day
cod_mg_L = cod / Q_m3_d * 1000
frac = dict(ch=0.6, pr=0.15, li=0.05, inert=0.2)  # P, central guess
cmps = pc.create_adm1_cmps()
adm1 = pc.ADM1()
inf = qs.WasteStream("inf", T=308.15)
inf.set_flow_by_concentration(Q_m3_d, concentrations=dict(
    X_ch=cod_mg_L * frac["ch"], X_pr=cod_mg_L * frac["pr"], X_li=cod_mg_L * frac["li"], X_I=cod_mg_L * frac["inert"],
    S_IN=feed["N"] * 1e6 / Q_m3_d / 1000 * 0.2, S_cat=0.04 * 1000, S_an=0.02 * 1000), units=("m3/d", "mg/L"))
eff, gas = qs.WasteStream("eff", T=308.15), qs.Stream("gas", phase="g")
AD = su.AnaerobicCSTR("AD", ins=inf, outs=(gas, eff), model=adm1, V_liq=Q_m3_d * 20, V_gas=Q_m3_d * 2, T=308.15)
AD.set_init_conc(S_su=5, X_su=100, X_aa=100, X_fa=100, X_c4=100, X_pro=100, X_ac=300, X_h2=100)
sys = qs.System("s", path=(AD,))
sys.simulate(t_span=(0, 200), method="BDF")
ch4_kg_d = gas.imass["S_ch4"] * 24 / 1000 * 1e3 if gas.F_mass else 0.0
lum, info = dg.digest(feed, v, v["bmp_lowT_liquors"], v["k_hydrolysis_salgado"])
out = {"COD_kg": cod, "COD_mg_L": cod_mg_L, "ADM1_CH4_COD_kg_d": float(gas.imass["S_ch4"] * 24),
       "lumped_CH4_kg": info["CH4_MJ"] / 55.5, "note": "ADM1 S_ch4 is in kg COD; 4 kg COD per kg CH4"}
out["ADM1_CH4_kg_d"] = out["ADM1_CH4_COD_kg_d"] / 4
print(json.dumps(out, indent=1))
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "out/adm1_check.json").write_text(json.dumps(out, indent=1))
