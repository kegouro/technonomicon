from __future__ import annotations

from .adapters import PackagingAdapter
from .artifacts import ArtifactStore
from .compiler import AporiaCompiler
from .crystal import CrystalBuilder
from .enums import (
    ErrorClassification,
    ErrorSeverity,
    InterventionKind,
    MemoryTrustPlane,
    NodeType,
    OutcomeStatus,
    RelationType,
)
from .fingerprint import compute_error_fingerprint
from .graph import CausalEdge, CausalNode, CausalRepairGraph
from .index import AporiaIndex
from .journal import EventJournal, JournalIntegrityError
from .lifecycle import ContextualMemorySpec, MemoryLifecycleState, evaluate_context_compatibility
from .models import (
    ArtifactRef,
    CommandEvent,
    DiagnosticSlice,
    ErrorFingerprint,
    ErrorProfile,
    EvidenceCrystal,
    HardwareCostSample,
    InterventionRecord,
    NegativeKnowledgeRecord,
    OutcomeRecord,
    ResolutionProfile,
)
from .normalization import normalize_diagnostic_text, normalize_paths
from .ontology import HypothesisStatus, RootCauseHypothesis, SurfaceFailureCode
from .preflight import PreflightCheckResult, PreflightEngine
from .promotion import PromotionError, TrustManager
from .redaction import redact_structure, redact_text
from .redaction_policy import RedactionVerdict, evaluate_redaction
from .retention import (
    GCActionProposal,
    RetentionReport,
    evaluate_memory_retention,
    plan_garbage_collection,
)
from .retrieval import AporiaRetrieval
from .runner import CommandRunner
from .service import AporiaService
from .utility import compute_net_value_per_byte, compute_utility_score, wilson_score_interval

__all__ = [
    "AporiaCompiler",
    "AporiaIndex",
    "AporiaRetrieval",
    "AporiaService",
    "ArtifactRef",
    "ArtifactStore",
    "CausalEdge",
    "CausalNode",
    "CausalRepairGraph",
    "CommandEvent",
    "CommandRunner",
    "ContextualMemorySpec",
    "CrystalBuilder",
    "DiagnosticSlice",
    "ErrorClassification",
    "ErrorFingerprint",
    "ErrorProfile",
    "ErrorSeverity",
    "EventJournal",
    "EvidenceCrystal",
    "GCActionProposal",
    "HardwareCostSample",
    "HypothesisStatus",
    "InterventionKind",
    "InterventionRecord",
    "JournalIntegrityError",
    "MemoryLifecycleState",
    "MemoryTrustPlane",
    "NegativeKnowledgeRecord",
    "NodeType",
    "OutcomeRecord",
    "OutcomeStatus",
    "PackagingAdapter",
    "PreflightCheckResult",
    "PreflightEngine",
    "PromotionError",
    "RedactionVerdict",
    "RelationType",
    "ResolutionProfile",
    "RetentionReport",
    "RootCauseHypothesis",
    "SurfaceFailureCode",
    "TrustManager",
    "compute_error_fingerprint",
    "compute_net_value_per_byte",
    "compute_utility_score",
    "evaluate_context_compatibility",
    "evaluate_memory_retention",
    "evaluate_redaction",
    "normalize_diagnostic_text",
    "normalize_paths",
    "plan_garbage_collection",
    "redact_structure",
    "redact_text",
    "wilson_score_interval",
]
