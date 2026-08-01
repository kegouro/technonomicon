from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import Field

from ..models import FrozenModel


class BudgetTier(str, Enum):  # noqa: UP042
    B0 = "B0"  # exact deterministic resolution
    B1 = "B1"  # lexical retrieval + trusted Aporia memory
    B2 = "B2"  # one short model call (returns MODEL_REQUIRED in 0.1.0a4)
    B3 = "B3"  # additional L1/L2 hydration
    B4 = "B4"  # procedural speculation
    B5 = "B5"  # extended reasoning (returns MODEL_REQUIRED in 0.1.0a4)
    B6 = "B6"  # unrestricted generation (returns MODEL_REQUIRED in 0.1.0a4)


class LatticeDecision(FrozenModel):
    selected_tier: BudgetTier
    reason: str
    estimated_context_tokens: int = Field(default=0, ge=0)
    model_required: bool = False
    details: dict[str, Any] = Field(default_factory=dict)
