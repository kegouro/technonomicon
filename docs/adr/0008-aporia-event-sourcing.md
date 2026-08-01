# 8. Event-Sourced Procedural Memory Journal

- **Status**: Accepted
- **Date**: 2026-08-01

## Context
Procedural memory must maintain strict provenance, auditability, and deterministic rebuild capabilities without risking SQLite corruption as the single source of truth.

## Decision
Adopt daily append-only JSONL files under `.technikon/aporia/events/YYYY-MM-DD.jsonl` as the primary source of truth. The SQLite database is an unauthoritative derived index constructed deterministically by `AporiaCompiler`.

## Consequences
- **Positive**: Complete auditability, corrupt index can be safely deleted and rebuilt.
- **Negative**: Disk usage grows linearly with execution events; requires GC policies.
