#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

cd "$ROOT"
technikon compile >/dev/null
cp examples/demo_target.py "$WORK/target.py"
technikon plan numpy.normalize_axis \
  --workspace "$WORK" \
  --target "$WORK/target.py" \
  --set function_name=normalize_rows \
  --set default_axis=1 \
  --output "$WORK/plan.json" >/dev/null
technikon apply "$WORK/plan.json" --dry-run
