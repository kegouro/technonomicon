from __future__ import annotations

import math

from .enums import MemoryTrustPlane

EVIDENCE_WEIGHTS: dict[MemoryTrustPlane, float] = {
    MemoryTrustPlane.TRUSTED: 1.0,
    MemoryTrustPlane.CANDIDATE: 0.5,
    MemoryTrustPlane.OBSERVATION: 0.2,
    MemoryTrustPlane.QUARANTINED: 0.0,
    MemoryTrustPlane.ARCHIVED: 0.1,
}


def wilson_score_interval(successes: int, total: int, z: float = 1.96) -> float:
    """Calculates Wilson lower bound for binomial proportion confidence interval."""
    if total <= 0:
        return 0.0
    p_hat = successes / total
    denominator = 1 + (z**2) / total
    centre = p_hat + (z**2) / (2 * total)
    spread = z * math.sqrt((p_hat * (1 - p_hat) + (z**2) / (4 * total)) / total)
    lower = (centre - spread) / denominator
    return max(0.0, float(lower))


compute_wilson_lower_bound = wilson_score_interval


def compute_utility_score(
    evidence_level: MemoryTrustPlane,
    success_count: int,
    failure_count: int,
    context_compatibility: float = 1.0,
) -> float:
    weight = EVIDENCE_WEIGHTS.get(evidence_level, 0.0)
    total = success_count + failure_count
    wilson = wilson_score_interval(success_count, total) if total > 0 else 0.5
    return weight * wilson * context_compatibility


def compute_net_value_per_byte(utility_score: float, size_bytes: int) -> float:
    return utility_score / max(size_bytes, 1)
