# Install (3 steps, no terminal)
1. Unzip this kit into the root of the PYRO-CELL repo folder (the one that has `pyrocell/`, `docs/`, `src/`, `web/`). Replace nothing: all kit files are new.
2. Open that folder in the Claude Code desktop app.
3. Type `/run`.
That is all. Claude Code reads `CLAUDE.md`, follows `PLAN.md`, and writes to `NEEDS_CARLO.md` when it needs you.
Optional (makes local AI work): tell Claude Code the Ollama URL of Emilio lab (row N1). Ollama must listen on the network (`OLLAMA_HOST=0.0.0.0`); if Ollama runs on the same machine as Claude Code, nothing is needed.
