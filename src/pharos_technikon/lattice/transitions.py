from __future__ import annotations

from .attempts import AttemptState

# Explicit table of allowed state transitions: from_state -> set of valid to_states
ALLOWED_TRANSITIONS: dict[AttemptState | None, set[AttemptState]] = {
    None: {AttemptState.NEW},
    AttemptState.NEW: {
        AttemptState.PROFILED,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
    },
    AttemptState.PROFILED: {
        AttemptState.LANGUAGE_RESOLVED,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
    },
    AttemptState.LANGUAGE_RESOLVED: {
        AttemptState.PREFLIGHTED,
        AttemptState.MEMORY_MATCHED,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
    },
    AttemptState.PREFLIGHTED: {
        AttemptState.MEMORY_MATCHED,
        AttemptState.PLANNED,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
    },
    AttemptState.MEMORY_MATCHED: {
        AttemptState.PLANNED,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
        AttemptState.DECISION_REQUIRED,
    },
    AttemptState.PLANNED: {
        AttemptState.DRY_RUN,
        AttemptState.VERIFYING,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
    },
    AttemptState.DRY_RUN: {
        AttemptState.VERIFYING,
        AttemptState.VERIFIED,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
    },
    AttemptState.VERIFYING: {
        AttemptState.VERIFIED,
        AttemptState.FAILED,
        AttemptState.ABSTAINED,
    },
    AttemptState.FAILED: {
        AttemptState.DISTILLED,
        AttemptState.ABSTAINED,
    },
    AttemptState.DISTILLED: {
        AttemptState.DECISION_REQUIRED,
        AttemptState.MODEL_REQUIRED,
        AttemptState.ABSTAINED,
        AttemptState.MEMORY_MATCHED,
    },
    AttemptState.DECISION_REQUIRED: {
        AttemptState.PLANNED,
        AttemptState.MODEL_REQUIRED,
        AttemptState.ABSTAINED,
    },
    AttemptState.VERIFIED: {AttemptState.DISTILLED},
    AttemptState.MODEL_REQUIRED: set(),
    AttemptState.ABSTAINED: set(),
}


def is_valid_transition(from_state: AttemptState | None, to_state: AttemptState) -> bool:
    valid_next = ALLOWED_TRANSITIONS.get(from_state, set())
    return to_state in valid_next
