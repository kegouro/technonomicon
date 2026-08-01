from __future__ import annotations

import argparse
import json
import statistics
import time
from pathlib import Path

from pharos_technikon.registry.compiler import RegistryCompiler
from pharos_technikon.registry.sqlite_registry import SQLiteRegistry
from pharos_technikon.retrieval.resolver import RecipeResolver


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--recipes', default='recipes')
    parser.add_argument('--cases', default='benchmarks/technikon_v1/cases.jsonl')
    parser.add_argument('--db', default='.technikon/benchmark-registry.sqlite')
    parser.add_argument('--output', default='reports/seed_benchmark.json')
    args = parser.parse_args()

    registry = SQLiteRegistry(Path(args.db))
    count, registry_hash = RegistryCompiler(Path(args.recipes), registry).compile()
    resolver = RecipeResolver(registry)
    case_lines = Path(args.cases).read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in case_lines if line.strip()]
    results = []
    latencies = []
    reciprocal_ranks = []
    recall1 = 0
    recall3 = 0
    for case in cases:
        started = time.perf_counter()
        response = resolver.search(case['query'], limit=5)
        latency_ms = (time.perf_counter() - started) * 1000
        latencies.append(latency_ms)
        ids = [hit.recipe_id for hit in response.hits]
        expected = case['expected_recipe']
        rank = ids.index(expected) + 1 if expected in ids else None
        if rank == 1:
            recall1 += 1
        if rank is not None and rank <= 3:
            recall3 += 1
        reciprocal_ranks.append(0.0 if rank is None else 1.0 / rank)
        results.append({**case, 'retrieved': ids, 'rank': rank, 'latency_ms': latency_ms})

    report = {
        'status': 'SEED_ONLY_NOT_FROZEN',
        'claims_allowed': False,
        'recipe_count': count,
        'registry_hash': registry_hash,
        'case_count': len(cases),
        'recall_at_1': recall1 / len(cases),
        'recall_at_3': recall3 / len(cases),
        'mrr': statistics.fmean(reciprocal_ranks),
        'latency_ms_mean': statistics.fmean(latencies),
        'results': results,
    }
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
