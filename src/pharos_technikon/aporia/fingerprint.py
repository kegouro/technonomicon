from __future__ import annotations

import hashlib

from .models import ErrorFingerprint
from .normalization import normalize_diagnostic_text


def compute_error_fingerprint(
    tool_family: str,
    phase: str,
    exception_type: str,
    diagnostic_text: str,
    diagnostic_codes: tuple[str, ...] = (),
    workspace: str | None = None,
) -> ErrorFingerprint:
    normalized_signature = normalize_diagnostic_text(diagnostic_text, workspace=workspace)

    stable_tokens_list: list[str] = [tool_family, phase, exception_type]
    stable_tokens_list.extend(diagnostic_codes)
    for line in normalized_signature.splitlines():
        line_s = line.strip()
        if line_s and not line_s.startswith("#"):
            stable_tokens_list.append(line_s[:100])

    stable_tokens = tuple(sorted(set(stable_tokens_list)))

    codes_str = ",".join(sorted(diagnostic_codes))
    raw_canonical = (
        f"{tool_family}|{phase}|{exception_type}|{codes_str}|{normalized_signature}"
    )
    fingerprint_sha256 = hashlib.sha256(raw_canonical.encode("utf-8")).hexdigest()

    return ErrorFingerprint(
        fingerprint_version=1,
        tool_family=tool_family,
        phase=phase,
        exception_type=exception_type,
        diagnostic_codes=tuple(sorted(diagnostic_codes)),
        normalized_signature=normalized_signature,
        stable_tokens=stable_tokens,
        fingerprint_sha256=fingerprint_sha256,
    )
