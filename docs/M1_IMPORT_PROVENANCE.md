# M1 Import Provenance & Technikon Integration Record

## Source Repository Information

- **Source Repository Path:** `/home/kegouro/HIBRIS/Workshop ⁄ Proyectos/Technikon/pharos-procedural-memory-0.1.0a1-first-light`
- **Source Branch:** `main`
- **Source HEAD:** `3b4791b`
- **Source Commits Preserved in Git History (`archive/antigravity-m1`):**
  - `b729876` initial baseline from zip
  - `a612488` fix(baseline): resolve pre-existing type annotation and linting issues
  - `3b4791b` feat(repository): implement M1 Repository Awareness / RepositoryProfile v1

## Integration Target Information

- **Integration Target Path:** `/home/kegouro/HIBRIS/Workshop ⁄ Proyectos/Technikon/pharos-technikon`
- **Integration Branch:** `integrate/m1-repository-awareness`
- **Canonical Namespace:** `pharos_technikon`
- **Legacy Compatibility Namespace:** `pharos_procedural_memory`
- **Canonical CLI:** `technikon`
- **Legacy CLI:** `ppm`
- **Canonical State Directory:** `.technikon/`

## Ported Subsystem Files

- `src/pharos_technikon/repository/__init__.py`
- `src/pharos_technikon/repository/models.py`
- `src/pharos_technikon/repository/profiler.py`
- `src/pharos_technikon/repository/configuration.py`
- `src/pharos_technikon/repository/dependencies.py`
- `src/pharos_technikon/repository/symbols.py`
- `src/pharos_technikon/repository/generated.py`
- `src/pharos_technikon/repository/conventions.py`

## Core Integration Modifications

- `src/pharos_technikon/models.py`: Added `profile_sha256: str | None = None` to `ApplicationPlan`.
- `src/pharos_technikon/retrieval/resolver.py`: Integrated `RepositoryProfile` hard compatibility filters.
- `src/pharos_technikon/application/planner.py`: Integrated generated file blocking, dependency checks, `SymbolIndex` collision detection, and `profile_sha256` binding.
- `src/pharos_technikon/application/transaction.py`: Integrated `profile_sha256` equality verification to reject stale plans.
- `src/pharos_technikon/cli.py`: Added `repo inspect` subcommand to `technikon` and `ppm` CLIs.

## Semantic Adjustments & Configuration Precedence

1. **Configuration Precedence:**
   Primary configuration section: `[tool.pharos-technikon.repository]`.
   Deprecated fallback section: `[tool.pharos-procedural-memory.repository]`.
   When both exist, `[tool.pharos-technikon.repository]` is used and a deterministic warning is added to profile warnings.

2. **Compatibility Namespace Generation:**
   `scripts/regenerate_legacy_shims.py` dynamically builds legacy wrappers in `src/pharos_procedural_memory/` that re-export symbols from `pharos_technikon`, maintaining strict class identity.
