# DECISIONS (max 4 lines each; newest last; max 120 lines)
Format: date | decision | reason | source

2026-12-18 | One product: Pyro-Cell Engine (digital twin plus lab loop plus decision page) | Carlo wants one useful executable thing, not many dashboards | chat 2026-12-18
2026-12-18 | Stack locked in STACK.md; React app and Vercel site frozen | Avoid rebuild, follow Master Plan section 13 | Master Plan v1.0
2026-12-18 | Local AI only for summaries, quote-checked extraction, Spanish first drafts | Small GPU, accuracy risk | STACK.md
2026-12-18 | Windows install: `numpoly` has no cp314 wheel, so it is compiled. Run pip inside `vcvars64.bat` with `DISTUTILS_USE_SDK=1` | Plain pip did not find the compiler. Pinned versions unchanged, 78 of 78 tests pass on Python 3.14.0 | M0.1
