# Failure Ontology & Diagnostic Adapters

## 1. Overview
Pharos Technikon separates observed surface error symptoms from root-cause hypotheses. Surface failures are classified into discrete `SurfaceFailureCode`s, while root-cause hypotheses maintain typed evidence status (`HYPOTHESIZED`, `REPRODUCED`, `CONTRADICTED`, `CONFIRMED`).

## 2. Surface Failure Codes
- `SYNTAX_ERROR`: Code or configuration parsing failure.
- `IMPORT_ERROR`: Missing module or symbol resolution error.
- `DEPENDENCY_ERROR`: Missing requirement or version mismatch.
- `TYPE_ERROR`: Typechecker validation failure.
- `LINT_ERROR`: Code formatting or lint rule violation.
- `TEST_FAILURE`: Assertion failure during verification.
- `PACKAGING_ERROR`: Build backend, sdist, or wheel build failure.
- `TOOL_MISSING`: Executable or toolchain binary unavailable.
- `PATH_ERROR`: Missing or invalid path.
- `METADATA_MISMATCH`: Version or digest mismatch.
- `GENERATED_FILE_BLOCKED`: Attempted direct modification of generated asset.
- `STALE_PLAN`: Plan preconditions invalidated by workspace changes.
- `RESOURCE_EXHAUSTION`: Memory, disk, or timeout limit reached.
- `UNKNOWN`: Unclassified failure.

## 3. Diagnostic Adapters
Diagnostic adapters parse stdout/stderr from CLI tool executions:
- `PythonAdapter`: Captures Python tracebacks and syntax errors.
- `MypyAdapter`: Captures type checking errors with line references.
- `RuffAdapter`: Captures lint violations.
- `PytestAdapter`: Captures test failure assertions.
- `PackagingAdapter`: Captures build failures from `build`, `pip`, `wheel`, and `pyproject.toml`.
