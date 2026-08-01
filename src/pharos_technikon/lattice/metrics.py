from __future__ import annotations

from ..models import FrozenModel


class LatticeMetrics(FrozenModel):
    verified_success_rate: float
    generated_tokens_per_verified_task: float
    model_calls_per_verified_task: float
    peak_rss_kib: float
    wall_time_seconds: float
    verifier_calls: int
    context_bytes_injected: int
    time_to_first_valid_candidate_ms: float
    experimental_verified_capability_density: float


def compute_verified_capability_density(
    verified_tasks: int,
    generated_tokens: int,
    peak_rss_kib: float,
    wall_seconds: float,
    epsilon: float = 1e-6,
) -> float:
    """Calculates Verified Capability Density (VCD).

    PROPOSED EXPERIMENTAL METRIC.
    Formula: verified_tasks /
    (max(generated_tokens, 1) * max(peak_gib, epsilon) * max(wall_seconds, epsilon))
    """
    peak_gib = max(peak_rss_kib / (1024.0 * 1024.0), epsilon)
    tokens_factor = max(generated_tokens, 1)
    time_factor = max(wall_seconds, epsilon)
    return float(verified_tasks / (tokens_factor * peak_gib * time_factor))
