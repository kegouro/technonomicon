from __future__ import annotations

import re
from enum import Enum


class RedactionVerdict(str, Enum):  # noqa: UP042
    SAFE_TO_PERSIST = "SAFE_TO_PERSIST"
    METADATA_ONLY = "METADATA_ONLY"
    REJECTED = "REJECTED"


UNSUPPORTED_SENSITIVE_PATTERNS = (
    re.compile(r"-----BEGIN (?:[A-Z0-9_-]+\s+)?(?:PRIVATE\s+)?KEY-----"),
    re.compile(r"(?i)unclosed_secret_block_start"),
)


def evaluate_redaction(content: str | bytes) -> tuple[RedactionVerdict, str]:
    """Evaluate text or binary content for persistence safety.

    If private keys, unclosed secret blocks, or non-text binary are detected,
    returns METADATA_ONLY or REJECTED to prevent persisting hazardous content.
    """
    if isinstance(content, bytes):
        if b"\x00" in content:
            return RedactionVerdict.REJECTED, "<REJECTED:BINARY_NUL_BYTES>"
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            return RedactionVerdict.METADATA_ONLY, "<METADATA_ONLY:NON_UTF8_BINARY>"
    else:
        text = content

    if "\x00" in text:
        return RedactionVerdict.REJECTED, "<REJECTED:BINARY_NUL_BYTES>"

    for pattern in UNSUPPORTED_SENSITIVE_PATTERNS:
        if pattern.search(text):
            return RedactionVerdict.METADATA_ONLY, "<METADATA_ONLY:SENSITIVE_STRUCTURE_DETECTED>"

    return RedactionVerdict.SAFE_TO_PERSIST, text
