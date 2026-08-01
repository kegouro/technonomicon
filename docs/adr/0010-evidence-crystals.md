# 10. Distilled Evidence Crystals

- **Status**: Accepted
- **Date**: 2026-08-01

## Context
Language models and bounded intelligence runtimes operate under strict token and context limits. Raw log files exceed these bounds.

## Decision
Implement `CrystalBuilder` to distill accepted facts, diagnostic slices, and negative knowledge records into compact, content-addressed `EvidenceCrystal` objects under configurable token/byte ceilings.

## Consequences
- **Positive**: Fits complex task histories into small context budgets.
- **Negative**: Truncates non-essential log lines.
