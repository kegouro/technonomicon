from __future__ import annotations

import hashlib
import re

from ..models import DiagnosticSlice
from .base import BaseDiagnosticAdapter, DiagnosticResult


class MypyAdapter(BaseDiagnosticAdapter):
    def parse(self, output: str) -> DiagnosticResult:
        cleaned = output.strip()
        codes: list[str] = list(sorted(set(re.findall(r"\[([a-z\-]+)\]", cleaned))))

        content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        slice_obj = DiagnosticSlice(
            source="mypy_output",
            start_line=1,
            end_line=len(cleaned.splitlines()) or 1,
            kind="type_check",
            content=cleaned[:1000],
            content_sha256=content_hash,
        )

        summary_text = (
            f"Mypy found type errors: {', '.join(codes[:5])}" if codes else "Mypy check failed"
        )
        return DiagnosticResult(
            tool_family="mypy",
            phase="type_check",
            exception_type="MypyTypeError",
            diagnostic_codes=tuple(codes),
            diagnostic_slices=(slice_obj,),
            summary=summary_text,
        )
