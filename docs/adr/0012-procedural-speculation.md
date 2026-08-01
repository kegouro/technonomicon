# 12. Procedural Speculation Over Recipe Parameter Spaces

- **Status**: Accepted
- **Date**: 2026-08-01

## Context
Applying recipe parameters blindly can corrupt codebase state or trigger breaking changes.

## Decision
Introduce `ProceduralSpeculator` to dry-run parameter alternatives across recipe manifests before writing plans to disk or applying AST modifications.

## Consequences
- **Positive**: Prevents application of invalid parameter combinations.
- **Negative**: Adds light CPU evaluation cost per candidate during planning.
