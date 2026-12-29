# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Optional official LinkedIn OAuth audit adapter via Composio CLI (read-only baseline)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .analyzers import score_profile


def find_composio_bin(explicit: str | None = None) -> str | None:
    """Locate the local composio CLI binary if installed."""
    if explicit and Path(explicit).exists():
        return explicit
    found = shutil.which("composio")
    if found:
        return found
    win_default = Path.home() / ".composio" / "composio.exe"
    if win_default.exists():
        return str(win_default)
    unix_default = Path.home() / ".composio" / "composio"
    if unix_default.exists():
        return str(unix_default)
    return None


def normalize_composio_profile_to_scorer(raw_data: dict[str, Any]) -> dict[str, Any]:
    """Map a Composio LINKEDIN_GET_MY_INFO payload to ombra.analyzers.score_profile input."""
    data = raw_data.get("data", raw_data) if isinstance(raw_data, dict) else {}
    if not isinstance(data, dict):
        data = {}

    first_name = str(
        data.get("localizedFirstName")
        or data.get("given_name")
        or data.get("firstName")
        or ""
    ).strip()
    last_name = str(
        data.get("localizedLastName")
        or data.get("family_name")
        or data.get("lastName")
        or ""
    ).strip()
    vanity = str(data.get("vanityName") or data.get("vanity_slug") or "").strip()
    headline = str(data.get("localizedHeadline") or data.get("headline") or "").strip()
    about = str(data.get("summary") or data.get("about") or "").strip()

    first_name_locales = data.get("firstName", {})
    has_secondary_language = False
    if isinstance(first_name_locales, dict):
        localized = first_name_locales.get("localized", {})
        if isinstance(localized, dict) and len(localized) >= 2:
            has_secondary_language = True

    experiences = data.get("experiences", []) if isinstance(data.get("experiences"), list) else []
    is_partial_oauth = not bool(about) and len(experiences) == 0

    return {
        "first_name": first_name,
        "last_name": last_name,
        "full_name": f"{first_name} {last_name}".strip(),
        "vanity_slug": vanity,
        "headline": headline,
        "about": about,
        "featured_count": int(data.get("featured_count", 0) or 0),
        "experiences": experiences,
        "has_secondary_language": has_secondary_language,
        "has_custom_banner": bool(data.get("backgroundPicture") or data.get("has_custom_banner")),
        "posts_last_30d": int(data.get("posts_last_30d", 0) or 0),
        "author_urn": f"urn:li:person:{data['id']}" if data.get("id") else "",
        "_partial_oauth": is_partial_oauth,
    }


def fetch_linkedin_baseline(composio_bin: str | None = None) -> dict[str, Any]:
    """Run read-only LINKEDIN_GET_MY_INFO via Composio CLI and score baseline profile."""
    cbin = find_composio_bin(composio_bin)
    if not cbin:
        return {
            "ok": False,
            "error": "Composio CLI no encontrado en PATH ni en ~/.composio/.",
            "next_steps": [
                "Instala Composio CLI y ejecuta: composio login",
                "Conecta tu cuenta oficial de LinkedIn por OAuth: composio link linkedin",
                "Vuelve a ejecutar: python run.py sync-composio",
            ],
        }

    try:
        proc = subprocess.run(
            [cbin, "execute", "LINKEDIN_GET_MY_INFO", "-d", "{}"],
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=45,
        )
    except Exception as exc:
        return {
            "ok": False,
            "error": f"No se pudo ejecutar Composio CLI: {exc}",
            "next_steps": ["Verifica tu sesion con 'composio connections list'."],
        }

    raw = (proc.stdout or "").strip()
    start = raw.find("{")
    if proc.returncode != 0 or start == -1:
        detail = (proc.stderr or raw or "sin salida")[:400]
        return {
            "ok": False,
            "error": f"Composio devolvio error al consultar LINKEDIN_GET_MY_INFO: {detail}",
            "next_steps": [
                "Verifica si LinkedIn esta activo con: composio connections list",
                "Si no esta conectado o expiro, ejecuta: composio link linkedin",
            ],
        }

    payload = json.loads(raw[start:])
    if not payload.get("successful", True):
        return {
            "ok": False,
            "error": f"LINKEDIN_GET_MY_INFO no fue exitoso: {str(payload)[:300]}",
            "next_steps": ["Ejecuta: composio link linkedin"],
        }

    profile_snapshot = normalize_composio_profile_to_scorer(payload)
    audit = score_profile(profile_snapshot)
    eval_pct = int(audit.get("evaluable_pct", audit["score"]))
    recommended_stage = "perfil_base" if eval_pct < 65 else "traccion_contenido"
    note = ""
    if audit.get("partial"):
        missing_txt = ", ".join(audit.get("missing_fields", [])) or "about, experience, featured, languages"
        note = (
            f"OAuth evaluo {audit['score']}/{audit['max_evaluable']} puntos ({eval_pct}%, grado {audit['grade']}) "
            f"con nombre, slug, titular e higiene. La API de LinkedIn no entrega: {missing_txt}. "
            "Pega tu 'Acerca de' y 'Experiencia' para una auditoria completa sobre 100/100."
        )
    return {
        "ok": True,
        "source": "composio_oauth",
        "profile_snapshot": profile_snapshot,
        "audit": audit,
        "recommended_stage": recommended_stage,
        "note": note,
    }
