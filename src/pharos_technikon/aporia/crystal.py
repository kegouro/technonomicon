from __future__ import annotations

import hashlib
import json

from .models import EvidenceCrystal


class CrystalBuilder:
    def __init__(self, task_id: str, goal: str, max_tokens: int = 1000) -> None:
        self.task_id = task_id
        self.goal = goal
        self.max_tokens = max_tokens
        self.selected_recipe_ids: list[str] = []
        self.selected_memory_ids: list[str] = []
        self.accepted_facts: list[str] = []
        self.rejected_actions: list[str] = []
        self.failure_chain: list[str] = []
        self.unresolved_decisions: list[str] = []
        self.repository_profile_sha256: str | None = None
        self.next_budget: str = "B1"

    def build(self) -> EvidenceCrystal:
        # Approximate 4 chars per token
        max_bytes = self.max_tokens * 4

        # Prune if exceeding
        facts = list(self.accepted_facts)
        failures = list(self.failure_chain)

        raw = {
            "task_id": self.task_id,
            "goal": self.goal,
            "accepted_facts": facts,
            "failure_chain": failures,
            "unresolved": self.unresolved_decisions,
        }
        encoded = json.dumps(raw, sort_keys=True).encode("utf-8")

        while len(encoded) > max_bytes and len(facts) > 1:
            facts.pop()
            raw["accepted_facts"] = facts
            encoded = json.dumps(raw, sort_keys=True).encode("utf-8")

        crystal_sha256 = hashlib.sha256(encoded).hexdigest()
        crystal_id = f"crystal-{crystal_sha256[:12]}"
        estimated_tokens = len(encoded) // 4

        return EvidenceCrystal(
            crystal_id=crystal_id,
            task_id=self.task_id,
            repository_profile_sha256=self.repository_profile_sha256,
            goal=self.goal,
            selected_recipe_ids=tuple(sorted(set(self.selected_recipe_ids))),
            selected_memory_ids=tuple(sorted(set(self.selected_memory_ids))),
            accepted_facts=tuple(facts),
            rejected_actions=tuple(self.rejected_actions),
            failure_chain=tuple(failures),
            unresolved_decisions=tuple(self.unresolved_decisions),
            next_budget=self.next_budget,
            estimated_context_tokens=estimated_tokens,
            crystal_sha256=crystal_sha256,
        )
