"""Layer 2: the same plant as BioSTEAM units and streams, with BioSTEAM's TEA cash-flow engine.

Each element key is a pseudo chemical, so BioSTEAM streams carry exactly the flowsheet streams.
Each unit's _run calls the same unit function as Layer 1. Equipment cost correlations for these
units do not exist in the library, so CAPEX is the Flores-Mendoza scaled prior (all CAPEX is P).
"""
import biosteam as bst
import thermosteam as tmo

from pyrocell import balances as B
from pyrocell.steady import flowsheet as fs
from pyrocell.units import digestion as dg, extraction as ex, press as pr, pyrolysis as py

_MW = {"H2O": 18.015, "C": 12.011, "H": 1.008, "O": 15.999, "N": 14.007, "S": 32.06,
       "Na": 22.99, "Cl": 35.45, "ASH": 100.0, "As": 74.92}


def chemicals():
    chems = []
    for k in B.KEYS:
        ID = "Water" if k == "H2O" else f"X_{k}"
        c = tmo.Chemical(ID, search_db=(k == "H2O"), **({} if k == "H2O" else dict(phase="l", MW=_MW[k], default=True)))
        if k != "H2O":
            c.at_state("l")
        chems.append(c)
    tmo.settings.set_thermo(tmo.Chemicals(chems), skip_checks=True)


def _get(s):
    return {k: s.imass["Water" if k == "H2O" else f"X_{k}"] * 24 for k in B.KEYS}   # kg/d


def _set(s, d):
    for k in B.KEYS:
        s.imass["Water" if k == "H2O" else f"X_{k}"] = d.get(k, 0.0) / 24              # kg/h


class _Node(bst.Unit):
    _N_ins = 1
    _N_outs = 1
    _link_streams = False   # BioSTEAM default shares inlet and first outlet data; these units transform streams
    v = None

    def _load_stream_links(self):
        pass

    def _design(self):
        pass

    def _cost(self):
        pass


class Press(_Node):
    _N_outs = 3

    def _run(self):
        cake, liq, eff, _ = pr.press(_get(self.ins[0]), self.v)
        _set(self.outs[0], cake); _set(self.outs[1], liq); _set(self.outs[2], B.zero())


class Dryer(_Node):
    _N_outs = 2

    def _run(self):
        d, vap = fs.to_moisture(_get(self.ins[0]), self.v["bale_moisture_wb"])
        _set(self.outs[0], d); _set(self.outs[1], vap)


class Extraction(_Node):
    _N_outs = 4

    def _run(self):
        p, self.info = ex.extract(_get(self.ins[0]), self.v)
        for o, k in zip(self.outs, ("alginate", "fucoidan", "residue", "liquor")):
            _set(o, p[k])


class Pyrolysis(_Node):
    _N_outs = 4

    def _run(self):
        p, self.info = py.pyrolyse(_get(self.ins[0]), self.v, self.v["pyro_T_C"], self.v["pyro_tau_min"], yield_mode="registry")   # same default as flowsheet.run (route B)
        for o, k in zip(self.outs, ("char", "oil", "gas", "vapour")):
            _set(o, p[k])


class Digestion(_Node):
    _N_ins = 2
    _N_outs = 2

    def _run(self):
        p, self.info = dg.digest(B.add(_get(self.ins[0]), _get(self.ins[1])), self.v, self.v["bmp_lowT_liquors"],
                                 self.v["k_hydrolysis_salgado"], self.v["digestion_hrt_d"])
        _set(self.outs[0], p["biogas"]); _set(self.outs[1], p["digestate"])


def build(F, v, prices):
    """Build and simulate the system. prices: USD/kg for alginate, fucoidan, biochar; opex per kg fresh."""
    chemicals()
    bst.main_flowsheet.clear()
    for cls in (Press, Dryer, Extraction, Pyrolysis, Digestion):
        cls.v = v
    feed = bst.Stream("fresh"); _set(feed, pr.fresh(F, v)); feed.price = prices["opex_per_kg_fresh"]
    P1 = Press("A", ins=feed, outs=("cake", "press_liquor", "wash"))
    S1 = Dryer("S", ins=P1-0, outs=("bale", "vapour_S"))
    X1 = Extraction("X", ins=S1-0, outs=("alginate", "fucoidan", "residue", "liquor"))
    R1 = Dryer("R", ins=X1-2, outs=("residue_dry", "vapour_R"))
    P2 = Pyrolysis("P", ins=R1-0, outs=("biochar", "biooil", "pyrogas", "vapour_P"))
    D1 = Digestion("D", ins=(X1-3, P1-1), outs=("biogas", "digestate"))
    sys = bst.System("pyrocell", path=(P1, S1, X1, R1, P2, D1))
    sys.simulate()
    for ID, key in (("alginate", "alginate"), ("fucoidan", "fucoidan"), ("biochar", "biochar")):
        bst.main_flowsheet.stream[ID].price = prices[key]
    return sys


class PyroTEA(bst.TEA):
    """CAPEX and fixed costs from priors. Variable costs come from stream prices."""

    def __init__(self, system, capex, foc, **kw):
        self.capex, self.foc = capex, foc
        super().__init__(system, **kw)

    def _DPI(self, installed_equipment_cost):
        return self.capex

    def _TDC(self, DPI):
        return DPI

    def _FCI(self, TDC):
        return TDC

    def _FOC(self, FCI):
        return self.foc


def tea(sys, capex, foc, operating_days=330, IRR=0.10):
    return PyroTEA(sys, capex, foc, IRR=IRR, duration=(2027, 2047), depreciation="MACRS7", income_tax=0.30,
                   operating_days=operating_days, lang_factor=None, construction_schedule=(0.4, 0.6),
                   startup_months=6, startup_FOCfrac=1, startup_VOCfrac=0.75, startup_salesfrac=0.5,
                   WC_over_FCI=0.05, finance_interest=0, finance_years=0, finance_fraction=0)
