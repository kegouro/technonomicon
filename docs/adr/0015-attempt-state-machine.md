# 15. Attempt State Machine & Step Execution

- Status: Accepted
- Date: 2026-08-01

## Context
Closed-loop repair attempts need deterministic step-by-step progress tracking, auditability, and replay capabilities.

## Decision
Implement `AttemptEngine` with an append-only event log (`AttemptEvent`) and state snapshots (`AttemptSnapshot`). Enforce explicit allowed state transitions and prohibit invalid shortcuts (e.g. `NEW -> VERIFIED`).

## Consequences
Guarantees step-by-step execution without hidden loops and provides full event replay capability.
