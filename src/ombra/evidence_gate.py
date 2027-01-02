# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Deterministic evidence & canon claim verifier for LinkedIn posts and carousels (`ombra verify-evidence`)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re
from typing import Any

# Matches percentages (e.g. 94%, +32.5%), multipliers (30x, 2.5x), currencies ($40, $1,200), and explicit counts/ratios (67/67, +900)
_CLAIM_TOKEN_RE = re.compile(
    r"(?:\$\d+(?:[.,]\d+)*(?:[kKmM])?|[+-]?\d+(?:[.,]\d+)?%|\b\d+(?:[.,]\d+)?[xX]\b|\b\d+/\d+\b|\+\d{2,}\b)"
)
_PLACEHOLDER_RE = re.compile(r"\[FALTA_EVIDENCIA(?::[^\]]*)?\]", re.IGNORECASE)
_EM_DASH_RE = re.compile(r"—")


@dataclass(frozen=True)
class ClaimFinding:
    token: str
    line: int
    status: str  # "VERIFIED" | "UNVERIFIED"
    matched_source: str | None
    context: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _normalize_numeric_token(tok: str) -> str:
    clean = tok.strip().rstrip(".,;:").lower().replace(",", ".")
    return clean


def _collect_canon_tokens(canon_paths: list[str | Path]) -> dict[str, str]:
    token_to_source: dict[str, str] = {}
    for raw in canon_paths:
        p = Path(raw).expanduser().resolve()
        files: list[Path] = []
        if p.is_file():
            files.append(p)
        elif p.is_dir():
            for ext in ("*.md", "*.txt", "*.json", "*.csv", "*.yaml", "*.yml"):
                files.extend(sorted(p.rglob(ext)))
        for fp in files:
            try:
                text = fp.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for m in _CLAIM_TOKEN_RE.finditer(text):
                norm = _normalize_numeric_token(m.group(0))
                token_to_source.setdefault(norm, fp.name)
                # Also index bare unsigned form (e.g. "+900" -> "900")
                if norm.startswith("+"):
                    token_to_source.setdefault(norm[1:], fp.name)
    return token_to_source


def verify_draft_evidence(
    draft_text: str,
    canon_paths: list[str | Path] | None = None,
) -> dict[str, Any]:
    """Cross-checks quantitative claims, placeholders, and em-dash hygiene against local canon files."""
    canon_index = _collect_canon_tokens(canon_paths or [])
    has_canon = bool(canon_paths)

    findings: list[ClaimFinding] = []
    placeholders = len(_PLACEHOLDER_RE.findall(draft_text))
    em_dashes = len(_EM_DASH_RE.findall(draft_text))

    for line_no, line in enumerate(draft_text.splitlines(), start=1):
        # Skip lines explicitly marked with [FALTA_EVIDENCIA]
        if _PLACEHOLDER_RE.search(line):
            continue
        for m in _CLAIM_TOKEN_RE.finditer(line):
            raw_tok = m.group(0)
            norm = _normalize_numeric_token(raw_tok)
            alt = norm[1:] if norm.startswith("+") else norm
            matched = canon_index.get(norm) or canon_index.get(alt)
            status = "VERIFIED" if (matched is not None) else ("UNVERIFIED" if has_canon else "UNCHECKED")
            findings.append(
                ClaimFinding(
                    token=raw_tok,
                    line=line_no,
                    status=status,
                    matched_source=matched,
                    context=line.strip()[:140],
                )
            )

    total = len(findings)
    verified = sum(1 for f in findings if f.status == "VERIFIED")
    unverified = sum(1 for f in findings if f.status == "UNVERIFIED")
    coverage_pct = round((verified / total) * 100.0, 1) if (has_canon and total > 0) else (100.0 if total == 0 else 0.0)

    ready_to_publish = (unverified == 0) and (placeholders == 0) and (em_dashes == 0)
    return {
        "ready_to_publish": ready_to_publish,
        "has_canon": has_canon,
        "total_claims": total,
        "verified_claims": verified,
        "unverified_claims": unverified,
        "coverage_pct": coverage_pct,
        "placeholders_pending": placeholders,
        "em_dashes_found": em_dashes,
        "findings": [f.to_dict() for f in findings],
    }


def redact_unverified_claims(draft_text: str, canon_paths: list[str | Path]) -> str:
    """Replaces unverified quantitative tokens with `[FALTA_EVIDENCIA: <token>]` so no invented figure ships."""
    canon_index = _collect_canon_tokens(canon_paths)
    out_lines: list[str] = []
    for line in draft_text.splitlines():
        if _PLACEHOLDER_RE.search(line):
            out_lines.append(line.replace("—", ", "))
            continue

        def _repl(m: re.Match[str]) -> str:
            raw_tok = m.group(0)
            norm = _normalize_numeric_token(raw_tok)
            alt = norm[1:] if norm.startswith("+") else norm
            if norm in canon_index or alt in canon_index:
                return raw_tok
            return f"[FALTA_EVIDENCIA: {raw_tok}]"

        cleaned = _CLAIM_TOKEN_RE.sub(_repl, line).replace("—", ", ")
        out_lines.append(cleaned)
    trailing_nl = "\n" if draft_text.endswith("\n") else ""
    return "\n".join(out_lines) + trailing_nl
