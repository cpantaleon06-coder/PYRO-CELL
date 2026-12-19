#!/usr/bin/env python3
"""Local LLM helper (Ollama). Standard library only.

Env: LOCAL_LLM_URL (default http://localhost:11434), LOCAL_MODEL (default: first installed tag containing "gemma").
Commands:
  ping                              show URL, model, or exit 2 if unreachable
  summarize FILE [--max-words N] [--out FILE]
  extract FILE --fields name1,name2 [--out FILE.json]   verbatim-quote extraction, checked in code
Rule: the local model never produces numbers that are not found verbatim in the source text.
"""
import argparse, json, os, re, sys, urllib.request, urllib.error

URL = os.environ.get("LOCAL_LLM_URL", "http://localhost:11434").rstrip("/")
CHUNK = 6000


def _http(path, payload=None, timeout=600):
    req = urllib.request.Request(URL + path, data=None if payload is None else json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def model():
    m = os.environ.get("LOCAL_MODEL")
    if m:
        return m
    tags = [t["name"] for t in _http("/api/tags", timeout=10).get("models", [])]
    for t in tags:
        if "gemma" in t.lower():
            return t
    if tags:
        return tags[0]
    raise RuntimeError("no model installed in Ollama")


def generate(prompt, temperature=0.0):
    out = _http("/api/generate", {"model": model(), "prompt": prompt, "stream": False,
                                  "options": {"temperature": temperature, "num_ctx": 8192}})
    return out["response"].strip()


def chunks(text, n=CHUNK):
    parts, cur = [], ""
    for para in text.split("\n\n"):
        if len(cur) + len(para) > n and cur:
            parts.append(cur); cur = ""
        cur += para + "\n\n"
    if cur.strip():
        parts.append(cur)
    return parts


def summarize(text, max_words=200):
    partial = [generate(f"Summarize in at most {max_words} words. Keep every number, unit, id and decision. "
                        f"No opinions, no new facts.\n\n{c}") for c in chunks(text)]
    if len(partial) == 1:
        return partial[0]
    joined = "\n\n".join(partial)
    return generate(f"Merge these notes into one summary of at most {max_words} words. Keep every number, "
                    f"unit, id and decision. No new facts.\n\n{joined}")


def _norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def extract(text, fields):
    """Ask for JSON lines {field, value, unit, quote}. Keep a row only if quote is verbatim in the source
    and the value string appears inside the quote."""
    src = _norm(text)
    accepted, rejected = [], 0
    for c in chunks(text):
        raw = generate("From the text, list values for these fields: " + ", ".join(fields) +
                       ". Output only JSON lines, one object per line, keys: field, value, unit, quote. "
                       "quote must be copied exactly from the text and contain the value. "
                       "If a field is absent, output nothing for it.\n\n" + c)
        for line in raw.splitlines():
            line = line.strip().strip("`")
            if not line.startswith("{"):
                continue
            try:
                row = json.loads(line)
                q, v = _norm(str(row["quote"])), _norm(str(row["value"]))
            except Exception:
                rejected += 1; continue
            if row.get("field") in fields and q and q in src and v and v in q:
                accepted.append(row)
            else:
                rejected += 1
    return {"accepted": accepted, "rejected": rejected, "model": model(), "note": "candidates only; a human or Claude must confirm the source before any registry change"}


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ping")
    s = sub.add_parser("summarize"); s.add_argument("file"); s.add_argument("--max-words", type=int, default=200); s.add_argument("--out")
    e = sub.add_parser("extract"); e.add_argument("file"); e.add_argument("--fields", required=True); e.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "ping":
            print(json.dumps({"url": URL, "model": model()})); return 0
        text = open(a.file, encoding="utf-8", errors="replace").read()
        if a.cmd == "summarize":
            r = summarize(text, a.max_words)
        else:
            r = json.dumps(extract(text, [f.strip() for f in a.fields.split(",")]), indent=1, ensure_ascii=False)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(r + "\n")
        else:
            print(r)
        return 0
    except (urllib.error.URLError, OSError, RuntimeError) as ex:
        print(f"LOCAL_LLM_UNAVAILABLE: {ex}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
