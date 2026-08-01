# Pharos Technikon — Low-Spec Research Protocol

## Objective
To establish rigorous benchmark protocols for evaluating procedural memory performance, context efficiency, and execution latency on hardware with strict resource constraints (e.g. low-power CPUs, limited RAM, no GPU acceleration).

## Experimental Metrics

### Verified Capability Density (VCD)
Formula:
$$\text{VCD} = \frac{\text{verified\_tasks}}{\max(\text{generated\_tokens}, 1) \times \max(\text{peak\_rss\_gib}, \epsilon) \times \max(\text{wall\_seconds}, \epsilon)}$$

Where:
- `verified_tasks`: Count of tasks passing deterministic test suites (AST/linter verified).
- `generated_tokens`: Count of LLM generated tokens (0 in B0/B1 deterministic modes).
- `peak_rss_gib`: Peak RAM consumption in GiB.
- `wall_seconds`: Total wall-clock execution time in seconds.

## Evaluation Rules
1. All baseline evaluations must run inside isolated virtual environments (`.venv`).
2. Multi-tier budget benchmarks must measure B0 and B1 deterministic fallback prior to any higher-tier invocation.
3. Seed benchmark results without full hardware matrix validation are tagged as `SEED_ONLY_NOT_FROZEN`.
