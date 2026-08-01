# Language Intelligence Specification

## 1. Overview
Pharos Technikon `0.1.0a5` introduces deterministic language awareness and index partitioning. Language intelligence profiles workspaces to build a `LanguageInventory` and resolves task language using explicit deterministic precedence rules.

## 2. Detection Precedence Rules
Task language resolution follows an immutable deterministic evaluation sequence:

1. **Explicit Task Language**: Command-line flag or explicit override parameter.
2. **Target File Extension**: Standard extension mapping (`.py`, `.ts`, `.rs`, `.c`, `.cpp`, `.sh`, etc.).
3. **Static Parser / Shebang**: Shebang header inspection for extensionless scripts (`#!/bin/bash`, `#!/usr/bin/env python3`).
4. **Subproject Configuration**: Manifest inspection (`pyproject.toml`, `package.json`, `Cargo.toml`).
5. **Dominant Repository Language**: File count and source byte calculation across workspace.
6. **UNKNOWN**: Fallback when no language indicators match.

## 3. Filtering & Search Order
Search order enforces pre-filtering before lexical FTS or utility ranking:

```text
Compatibility Partition -> Context Filter -> Trust Filter -> FTS Lexical Retrieval -> Utility Ranking
```

- **EXPLICIT / EXACT / STRONG**: Enforces hard language compatibility filtering.
- **WEAK**: Provides ranking score boost without hard exclusion.
- **AMBIGUOUS**: Performs union query across candidate language partitions.
- **UNKNOWN**: Skips language-based exclusion.
