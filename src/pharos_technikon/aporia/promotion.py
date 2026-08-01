from __future__ import annotations

from ..errors import RegistryError
from .enums import MemoryTrustPlane
from .index import AporiaIndex
from .journal import EventJournal
from .models import ErrorProfile


class PromotionError(RegistryError):
    """Raised when memory promotion fails policy validation."""


class TrustManager:
    def __init__(self, journal: EventJournal, index: AporiaIndex) -> None:
        self.journal = journal
        self.index = index

    def promote_error(
        self,
        error_id: str,
        target_plane: MemoryTrustPlane,
        *,
        reason: str,
        promoted_by: str = "human_operator",
        verified_outcome_id: str | None = None,
    ) -> ErrorProfile:
        if not reason or len(reason.strip()) < 5:
            raise PromotionError("promotion requires a valid textual reason (at least 5 chars)")
        if promoted_by.startswith("technikon.") or promoted_by == "auto":
            raise PromotionError("autonomous self-promotion is strictly forbidden")

        # Search directly by error_id
        target_profile: ErrorProfile | None = None
        with self.index.connect() as conn:
            row = conn.execute(
                "SELECT data_json FROM error_profiles WHERE error_id = ?", (error_id,)
            ).fetchone()
            if row:
                target_profile = ErrorProfile.model_validate_json(row["data_json"])

        if not target_profile:
            raise PromotionError(f"error profile {error_id} not found")

        if target_plane == MemoryTrustPlane.TRUSTED and not verified_outcome_id:
            raise PromotionError("promotion to TRUSTED requires a verified outcome record")

        updated_dict = target_profile.model_dump()
        updated_dict["evidence_level"] = target_plane.value
        updated_profile = ErrorProfile.model_validate(updated_dict)

        self.journal.append(
            "ERROR_PROFILE",
            updated_profile.model_dump(),
        )
        self.index.insert_error_profile(updated_profile)
        return updated_profile

    def quarantine_error(self, error_id: str, *, reason: str) -> ErrorProfile:
        if not reason:
            raise PromotionError("quarantine requires a textual reason")

        with self.index.connect() as conn:
            row = conn.execute(
                "SELECT data_json FROM error_profiles WHERE error_id = ?", (error_id,)
            ).fetchone()
            if not row:
                raise PromotionError(f"error profile {error_id} not found")
            target_profile = ErrorProfile.model_validate_json(row["data_json"])

        updated_dict = target_profile.model_dump()
        updated_dict["evidence_level"] = MemoryTrustPlane.QUARANTINED.value
        updated_dict["status"] = "quarantined"
        updated_profile = ErrorProfile.model_validate(updated_dict)

        self.journal.append("ERROR_PROFILE", updated_profile.model_dump())
        self.index.insert_error_profile(updated_profile)
        return updated_profile
