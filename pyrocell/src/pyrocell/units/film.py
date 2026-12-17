"""Node F: alginate film. LOW CONFIDENCE placeholder. Plasticizer, crosslinker and losses are P."""
from pyrocell import balances as B


def film(alginate, v, glycerol_per_alg=0.3, cacl2_per_alg=0.02, loss=0.1, cast_water_per_kg=50.0):
    gly = B.zero(); g = alginate_mass = B.mass(alginate)
    m = glycerol_per_alg * g / 92.09 * 1000
    gly["C"], gly["H"], gly["O"] = 3 * m * 12.011e-3, 8 * m * 1.008e-3, 3 * m * 15.999e-3
    ca = B.zero(); ca["ASH"] = cacl2_per_alg * g   # CaCl2 lumped as ASH (S)
    water = B.zero(); water["H2O"] = cast_water_per_kg * g
    tot = B.add(alginate, gly, ca, water)
    product = B.scale({k: x for k, x in tot.items() if k != "H2O"} | {"H2O": 0.0}, 1 - loss)
    waste = B.scale({k: x for k, x in tot.items() if k != "H2O"} | {"H2O": 0.0}, loss)
    vapour = B.zero(); vapour["H2O"] = tot["H2O"]
    B.check([alginate, gly, ca, water], [product, waste, vapour], name="film")
    return {"film": product, "film_waste": waste, "vapour": vapour}, {"heat_MJ": tot["H2O"] * 2.45 / 0.6}
