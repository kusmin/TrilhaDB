"""Sanitização de segredos antes de qualquer log."""

from __future__ import annotations

import re

_PATTERNS = [
    # scheme://user:pass@host
    (re.compile(r"([a-zA-Z][a-zA-Z0-9+.-]*://[^:/@\s]+:)[^@\s]+(@)"), r"\1***\2"),
    # chave=valor para nomes sensíveis
    (
        re.compile(
            r"(?i)\b(password|passwd|pwd|token|api[_-]?key|secret)\s*=\s*[^\s;]+"
        ),
        r"\1=***",
    ),
    # Bearer <token>
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]+"), "Bearer ***"),
]


def redact(text: str) -> str:
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    return text
