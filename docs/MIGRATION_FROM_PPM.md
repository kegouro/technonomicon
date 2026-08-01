# Migration from the First Light PPM identity

## Scope

Version `0.1.0a2` changes the public identity from **Pharos Procedural Memory** to **Pharos Technikon** without changing the semantics of the immutable contract set.

## Public replacements

| Historical surface | Technikon surface | Status |
|---|---|---|
| `pharos-procedural-memory` | `pharos-technikon` | distribution renamed |
| `pharos_procedural_memory` | `pharos_technikon` | new canonical import |
| `ppm` | `technikon` | new canonical CLI |
| `.ppm/` | `.technikon/` | new canonical state directory |
| PPM project label | Pharos Technikon | public identity renamed |

## Compatibility window

The following remain temporarily available:

```python
import pharos_procedural_memory
```

```bash
ppm doctor
```

Compatibility wrappers re-export the canonical implementation from `pharos_technikon`. New code must not use the historical namespace.

The `ppm` CLI reads `.technikon/registry.sqlite` by default. If the Technikon database does not exist but a legacy `.ppm/registry.sqlite` does, the CLI can read the legacy path for migration continuity.

## Immutable contracts

`contracts/immutable_contracts.json` and its SHA-256 file are intentionally unchanged. Contract IDs beginning with `PPM-C` remain stable because they may be referenced by reports, tests, and future datasets.

The branding migration adds `contracts/identity_binding.json`; it does not reinterpret contract semantics.

## Integrating Antigravity M1

Antigravity began RepositoryProfile v1 against the `0.1.0a1` package namespace. The safe integration order is:

1. preserve the Antigravity M1 commits or patch;
2. apply its functional changes to the Technikon tree;
3. move new modules from `pharos_procedural_memory` to `pharos_technikon`;
4. run `python scripts/regenerate_legacy_shims.py`;
5. update imports in new tests and scripts;
6. execute the complete Technikon validation suite;
7. keep the identity migration and M1 evidence distinguishable in history.

Do not resolve conflicts by restoring the old distribution name or CLI as canonical.

## Planned removal

No removal version is frozen yet. Before deleting compatibility surfaces, the project must:

- publish an explicit deprecation policy;
- verify no frozen benchmark or recipe references depend on them;
- add a migration test;
- record the decision in an ADR and changelog.
