# Repository Profile Specification v1

## Overview

`RepositoryProfile` represents a frozen, deterministic snapshot of a target workspace analyzed prior to recipe resolution, planning, and execution in Pharos Technikon.

## Schema Fields

- `repository_id`: Identifier for the profiled workspace (defaults to root directory name).
- `root`: Normalized POSIX string path of the workspace root.
- `profile_version`: Version of the profiler schema (`"1.0.0"`).
- `profile_sha256`: Canonical SHA-256 hash computed over all profile fields.
- `python_constraint`: Discovered Python version constraint (e.g., `">=3.11"`).
- `source_roots`: Tuple of identified source directories (e.g., `("src",)` or `(".",)`).
- `test_roots`: Tuple of test directories (e.g., `("tests",)`).
- `package_roots`: Discovered Python package directories containing `__init__.py`.
- `configuration_files`: Discovered configuration files (`pyproject.toml`, `setup.cfg`, etc.).
- `dependency_files`: Discovered dependency files (`pyproject.toml`, `requirements.txt`, etc.).
- `dependencies`: Extracted `DependencySpec` tuples (`name`, `constraint`, `kind`, `group`, `source_file`).
- `optional_dependency_groups`: Dictionary mapping optional group names to dependency names.
- `formatter`: Discovered formatter (`"ruff"`, `"black"`, or `None`).
- `linters`: Tuple of configured linters (`("flake8", "ruff")`).
- `typecheckers`: Tuple of configured typecheckers (`("mypy", "pyright")`).
- `test_runners`: Tuple of test runners (`("pytest", "tox")`).
- `top_level_symbols`: Discovered top-level AST symbols (`SymbolLocation`).
- `generated_file_patterns`: Explicit glob patterns designating generated files.
- `import_conventions`: Discovered import style and alias preferences.
- `warnings`: Diagnostic messages from static analysis or syntax errors.
- `unsupported_configuration`: Configuration elements detected but excluded from automatic processing.

## Configuration Section

In `pyproject.toml`:

```toml
[tool.pharos-technikon.repository]
generated-patterns = [
  "src/generated/**",
  "**/*_pb2.py",
]
```

Legacy section `[tool.pharos-procedural-memory.repository]` remains supported as a deprecated fallback in version `0.1.0a3`.

## CLI Usage

Inspect any workspace root using `technikon`:

```bash
technikon repo inspect /path/to/repo --output profile.json
```

Or using legacy CLI:

```bash
ppm repo inspect /path/to/repo --output profile.json
```
