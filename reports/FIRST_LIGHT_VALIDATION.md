# First Light validation report

**Version:** `0.1.0a1`  
**Date:** 2026-08-01  
**Status:** executable foundation validated; not production-ready

## Mechanical validation

- Python bytecode compilation: **PASS**
- Test suite: **23 passed**
- Registry compilation: **PASS**
- Seed recipes compiled: **8**
- Exact, alias and lexical retrieval: **PASS**
- Dry-run application: **PASS**
- Atomic application: **PASS**
- Stale-plan refusal: **PASS**
- Path escape refusal: **PASS**
- Recipe semantic tests: **7 unit-verified recipes**
- Pytest matrix recipe: **SYNTAX_VERIFIED only**, by design
- Wheel build: **PASS**

## Seed retrieval check

The bundled five-case check produced Recall@1 = `1.00` and MRR = `1.00` in this environment. This result is **not a research benchmark**: the corpus is tiny, visible and explicitly marked `SEED_ONLY_NOT_FROZEN`; `claims_allowed` is `false`.

## Size at validation

- tracked source/document files before manifest: `129`
- Python files: `43`
- Python lines: `2202`
- Markdown lines: `2822`

## Checks not executed here

- Ruff lint: tool unavailable in the isolated build environment.
- Mypy strict typing: tool unavailable in the isolated build environment.
- Target-hardware thermal/RAM benchmark on the Lenovo Yoga: not executed.
- Real local-model intent extraction: not implemented in First Light.

These absences are not counted as passes. CI definitions and roadmap entries remain for later execution.
