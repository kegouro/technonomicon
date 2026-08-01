from __future__ import annotations

from .index import AporiaIndex
from .journal import EventJournal
from .models import (
    CommandEvent,
    ErrorProfile,
    EvidenceCrystal,
    NegativeKnowledgeRecord,
    ResolutionProfile,
)


class AporiaCompiler:
    def __init__(self, journal: EventJournal, index: AporiaIndex) -> None:
        self.journal = journal
        self.index = index

    def rebuild(self) -> int:
        self.index.clear()
        records = self.journal.read_all()
        count = 0
        for record in records:
            event_type = record.get("event_type")
            payload = record.get("payload", {})
            if event_type == "COMMAND_EVENT":
                event = CommandEvent.model_validate(payload)
                self.index.insert_command_event(event)
                count += 1
            elif event_type == "ERROR_PROFILE":
                profile = ErrorProfile.model_validate(payload)
                self.index.insert_error_profile(profile)
                count += 1
            elif event_type == "RESOLUTION_PROFILE":
                res = ResolutionProfile.model_validate(payload)
                self.index.insert_resolution_profile(res)
                count += 1
            elif event_type == "NEGATIVE_KNOWLEDGE":
                neg = NegativeKnowledgeRecord.model_validate(payload)
                self.index.insert_negative_knowledge(neg)
                count += 1
            elif event_type == "EVIDENCE_CRYSTAL":
                crystal = EvidenceCrystal.model_validate(payload)
                self.index.insert_evidence_crystal(crystal)
                count += 1
        return count
