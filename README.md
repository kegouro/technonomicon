<p align="center">
  <img src="assets/brand/technikon-banner.svg" alt="Technonomicon — Executable knowledge for machines that cannot afford to forget." width="100%">
</p>

# Technonomicon

### Executable knowledge for machines that cannot afford to forget.

[![Version](https://img.shields.io/badge/version-0.1.0a5-F5A72C)](#status)
[![Stage](https://img.shields.io/badge/stage-pre--alpha-626A72)](#status)
[![Core](https://img.shields.io/badge/core-deterministic--first-E7E1D5)](#design-law)
[![Network](https://img.shields.io/badge/network-off%20by%20default-252B31)](docs/SECURITY.md)

**Release:** `0.1.0a5 — Semantic Routing / Closed Loop`
**Project:** Pharos Project · first AI/LLM systems division  
**Execution model:** local-first · deterministic-first · evidence-bearing

Technikon is a local-first procedural intelligence layer for software agents. It stores reusable operations as **typed, versioned, inspectable, and verifiable procedure packages**. A small language model may identify what should be done; deterministic components decide which procedure is compatible, how it can be applied, and whether the result is valid.

```text
intent
  → compatibility filtering
  → procedural retrieval
  → constrained parameter resolution
  → structural application
  → mechanical verification
  → evidence-bearing result
```

> **The model may change. The procedure remains.**

---

## Why Technikon exists

Small local models can often recognize a familiar programming task while still failing to reconstruct it reliably. They may invent APIs, omit boundary conditions, duplicate existing helpers, introduce incompatible dependencies, mutate data unexpectedly, or consume substantial context recreating procedures already known to the system.

Technikon moves reusable implementation knowledge outside model weights and into an auditable procedural layer.

The model is responsible for **recognition and selection**. Technikon is responsible for:

- compatibility and contracts;
- parameter validation;
- bounded structural application;
- provenance and versioning;
- verification and rollback;
- evidence attached to the result.

Technikon does not try to make a small model imitate a large one. It reduces how much intelligence the model must supply for known tasks.

## Core thesis

> Typed procedural retrieval and structural application can make constrained local agents more correct, repeatable, and token-efficient than unrestricted code generation for recurring operations.

This is a **research hypothesis**, not a completed claim. The repository includes benchmark scaffolding so it can later be compared against:

1. unrestricted generation;
2. lexical snippet retrieval;
3. typed procedural rendering;
4. repository-aware retrieval;
5. structural application with mechanical verification.

No correctness or efficiency claim is accepted without a frozen benchmark and reproducible evidence.

## What Technikon is

- an external procedural memory for models and agents;
- a canonical registry of reusable operations;
- a compatibility-aware retrieval system;
- a constrained rendering and application engine;
- a deterministic verification pipeline;
- a foundation for scientific domain adapters;
- an experimental platform for local-agent knowledge optimization.

## What Technikon is not

- a snippet pastebin;
- a generic vector database;
- an autonomous agent swarm;
- a replacement for repository tests;
- a self-modifying authority;
- an automatic trust-promotion mechanism;
- a wrapper hiding unrestricted generation.

Free generation is a fallback after `NO_MATCH`, never the first operation.

---

## Design law

```text
recognition is probabilistic
contracts are explicit
application is constrained
verification is mechanical
trust is earned
history is preserved
```

The architecture separates four responsibilities:

```text
┌──────────────────────────────┐
│ Recognition                  │
│ Human request or local model │
└──────────────┬───────────────┘
               │ IntentSpec
┌──────────────▼───────────────┐
│ Procedural knowledge         │
│ Registry, contracts, context │
└──────────────┬───────────────┘
               │ ApplicationPlan
┌──────────────▼───────────────┐
│ Structural execution         │
│ Bounded workspace mutation   │
└──────────────┬───────────────┘
               │ Candidate result
┌──────────────▼───────────────┐
│ Verification                 │
│ Parse, tests, evidence       │
└──────────────────────────────┘
```

An LLM may assist with intent normalization or candidate disambiguation. It cannot bypass contracts, compatibility filters, path boundaries, hashes, or verification gates.

## Procedure packages

A Technikon procedure is more than a code template:

```text
procedure/
├── manifest.yaml       identity, version, compatibility, provenance
├── card.md             compact L0 retrieval representation
├── contract.md         preconditions, postconditions, side effects
├── examples.md         usage, counterexamples, known traps
├── template.py.tpl     restricted executable payload
└── tests/              procedure-level verification
```

Packages under `recipes/` are canonical. SQLite and FTS indexes are disposable compiled artifacts.

## Progressive hydration

Technikon does not inject the entire procedure library into model context.

```text
L0 — Card       identity, purpose, aliases, compact signature
L1 — Contract   parameters, compatibility, preconditions, effects
L2 — Context    examples, counterexamples, integration notes
L3 — Payload    executable template and verification material
```

The model normally sees L0. L3 is loaded only after selection or explicit inspection. Long context is treated as a constrained resource, not as a substitute for retrieval architecture.

## Deterministic-first retrieval

```text
exact procedure ID
  → exact alias
  → compatibility-filtered lexical retrieval
  → optional dense retrieval
  → rank fusion
  → bounded relationship expansion
  → optional model-assisted disambiguation
  → NO_MATCH
```

Compatibility filters execute before semantic ranking. A similar but incompatible procedure is not a candidate.

## Trust states

```text
DRAFT
  → CANDIDATE
  → SYNTAX_VERIFIED
  → UNIT_VERIFIED
  → REPOSITORY_VERIFIED
  → PRODUCTION
```

Alternative states are `QUARANTINED`, `DEPRECATED`, and `REJECTED`. A successful execution may create a candidate; it may not promote one. Frequency is not correctness, plausibility is not evidence, and generation is not verification.

---

## First Light capabilities

The executable foundation currently includes:

- strict immutable Pydantic contracts;
- machine-readable JSON Schemas;
- canonical filesystem procedure packages;
- reproducible SQLite and FTS5 compilation;
- exact ID, alias, and lexical resolution;
- hard compatibility filtering;
- progressive L0–L3 hydration;
- typed placeholder validation;
- restricted template rendering;
- target-hash-bound application plans;
- bounded Python insertion;
- import deduplication and symbol collision detection;
- idempotence checks;
- dry-run and unified diff generation;
- atomic writes and stale-plan refusal;
- seed procedures for scientific Python and agent infrastructure;
- unit, integration, semantic, and security tests;
- architecture decisions, security policy, research basis, and roadmap;
- a temporary compatibility surface for the former `ppm` CLI and `pharos_procedural_memory` import namespace.

Repository awareness is the next architectural layer under development. Dense retrieval, reranking, and model adapters remain replaceable extension points rather than core dependencies.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'

technikon doctor
technikon compile
technikon search "normalize NumPy arrays safely"
technikon inspect numpy.normalize_axis --level L1
```

Create a hash-bound plan:

```bash
cp examples/demo_target.py /tmp/technikon-demo.py

technikon plan numpy.normalize_axis \
  --target /tmp/technikon-demo.py \
  --workspace /tmp \
  --set function_name=normalize_rows \
  --set default_axis=1 \
  --output /tmp/normalize-plan.json
```

Inspect and apply:

```bash
technikon apply /tmp/normalize-plan.json --dry-run
technikon apply /tmp/normalize-plan.json
```

The historical command remains temporarily available:

```bash
ppm doctor
```

New integrations must use `technikon` and `pharos_technikon`.

## Repository structure

```text
assets/brand/               canonical visual identity assets
contracts/                  immutable Pharos contracts and identity binding
recipes/                    versioned procedural knowledge
schemas/                    public machine-readable schemas

src/pharos_technikon/
├── application/            plans, structural edits, transactions
├── context/                progressive hydration and evidence bundles
├── registry/               package compilation and SQLite/FTS indexes
├── rendering/              typed parameters and restricted templates
├── retrieval/              exact, lexical, fusion, future hybrid retrieval
├── tools/                  stable agent-facing protocols
└── verification/           deterministic quality gates

src/pharos_procedural_memory/
└── ...                     temporary compatibility wrappers

benchmarks/                 frozen evaluation protocols and seed cases
docs/                       architecture, identity, research, security, ADRs
tests/                      unit, integration, semantic, security tests
```

## Seed procedures

```text
numpy.normalize_axis
numpy.safe_divide
numpy.require_finite
numpy.validate_numeric_array
python.atomic_text_write
python.append_jsonl_event
pydantic.strict_model
pytest.numeric_parameter_matrix
```

Trust is assigned per procedure. A syntax-verified procedure is not presented as numerically or scientifically verified.

## Domain adapters

Technikon Core is domain-neutral. Future adapters may contribute procedure packages, repository enrichers, parameter kinds, verification gates, benchmarks, and provenance policies without weakening the core.

Planned directions include:

```text
Technikon Scientific Python
Technikon SPMKit / AFM
Technikon KegOS
Technikon Physics
Technikon Defensive Security
```

An AFM/SPM adapter may eventually encode procedures involving physical units, masks, channel invariants, boundary policies, frozen numerical fixtures, and scientific provenance. Technikon must depend on public, versioned SPMKit APIs rather than silently reproducing SPMKit algorithms.

## Local and edge deployment

The deterministic core remains useful without any model loaded:

```text
deterministic registry   always available
lexical retrieval        always available
structural execution     model-independent
verification             model-independent
embeddings               optional
reranking                optional
LLM disambiguation       optional
```

Models are clients of Technikon, not owners of its knowledge.

## Security model

Technikon assumes generated code may be wrong, procedure packages may be hostile, models may invent parameters, repository configuration may be unsafe, and files may change between planning and application.

Consequently:

- configuration is parsed, never executed;
- paths are confined to an explicit workspace;
- plans bind to pre-write hashes;
- unknown parameters are rejected;
- arbitrary-code placeholders are forbidden;
- network access is off by default;
- writes are transactional;
- failed gates preserve the original state;
- promotion requires explicit review;
- outputs carry evidence.

See [`docs/SECURITY.md`](docs/SECURITY.md).

## Research status

Technikon is experimental infrastructure. Its primary research question is:

> Does typed procedural retrieval combined with repository-aware structural application improve correctness, repeatability, and token efficiency for constrained local coding agents?

The included seed benchmark is deliberately marked `SEED_ONLY_NOT_FROZEN`; it cannot support research claims. Future claims require frozen cases, declared distractors, reproducible baselines, controlled ablations, fixed model versions, hardware telemetry, and preserved artifacts.

See [`docs/RESEARCH_BASIS.md`](docs/RESEARCH_BASIS.md).

## Project principles

```text
Evidence before eloquence.
No success without verification.
History remains inspectable.
Autonomy requires reversibility.
Models are replaceable.
Tools outrank confidence.
Product and research remain separate.
```

## Pharos Project

Technikon is the first AI/LLM systems division of **Pharos Project**. Pharos develops open scientific infrastructure around a common requirement: computational conclusions should remain inspectable from raw evidence to final claim.

Technikon extends that requirement to machine procedures. It preserves what was selected, why it was compatible, how it was applied, what was verified, and which claims remain unsupported.

## Status

`0.1.0a2 — First Light / Technikon Identity Cut` is an executable pre-alpha foundation, not a production release.

Before public publication, the project still requires:

- completion and integration of RepositoryProfile v1;
- a license decision;
- frozen benchmark v1;
- public security review;
- release reproducibility verification;
- final availability checks for repository and package names.

Read next:

- [`docs/PROJECT_CHARTER.md`](docs/PROJECT_CHARTER.md)
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- [`docs/IDENTITY.md`](docs/IDENTITY.md)
- [`docs/CONTRACTS_IMMUTABLE.md`](docs/CONTRACTS_IMMUTABLE.md)
- [`docs/MIGRATION_FROM_PPM.md`](docs/MIGRATION_FROM_PPM.md)
- [`docs/ROADMAP.md`](docs/ROADMAP.md)

## License

A public redistribution license has not yet been selected. See [`docs/LICENSE_DECISION.md`](docs/LICENSE_DECISION.md). Do not publish the repository before that decision is recorded.
