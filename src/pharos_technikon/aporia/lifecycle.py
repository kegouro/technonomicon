from __future__ import annotations

from enum import Enum

from pydantic import Field

from ..models import FrozenModel
from ..repository.languages import TaskLanguageResolution


class MemoryLifecycleState(str, Enum):  # noqa: UP042
    ACTIVE = "ACTIVE"
    STALE = "STALE"
    SUPERSEDED = "SUPERSEDED"
    CONTRADICTED = "CONTRADICTED"
    QUARANTINED = "QUARANTINED"
    ARCHIVED = "ARCHIVED"


class ContextualMemorySpec(FrozenModel):
    language_predicates: tuple[str, ...] = ()
    dialect_predicates: tuple[str, ...] = ()
    runtime_ranges: tuple[str, ...] = ()
    ecosystems: tuple[str, ...] = ()
    toolchains: tuple[str, ...] = ()
    tool_versions: dict[str, str] = Field(default_factory=dict)
    repository_characteristics: tuple[str, ...] = ()
    valid_from: str | None = None
    valid_until: str | None = None
    superseded_by: str | None = None
    contradictions: tuple[str, ...] = ()
    lifecycle_state: MemoryLifecycleState = MemoryLifecycleState.ACTIVE


def evaluate_context_compatibility(
    spec: ContextualMemorySpec,
    lang_resolution: TaskLanguageResolution | None = None,
) -> tuple[float, bool]:
    """Evaluate compatibility score (0.0 to 1.0) and whether it's a strong match."""
    if spec.lifecycle_state in (
        MemoryLifecycleState.ARCHIVED,
        MemoryLifecycleState.QUARANTINED,
        MemoryLifecycleState.SUPERSEDED,
    ):
        return 0.0, False

    if not lang_resolution or not lang_resolution.selected_languages:
        return 0.5, False

    sel_lang = lang_resolution.selected_languages[0]
    if spec.language_predicates and sel_lang not in spec.language_predicates:
        return 0.0, False

    score = 0.5
    strong = False

    if spec.language_predicates and sel_lang in spec.language_predicates:
        score += 0.3
        strong = True

    if spec.ecosystems and any(e in lang_resolution.ecosystems for e in spec.ecosystems):
        score += 0.1

    if spec.toolchains and any(t in lang_resolution.toolchains for t in spec.toolchains):
        score += 0.1

    return min(score, 1.0), strong
