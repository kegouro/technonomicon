from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ..errors import RegistryError
from .redaction import redact_structure


class JournalIntegrityError(RegistryError):
    """Raised when an append-only journal record is truncated or corrupted."""


class EventJournal:
    def __init__(self, base_dir: Path | str) -> None:
        self.base_dir = Path(base_dir).expanduser().resolve() / "events"
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _today_file(self) -> Path:
        date_str = datetime.now(UTC).strftime("%Y-%m-%d")
        return self.base_dir / f"{date_str}.jsonl"

    def append(self, event_type: str, data: dict[str, Any]) -> dict[str, Any]:
        redacted_data = redact_structure(data)
        record = {
            "event_type": event_type,
            "timestamp_utc": datetime.now(UTC).isoformat(),
            "payload": redacted_data,
        }
        line = json.dumps(record, ensure_ascii=False) + "\n"
        today_path = self._today_file()
        with today_path.open("a", encoding="utf-8", newline="") as handle:
            handle.write(line)
            handle.flush()
        return record

    def read_all(self) -> list[dict[str, Any]]:
        records: list[dict[str, Any]] = []
        for jsonl_file in sorted(self.base_dir.glob("*.jsonl")):
            try:
                content = jsonl_file.read_text(encoding="utf-8")
            except Exception as exc:
                msg = f"Failed to read journal file {jsonl_file}: {exc}"
                raise JournalIntegrityError(msg) from exc

            for line_no, line in enumerate(content.splitlines(), start=1):
                line_str = line.strip()
                if not line_str:
                    continue
                try:
                    record = json.loads(line_str)
                    if (
                        not isinstance(record, dict)
                        or "event_type" not in record
                        or "payload" not in record
                    ):
                        msg = f"Malformed journal record at {jsonl_file}:{line_no}"
                        raise JournalIntegrityError(msg)
                    records.append(record)
                except json.JSONDecodeError as exc:
                    msg = f"Truncated or corrupted JSON line at {jsonl_file.name}:{line_no}"
                    raise JournalIntegrityError(msg) from exc
        return records
