from __future__ import annotations

import os
import re
from typing import Any

PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    # GitHub Tokens
    (re.compile(r"gh[pousr]_[A-Za-z0-9_]{36,255}"), "<SECRET:GITHUB_TOKEN>"),
    (re.compile(r"github_pat_[A-Za-z0-9_]{22}_[A-Za-z0-9_]{59}"), "<SECRET:GITHUB_TOKEN>"),
    # OpenAI / Anthropic / Google API keys
    (re.compile(r"sk-[A-Za-z0-9_]{32,64}"), "<SECRET:API_KEY>"),
    (re.compile(r"sk-ant-[A-Za-z0-9_]{32,64}"), "<SECRET:API_KEY>"),
    (re.compile(r"AIzaSy[A-Za-z0-9_\-]{33}"), "<SECRET:API_KEY>"),
    (
        re.compile(r"Bearer\s+[A-Za-z0-9\-\._~\+\/]+=*", re.IGNORECASE),
        "Bearer <SECRET:BEARER_TOKEN>",
    ),
    # URL Passwords
    (re.compile(r"://([^:]+):([^@]+)@"), "://\\1:<SECRET:PASSWORD>@"),
    # Cookies
    (re.compile(r"(Cookie|Set-Cookie):\s*[^;\r\n]+", re.IGNORECASE), "\\1: <SECRET:COOKIE>"),
    # Private PEM Keys
    (
        re.compile(
            r"-----BEGIN (?:RSA|OPENSSH|EC|DSA|PRIVATE) KEY-----"
            r"[\s\S]+?-----END (?:RSA|OPENSSH|EC|DSA|PRIVATE) KEY-----"
        ),
        "<SECRET:PEM_PRIVATE_KEY>",
    ),
    # Env Var assignments matching TOKEN, SECRET, PASSWORD, API_KEY
    (
        re.compile(r"(?i)\b([A-Z0-9_]*(?:TOKEN|SECRET|PASSWORD|API_KEY)[A-Z0-9_]*)=([^\s;\n]+)"),
        "\\1=<SECRET:ENV_VAR>",
    ),
    # Emails
    (re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"), "<EMAIL>"),
    # Home Directories
    (re.compile(r"/home/[a-zA-Z0-9._-]+"), "<HOME>"),
    (re.compile(r"/Users/[a-zA-Z0-9._-]+"), "<HOME>"),
    # Temp Paths
    (re.compile(r"/tmp/pytest-of-[a-zA-Z0-9._-]+/pytest-\d+/[a-zA-Z0-9._-]+"), "<TEMP_PATH>"),
    (re.compile(r"/tmp/[a-zA-Z0-9._\-]+\.(?:tmp|whl|json|log|txt|sqlite|py)"), "<TEMP_PATH>"),
    # UUIDs
    (
        re.compile(
            r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
        ),
        "<UUID>",
    ),
    # PIDs in log lines (e.g., [PID 12345] or pid: 12345)
    (re.compile(r"\b(?:pid|PID)[:=]\s*(\d+)\b"), "PID <PID>"),
    # Memory Addresses (0x7f...)
    (re.compile(r"\b0x[0-9a-fA-F]{8,16}\b"), "<MEMORY_ADDRESS>"),
)


def redact_text(text: str) -> str:
    if not text:
        return ""
    result = text
    # Also replace actual user home if set
    home = os.environ.get("HOME")
    if home and len(home) > 3:
        result = result.replace(home, "<HOME>")

    for pattern, replacement in PATTERNS:
        result = pattern.sub(replacement, result)
    return result


KNOWN_NON_SECRET_KEYS = {
    "stable_tokens",
    "generated_tokens",
    "token_budget",
    "estimated_context_tokens",
}


def redact_structure(data: Any) -> Any:
    if isinstance(data, str):
        return redact_text(data)
    if isinstance(data, dict):
        redacted_dict: dict[str, Any] = {}
        for key, value in data.items():
            key_str = str(key)
            upper_key = key_str.upper()
            sec_keys = {"SECRET", "PASSWORD", "API_KEY", "TOKEN", "AUTH_TOKEN", "BEARER_TOKEN"}
            sec_suffixes = ("_SECRET", "_PASSWORD", "_API_KEY", "_TOKEN")
            if (
                key_str not in KNOWN_NON_SECRET_KEYS
                and (
                    upper_key in sec_keys
                    or any(upper_key.endswith(suffix) for suffix in sec_suffixes)
                )
            ):
                redacted_dict[key_str] = "<SECRET:ENV_VAR>"
            else:
                redacted_dict[key_str] = redact_structure(value)
        return redacted_dict
    if isinstance(data, (list, tuple)):
        return [redact_structure(item) for item in data]
    return data
