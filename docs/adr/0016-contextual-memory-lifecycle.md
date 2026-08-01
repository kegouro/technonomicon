# 16. Contextual Memory Lifecycle and Redaction Policy

- Status: Accepted
- Date: 2026-08-01

## Context
Aporia memory records require lifecycle state management, context matching, net value budgeting, and sensitive content redaction.

## Decision
Define `ContextualMemorySpec` with lifecycle states (`ACTIVE`, `STALE`, `SUPERSEDED`, `CONTRADICTED`, `QUARANTINED`, `ARCHIVED`). Implement `evaluate_redaction` returning `RedactionVerdict` (`SAFE_TO_PERSIST`, `METADATA_ONLY`, `REJECTED`). Calculate net value per byte and provide dry-run garbage collection.

## Consequences
Protects against persisting private keys/secrets and keeps hot index memory bounded within 8 MiB limits.
