# Changelog

All notable changes will be documented here.

## [0.1.0a2] — 2026-08-01 — First Light / Technikon Identity Cut

### Added

- Canonical **Pharos Technikon** project identity.
- `pharos-technikon` distribution and `pharos_technikon` package namespace.
- Public `technikon` CLI and `.technikon/` state directory.
- Compatibility wrappers for the former `pharos_procedural_memory` namespace.
- Temporary `ppm` CLI compatibility entry point.
- Immutable contract identity binding without rewriting `PPM-Cxxx` IDs.
- Repository banner, wordmark, procedural-beacon mark, palette, and identity guide.
- Identity migration ADR, migration documentation, and shim-regeneration tooling.
- Compatibility and branding-integrity tests.

### Changed

- Public documentation, metadata, examples, benchmarks, and recipes now use the Technikon identity.
- Temporary transaction files use the `.technikon-tmp` suffix.
- Seed benchmark state now defaults to `.technikon/`.

### Preserved

- All semantic immutable contracts.
- Filesystem procedure authority.
- Public model semantics and JSON Schema structure.
- Model-free deterministic execution path.

## [0.1.0a1] — 2026-08-01 — First Light

### Added

- Frozen Pharos/KegOSLabAI-derived contracts.
- Typed public models for recipes, intents, plans, evidence, and verification.
- Filesystem-to-SQLite recipe compiler with FTS5.
- Deterministic exact/alias/lexical resolver.
- Progressive context hydration.
- Restricted typed template renderer.
- AST-validated bounded Python insertion and transactional application workflow.
- Eight seed recipes.
- CLI, tests, ADRs, research basis, and Antigravity handoff.

### Explicitly not claimed

- Production readiness.
- Semantic retrieval superiority.
- Agent-quality gains before benchmark execution on target hardware.
- Repository-wide refactoring support.
