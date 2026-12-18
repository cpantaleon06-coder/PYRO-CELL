"""Command line: pyrocell run params/scenarios/plant_60.yaml --years 10 --mc 2000"""
import argparse
import json


def main(argv=None):
    ap = argparse.ArgumentParser(prog="pyrocell")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run a scenario and write out/<name>/REPORT.md and dashboard.html")
    r.add_argument("scenario")
    r.add_argument("--years", type=int, default=10)
    r.add_argument("--mc", type=int, default=2000)
    r.add_argument("--sobol-n", type=int, default=256)
    sub.add_parser("ledger", help="regenerate docs/LEDGER.md")
    a = ap.parse_args(argv)
    if a.cmd == "ledger":
        from pyrocell.report.ledger import main as m
        print(m())
    else:
        from pyrocell.report.make_report import run
        s = run(a.scenario, n_mc=a.mc, years=a.years, sobol_N=a.sobol_n)
        print(json.dumps({k: s[k] for k in ("scenario", "P_NPV_gt_0", "breakeven_alginate_USD_kg", "breakeven_scale_t_d", "p5_p50_p95")}, indent=1, default=float))


if __name__ == "__main__":
    main()
