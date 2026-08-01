from __future__ import annotations

import hashlib

from ..models import DiagnosticSlice
from .base import BaseDiagnosticAdapter, DiagnosticResult


class GenericAdapter(BaseDiagnosticAdapter):
    def parse(self, output: str) -> DiagnosticResult:
        cleaned = output.strip()
        first_line = cleaned.splitlines()[0] if cleaned else "Unknown Error"
        content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        slice_obj = DiagnosticSlice(
            source="generic_stdout_stderr",
            start_line=1,
            end_line=len(cleaned.splitlines()) or 1,
            kind="generic",
            content=cleaned[:500],
            content_sha256=content_hash,
        )
        return DiagnosticResult(
            tool_family="generic",
            phase="execution",
            exception_type="GenericFailure",
            diagnostic_codes=(),
            diagnostic_slices=(slice_obj,),
            summary=first_line,
        )
