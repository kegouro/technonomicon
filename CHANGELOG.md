# Changelog

All notable changes will be documented here.

## [0.1.0a6] — 2026-08-01 — Technonomicon Rebrand

### Changed
- Public project identity rebranded from **Pharos Technikon** to **Technonomicon**.
- Updated tagline to `Executable knowledge for machines that cannot afford to forget.`.
- Added new primary CLI executable `technonomicon` while retaining backward-compatible `technikon` and `ppm` commands.
- Synchronized release identity across package metadata, CITATION.cff, README, and CLI diagnostics.

## [0.1.0a5] — 2026-08-01 — Semantic Routing / Closed Loop

### Added
- **Language Intelligence Subsystem** (`pharos_technikon.repository.languages`): `LanguageDetector`, `LanguageInventory`, `LanguageInventoryEntry`, `TaskLanguageResolution`, `LanguageEvidence`, `LanguageCertainty`. Deterministic resolution precedence: Explicit -> Extension -> Shebang -> Subproject Config -> Manifests -> Dominant -> UNKNOWN.
- **Index Partitioning & Pre-Filtering**: Derived relational partition tables (`recipe_languages`, `memory_languages`, etc.) enforcing mandatory search order (`partition -> context -> trust -> FTS -> ranking`).
- **Failure Ontology & Diagnostic Adapters**: `SurfaceFailureCode`, `HypothesisStatus`, `RootCauseHypothesis`, and enhanced `PackagingAdapter` (`python -m build`, `pip`, `wheel`, `sdist`, `pyproject.toml`).
- **Attempt State Machine & Closed-Loop Engine** (`pharos_technikon.lattice.engine`): `AttemptEngine`, `AttemptEvent`, `AttemptSnapshot`, `AttemptState`, append-only JSONL log, explicit state transition table, deterministic replay, and explicit `LANGUAGE_APPLICATION_UNSUPPORTED` failure on non-Python structural edits.
- **Real Budget Tiers B0, B1, B3, B4**: Extended `AdaptiveScheduler` with real budget tier decisions and context token estimates.
- **Contextual Memory Lifecycle, Retention & Redaction**: `ContextualMemorySpec`, `MemoryLifecycleState`, Wilson lower bound utility score, net value per byte calculation, 8 MiB hot-index budget GC planner, and `RedactionVerdict` policy (`SAFE_TO_PERSIST`, `METADATA_ONLY`, `REJECTED`).
- **CLI Subcommands**: `technikon language [inspect|resolve]`, `technikon attempt [start|step|show|replay|trace]`, `technikon aporia [ingest|explain|graph|resolutions|gc]`.

## [0.1.0a4] — 2026-08-01 — Aporia / Lattice Foundation

### Added
- **Aporia Procedural Memory Subsystem** (`pharos_technikon.aporia`): Event-sourced JSONL journal (`.technikon/aporia/events/`), rebuildable SQLite derivative index (`indexes/aporia.sqlite`), regex secret redaction, path normalization, error fingerprinting, content-addressed artifact store, causally structured repair graph (`CausalRepairGraph`), multi-plane memory trust governance (`TrustManager`), evidence crystal builder (`CrystalBuilder`), diagnostic adapters (`generic`, `python`, `pytest`, `ruff`, `mypy`), preflight engine (`PreflightEngine`), and captive subprocess runner (`CommandRunner`).
- **Lattice Subsystem** (`pharos_technikon.lattice`): Hardware profile detector (`detect_hardware_profile`), declarative task schema (`PraxisIR`), budget tier scheduler (`AdaptiveScheduler` for B0..B6), procedural speculator (`ProceduralSpeculator`), task crystallizer (`TaskCrystallizer`), and Verified Capability Density (`VCD`) metrics.
- `technikon aporia [capture|rebuild|stats|preflight|crystal|match|promote|quarantine|gc]` and `technikon lattice [inspect|decide|speculate]` CLI subcommands.
- Dual-contract suite with `contracts/aporia_contracts_v1.json` and `aporia_contracts_v1.sha256`.
- Apache 2.0 Licensing (`LICENSE`, `pyproject.toml`, `CITATION.cff`).
- JSON schemas: `command-event.schema.json`, `error-profile.schema.json`, `evidence-crystal.schema.json`, `praxis-ir.schema.json`.

## [0.1.0a3] — 2026-08-01 — Repository Awareness

### Added

- Modular Repository Awareness subsystem (`pharos_technikon.repository`): `RepositoryProfile` v1, `RepositoryProfiler`, `SymbolIndex`, `GeneratedFileDetector`, static configuration parser, static dependency extractor, and import convention detector.
- Integration of `RepositoryProfile` into `RecipeResolver` (hard compatibility filters for language, Python version, dependencies, repository ID, required imports).
- Integration of `RepositoryProfile` into `ApplicationPlanner` and `ApplicationTransaction` via `profile_sha256` binding, generated file blocking, and exact symbol collision blocking.
- `technikon repo inspect PATH [--output FILE]` subcommand and legacy `ppm repo inspect` support.
- ADR 0007 (`docs/adr/0007-repository-profile-v1.md`), `docs/REPOSITORY_PROFILE.md`, `docs/M1_IMPORT_PROVENANCE.md`, and `reports/M1_TECHNIKON_FUSION_VALIDATION.md`.
- `repository-profile.schema.json` schema export.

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
