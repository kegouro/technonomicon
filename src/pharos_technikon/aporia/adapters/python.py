from __future__ import annotations

import hashlib
import re

from ..models import DiagnosticSlice
from .base import BaseDiagnosticAdapter, DiagnosticResult


class PythonTracebackAdapter(BaseDiagnosticAdapter):
    def parse(self, output: str) -> DiagnosticResult:
        cleaned = output.strip()
        exc_type = "PythonException"
        missing_module = None

        match_exc = re.search(r"^([A-Za-z_][A-Za-z0-9_.]*Error):\s*(.*)$", cleaned, re.MULTILINE)
        if match_exc:
            exc_type = match_exc.group(1)
            msg = match_exc.group(2)
            if exc_type == "ModuleNotFoundError":
                mod_match = re.search(r"No module named '([^']+)'", msg)
                if mod_match:
                    missing_module = mod_match.group(1)

        codes: list[str] = []
        if missing_module:
            codes.append(f"missing_module:{missing_module}")

        content_hash = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
        slice_obj = DiagnosticSlice(
            source="python_traceback",
            start_line=1,
            end_line=len(cleaned.splitlines()) or 1,
            kind="traceback",
            content=cleaned[:1000],
            content_sha256=content_hash,
        )

        return DiagnosticResult(
            tool_family="python",
            phase="execution",
            exception_type=exc_type,
            diagnostic_codes=tuple(codes),
            diagnostic_slices=(slice_obj,),
            summary=cleaned.splitlines()[-1] if cleaned else exc_type,
        )
