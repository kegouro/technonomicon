from __future__ import annotations

import re
from pathlib import Path

from .redaction import redact_text


def normalize_paths(text: str, workspace: Path | str | None = None) -> str:
    if not text:
        return ""
    result = redact_text(text)
    if workspace:
        ws_str = Path(workspace).resolve().as_posix()
        result = result.replace(ws_str, "<WORKSPACE>")
    return result


def normalize_diagnostic_text(text: str, workspace: Path | str | None = None) -> str:
    cleaned = normalize_paths(text, workspace)
    # Normalize absolute directory paths e.g. /tmp/path_a/main.py -> <PATH>/main.py
    cleaned = re.sub(r"/(?:[a-zA-Z0-9._\-]+/)+", "<PATH>/", cleaned)
    # Normalize variable pytest temporary directory numbers pytest-14 -> pytest-<N>
    cleaned = re.sub(r"pytest-\d+", "pytest-<N>", cleaned)
    # Normalize timestamp strings
    cleaned = re.sub(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?", "<TIMESTAMP>", cleaned)
    # Normalize durations in seconds or ms e.g. 0.72s -> <DURATION>s
    cleaned = re.sub(r"\b\d+\.\d+s\b", "<DURATION>s", cleaned)
    cleaned = re.sub(r"\b\d+ms\b", "<DURATION>ms", cleaned)
    return cleaned.strip()
