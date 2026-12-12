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
n_ic = max(feed["Na"] / 22.99 - feed["Cl"] / 35.45, 0)   # kmol carbonate left from Na2CO3 (as HCO3-)
# organic part only: remove HCO3- (1 C, 1 H, 3 O per kmol) before the oxygen demand
C_org, H_org, O_org = feed["C"] - 12.011 * n_ic, feed["H"] - 1.008 * n_ic, feed["O"] - 3 * 15.999 * n_ic
cod = 32 * (C_org / M["C"] + H_org / M["H"] / 4 - O_org / M["O"] / 2 - 3 * feed["N"] / M["N"] / 4)
Q_m3_d = feed["H2O"] / 1000                     # per tonne fresh per day
cod_mg_L = cod / Q_m3_d * 1000
frac = dict(ch=0.6, pr=0.15, li=0.05, inert=0.2)  # P, central guess
cmps = pc.create_adm1_cmps()
adm1 = pc.ADM1()
inf = qs.WasteStream("inf", T=308.15)
inf.set_flow_by_concentration(Q_m3_d, concentrations=dict(
    X_ch=cod_mg_L * frac["ch"], X_pr=cod_mg_L * frac["pr"], X_li=cod_mg_L * frac["li"], X_I=cod_mg_L * frac["inert"],
    S_IN=feed["N"] * 1e6 / Q_m3_d / 1000 * 0.2,
    # ions from the feed itself (Na from Na2CO3 extraction, Cl from HCl). The Na not paired with Cl is
    # still carbonate, so S_IC = that excess as HCO3- (S: the CO2 lost at neutralisation is unknown)
    # S_cat and S_an have MW 1 in QSDsan, so "mg/L" means mmol/L: divide by molar mass
    S_cat=feed["Na"] * 1e6 / Q_m3_d / 1000 / 22.99, S_an=feed["Cl"] * 1e6 / Q_m3_d / 1000 / 35.45, S_IC=n_ic / Q_m3_d * 12 * 1000), units=("m3/d", "mg/L"))
eff, gas = qs.WasteStream("eff", T=308.15), qs.Stream("gas", phase="g")
AD = su.AnaerobicCSTR("AD", ins=inf, outs=(gas, eff), model=adm1, V_liq=Q_m3_d * 20, V_gas=Q_m3_d * 2, T=308.15)
AD.set_init_conc(S_su=5, X_su=100, X_aa=100, X_fa=100, X_c4=100, X_pro=100, X_ac=300, X_h2=100)
sys = qs.System("s", path=(AD,))
sys.simulate(t_span=(0, 200), method="BDF")
gas = AD.outs[0]   # QSDsan replaces the outlet object, so read it back from the unit
lum, info = dg.digest(feed, v, v["bmp_lowT_liquors"], v["k_hydrolysis_salgado"])
out = {"COD_kg": cod, "COD_mg_L": cod_mg_L, "ADM1_CH4_COD_kg_d": float(gas.imass["S_ch4"] * 24),
       "lumped_CH4_kg": info["CH4_MJ"] / 55.5, "pH": float(eff.pH), "S_ac_mg_L": float(eff.iconc["S_ac"]),
       "note": "ADM1 S_ch4 is in kg COD; 4 kg COD per kg CH4. ADM1 has no Na inhibition term."}
out["ADM1_CH4_kg_d"] = out["ADM1_CH4_COD_kg_d"] / 4
print(json.dumps(out, indent=1))
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "out/adm1_check.json").write_text(json.dumps(out, indent=1))
