from __future__ import annotations

import hashlib
from enum import Enum

from ..models import FrozenModel
from .models import BudgetTier


class AttemptState(str, Enum):  # noqa: UP042
    NEW = "NEW"
    PROFILED = "PROFILED"
    LANGUAGE_RESOLVED = "LANGUAGE_RESOLVED"
    PREFLIGHTED = "PREFLIGHTED"
    PLANNED = "PLANNED"
    DRY_RUN = "DRY_RUN"
    VERIFYING = "VERIFYING"
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"
    DISTILLED = "DISTILLED"
    MEMORY_MATCHED = "MEMORY_MATCHED"
    DECISION_REQUIRED = "DECISION_REQUIRED"
    MODEL_REQUIRED = "MODEL_REQUIRED"
    ABSTAINED = "ABSTAINED"


class AttemptEvent(FrozenModel):
    event_id: str
    attempt_id: str
    from_state: AttemptState | None = None
    to_state: AttemptState
    evidence_ids: tuple[str, ...] = ()
    reason_code: str
    timestamp_utc: str
    event_sha256: str = ""


class AttemptSnapshot(FrozenModel):
    attempt_id: str
    current_state: AttemptState
    repository_profile_sha256: str = ""
    language_resolution_sha256: str = ""
    praxis_ir_sha256: str = ""
    budget_tier: BudgetTier = BudgetTier.B0
    step_count: int = 0
    candidate_count: int = 0
    evidence_ids: tuple[str, ...] = ()
    unresolved_decisions: tuple[str, ...] = ()
    snapshot_sha256: str = ""


def compute_event_hash(event: AttemptEvent) -> str:
    raw = (
        f"{event.event_id}|{event.attempt_id}|{event.from_state}|{event.to_state}|"
        f"{','.join(event.evidence_ids)}|{event.reason_code}|{event.timestamp_utc}"
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def compute_snapshot_hash(snapshot: AttemptSnapshot) -> str:
    raw = (
        f"{snapshot.attempt_id}|{snapshot.current_state}|{snapshot.repository_profile_sha256}|"
        f"{snapshot.language_resolution_sha256}|{snapshot.praxis_ir_sha256}|{snapshot.budget_tier.value}|"
        f"{snapshot.step_count}|{snapshot.candidate_count}"
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
