from __future__ import annotations

from typing import Any

from pydantic import Field

from ..models import FrozenModel
from .enums import (
    ErrorClassification,
    ErrorSeverity,
    InterventionKind,
    MemoryTrustPlane,
    OutcomeStatus,
)


class ArtifactRef(FrozenModel):
    sha256: str
    media_type: str = "text/plain"
    encoding: str = "utf-8"
    size_bytes: int = Field(ge=0)
    relative_storage_path: str
    redacted: bool = True
    truncated: bool = False


class DiagnosticSlice(FrozenModel):
    source: str
    start_line: int = Field(ge=1)
    end_line: int = Field(ge=1)
    kind: str
    content: str
    content_sha256: str


class HardwareCostSample(FrozenModel):
    hardware_profile_id: str
    wall_time_ms: float = Field(ge=0.0)
    peak_rss_kib: float | None = None
    stdout_bytes: int = Field(ge=0)
    stderr_bytes: int = Field(ge=0)
    generated_tokens: int = Field(default=0, ge=0)
    model_calls: int = Field(default=0, ge=0)
    verifier_calls: int = Field(default=0, ge=0)
    gpu_shared_memory_kib: float | None = None
    measurement_limitations: tuple[str, ...] = ()


class CommandEvent(FrozenModel):
    schema_version: str = "1.0.0"
    event_id: str
    timestamp_utc: str
    command_argv: tuple[str, ...]
    tool_family: str
    workspace: str
    cwd_relative: str
    repository_profile_sha256: str | None = None
    environment_fingerprint: str
    exit_code: int
    signal: int | None = None
    duration_ms: float = Field(ge=0.0)
    stdout_artifact: ArtifactRef | None = None
    stderr_artifact: ArtifactRef | None = None
    diagnostic_slices: tuple[DiagnosticSlice, ...] = ()
    hardware_cost: HardwareCostSample | None = None
    invoked_by: str = "technikon.runner"
    provenance: dict[str, str] = Field(default_factory=dict)


class ErrorFingerprint(FrozenModel):
    fingerprint_version: int = 1
    tool_family: str
    phase: str
    exception_type: str
    diagnostic_codes: tuple[str, ...] = ()
    normalized_signature: str
    stable_tokens: tuple[str, ...] = ()
    fingerprint_sha256: str


class ErrorProfile(FrozenModel):
    error_id: str
    fingerprint: ErrorFingerprint
    classification: ErrorClassification
    severity: ErrorSeverity
    reproducibility: float = Field(default=1.0, ge=0.0, le=1.0)
    context_predicates: dict[str, Any] = Field(default_factory=dict)
    possible_causes: tuple[str, ...] = ()
    resolution_ids: tuple[str, ...] = ()
    anti_resolution_ids: tuple[str, ...] = ()
    observation_count: int = Field(default=1, ge=1)
    first_observed_at: str
    last_observed_at: str
    evidence_level: MemoryTrustPlane = MemoryTrustPlane.OBSERVATION
    status: str = "active"


class InterventionRecord(FrozenModel):
    intervention_id: str
    error_id: str
    action_kind: InterventionKind
    parameters: dict[str, Any] = Field(default_factory=dict)
    persistence: str = "transient"
    risk: str = "LOW"
    plan_sha256: str | None = None
    performed_at: str
    performed_by: str = "technikon.aporia"


class OutcomeRecord(FrozenModel):
    outcome_id: str
    intervention_id: str
    status: OutcomeStatus
    immediate_error_resolved: bool
    clean_environment_verified: bool
    verification_records: tuple[dict[str, Any], ...] = ()
    next_error_id: str | None = None
    hardware_cost: HardwareCostSample | None = None
    observed_at: str


class ResolutionProfile(FrozenModel):
    resolution_id: str
    applies_to_fingerprints: tuple[str, ...]
    preconditions: tuple[str, ...] = ()
    intervention_template: dict[str, Any]
    required_verification: tuple[str, ...] = ()
    success_count: int = Field(default=0, ge=0)
    failure_count: int = Field(default=0, ge=0)
    contextual_statistics: dict[str, Any] = Field(default_factory=dict)
    evidence_level: MemoryTrustPlane = MemoryTrustPlane.CANDIDATE
    supported_versions: tuple[str, ...] = ()
    unsupported_versions: tuple[str, ...] = ()
    average_cost: HardwareCostSample | None = None
    status: str = "active"


class NegativeKnowledgeRecord(FrozenModel):
    negative_id: str
    error_fingerprint: ErrorFingerprint
    rejected_action: dict[str, Any]
    reason: str
    context_predicates: dict[str, Any] = Field(default_factory=dict)
    contradicting_evidence: tuple[str, ...] = ()
    evidence_level: MemoryTrustPlane = MemoryTrustPlane.CANDIDATE
    status: str = "active"


class EvidenceCrystal(FrozenModel):
    crystal_id: str
    task_id: str
    repository_profile_sha256: str | None = None
    goal: str
    selected_recipe_ids: tuple[str, ...] = ()
    selected_memory_ids: tuple[str, ...] = ()
    accepted_facts: tuple[str, ...] = ()
    rejected_actions: tuple[str, ...] = ()
    failure_chain: tuple[str, ...] = ()
    unresolved_decisions: tuple[str, ...] = ()
    next_budget: str = "B1"
    estimated_context_tokens: int = Field(ge=0)
    crystal_sha256: str
