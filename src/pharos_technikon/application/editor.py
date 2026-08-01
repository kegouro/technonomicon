from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class EditResult:
    source: str
    changed: bool
    symbols: tuple[str, ...]


class LanguageEditor(Protocol):
    def insert_module_members(
        self,
        original: str,
        snippet: str,
        required_imports: tuple[str, ...],
    ) -> EditResult: ...
