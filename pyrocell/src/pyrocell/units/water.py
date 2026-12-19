"""Water indicators of node A's wash loop (steady, per day). The loop itself is closed form in press.press."""


def indicators(S, v, F, extraction_m3):
    """S: stream dict of a run, F: t fresh/day, extraction_m3: extraction water in (m3/d)."""
    eff, mk = S["wash_effluent"], S["wash_in"]["H2O"] / 1000          # purge leaves with effluent, make-up enters
    w = v["wash_water_m3_per_t"] * sum(S["fresh"].values()) / 1000                                   # wash volume circulated, m3/d
    purge = eff["H2O"] / 1000
    # recirculated water is the effluent water: concentration = purge salt / purge water (kg/m3 = g/L)
    na, cl = (eff[k] / purge if purge > 0 else 0.0 for k in ("Na", "Cl"))
    as_in = S["fresh"]["As"]
    as_out = eff["As"] + S["press_liquor"]["As"]
    return {"fresh_m3_per_t": (mk + extraction_m3) / F if F else 0.0, "wash_fresh_m3_per_t": mk / F if F else 0.0,
            "recovered_share": 1 - mk / w if w else 0.0, "na_g_L": na, "cl_g_L": cl,
            "na_limit_g_L": v["water_na_limit_g_L"], "na_above_limit": na > v["water_na_limit_g_L"],
            "purge_m3_d": purge, "as_removed_kg_d": as_out, "as_removed_share": as_out / as_in if as_in else 0.0}
