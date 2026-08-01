from __future__ import annotations

import sqlite3
from pathlib import Path

from .enums import MemoryTrustPlane
from .models import (
    CommandEvent,
    ErrorProfile,
    EvidenceCrystal,
    NegativeKnowledgeRecord,
    ResolutionProfile,
)


class AporiaIndex:
    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path).expanduser().resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_schema(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS command_events (
                    event_id TEXT PRIMARY KEY,
                    timestamp_utc TEXT NOT NULL,
                    tool_family TEXT NOT NULL,
                    exit_code INTEGER NOT NULL,
                    data_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS error_profiles (
                    error_id TEXT PRIMARY KEY,
                    fingerprint_sha256 TEXT NOT NULL,
                    tool_family TEXT NOT NULL,
                    classification TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    evidence_level TEXT NOT NULL,
                    status TEXT NOT NULL,
                    data_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS resolution_profiles (
                    resolution_id TEXT PRIMARY KEY,
                    evidence_level TEXT NOT NULL,
                    status TEXT NOT NULL,
                    data_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS negative_knowledge (
                    negative_id TEXT PRIMARY KEY,
                    fingerprint_sha256 TEXT NOT NULL,
                    evidence_level TEXT NOT NULL,
                    status TEXT NOT NULL,
                    data_json TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS evidence_crystals (
                    crystal_id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    crystal_sha256 TEXT NOT NULL,
                    data_json TEXT NOT NULL
                );

                CREATE VIRTUAL TABLE IF NOT EXISTS error_fts USING fts5(
                    error_id,
                    fingerprint_sha256,
                    tool_family,
                    classification,
                    normalized_signature
                );
                """
            )

    def insert_command_event(self, event: CommandEvent) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO command_events
                (event_id, timestamp_utc, tool_family, exit_code, data_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    event.event_id,
                    event.timestamp_utc,
                    event.tool_family,
                    event.exit_code,
                    event.model_dump_json(),
                ),
            )

    def insert_error_profile(self, profile: ErrorProfile) -> None:
        with self.connect() as conn:
            data_json = profile.model_dump_json()
            conn.execute(
                """
                INSERT OR REPLACE INTO error_profiles
                (error_id, fingerprint_sha256, tool_family, classification,
                 severity, evidence_level, status, data_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    profile.error_id,
                    profile.fingerprint.fingerprint_sha256,
                    profile.fingerprint.tool_family,
                    profile.classification.value,
                    profile.severity.value,
                    profile.evidence_level.value,
                    profile.status,
                    data_json,
                ),
            )
            conn.execute("DELETE FROM error_fts WHERE error_id = ?", (profile.error_id,))
            conn.execute(
                """
                INSERT INTO error_fts
                (error_id, fingerprint_sha256, tool_family, classification,
                 normalized_signature)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    profile.error_id,
                    profile.fingerprint.fingerprint_sha256,
                    profile.fingerprint.tool_family,
                    profile.classification.value,
                    profile.fingerprint.normalized_signature,
                ),
            )

    def insert_resolution_profile(self, res: ResolutionProfile) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO resolution_profiles
                (resolution_id, evidence_level, status, data_json)
                VALUES (?, ?, ?, ?)
                """,
                (res.resolution_id, res.evidence_level.value, res.status, res.model_dump_json()),
            )

    def insert_negative_knowledge(self, neg: NegativeKnowledgeRecord) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO negative_knowledge
                (negative_id, fingerprint_sha256, evidence_level, status, data_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    neg.negative_id,
                    neg.error_fingerprint.fingerprint_sha256,
                    neg.evidence_level.value,
                    neg.status,
                    neg.model_dump_json(),
                ),
            )

    def insert_evidence_crystal(self, crystal: EvidenceCrystal) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO evidence_crystals
                (crystal_id, task_id, crystal_sha256, data_json)
                VALUES (?, ?, ?, ?)
                """,
                (
                    crystal.crystal_id,
                    crystal.task_id,
                    crystal.crystal_sha256,
                    crystal.model_dump_json(),
                ),
            )

    def find_error_by_fingerprint(
        self, fingerprint_sha256: str, include_candidates: bool = False
    ) -> list[ErrorProfile]:
        allowed_levels = {MemoryTrustPlane.TRUSTED.value}
        if include_candidates:
            allowed_levels.add(MemoryTrustPlane.CANDIDATE.value)
            allowed_levels.add(MemoryTrustPlane.OBSERVATION.value)

        with self.connect() as conn:
            rows = conn.execute(
                "SELECT data_json, evidence_level FROM error_profiles WHERE fingerprint_sha256 = ?",
                (fingerprint_sha256,),
            ).fetchall()

            res: list[ErrorProfile] = []
            for row in rows:
                if row["evidence_level"] in allowed_levels:
                    res.append(ErrorProfile.model_validate_json(row["data_json"]))
            return res

    def lexical_search_errors(self, query: str, limit: int = 5) -> list[ErrorProfile]:
        escaped = query.replace('"', '""')
        clean_query = f'"{escaped}"'
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT ep.data_json FROM error_profiles ep
                JOIN error_fts fts ON ep.error_id = fts.error_id
                WHERE error_fts MATCH ? LIMIT ?
                """,
                (clean_query, limit),
            ).fetchall()
            return [ErrorProfile.model_validate_json(row["data_json"]) for row in rows]

    def clear(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                DELETE FROM command_events;
                DELETE FROM error_profiles;
                DELETE FROM resolution_profiles;
                DELETE FROM negative_knowledge;
                DELETE FROM evidence_crystals;
                DELETE FROM error_fts;
                """
            )
