# Contributing to Pharos Technikon

Technikon is pre-alpha research infrastructure. Contributions must preserve deterministic behavior, evidence boundaries, and the immutable contracts.

## Before changing code

Read:

1. `AGENTS.md`;
2. `docs/CONTRACTS_IMMUTABLE.md`;
3. `docs/ARCHITECTURE.md`;
4. the relevant ADRs.

Run the baseline:

```bash
python -m pip install -e '.[dev]'
python -m pytest
python -m ruff check src tests scripts
python -m mypy src/pharos_technikon
python scripts/validate_release.py
```

## Change discipline

Use the smallest coherent change that satisfies a testable requirement:

```text
inspect → hypothesis → focal test → minimal implementation
→ focal validation → full validation → evidence report
```

Do not:

- delegate deterministic validation to an LLM;
- add arbitrary-code placeholders;
- mutate canonical procedure packages during compilation;
- make SQLite canonical;
- enable network access by default;
- promote procedures automatically;
- weaken or silently reinterpret contracts;
- restore historical PPM names as canonical;
- report benchmark improvements from the seed suite.

## Naming

New code uses:

```text
pharos_technikon
technikon
.technikon/
```

The legacy package and CLI are compatibility-only.

## Evidence in pull requests

Include:

- problem and bounded scope;
- files changed;
- tests added or changed;
- exact validation commands and results;
- contract impact;
- known limitations;
- benchmark impact, when applicable.

## License status

No public contribution license has been selected yet. Do not accept external contributions until `docs/LICENSE_DECISION.md` is resolved.
