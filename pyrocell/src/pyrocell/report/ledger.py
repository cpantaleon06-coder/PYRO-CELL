"""Generate docs/LEDGER.md from params/registry.yaml."""
from collections import Counter
from pyrocell.registry import ROOT, load


def main():
    r = load()
    ps = r["params"]
    n = Counter(p["tag"] for p in ps)
    out = ["# Parameter ledger", "", "Generated from params/registry.yaml. Do not edit by hand.", "",
           f"Counts: V {n['V']}, E {n['E']}, S {n['S']}, P {n['P']} (total {len(ps)}).", "",
           "Order: by tag (P, S, E, V). Ranking by influence comes after the Phase 5 sensitivity run.", "",
           "| name | value or distribution | unit | tag | source | notes |", "|---|---|---|---|---|---|"]
    order = {"P": 0, "S": 1, "E": 2, "V": 3}
    for p in sorted(ps, key=lambda p: order[p["tag"]]):
        val = p.get("value", p.get("dist"))
        note = " ".join(str(p[k]) for k in ("how", "note", "conflict") if k in p).replace("|", "/")
        if "conflict" in p:
            note = "CONFLICT. " + note
        out.append(f"| {p['name']} | {val} | {p['unit']} | {p['tag']} | {p['source']} | {note} |")
    out += ["", "## Sources not opened", ""] + [f"- {s['key']}: {s['url']} ({s['reason']})" for s in r["not_opened"]]
    (ROOT / "docs/LEDGER.md").write_text("\n".join(out) + "\n")
    return n


if __name__ == "__main__":
    print(main())
