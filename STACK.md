# Locked stack (change only through a DECISIONS.md entry that Carlo approves)

| Layer | Choice | Why | Not used |
|---|---|---|---|
| Core model | Python 3.11+, package `pyrocell/` (numpy, scipy, pandas, pydantic, pyyaml) | Already built: 131 parameters, unit models, Monte Carlo, Sobol, tests | Rewrite of what already works, MATLAB (removed, old files go to `legacy/matlab/`) |
| Numeric kernels | C++17 in `engine/`, CMake, standard library, pybind11 for the Python binding | Fast unit models, balances and sampling loops. Replaces MATLAB (approved by Carlo, 2026-12-18). Python is the reference: a kernel switches only after 1e-9 parity | Other C++ libraries (log in DECISIONS.md if a task needs one) |
| Process and cost | BioSTEAM + QSDsan (already in `steady/`) | Industrial TEA and flowsheet, already wired | New simulators |
| Uncertainty | SALib (Sobol), LHS Monte Carlo (already in `uncertainty/`) | Tells us which measurement matters most | Machine learning surrogates (later, not now) |
| Data | Files in git: YAML registry, CSV lab data in `data/lab/` | Traceable, no server, easy to audit | Database, cloud storage |
| Interface | CLI (`pyrocell ...`) and ONE self-contained HTML/Markdown report | Fast, reproducible, nothing to host | New web app, dashboards, `web/` React app (frozen) |
| Agents | Claude Code desktop app: main session plus subagents in `.claude/agents/` | Already in use; no extra infra | Custom harness (Kosmonaut stays a separate project) |
| Local AI | Gemma 4 via Ollama on Emilio lab, called by `tools/local_llm.py` | Free, private, fine for summaries and checked extraction | Any local model for numbers or decisions |
| Memory | Markdown files with size caps (`memory/`, `NEEDS_CARLO.md`) | Cheap context, human readable | Vector DB |
| Quality gate | `python tools/verify.py` (pytest, ledger, C++ build and ctest, memory caps, text rules) | One command, same everywhere | Extra CI |
| Deploy | None. Runs locally | Master Plan: no investment before evidence | Vercel app (kept as is, frozen) |

Language of the model and docs is English. Human-facing outputs are Spanish.
Honest limits: local model quality on a small GPU is modest (Emilio lab has about 4 GB VRAM, 40 GB RAM), so every local output is checked in code or by Claude. BioSTEAM/QSDsan installs were tested by the repo author on Python 3.14.4; on other machines `M0.1` must confirm they install.
