# Architecture

## Design objective

The system separates **recognition**, **procedural knowledge**, **structural execution** and **verification**. An LLM may help recognize intent or disambiguate candidates, but it cannot bypass contracts.

```text
IntentSpec
   │
   ▼
Deterministic resolver ── optional embedding/reranker adapters
   │
   ▼
RecipeCard L0 ── Contract L1 ── Examples L2 ── Payload L3
   │
   ▼
ResolvedParameters → ApplicationPlan(target hash + workspace)
   │
   ▼
Python structural editor → temporary result → deterministic gates
   │
   ├── fail: rollback + evidence
   └── pass: atomic write + evidence
```

## Stable contracts

- `RecipeManifest`
- `IntentSpec`
- `RecipeCard`
- `RecipeContextBundle`
- `ApplicationPlan`
- `VerificationReport`
- `ToolResult`

These are strict Pydantic models and exported as JSON Schema.

## Source of truth

Recipe packages in `recipes/` are canonical. Compilation validates each package and builds an SQLite/FTS index. Deleting `.technikon/registry.sqlite` must never destroy knowledge.

## Retrieval policy

1. exact recipe ID;
2. exact alias;
3. filtered FTS lexical retrieval;
4. future dense retrieval;
5. rank fusion;
6. bounded relationship expansion;
7. optional model-assisted disambiguation.

Hard compatibility filters precede semantic score. A highly similar incompatible recipe is not a candidate.

## Context policy

- **L0:** compact card;
- **L1:** contract and parameter semantics;
- **L2:** examples and known traps;
- **L3:** executable template and validators.

The model does not receive all payloads. The application engine loads L3 only for a selected recipe.

## Write policy

An `ApplicationPlan` binds to:

- recipe ID and version;
- registry content hash;
- workspace root;
- target path;
- target-file hash before modification;
- repository profile hash (`profile_sha256`);
- resolved parameters;
- expected symbols and imports.

If any bound precondition changes, application stops.

## Replaceable layers

- embedding backend;
- reranker;
- model backend;
- repository profiler;
- language editor;
- verification commands;
- persistence index.

## Future domain adapters

A domain package contributes recipes, compatibility rules, repository profilers and validators. It cannot weaken core safety. See `docs/DOMAIN_ADAPTERS.md`.

## Current editor and future CST adapter

The First Light editor performs AST validation, exact top-level symbol comparison, import deduplication and bounded module-member insertion while preserving all pre-existing source text. A future LibCST adapter may improve placement and formatting, but it must implement the same editor protocol and pass the same transaction tests.

## Identity and compatibility boundary

The canonical implementation namespace is `pharos_technikon`; `technikon` is the public CLI and `.technikon/` is the state namespace. The historical `pharos_procedural_memory` package and `ppm` CLI are generated compatibility surfaces only.

Compatibility wrappers contain no independent implementation. They re-export the canonical modules and can be regenerated with:

```bash
python scripts/regenerate_legacy_shims.py
```

The immutable contract IDs retain their `PPM-Cxxx` namespace. This is a stable identifier lineage, not an architectural dependency on the former public name.
