from __future__ import annotations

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
from .preflight import PreflightCheckResult, PreflightEngine
from .promotion import PromotionError, TrustManager
from .redaction import redact_structure, redact_text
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
    "CrystalBuilder",
    "DiagnosticSlice",
    "ErrorClassification",
    "ErrorFingerprint",
    "ErrorProfile",
    "ErrorSeverity",
    "EventJournal",
    "EvidenceCrystal",
    "HardwareCostSample",
    "InterventionKind",
    "InterventionRecord",
    "JournalIntegrityError",
    "MemoryTrustPlane",
    "NegativeKnowledgeRecord",
    "NodeType",
    "OutcomeRecord",
    "OutcomeStatus",
    "PreflightCheckResult",
    "PreflightEngine",
    "PromotionError",
    "RelationType",
    "ResolutionProfile",
    "TrustManager",
    "compute_error_fingerprint",
    "compute_net_value_per_byte",
    "compute_utility_score",
    "normalize_diagnostic_text",
    "normalize_paths",
    "redact_structure",
    "redact_text",
    "wilson_score_interval",
]
