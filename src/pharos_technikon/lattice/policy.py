from __future__ import annotations

from ..models import FrozenModel


class AttemptPolicy(FrozenModel):
    max_steps: int = 12
    max_candidates: int = 3
    max_verifier_calls: int = 5
    max_wall_time_sec: float = 60.0
    concurrency: int = 1
    allow_non_python_edits: bool = False
