from __future__ import annotations

import ast
import time

from ..enums import VerificationStatus
from ..models import VerificationRecord


def verify_python_source(source: str) -> VerificationRecord:
    started = time.perf_counter()
    try:
        ast.parse(source)
    except SyntaxError as exc:
        return VerificationRecord(
            stage="python_parse",
            status=VerificationStatus.FAIL,
            reason=str(exc),
            duration_ms=(time.perf_counter() - started) * 1000,
        )
    return VerificationRecord(
        stage="python_parse",
        status=VerificationStatus.PASS,
        duration_ms=(time.perf_counter() - started) * 1000,
        evidence="ast.parse completed without SyntaxError",
    )
