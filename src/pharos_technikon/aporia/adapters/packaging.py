from __future__ import annotations

import hashlib

from ..models import DiagnosticSlice
from .base import BaseDiagnosticAdapter, DiagnosticResult


class PackagingAdapter(BaseDiagnosticAdapter):
    def parse(self, output: str) -> DiagnosticResult:
        cleaned = output.strip()
        codes: list[str] = []

        if "command not found" in cleaned:
            codes.append("command_not_found")
        if "No matching distribution" in cleaned:
            codes.append("no_matching_distribution")

        content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        slice_obj = DiagnosticSlice(
            source="packaging_output",
            start_line=1,
            end_line=len(cleaned.splitlines()) or 1,
            kind="packaging",
            content=cleaned[:1000],
            content_sha256=content_hash,
        )

        return DiagnosticResult(
            tool_family="packaging",
            phase="build",
            exception_type="PackagingError",
            diagnostic_codes=tuple(codes),
            diagnostic_slices=(slice_obj,),
            summary=cleaned.splitlines()[0] if cleaned else "Packaging build failed",
        )
