# Pyro-Cell Engine (read this first, every session)

## What we build
ONE thing: the Pyro-Cell Engine. It takes feedstock data and lab results, runs the digital twin in `pyrocell/`, and writes ONE decision page: `out/DECISION.md` (Spanish, max 60 lines).
The plan is `PLAN.md`. The source of truth for scope is the Master Plan v1.0 (`docs/plan-maestro/` and `docs/engine/MASTER_PLAN_v1.0.md`). Stack is locked in `STACK.md`.

## Read order (stop reading when you have enough)
1. `memory/STATE.md` (current state, max 80 lines)
2. `PLAN.md`, only the current milestone
3. `NEEDS_CARLO.md` (what is blocked by a human)
Do not open other files unless the task needs them. Do not re-read what STATE.md already says.

## Hard rules
- No new frameworks. No new dashboards. `src/` (React app) and `api/` are FROZEN. Do not touch them.
- Every number in the registry has a tag: V verified in an opened source, E computed from V, S assumed, P pending, M measured by our own lab (needs a file in `data/lab/reports/`). Never promote a tag without the source or file.
- Model output is "simulated", never "validated" (Master Plan section 12). Validation needs independent lab data.
- Arsenic never vanishes: every balance reports its closure error. Closure limit 1e-6 for balances.
- Never invent a value, a source, a quote, a price, a buyer or a lab. If you cannot verify, write `UNVERIFIED` and add it to the data-gap list.
- Never send anything in Carlo's name. Drafts go to `outbox/` marked BORRADOR. Carlo sends.
- No em dashes in any file you write (use parentheses or commas).
- Never add Claude as author, co-author, "Generated with" line or session link in commits, PRs or files. This also applies to cloud sessions: check `git log -1 --format='%an %ae'` before any push.
- Language: code, docs, prompts, commit messages in English. Files Carlo reads (`NEEDS_CARLO.md`, `out/DECISION.md`, `outbox/*`) in simple Spanish, short sentences.

## Autonomy
You may, without asking: create files, edit code under `pyrocell/` and `tools/`, install packages listed in `pyrocell/pyproject.toml`, run tests, commit to branch `engine/loop`, use any installed skill or plugin when it helps (for example gstack `/plan-eng-review` once at the start of each milestone), run web research for sources.
You may NOT: push, force anything, delete data, change `STACK.md` (propose in `memory/DECISIONS.md` instead), spend money, create accounts, contact third parties.
If blocked by a human input: write a row in `NEEDS_CARLO.md` with a ready draft, mark the task BLOCKED in `memory/STATE.md`, and continue with the next independent task. Never stop the loop just to ask.

## Loop
Use `/run`. Each task: delegate to a subagent, run `python tools/verify.py`, have `auditor` check anything that changes numbers, commit, update STATE.md. Max 6 tasks per `/run`.

## Subagents (in `.claude/agents/`)
`modeler`, `data-curator`, `lab-ops`, `economist`, `auditor`, `scribe`. Run independent tasks in parallel (several Agent calls in one message). Each subagent returns at most 15 lines: what changed, files, test result, open issues. Do not paste subagent output into memory files; summarize it.

## Memory and compaction
- `memory/STATE.md`: what is done, what is next, what is blocked, key numbers. Rewrite it, do not append forever. Cap 80 lines.
- `memory/DECISIONS.md`: one entry per decision, max 4 lines each (date, decision, reason, source). Cap 120 lines.
- `python tools/mem.py check` must pass. If a file is over its cap: `python tools/mem.py archive memory/DECISIONS.md --keep 30`, then have `scribe` summarize the archive into 10 lines.
- Before the session context gets long (about 60 percent), update STATE.md, then run `/compact`.
- Big inputs (papers, lab reports, long logs): summarize with the local model first (`tools/local_llm.py`), then read the summary.

## Local AI (Emilio lab, Ollama, Gemma 4)
Use `python tools/local_llm.py ping` once per session. If it answers: use it for (1) summaries and compaction, (2) quote-checked extraction of numbers from papers and lab reports, (3) first drafts of Spanish text from templates. Never use it for numbers you did not extract with a verified quote, for code, or for decisions. If it is unreachable (exit code 2): do the same jobs with a `haiku` subagent and put the Ollama URL question in `NEEDS_CARLO.md` once.
