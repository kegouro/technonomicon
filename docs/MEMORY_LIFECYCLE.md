# Memory Lifecycle & Retention Policy

## 1. Overview
Aporia memory items advance through explicit lifecycle states (`ACTIVE`, `STALE`, `SUPERSEDED`, `CONTRADICTED`, `QUARANTINED`, `ARCHIVED`). Context compatibility and Wilson lower bound utility scores dictate memory retention.

## 2. Retention Metrics & Budgeting
- **Utility Score**: Computed using Wilson lower bound on historical success/trials multiplied by context compatibility.
- **Net Value Per Byte**: Utility divided by record byte size.
- **Hot Index Budget**: Default 8 MiB limit (`MAX_HOT_INDEX_BYTES`). Entries exceeding budget are proposed for demotion/archiving via `technikon aporia gc --dry-run`.
- **Journal Preservation**: Garbage collection never deletes event log journal entries or referenced artifacts.

## 3. Redaction Policy
Content submitted for persistence undergoes redaction evaluation:
- `SAFE_TO_PERSIST`: Content contains no sensitive keys or hazardous structures.
- `METADATA_ONLY`: Content contains private keys (`-----BEGIN PRIVATE KEY-----`) or non-UTF8 binary data; only metadata and hash are persisted.
- `REJECTED`: Content contains NUL bytes or unclosed secret blocks; content is rejected.
