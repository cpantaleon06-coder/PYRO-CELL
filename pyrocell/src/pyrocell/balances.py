"""Streams as element dictionaries, and closure checks.

A stream is a dict of kg per key. Keys:
  H2O            liquid or vapour water
  C, H, O, N, S  elements in organic matter (and in gases other than water)
  Na, Cl         from salt and chemicals
  ASH            other inorganic matter (minerals, sand)
  As             arsenic
Mass closure is the sum of all keys. Element closure counts the H and O inside H2O.
"""
KEYS = ("H2O", "C", "H", "O", "N", "S", "Na", "Cl", "ASH", "As")
MH, MO, MW = 1.008, 15.999, 18.015


def zero():
    return dict.fromkeys(KEYS, 0.0)


def add(*streams):
    out = zero()
    for s in streams:
        for k, v in s.items():
            out[k] += v
    return out


def scale(s, f):
    return {k: v * f for k, v in s.items()}


def mass(s):
    return sum(s.values())


def elements(s):
    e = {k: v for k, v in s.items() if k != "H2O"}
    e["H"] += s["H2O"] * 2 * MH / MW
    e["O"] += s["H2O"] * MO / MW
    return e


def closure(ins, outs):
    """Closure errors kept as numbers: total mass and largest element relative to total input,
    arsenic relative to the arsenic input (a trace element would hide inside a mass-relative error)."""
    a, b = elements(add(*ins)), elements(add(*outs))
    tot = max(mass(add(*ins)), 1e-12)
    return {"mass_rel": abs(sum(a.values()) - sum(b.values())) / tot,
            "element_rel_max": max(abs(a[k] - b[k]) for k in a) / tot,
            "As_in_kg": a["As"], "As_out_kg": b["As"],
            "As_rel": abs(a["As"] - b["As"]) / a["As"] if a["As"] > 0 else 0.0}


def check(ins, outs, tol=1e-6, name="unit"):
    """Raise if total mass or any element does not close within tol (relative to total input)."""
    a, b = elements(add(*ins)), elements(add(*outs))
    tot = max(mass(add(*ins)), 1e-12)
    bad = {k: (a[k], b[k]) for k in a if abs(a[k] - b[k]) / tot > tol}
    if bad:
        raise AssertionError(f"{name}: closure error {bad}")
    return True


def organic(dm_daf, ult):
    """Organic matter of mass dm_daf (kg) with ultimate analysis ult (wt% daf, C H N S O)."""
    s = zero()
    tot = sum(ult.values())
    for k, v in ult.items():
        s[k] = dm_daf * v / tot
    return s
