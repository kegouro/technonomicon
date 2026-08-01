# Pharos Technikon — Research Basis: Aporia Memory & Lattice Governance

## Theoretical Foundations

### 1. Deterministic Event-Sourced Procedural Memory
Traditional LLM memory systems store unstructured vector embeddings or unredacted conversation histories. This creates three major vulnerabilities:
- High latency and RAM consumption.
- Susceptibility to secret leakage and prompt injection.
- Unreproducible memory states.

Aporia addresses this by implementing an append-only JSONL event journal as the sole authority, combined with a rebuildable SQLite FTS5 index.

### 2. Multi-Plane Trust Governance
Memory records are partitioned across five trust planes:
- `OBSERVATION`: Raw execution outputs.
- `CANDIDATE`: Verified repair paths under evaluation.
- `TRUSTED`: Human-approved, policy-verified procedural knowledge.
- `QUARANTINED`: Suspicious or dangerous execution paths.
- `ARCHIVED`: Obsolete knowledge records.

### 3. Procedural Speculation
Instead of executing arbitrary code edits, Lattice dry-runs recipe parameter combinations using `ProceduralSpeculator` to filter out non-viable candidates prior to execution.
