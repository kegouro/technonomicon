# ADR 0006 — Technikon identity and compatibility boundary

**Status:** accepted  
**Date:** 2026-08-01

## Context

The executable First Light foundation was initially named Pharos Procedural Memory and exposed `pharos_procedural_memory`, `ppm`, and `.ppm/`. That descriptor accurately identified one mechanism but was too narrow for the first AI/LLM systems division of Pharos Project, which is expected to include repository intelligence, scientific skill systems, verification, local inference integration, and domain adapters.

## Decision

The canonical identity becomes **Pharos Technikon**:

```text
repository/distribution: pharos-technikon
Python package:          pharos_technikon
CLI:                     technikon
state directory:         .technikon/
```

The historical Python namespace and CLI remain compatibility surfaces during the pre-alpha migration window.

The immutable v1 contract JSON and `PPM-Cxxx` IDs remain byte-for-byte unchanged. A separate identity-binding document records that those machine identifiers belong to the Technikon lineage.

## Consequences

Positive:

- the brand can encompass more than procedural memory;
- the public API has a distinctive and coherent name;
- the historical foundation remains traceable;
- Antigravity M1 can be migrated without semantic contract changes.

Costs:

- the wheel temporarily contains two import namespaces;
- compatibility wrappers require tests and later removal policy;
- the state-directory fallback adds a small migration branch;
- new contributors must distinguish stable contract IDs from branding.

## Rejected alternatives

- rewriting `PPM-Cxxx` IDs, because that would break immutable references for aesthetic reasons;
- keeping `ppm` as the canonical CLI, because it is generic and no longer reflects project scope;
- renaming all internal concepts from recipe to skill immediately, because branding must not trigger a semantic contract rewrite;
- coupling the migration to RepositoryProfile M1, because identity and functionality should remain independently auditable.
