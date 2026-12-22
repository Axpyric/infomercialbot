from __future__ import annotations

import re
from typing import Any

_ASSIGNMENT_SECRET = re.compile(
    r"(?i)([\"']?\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|token|"
    r"secret(?:[_-]?key)?|password|passwd|credential|authorization)\b[\"']?)"
    r"(\s*[:=]\s*)(?:\"[^\"]*\"|'[^']*'|[^\s,;}]+)"
)
_BEARER_SECRET = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]+")
_KNOWN_TOKEN = re.compile(
    r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16})\b"
)


def redact_sensitive_values(value: Any) -> Any:
    if isinstance(value, str):
        value = _BEARER_SECRET.sub("Bearer [REDACTED]", value)
        value = _KNOWN_TOKEN.sub("[REDACTED]", value)
        return _ASSIGNMENT_SECRET.sub(r"\1\2[REDACTED]", value)
    if isinstance(value, dict):
        return {key: redact_sensitive_values(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact_sensitive_values(item) for item in value]
    if isinstance(value, tuple):
        return tuple(redact_sensitive_values(item) for item in value)
    return value
