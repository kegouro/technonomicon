# Pharos Technikon — Aporia Memory Subsystem Architecture

## Overview
Aporia is the bounded, deterministic procedural memory subsystem of Pharos Technikon (`0.1.0a4`).
It provides event-sourced observation logging, secret-redacted evidence capture, error fingerprinting, causally structured repair graphs, and multi-plane trust governance.

## Architectural Principles
1. **Append-Only File Journal**: All execution events are appended to daily JSONL files (`.technikon/aporia/events/YYYY-MM-DD.jsonl`).
2. **Rebuildable SQLite Derivative Index**: The SQLite database (`indexes/aporia.sqlite`) is an unauthoritative index that can be destroyed and reconstructed deterministically from the journal.
3. **Strict Secret Redaction**: Absolute regex-based stripping of API keys, Bearer tokens, PEM keys, passwords, cookies, home paths, UUIDs, and email addresses prior to journal insertion or indexing.
4. **Deterministic Fingerprinting**: Stable SHA-256 error fingerprints derived from normalized tool family, execution phase, exception type, diagnostic codes, and path-sanitized stack signatures.
5. **Multi-Tier Trust Planes**: Five explicit memory governance levels (`OBSERVATION`, `CANDIDATE`, `TRUSTED`, `QUARANTINED`, `ARCHIVED`). Autonomous self-promotion to `TRUSTED` is strictly forbidden.

## Storage Hierarchy
```text
.technikon/aporia/
├── events/
│   └── YYYY-MM-DD.jsonl            # Primary append-only event source of truth
├── artifacts/
│   └── sha256/
│       └── <prefix>/
│           └── <hash>              # Content-addressed raw execution logs (redacted)
└── indexes/
    └── aporia.sqlite               # Derived FTS5 & relational search index
```

## Subsystem Components
- `EventJournal`: Manages line-delimited JSON log files with strict schema validation and truncation detection (`JournalIntegrityError`).
- `ArtifactStore`: Content-addressed storage for stdout/stderr logs.
- `AporiaIndex`: SQLite database with FTS5 virtual table (`error_fts`) for lexical and exact fingerprint queries.
- `AporiaCompiler`: Reads journal records sequentially to rebuild the SQLite index.
- `AporiaRetrieval`: Exact fingerprint matching, normalized signature fallback, and FTS search.
- `CausalRepairGraph`: Directed graph modeling causal relationships between commands, errors, hypotheses, interventions, and outcomes.
- `TrustManager`: Enforces policy-governed transitions across trust planes.
