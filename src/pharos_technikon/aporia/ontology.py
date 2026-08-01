from __future__ import annotations

from enum import Enum

from ..models import FrozenModel


class SurfaceFailureCode(str, Enum):  # noqa: UP042
    SYNTAX_ERROR = "SYNTAX_ERROR"
    IMPORT_ERROR = "IMPORT_ERROR"
    DEPENDENCY_ERROR = "DEPENDENCY_ERROR"
    TYPE_ERROR = "TYPE_ERROR"
    LINT_ERROR = "LINT_ERROR"
    TEST_FAILURE = "TEST_FAILURE"
    PACKAGING_ERROR = "PACKAGING_ERROR"
    TOOL_MISSING = "TOOL_MISSING"
    PATH_ERROR = "PATH_ERROR"
    METADATA_MISMATCH = "METADATA_MISMATCH"
    GENERATED_FILE_BLOCKED = "GENERATED_FILE_BLOCKED"
    STALE_PLAN = "STALE_PLAN"
    RESOURCE_EXHAUSTION = "RESOURCE_EXHAUSTION"
    UNKNOWN = "UNKNOWN"


class HypothesisStatus(str, Enum):  # noqa: UP042
    HYPOTHESIZED = "HYPOTHESIZED"
    REPRODUCED = "REPRODUCED"
    CONTRADICTED = "CONTRADICTED"
    CONFIRMED = "CONFIRMED"


class RootCauseHypothesis(FrozenModel):
    hypothesis_id: str
    error_id: str
    cause_code: str
    context_predicates: tuple[str, ...] = ()
    supporting_evidence_ids: tuple[str, ...] = ()
    contradicting_evidence_ids: tuple[str, ...] = ()
    status: HypothesisStatus = HypothesisStatus.HYPOTHESIZED
