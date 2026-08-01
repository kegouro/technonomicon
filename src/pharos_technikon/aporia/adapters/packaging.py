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
        if "No matching distribution" in cleaned or "Could not find a version" in cleaned:
            codes.append("no_matching_distribution")
        if "No module named build" in cleaned or "build backend" in cleaned:
            codes.append("missing_build_backend")
        if "metadata mismatch" in cleaned.lower() or "version mismatch" in cleaned.lower():
            codes.append("metadata_mismatch")
        if "pyproject.toml" in cleaned and (
            "invalid" in cleaned.lower() or "error" in cleaned.lower()
        ):
            codes.append("invalid_pyproject")
        if "build dependency" in cleaned.lower() or "requires" in cleaned.lower():
            codes.append("missing_build_dependency")
        if "wheel" in cleaned.lower() and "failed" in cleaned.lower():
            codes.append("wheel_build_failure")

        content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        slice_obj = DiagnosticSlice(
            source="packaging_output",
            start_line=1,
            end_line=len(cleaned.splitlines()) or 1,
            kind="packaging",
            content=cleaned[:1000],
            content_sha256=content_hash,
        )

        first_line = cleaned.splitlines()[0] if cleaned else "Packaging operation failed"
        summary_text = first_line[:95] if len(first_line) > 95 else first_line

        return DiagnosticResult(
            tool_family="packaging",
            phase="build",
            exception_type="PackagingError",
            diagnostic_codes=tuple(codes),
            diagnostic_slices=(slice_obj,),
            summary=summary_text,
        )
