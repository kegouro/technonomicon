from __future__ import annotations

from abc import ABC, abstractmethod

from ...models import FrozenModel
from ..models import DiagnosticSlice


class DiagnosticResult(FrozenModel):
    tool_family: str
    phase: str
    exception_type: str
    diagnostic_codes: tuple[str, ...] = ()
    diagnostic_slices: tuple[DiagnosticSlice, ...] = ()
    summary: str


class BaseDiagnosticAdapter(ABC):
    @abstractmethod
    def parse(self, output: str) -> DiagnosticResult:
        pass
