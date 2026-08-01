# Antigravity handoff

Antigravity is not being asked to invent the architecture. It is being asked to finish bounded implementation milestones while preserving the existing contracts.

The canonical identity is `pharos-technikon` / `pharos_technikon` / `technikon`. If M1 work was produced against the historical namespace, follow `docs/MIGRATION_FROM_PPM.md` and regenerate compatibility shims after moving the new modules.

## Baseline command

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest
technikon doctor
technikon compile
technikon search "normalize arrays safely"
```

Do not edit until the baseline result is recorded.

## First allowed milestone

Implement **RepositoryProfile v1** without changing public contracts unnecessarily.

Required outputs:

1. parse `pyproject.toml`, `setup.cfg`, `tox.ini` and common lockfiles;
2. detect Python/source/test roots;
3. detect formatter, linter, typechecker and test runner;
4. discover existing top-level symbols using AST;
5. identify generated files using explicit patterns only;
6. add focused tests;
7. integrate the profile into hard compatibility checks and planning;
8. preserve the `NoModel` execution path.

## Explicit prohibitions

- no LangChain/LlamaIndex dependency;
- no dashboard;
- no agent swarm;
- no learned retrieval before deterministic benchmarks;
- no arbitrary Python validators executed on the host;
- no rewriting recipe manifests during compilation;
- no semantic change to immutable contracts;
- no publication or Git history rewriting.

## Acceptance evidence

Antigravity must return:

```text
STATUS
BASELINE TEST RESULT
COMMITS
FILES CHANGED
FOCAL TESTS
FULL TESTS
CONTRACTS PRESERVED
KNOWN LIMITATIONS
NEXT SMALLEST STEP
```
