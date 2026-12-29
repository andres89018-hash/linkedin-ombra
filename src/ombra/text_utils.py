# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Shared text normalization and slug helpers for linkedin-ombra."""

from __future__ import annotations

import re
import unicodedata

_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def strip_accents(text: str) -> str:
    """Normalize text to ASCII letters/characters by removing diacritics (incl. ñ -> n)."""
    normalized = unicodedata.normalize("NFD", text or "")
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn")


def slugify(text: str, fallback: str = "pieza") -> str:
    """Convert arbitrary text into a lowercase ASCII hyphen-separated slug."""
    ascii_text = strip_accents(text).lower()
    slug = _NON_ALNUM_RE.sub("-", ascii_text).strip("-")
    return slug or fallback
