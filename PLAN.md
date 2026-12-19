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
- [ ] M1.2 | modeler | implement the missing items in this order: (a) arsenic closure error in every report, (b) water balance with salt accumulation, (c) conservative/base/optimized scenarios, (d) lot id in outputs, (e) wash W0-W3, (f) digestion A-E | each item has a test; closure within 1e-6
- [ ] M1.3 | data-curator | add tag M to the registry loader, ledger and tests; add the 7 new parameters of Parameter Register v1 if not present (`docs/plan-maestro/registro-parametros-conciliacion.md`) | `pyrocell ledger` shows V/E/S/P/M counts
- [ ] M1.4 | data-curator | for each P parameter: owner, test that closes it (PC-01..04, BMP A-E in `docs/plan-maestro/test-plan-PC01-PC04.md`), cheapest source option | column added to ledger
GATE M1: verify OK; auditor confirms no balance leaks and no tag was raised without a source.

## M1.5 MATLAB to C++ (stack change approved by Carlo, 2026-12-18)
Inventory, findings and the parity rule: `docs/engine/MATLAB_PORT.md`. Python stays the reference. C++17, CMake, standard library plus pybind11. Order follows measured cost.
- [x] M1.5.1 | modeler | inventory, `engine/` skeleton with the balance closure kernel, engine step in `tools/verify.py` (skips with a message if there is no toolchain) | `python tools/verify.py` prints `100% tests passed` for ctest
- [ ] M1.5.2 | modeler | pybind11 module `pyrocell_native`, `PYROCELL_ENGINE=python` (default) or `cpp`, parity test file; add pybind11 to `pyrocell/pyproject.toml` and `requirements.lock` | `python -m pytest -q pyrocell/tests/test_engine_parity.py` passes, and skips with a message when the module is not built
- [ ] M1.5.3 | modeler | drying yard kernel (`dryer.step_lumped`, `dryer.yard_year`), the slowest part | `python -m pytest -q pyrocell/tests/test_engine_parity.py -k yard` within 1e-9 on the 3 scenarios; Phase 1 time before and after in STATE.md
- [ ] M1.5.4 | modeler | steady flowsheet units (press, extraction, pyrolysis ODE, digestion) and the loop that evaluates a Monte Carlo or Sobol sample matrix; sampling stays in Python; the parity test runs the Python ODE at rtol 1e-12 | `python -m pytest -q pyrocell/tests/test_engine_parity.py -k "flowsheet or sampling"` within 1e-9 on the 3 scenarios, same `mc.csv` inputs
- [ ] M1.5.5 | modeler | MATLAB route model (`cadena`, `pirolisis`, `grado`, `planta`, 140-route ranking, six business cases); inputs in a data file marked UNVERIFIED; not used by `pyrocell decide` | golden run made with Octave from the original functions and saved as a fixture; `ctest --test-dir engine/build -C Release -R matlab_route` matches the golden run within 1e-9
- [ ] M1.5.6 | modeler | `git mv` the 6 MATLAB files together to `legacy/matlab/`, fix links in `README.md` (after M1.5.5, or earlier if Carlo drops the route model) | `git ls-files "*.m" ":!legacy/matlab"` prints nothing
- [ ] M1.5.7 | auditor | confirm parity numbers, no Python kernel deleted, no untagged MATLAB value in a decision output | PASS
GATE M1.5: verify OK with the engine step run (not skipped) on this machine; parity test green on `unit_200`, `unit_400`, `plant_60`.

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
