# Domain adapters

Technikon Core remains domain-neutral. Domain adapters may add procedure packages, repository-profile enrichers, deterministic parameter kinds, verification gates, benchmark cases, and provenance rules.

An adapter may not weaken core path, contract, provenance, or verification requirements.

## Candidate adapter families

```text
pharos-technikon-scientific-python
pharos-technikon-spmkit
pharos-technikon-kegos
pharos-technikon-physics
pharos-technikon-defensive-security
```

These names are architectural placeholders, not published packages.

## AFM/SPMKit direction

A future `pharos-technikon-spmkit` adapter could define procedures such as:

- validating channel shape, units, and metadata;
- generating immutable result wrappers;
- preserving masks and exclusion semantics;
- constructing frozen numerical test matrices;
- selecting public SPMKit preprocessing operations;
- generating cross-validation scaffolds;
- attaching scientific provenance to procedure application.

The adapter should depend on public SPMKit APIs and frozen scientific contracts. Technikon must never silently reproduce or fork SPMKit algorithms. Scientific trust belongs to the domain implementation and its validation evidence, not to the fact that a procedure package exists.
