# ADR 0007: RepositoryProfile v1 and Deterministic Awareness

**Status:** accepted and frozen

## Context

Before searching, planning, or applying a recipe, Pharos Technikon must understand the target repository's structure, toolchain, Python version constraints, dependencies, top-level symbols, generated file locations, and code conventions.

## Decision

We implement a modular, deterministic repository profiling subsystem (`pharos_technikon.repository`) without relying on an LLM or executing target repository code.

### 1. Configuration Sources & Precedence

Static configuration discovery inspects `pyproject.toml`, `setup.cfg`, `tox.ini`, `pytest.ini`, and standard tool configs.
Canonical configuration section: `[tool.pharos-technikon.repository]`.
Legacy configuration section fallback: `[tool.pharos-procedural-memory.repository]`.

If both sections exist, `[tool.pharos-technikon.repository]` takes precedence and a deterministic warning is recorded in the profile warnings.

### 2. Scanning Limits & Boundary Safety

To guarantee safe and bounded execution across large codebases, filesystem scanning excludes standard build/cache directories (`.git`, `.venv`, `.tox`, `.mypy_cache`, `node_modules`, etc.) and enforces configurable maximum depth (`max_depth=10`) and maximum file count (`max_files=5000`).

### 3. Strategy for Hashing & Reproducibility

`profile_sha256` is derived deterministically from the canonical JSON representation of the profile (with `profile_sha256` omitted). All collections are sorted deterministically before hashing. `ApplicationPlan` binds to `profile_sha256`, invalidating plans if repository configuration or symbols change prior to transaction commit.

### 4. Error Treatment

Files with invalid Python syntax or unreadable encoding do not halt profiling. Parsing errors are captured as explicit items in `warnings`, allowing remaining valid modules and metadata to be profiled safely.

### 5. Why the Profiler Does Not Use an LLM

Per Core Law 6 (**deterministic first**), structural facts, AST symbol extraction, configuration keys, file paths, and hashes must be exact, reproducible, and mechanically verifiable. Delegating path safety or symbol lookup to a probabilistic model introduces hallucination risks and breaks fail-closed guarantees.

### 6. Postponed Features

Semantic symbol similarity, embedding indexes, learned dependency resolution, and CST-based code rewriting are deferred to subsequent milestones (M2–M3).
