#!/usr/bin/env python3
"""Memory size guard. `check` fails if a memory file is over its cap. `archive FILE --keep N` moves old lines out.
Caps (lines): memory/STATE.md 80, memory/DECISIONS.md 120, NEEDS_CARLO.md 60, any other memory/*.md 120.
"""
import argparse, datetime, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CAPS = {"memory/STATE.md": 80, "memory/DECISIONS.md": 120, "NEEDS_CARLO.md": 60}


def files():
    seen = {}
    for rel, cap in CAPS.items():
        seen[ROOT / rel] = cap
    for p in (ROOT / "memory").glob("*.md"):
        seen.setdefault(p, 120)
    return seen


def check():
    bad = 0
    for p, cap in files().items():
        if not p.exists():
            continue
        n = len(p.read_text(encoding="utf-8").splitlines())
        flag = "OVER" if n > cap else "ok"
        bad += n > cap
        print(f"{flag:4} {n:4}/{cap:<4} {p.relative_to(ROOT)}")
    return 1 if bad else 0


def archive(rel, keep):
    p = ROOT / rel
    lines = p.read_text(encoding="utf-8").splitlines()
    head, body = lines[:6], lines[6:]
    if len(body) <= keep:
        print("nothing to archive"); return 0
    old, new = body[:-keep], body[-keep:]
    dest = ROOT / "memory/archive" / f"{p.stem}-{datetime.date.today().isoformat()}.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("a", encoding="utf-8") as f:
        f.write("\n".join(old) + "\n")
    p.write_text("\n".join(head + [f"(older lines archived in {dest.relative_to(ROOT)}; summarize them with tools/local_llm.py or the scribe agent)"] + new) + "\n", encoding="utf-8")
    print(f"archived {len(old)} lines to {dest.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="c", required=True)
    sub.add_parser("check")
    a_ = sub.add_parser("archive"); a_.add_argument("file"); a_.add_argument("--keep", type=int, default=40)
    a = ap.parse_args()
    sys.exit(check() if a.c == "check" else archive(a.file, a.keep))
