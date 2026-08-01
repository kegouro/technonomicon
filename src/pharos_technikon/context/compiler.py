from __future__ import annotations

from pathlib import Path

from ..enums import HydrationLevel
from ..models import EvidenceItem, RecipeContextBundle
from ..registry.sqlite_registry import SQLiteRegistry


class ContextCompiler:
    def __init__(self, registry: SQLiteRegistry) -> None:
        self.registry = registry

    def hydrate(
        self,
        recipe_id: str,
        *,
        levels: tuple[HydrationLevel, ...] = (HydrationLevel.L0,),
        token_budget: int = 4096,
    ) -> RecipeContextBundle:
        manifest = self.registry.get_manifest(recipe_id)
        package = self.registry.package_path(recipe_id)
        evidence: list[EvidenceItem] = []
        omitted: list[str] = []
        total = 0

        def add(kind: str, source: Path, priority: int) -> None:
            nonlocal total
            if not source.is_file():
                omitted.append(f"missing:{source.name}")
                return
            content = source.read_text(encoding="utf-8")
            estimate = max(1, len(content) // 4)
            if total + estimate > token_budget:
                omitted.append(f"budget:{source.name}")
                return
            evidence.append(
                EvidenceItem(
                    id=f"{recipe_id}:{kind}",
                    kind=kind,
                    content=content,
                    source=str(source),
                    exact=True,
                    priority=priority,
                    estimated_tokens=estimate,
                )
            )
            total += estimate

        if HydrationLevel.L0 in levels:
            add("card", package / manifest.card_path, 100)
        if HydrationLevel.L1 in levels:
            add("contract", package / manifest.contract_path, 90)
        if HydrationLevel.L2 in levels and manifest.examples_path:
            add("examples", package / manifest.examples_path, 60)
        if HydrationLevel.L3 in levels:
            add("payload", package / manifest.payload_path, 80)

        return RecipeContextBundle(
            recipe_id=manifest.id,
            version=manifest.version,
            levels=levels,
            evidence=tuple(evidence),
            omitted=tuple(omitted),
            estimated_tokens=total,
            registry_hash=self.registry.registry_hash(),
        )
