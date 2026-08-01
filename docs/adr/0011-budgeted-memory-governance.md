# 11. Budgeted Resource Governance and Scheduling Tiers

- **Status**: Accepted
- **Date**: 2026-08-01

## Context
Hardware environments vary from low-spec embedded nodes to cluster nodes. Execution must degrade gracefully when model inference is unavailable.

## Decision
Establish budget tiers B0 through B6. In version `0.1.0a4`, tiers B0 (deterministic AST) and B1 (lexical retrieval) execute without a model, while tiers B2-B6 return `MODEL_REQUIRED`.

## Consequences
- **Positive**: Fail-closed execution guarantees system predictability without requiring LLM dependencies.
- **Negative**: High-level semantic reasoning requires tier elevation when an LLM backend is configured.
