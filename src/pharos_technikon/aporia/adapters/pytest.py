from __future__ import annotations

import hashlib
import re

from ..models import DiagnosticSlice
from .base import BaseDiagnosticAdapter, DiagnosticResult


class PytestAdapter(BaseDiagnosticAdapter):
    def parse(self, output: str) -> DiagnosticResult:
        cleaned = output.strip()
        failed_tests: list[str] = []

        for match in re.finditer(r"FAILED\s+([^\s]+)", cleaned):
            failed_tests.append(match.group(1))

        content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        slice_obj = DiagnosticSlice(
            source="pytest_output",
            start_line=1,
            end_line=len(cleaned.splitlines()) or 1,
            kind="test_failure",
            content=cleaned[:1000],
            content_sha256=content_hash,
        )

        summary_text = (
            f"Pytest failed {len(failed_tests)} tests"
            if failed_tests
            else "Pytest execution failed"
        )
        return DiagnosticResult(
            tool_family="pytest",
            phase="test",
            exception_type="PytestFailure" if failed_tests else "PytestError",
            diagnostic_codes=tuple(failed_tests[:5]),
            diagnostic_slices=(slice_obj,),
            summary=summary_text,
        )
