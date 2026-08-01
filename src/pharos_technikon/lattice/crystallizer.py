from __future__ import annotations

from ..aporia.crystal import CrystalBuilder
from ..aporia.models import EvidenceCrystal


class TaskCrystallizer:
    def distill(
        self,
        task_id: str,
        goal: str,
        accepted_facts: list[str],
        rejected_actions: list[str],
        failure_chain: list[str],
        selected_recipes: list[str] | None = None,
        max_tokens: int = 1000,
    ) -> EvidenceCrystal:
        builder = CrystalBuilder(task_id=task_id, goal=goal, max_tokens=max_tokens)
        for fact in accepted_facts:
            builder.accepted_facts.append(fact)
        for rejected in rejected_actions:
            builder.rejected_actions.append(rejected)
        for fail in failure_chain:
            builder.failure_chain.append(fail)
        if selected_recipes:
            builder.selected_recipe_ids.extend(selected_recipes)
        return builder.build()
