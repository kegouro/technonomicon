from __future__ import annotations

from typing import Any

from ..models import FrozenModel
from .lifecycle import MemoryLifecycleState
from .utility import compute_net_value_per_byte, compute_wilson_lower_bound

DEFAULT_HOT_INDEX_BUDGET_BYTES = 8 * 1024 * 1024  # 8 MiB


class GCActionProposal(FrozenModel):
    memory_id: str
    current_status: str
    proposed_status: str
    reason: str
    size_bytes: int
    utility: float
    net_value_per_byte: float


class RetentionReport(FrozenModel):
    total_memories: int
    total_bytes: int
    target_budget_bytes: int
    exceeds_budget: bool
    proposals: tuple[GCActionProposal, ...] = ()


def evaluate_memory_retention(
    memory_id: str,
    successes: int,
    trials: int,
    evidence_level_weight: float = 1.0,
    context_compat: float = 1.0,
    size_bytes: int = 1024,
) -> tuple[float, float]:
    """Calculate utility score and net value per byte."""
    wilson = compute_wilson_lower_bound(successes, trials)
    utility = wilson * evidence_level_weight * context_compat
    net_val = compute_net_value_per_byte(utility, size_bytes)
    return utility, net_val


def plan_garbage_collection(
    records: list[dict[str, Any]],
    target_budget_bytes: int = DEFAULT_HOT_INDEX_BUDGET_BYTES,
) -> RetentionReport:
    """Plan garbage collection for index entries without modifying journal/artifacts."""
    proposals: list[GCActionProposal] = []
    total_bytes = 0

    evaluated: list[tuple[str, str, int, float, float]] = []

    for r in records:
        mem_id = r.get("error_id") or r.get("memory_id") or r.get("id") or "unknown"
        status = r.get("status") or MemoryLifecycleState.ACTIVE.value
        size = len(str(r))
        total_bytes += size

        succ = r.get("success_count", 1)
        trials = r.get("trial_count", 1)
        util, net_val = evaluate_memory_retention(mem_id, succ, trials, size_bytes=size)
        evaluated.append((mem_id, status, size, util, net_val))

    evaluated.sort(key=lambda x: x[4])  # sort by net_value_per_byte ascending

    current_bytes = total_bytes
    if current_bytes > target_budget_bytes:
        for mem_id, status, size, util, net_val in evaluated:
            if current_bytes <= target_budget_bytes:
                break
            if status != MemoryLifecycleState.ARCHIVED.value:
                proposals.append(
                    GCActionProposal(
                        memory_id=mem_id,
                        current_status=status,
                        proposed_status=MemoryLifecycleState.ARCHIVED.value,
                        reason="exceeds_hot_index_budget",
                        size_bytes=size,
                        utility=util,
                        net_value_per_byte=net_val,
                    )
                )
                current_bytes -= size

    return RetentionReport(
        total_memories=len(records),
        total_bytes=total_bytes,
        target_budget_bytes=target_budget_bytes,
        exceeds_budget=total_bytes > target_budget_bytes,
        proposals=tuple(proposals),
    )
