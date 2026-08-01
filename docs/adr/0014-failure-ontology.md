# 14. Failure Ontology and Diagnostic Adapters

- Status: Accepted
- Date: 2026-08-01

## Context
Failure analysis requires distinguishing immediate observed diagnostic symptoms from root cause hypotheses.

## Decision
Introduce `SurfaceFailureCode` for surface error classification and `PackagingAdapter` to parse build/packaging logs. Maintain `RootCauseHypothesis` with evidence tracking (`HYPOTHESIZED`, `REPRODUCED`, `CONTRADICTED`, `CONFIRMED`).

## Consequences
Enables structured diagnostic parsing across compilers, test runners, and packaging tools.
