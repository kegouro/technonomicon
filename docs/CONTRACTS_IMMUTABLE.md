# Immutable contracts

These contracts are inherited from KegOSLabAI and frozen for the first public architecture of Pharos Technikon.

The machine-readable authority is [`contracts/immutable_contracts.json`](../contracts/immutable_contracts.json). That file intentionally retains the historical `PPM-Cxxx` identifier namespace and remains byte-for-byte unchanged by the Technikon branding migration. The binding is documented in [`contracts/identity_binding.json`](../contracts/identity_binding.json).

A normal feature branch may add implementation detail but may not weaken these constraints.

## Core laws

1. **Evidence before eloquence.** Reports distinguish source material, tool output, inference, assumptions, and proposals.
2. **No success without verification.** Rendering is not verification; parsing is not testing; a skipped test is not a pass.
3. **Append-only history.** Agents never rewrite or publish Git history.
4. **Reversible autonomy.** Writes occur only inside an explicit workspace and bind to a pre-write hash.
5. **Models are replaceable.** The deterministic core remains useful with `NoModelBackend`.
6. **Deterministic first.** LLMs do not validate paths, hashes, syntax, command exit codes, or compatibility.
7. **Filesystem source of truth.** SQLite, FTS, and future vector indexes are disposable compiled artifacts.
8. **Typed placeholders only.** Parameters represent bounded semantic values, not arbitrary code.
9. **Progressive hydration.** L0 cards precede L1 contracts, L2 examples, and L3 executable payloads.
10. **Fail closed.** Ambiguity or incompatibility never silently falls through to execution.
11. **No autonomous promotion.** A successful patch can become a candidate, not a trusted production procedure.
12. **Network off by default.** The package can compile, search, and apply procedures offline.
13. **Product and research remain separate.** Dense retrieval, rerankers, and learned policies enter through champion–challenger evaluation.
14. **Provenance is required.** Every procedure version carries origin and licensing metadata.
15. **Repository context precedes writes.** Every plan is bound to a workspace, target, and hash.

## Changing a contract

A semantic contract change requires all of the following:

- explicit approval from José Labarca Baeza;
- major contract version increment;
- an Architecture Decision Record;
- migration and backward-compatibility analysis;
- contract tests;
- changelog entry;
- no silent reinterpretation of existing procedure packages.

A branding or documentation change may not be used to rewrite stable contract identifiers.
