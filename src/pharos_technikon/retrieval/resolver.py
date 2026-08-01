from __future__ import annotations

from ..enums import RecipeStatus, ResolutionStatus
from ..models import SearchHit, SearchResponse
from ..registry.sqlite_registry import SQLiteRegistry

_BLOCKED_STATES = {RecipeStatus.QUARANTINED, RecipeStatus.REJECTED}


class RecipeResolver:
    def __init__(self, registry: SQLiteRegistry) -> None:
        self.registry = registry

    def search(
        self,
        query: str,
        *,
        language: str = "python",
        repository_id: str | None = None,
        limit: int = 5,
    ) -> SearchResponse:
        exact = self.registry.exact_hit(query)
        candidates = (
            [exact]
            if exact
            else self.registry.lexical_hits(query, limit=max(limit * 2, 10))
        )
        filtered: list[SearchHit] = []
        incompatible_count = 0
        for hit in candidates:
            if hit is None:
                continue
            manifest = self.registry.get_manifest(hit.recipe_id, hit.version)
            compatible = self._compatible(manifest, language=language, repository_id=repository_id)
            if not compatible:
                incompatible_count += 1
                continue
            filtered.append(hit)
            if len(filtered) >= limit:
                break
        if filtered:
            return SearchResponse(status=ResolutionStatus.OK, query=query, hits=tuple(filtered))
        if incompatible_count:
            return SearchResponse(
                status=ResolutionStatus.INCOMPATIBLE,
                query=query,
                hits=(),
                reason="matching recipes failed hard compatibility filters",
            )
        return SearchResponse(
            status=ResolutionStatus.NO_MATCH,
            query=query,
            hits=(),
            reason="no indexed recipe matched the query",
        )

    @staticmethod
    def _compatible(manifest, *, language: str, repository_id: str | None) -> bool:
        if manifest.status in _BLOCKED_STATES:
            return False
        if language not in manifest.compatibility.languages:
            return False
        if repository_id and repository_id in manifest.compatibility.forbidden_repositories:
            return False
        if manifest.compatibility.repositories:
            return repository_id in manifest.compatibility.repositories
        return True
