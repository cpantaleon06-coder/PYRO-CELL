# Locked stack (change only through a DECISIONS.md entry that Carlo approves)

| Layer | Choice | Why | Not used |
|---|---|---|---|
| Core model | Python 3.11+, package `pyrocell/` (numpy, scipy, pandas, pydantic, pyyaml) | Already built: 131 parameters, unit models, Monte Carlo, Sobol, tests | Rewrite, MATLAB (old files stay as reference) |
| Process and cost | BioSTEAM + QSDsan (already in `steady/`) | Industrial TEA and flowsheet, already wired | New simulators |
| Uncertainty | SALib (Sobol), LHS Monte Carlo (already in `uncertainty/`) | Tells us which measurement matters most | Machine learning surrogates (later, not now) |
| Data | Files in git: YAML registry, CSV lab data in `data/lab/` | Traceable, no server, easy to audit | Database, cloud storage |
| Interface | CLI (`pyrocell ...`) and ONE self-contained HTML/Markdown report | Fast, reproducible, nothing to host | New web app, dashboards, `src/` React app (frozen) |
| Agents | Claude Code desktop app: main session plus subagents in `.claude/agents/` | Already in use; no extra infra | Custom harness (Kosmonaut stays a separate project) |
| Local AI | Gemma 4 via Ollama on Emilio lab, called by `tools/local_llm.py` | Free, private, fine for summaries and checked extraction | Any local model for numbers or decisions |
| Memory | Markdown files with size caps (`memory/`, `NEEDS_CARLO.md`) | Cheap context, human readable | Vector DB |
| Quality gate | `python tools/verify.py` (pytest, ledger, memory caps, text rules) | One command, same everywhere | Extra CI |
| Deploy | None. Runs locally | Master Plan: no investment before evidence | Vercel app (kept as is, frozen) |

Language of the model and docs is English. Human-facing outputs are Spanish.
Honest limits: local model quality on a small GPU is modest (Emilio lab has about 4 GB VRAM, 40 GB RAM), so every local output is checked in code or by Claude. BioSTEAM/QSDsan installs were tested by the repo author on Python 3.14.4; on other machines `M0.1` must confirm they install.
