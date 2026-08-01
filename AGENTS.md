# Agent Operating Contract

This file applies to every coding agent, including Antigravity and its subagents.

## Identity

The canonical project is **Pharos Technikon**.

```text
Distribution: pharos-technikon
Package:      pharos_technikon
CLI:          technikon
```

The historical `pharos_procedural_memory` package and `ppm` CLI are compatibility surfaces only. New implementation must use the Technikon namespace.

## Read first

1. `docs/CONTRACTS_IMMUTABLE.md`
2. `contracts/immutable_contracts.json`
3. `contracts/identity_binding.json`
4. `docs/ARCHITECTURE.md`
5. `docs/ANTIGRAVITY_HANDOFF.md`
6. the relevant ADRs

## Non-negotiable behavior

- Do not redesign the project before executing the existing tests.
- Do not replace strict models with loose dictionaries.
- Do not make an LLM responsible for deterministic checks.
- Do not add arbitrary-code placeholders.
- Do not mutate procedure packages during registry compilation.
- Do not treat SQLite as the source of truth.
- Do not write outside an explicit workspace.
- Do not enable network access by default.
- Do not add autonomous procedure promotion.
- Do not claim success without commands and results.
- Do not restore old PPM names as canonical during conflict resolution.
- Do not use `git push`, force push, rebase, amend, destructive reset, or history rewriting.

## Required change loop

```text
inspect → state hypothesis → add/adjust tests → minimal change
→ focal tests → broader tests → document evidence
```

## Handoff format

Every agent report must include:

```text
STATUS
FILES CHANGED
TESTS RUN
TEST RESULTS
KNOWN LIMITATIONS
CONTRACT IMPACT
NEXT SMALLEST STEP
```
