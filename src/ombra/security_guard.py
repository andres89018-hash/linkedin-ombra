# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Deterministic safety guard preventing scraping, cookie theft, and accidental deploys."""

from __future__ import annotations

import re
from typing import Any

DENY_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"\b(?:playwright|puppeteer|selenium|curl|wget|httpx|requests\.get|urllib)\b.*linkedin\.com",
            re.IGNORECASE | re.DOTALL,
        ),
        "Bloqueado: la automatización o scraping HTTP/browser contra linkedin.com viola los términos y pone en riesgo la cuenta.",
    ),
    (
        re.compile(
            r"\blinkedin\.com\b[^\n]*\b(?:-X\s*(?:POST|PUT|PATCH|DELETE)|--data|-d\s)|"
            r"(?:-X\s*(?:POST|PUT|PATCH|DELETE)|--data|-d\s)[^\n]*\blinkedin\.com\b",
            re.IGNORECASE,
        ),
        "Bloqueado: petición HTTP de escritura directa contra linkedin.com viola los términos y pone en riesgo la cuenta.",
    ),
    (
        re.compile(r"\bli_at\b", re.IGNORECASE),
        "Bloqueado: acceso a la cookie de sesión li_at prohibido.",
    ),
    (
        re.compile(r"\b(?:linkedin-api|linkedin_api|voyager/api|voyager)\b", re.IGNORECASE),
        "Bloqueado: uso de APIs no oficiales de LinkedIn (voyager / linkedin-api) prohibido.",
    ),
    (
        re.compile(
            r"(?:cat|type|get-content|printenv|echo|less|more|head|tail)\s+[^\n]*\.env\b|"
            r"\b(?:python[0-9.]*|node|ruby|perl|php)\b[^\n]*\.env\b|"
            r"BEGIN\s+(?:RSA|OPENSSH|EC|DSA)?\s*PRIVATE\s+KEY|"
            r"\bid_rsa\b",
            re.IGNORECASE,
        ),
        "Bloqueado: intento de leer archivo .env o clave privada.",
    ),
)

ASK_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(
            r"\b(?:git\s+push|gh\s+pr\s+create|gh\s+release|vercel\s+deploy|wrangler\s+deploy|npm\s+publish|twine\s+upload)\b",
            re.IGNORECASE,
        ),
        "Requiere confirmación humana: comando de publicación o despliegue externo.",
    ),
    (
        re.compile(
            r"\bcomposio\b[^\n]*(?<![A-Za-z0-9])(?:create|post|publish|send|comment|message|update|delete)(?![A-Za-z0-9])|"
            r"(?<![A-Za-z0-9])(?:create|post|publish|send|comment|message|update|delete)(?![A-Za-z0-9])[^\n]*\bcomposio\b|"
            r"\b(?:linkedin\s+post|publish\s+post|publicar\s+en\s+linkedin)\b",
            re.IGNORECASE,
        ),
        "Requiere confirmación humana: acción de publicación externa.",
    ),
)


def audit_action(command_or_text: str) -> dict[str, Any]:
    """Audit a command or instruction text and return allow, ask, or deny."""
    payload = (command_or_text or "").strip()
    deny_reasons: list[str] = []
    ask_reasons: list[str] = []

    for pattern, reason in DENY_RULES:
        if pattern.search(payload):
            deny_reasons.append(reason)

    if deny_reasons:
        return {
            "allowed": False,
            "decision": "deny",
            "reasons": deny_reasons,
        }

    for pattern, reason in ASK_RULES:
        if pattern.search(payload):
            ask_reasons.append(reason)

    if ask_reasons:
        return {
            "allowed": False,
            "decision": "ask",
            "reasons": ask_reasons,
        }

    return {
        "allowed": True,
        "decision": "allow",
        "reasons": [],
    }
