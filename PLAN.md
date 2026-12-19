# Plan (follow in order; tick with [x]; each milestone ends with its gate)

Principle: the model and the loop already exist in `pyrocell/`. We close the loop: lab data in, model updated, decision out. We do not rebuild.
Master Plan mapping: M1 = Phase 1-2 (design basis, alternatives), M2 = Phase 3 (lab integration), M3 = Phase 5 (decision), M4 = outreach for gates G1-G4, M5 = Phase 6 (software as a product).
Task format: `ID | owner agent | output | check`.

## M0 Baseline (one session)
- [x] M0.1 | modeler | branch `engine/loop`; environment installed per `pyrocell/README.md`; if BioSTEAM/QSDsan fails on this OS, log it in DECISIONS.md and use another machine (do not change dependencies) | `python -m pytest -q pyrocell/tests` passes
- [x] M0.2 | modeler | run `scripts/phase1.py`, then `unit_200`, `unit_400`, `plant_60` (use `--mc 500` first) | `out/*/summary.json` exist
- [x] M0.3 | scribe | baseline numbers into STATE.md: break-even scale, P(NPV>0), top 5 Sobol, count of V/E/S/P/M | numbers match `summary.json`
- [x] M0.4 | scribe | `python tools/local_llm.py ping`; result in STATE.md | row N1 stays open in NEEDS_CARLO.md if exit 2
- [x] M0.5 | done by kit | Master Plan text is in `docs/engine/MASTER_PLAN_v1.0.md` | file exists
GATE M0: `python tools/verify.py` exits 0.

## M1 Align the model to the Master Plan
- [x] M1.1 | auditor | `docs/engine/GAP.md`: one table, Master Plan item vs code status (done, partial, missing) vs file. Items: 5.1 preprocessing, 5.2 wash alternatives W0-W3, 5.3 water recirculation with salt build-up, 5.6 digestion A-E, 5.7 arsenic closure error, 5.8 energy (CPV and CSP separate, no free hydro), 8.1 lot traceability, 9.4 three scenarios | table has no empty cells
- [ ] M1.2 | modeler | implement the missing items in this order: (a) arsenic closure error in every report, (b) water balance with salt accumulation, (c) conservative/base/optimized scenarios, (d) lot id in outputs, (e) wash W0-W3, (f) digestion A-E, (g) energy balance check: thermal, electrical and recovered chemical energy are kept separate, and the heating value of a sold product is never counted as free process energy | each item has a test; closure within 1e-6; (g) done 2026-12-19: `pyrocell/tests/test_energy_separation.py`; (a) done 2026-12-19: `B.closure` keeps mass and arsenic errors in `r["checks"]`, `summary.json` and the report, arsenic relative to its own input (`pyrocell/tests/test_arsenic_closure.py`); (b) done 2026-12-19: wash water loop with salt and As build-up, closed form in `units/press.py`, indicators in `r["water"]` (`tests/test_water_loop.py`). Also 2026-12-19: energy breakdown by equipment (`steady/energy.py`), input guards (`guards.py`), validation suite (`tests/test_model_checks.py`), measurement map (`docs/engine/MEDIR.md`)
- [ ] M1.3 | data-curator | add tag M to the registry loader, ledger and tests; add the 7 new parameters of Parameter Register v1 if not present (`docs/plan-maestro/registro-parametros-conciliacion.md`) | `pyrocell ledger` shows V/E/S/P/M counts
- [ ] M1.4 | data-curator | for each P parameter: owner, test that closes it (PC-01..04, BMP A-E in `docs/plan-maestro/test-plan-PC01-PC04.md`), cheapest source option | column added to ledger
GATE M1: verify OK; auditor confirms no balance leaks and no tag was raised without a source.

## M1.5 Speed check, then C++ only where measured (correction by Carlo, 2026-12-18)
The MATLAB files are legacy and are not ported (`legacy/matlab/`). Python stays the reference. C++ only for kernels that profiling shows are hot.
- [x] M1.5.1 | modeler | inventory (`docs/engine/MATLAB_PORT.md`, now historical) and `engine/` skeleton | done
- [x] M1.5.2 | modeler | `git mv` the 6 MATLAB files (and the earlier C++ port `cpp/`) to `legacy/matlab/` with a README: reference only, not maintained | `git ls-files "*.m" ":!legacy/matlab"` prints nothing
- [x] M1.5.3 | modeler | time `pyrocell run params/scenarios/plant_60.yaml --mc 5000 --sobol-n 1024`, profile it, timings in `memory/STATE.md` | STATE.md has wall time and the top functions
- [x] M1.5.4 | modeler | (C++ not needed yet, 5.2 min) only if M1.5.3 takes more than 10 minutes: port the hottest profiled kernels to C++17 with pybind11 behind the same Python interface; accept a kernel only if it matches Python within 1e-9 relative error on `unit_200`, `unit_400`, `plant_60`. Otherwise write "C++ not needed yet" in `memory/DECISIONS.md` and continue with M1 | parity test green, or the DECISIONS line
- [ ] M1.5.5 | modeler | the CMake build step goes into `tools/verify.py` only after M1.5.4 ports a kernel | verify runs ctest only when a kernel exists
GATE M1.5: timings and profile in STATE.md; the C++ decision is in DECISIONS.md or a kernel passes parity.

## M2 Lab loop (the core of the product)
- [ ] M2.1 | modeler | `pyrocell ingest`: reads `data/lab/inbox/*.csv` (schema in `data/lab/schema.csv`), validates units and ids, requires `report_file` that exists in `data/lab/reports/`, writes a proposal to `data/lab/proposals/`, never edits the registry | test with a synthetic fixture under `pyrocell/tests/fixtures/` (lot ids start with `SYN`; ingest rejects `SYN` outside tests)
- [ ] M2.2 | modeler | `pyrocell calibrate --accept PROPOSAL`: sets tag M, value or distribution from n measurements, keeps calibration and validation lots separate | round-trip test; ledger updates
- [ ] M2.3 | data-curator | `tools/local_llm.py extract` on lab report text and papers in `refs/inbox/` produces candidates; Claude confirms each quote against the source before it becomes a V or M entry | no entry without a verbatim quote or a report file
- [ ] M2.4 | economist | after any calibration, rerun scenarios and write a 10-line change note to STATE.md (what moved, by how much) | note exists
GATE M2: with synthetic data the full path inbox, proposal, accept, rerun works; with no real data the registry is unchanged.

## M3 Decision engine
- [ ] M3.1 | economist | `pyrocell decide`: writes `out/DECISION.md` in Spanish, max 60 lines: (1) best route among B (biochar only), C (full plant), T (tolling) with P(NPV>0) and break-even scale, BIO and PAPEL marked "sin datos"; (2) top 5 uncertain parameters (Sobol) each with the cheapest test that closes it; (3) gates G1-G4 read from `data/gates.yaml`; (4) next 3 actions with owner; (5) honesty line: share of result variance that comes from S and P parameters | runs with `--mc 500` in under 10 minutes
- [ ] M3.2 | economist | deterministic: same inputs and seed give the same text, with git hash in the footer | two runs identical
- [ ] M3.3 | auditor | independent re-computation of the top-line numbers from `summary.json` | match
GATE M3: `out/DECISION.md` exists, is readable by a non-engineer, and every number in it traces to `summary.json`.

## M4 Outbox (gates G1-G4 need letters and lab results; Carlo sends)
- [ ] M4.1 | lab-ops | drafts in `outbox/` from `docs/plan-maestro/` templates, pre-filled with engine numbers: lab quote request (RFQ-05), sargassum supplier letter request (G1), two buyer letter requests (G2), Conapesca permit query, sample sheet for PC-01..04 | each file starts with BORRADOR
- [ ] M4.2 | lab-ops | keep `NEEDS_CARLO.md` in sync: one row per human action, file path, which gate it unlocks | every row path exists
GATE M4: Carlo can open `NEEDS_CARLO.md`, send the listed drafts, and drop results into `data/lab/inbox/` and `data/gates.yaml`. That is his whole job.

## M5 Software as a product (Master Plan Phase 6, rule 13: not tied to one plant)
- [ ] M5.1 | modeler | `feedstocks/` plugin: move sargassum constants to `feedstocks/sargassum.yaml`; add one second feedstock (all S tags, clearly marked) that runs end to end | both run through `pyrocell run`
- [ ] M5.2 | modeler | Mermaid flowsheet export inside the report (MVP "process diagram") | diagram renders in the report
- [ ] M5.3 | lab-ops | `docs/engine/OFFER.md`: one page for an engineering study service (what it delivers, inputs needed, price left blank for Carlo) | BORRADOR, no invented prices or clients
GATE M5: a stranger can run an engineering study on a different biomass with the same command.

## Definition of done for every task
`python tools/verify.py` OK, committed on `engine/loop`, STATE.md updated, no human step hidden.
