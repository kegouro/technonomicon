from __future__ import annotations

import itertools
from pathlib import Path
from typing import Any

from ..application.planner import ApplicationPlanner
from ..models import ApplicationPlan, FrozenModel, RecipeManifest
from ..registry.sqlite_registry import SQLiteRegistry


class SpeculationCandidate(FrozenModel):
    candidate_index: int
    parameters: dict[str, Any]
    plan: ApplicationPlan | None = None
    passed_dry_run: bool = False
    error: str | None = None


class ProceduralSpeculator:
    def __init__(self, registry: SQLiteRegistry, max_candidates: int = 3) -> None:
        self.registry = registry
        self.max_candidates = max_candidates
        self.planner = ApplicationPlanner(registry)

    def speculate(
        self,
        manifest: RecipeManifest,
        parameter_alternatives: dict[str, tuple[Any, ...]],
        workspace: Path | str,
        focal_symbol: str = "main",
    ) -> list[SpeculationCandidate]:
        if not parameter_alternatives:
            return []

        keys = sorted(parameter_alternatives.keys())
        value_tuples = [parameter_alternatives[k] for k in keys]
        combinations = list(itertools.product(*value_tuples))

        candidates: list[SpeculationCandidate] = []
        for idx, combo in enumerate(combinations[: self.max_candidates], start=1):
            supplied_params = dict(zip(keys, combo, strict=False))
            try:
                plan = self.planner.plan(
                    recipe_id=manifest.id,
                    target=Path("src/main.py"),
                    workspace=Path(workspace),
                    supplied_parameters=supplied_params,
                )
                candidates.append(
                    SpeculationCandidate(
                        candidate_index=idx,
                        parameters=supplied_params,
                        plan=plan,
                        passed_dry_run=True,
                        error=None,
                    )
                )
            except Exception as exc:
                candidates.append(
                    SpeculationCandidate(
                        candidate_index=idx,
                        parameters=supplied_params,
                        plan=None,
                        passed_dry_run=False,
                        error=str(exc),
                    )
                )

        return candidates
