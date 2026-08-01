from __future__ import annotations

from .enums import MemoryTrustPlane
from .index import AporiaIndex
from .models import ErrorFingerprint, ErrorProfile
from .utility import compute_utility_score


class AporiaRetrieval:
    def __init__(self, index: AporiaIndex) -> None:
        self.index = index

    def match_error(
        self,
        fingerprint: ErrorFingerprint,
        *,
        include_candidates: bool = False,
        limit: int = 5,
    ) -> list[tuple[ErrorProfile, float]]:
        # 1. Exact fingerprint match
        profiles = self.index.find_error_by_fingerprint(
            fingerprint.fingerprint_sha256, include_candidates=include_candidates
        )
        if not profiles:
            # 2. Lexical fallback
            profiles = self.index.lexical_search_errors(
                fingerprint.normalized_signature[:100], limit=limit * 2
            )

        # Trust plane filtering
        filtered: list[ErrorProfile] = []
        for p in profiles:
            if not include_candidates and p.evidence_level != MemoryTrustPlane.TRUSTED:
                continue
            filtered.append(p)

        # Utility ranking
        ranked: list[tuple[ErrorProfile, float]] = []
        for p in filtered:
            score = compute_utility_score(
                evidence_level=p.evidence_level,
                success_count=p.observation_count,
                failure_count=0,
            )
            ranked.append((p, score))

        ranked.sort(key=lambda item: item[1], reverse=True)
        return ranked[:limit]

    def search_by_intent(self, intent: str, limit: int = 5) -> list[ErrorProfile]:
        """Search error profiles by intent query using partitioned index."""
        return self.index.search_errors_partitioned(query=intent, limit=limit)
