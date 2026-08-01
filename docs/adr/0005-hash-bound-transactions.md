# ADR 0005: Hash-bound transactions

**Status:** accepted and frozen

An application plan binds to the target hash and workspace. Writes are staged, parsed, diffed and atomically replaced. Changed preconditions invalidate the plan.
