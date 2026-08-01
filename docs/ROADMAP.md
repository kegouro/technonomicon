# Roadmap

## M0 — First Light foundation (`0.1.0a1`)

Delivered:

- immutable contracts;
- registry compiler;
- exact/alias/FTS retrieval;
- progressive hydration;
- typed rendering;
- AST-validated bounded Python application;
- hash-bound transaction and basic verification;
- seed procedures;
- tests and documentation.

## M0.1 — Technikon identity (`0.1.0a2`)

Delivered:

- canonical Pharos Technikon identity;
- `pharos-technikon` distribution;
- `pharos_technikon` package;
- `technikon` CLI and `.technikon/` state namespace;
- temporary `ppm` and `pharos_procedural_memory` compatibility surfaces;
- immutable-contract identity binding;
- brand system and repository assets;
- migration ADR and compatibility tests.

## M1 — Repository awareness (`0.1.0a3` — Delivered)

- robust `RepositoryProfile` v1 (`pharos_technikon.repository`);
- symbol index and duplicate-helper detection (`SymbolIndex`);
- pyproject-driven formatter/linter/test runner/typechecker discovery;
- import-style adaptation;
- generated-file detection (`GeneratedFileDetector`);
- profile-bound planning (`profile_sha256`);
- hard compatibility profile integration in `RecipeResolver`;
- CLI command `technikon repo inspect` and legacy `ppm repo inspect`.

## M1.5 — Aporia / Lattice Foundation (`0.1.0a4` — Delivered)

- event-sourced JSONL journal (`.technikon/aporia/events/`);
- rebuildable SQLite derivative index (`indexes/aporia.sqlite`);
- fail-closed regex secret redaction & path normalization;
- deterministic SHA-256 error fingerprinting (`compute_error_fingerprint`);
- multi-plane trust governance (`TrustManager` with `OBSERVATION`, `CANDIDATE`, `TRUSTED`, `QUARANTINED`, `ARCHIVED`);
- distilled evidence crystal builder (`CrystalBuilder`);
- diagnostic adapters (`pytest`, `ruff`, `mypy`, `python`, `generic`);
- hardware profile auto-detection (`detect_hardware_profile`);
- budget tier scheduler (`AdaptiveScheduler` for B0..B6);
- procedural speculator (`ProceduralSpeculator`);
- Verified Capability Density metric (`VCD`).

## M1.6 — Semantic Routing / Closed Loop (`0.1.0a5` — Delivered)

- Language Intelligence (`LanguageDetector`, `LanguageInventory`, `TaskLanguageResolution`);
- Deterministic resolution precedence (Explicit -> Extension -> Shebang -> Subproject -> Manifest -> Dominant -> UNKNOWN);
- Relational partition tables (`recipe_languages`, `memory_languages`, etc.) with search order `partition -> context -> trust -> FTS -> ranking`;
- Surface failure ontology & `PackagingAdapter` parsing (`python -m build`, `pip`, `wheel`, `sdist`, `pyproject.toml`);
- Append-only `AttemptEngine` state machine, state transition table, deterministic replay, and explicit `LANGUAGE_APPLICATION_UNSUPPORTED` fail;
- Dynamic B0, B1, B3, B4 budget tier execution in `AdaptiveScheduler`;
- Contextual memory lifecycle, Wilson lower bound utility calculation, 8 MiB hot-index GC planner, and `RedactionVerdict` policy;
- CLI commands: `technikon language [inspect|resolve]`, `technikon attempt [start|step|show|replay|trace]`, `technikon aporia [ingest|explain|graph|resolutions|gc]`.

## M2 — Verification depth

- isolated focused-test runner;
- configurable Ruff/Mypy/Pyright gates;
- sandboxed procedure validators;
- event and evidence store;
- atomic multi-file transactions.

## M3 — Retrieval challengers

- embedding protocol implementation;
- local embedding benchmark;
- RRF and calibrated thresholds;
- bounded procedure-relationship graph;
- optional reranker;
- cache invalidation metrics.

## M4 — Small-model interface

- llama.cpp structured-output adapter;
- compact tool descriptions;
- intent extraction benchmark;
- `NoModel`, router, and challenger comparison.

## M5 — Scientific evaluation

- frozen task suite;
- free-generation baseline;
- snippet baseline;
- typed-procedure baseline;
- structural-application baseline;
- latency, RAM, token, and correctness measurements on the Yoga.

## M6 — AFM/SPM domain package

- design against public SPMKit contracts;
- scientific provenance;
- unit/mask/metadata invariants;
- cross-validation procedure families;
- no duplication of SPMKit core algorithms.
