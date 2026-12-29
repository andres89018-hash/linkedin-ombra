# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Canonical workspace paths and configuration contract for linkedin-ombra."""

from __future__ import annotations

import copy
import dataclasses
import json
import sys
from pathlib import Path
from typing import Any

VALID_OBJECTIVES = (
    "clientes_b2b",
    "autoridad_tecnica",
    "empleo_remoto",
    "capital_y_alianzas",
)

VALID_STAGES = (
    "perfil_base",
    "traccion_contenido",
    "conversion_dm",
)

VALID_SPEEDS = (
    "minimo_viable",
    "sostenible",
    "empuje",
)

SPEED_DEFAULTS: dict[str, dict[str, Any]] = {
    "minimo_viable": {
        "label": "Modo Mínimo Viable (60 min/sem)",
        "posts_per_week": 1,
        "comment_rounds_per_week": 3,
        "comment_batch_size": 3,
        "weekly_minutes": 60,
    },
    "sostenible": {
        "label": "Modo Sostenible Base (2 h/sem)",
        "posts_per_week": 3,
        "comment_rounds_per_week": 5,
        "comment_batch_size": 5,
        "weekly_minutes": 120,
    },
    "empuje": {
        "label": "Modo Empuje por Hito (3.5 h/sem · máx 2 sem seguidas)",
        "posts_per_week": 5,
        "comment_rounds_per_week": 5,
        "comment_batch_size": 5,
        "weekly_minutes": 210,
    },
}

VALID_PRESETS = (
    "executive-founder-b2b",
    "ai-tech-builder",
)

DEFAULT_CONFIG: dict[str, Any] = {
    "schema_version": "1.0.0",
    "preset": "executive-founder-b2b",
    "identity": {
        "full_name": "",
        "headline": "",
        "role_or_business": "",
        "location": "",
        "linkedin_slug": "",
        "website_url": "",
        "booking_url": "",
        "first_comment_cta": "",
    },
    "objective": {
        "primary": "clientes_b2b",
        "starting_stage": "perfil_base",
        "audience": "",
        "pain_point": "",
        "ninety_day_target": "",
    },
    "diagnostic": {
        "baseline_profile_score": None,
        "top_fixes": [],
        "source": "manual",
    },
    "cadence": {
        "speed": "sostenible",
        "posts_per_week": 3,
        "comment_batch_size": 5,
        "cooldown_hours": 20,
        "preferred_window": "08:00",
    },
    "languages": {
        "primary": "es",
        "secondary": "en",
        "primary_ratio": 0.85,
        "pronoun_style": "tu",
    },
    "voices": [
        {
            "id": "personal",
            "label": "Marca Personal",
            "type": "personal",
            "accent_hex": "#A78BFA",
        }
    ],
    "pillars": [],
    "visual": {
        "accent_hex": "#0062FD",
        "wordmark": "",
        "locale": "es",
        "ground_mode": "warm",
    },
    "policy": {
        "max_hashtags": 0,
        "max_paragraph_chars": 320,
        "fold_chars": 210,
        "min_post_chars": 280,
        "max_post_chars": 2800,
        "allow_outbound_links_in_body": False,
        "allow_markdown": False,
        "max_emojis_post": 2,
        "max_emojis_comment": 1,
        "max_comment_question_ratio": 0.4,
        "require_closing_trigger": True,
        "require_visual_motion": True,
        "blocked_topics": [],
        "custom_banned_phrases": [],
        "allowed_jargon": [],
    },
}


@dataclasses.dataclass(frozen=True)
class OmbraPaths:
    """Resolved filesystem layout for an isolated user workspace."""

    root: Path
    config_file: Path
    brief_file: Path
    roadmap_file: Path
    memoria_dir: Path
    voz_file: Path
    huella_file: Path
    pilares_file: Path
    pruebas_file: Path
    circulo_file: Path
    aprendizajes_file: Path
    colas_dir: Path
    posts_queue_file: Path
    comments_queue_file: Path
    metrics_file: Path
    dms_file: Path
    salidas_dir: Path
    studio_html_file: Path
    cockpit_html_file: Path
    carousels_dir: Path
    seo_dir: Path
    llms_txt_file: Path
    respaldo_dir: Path


def resolve_paths(workspace: str | Path | None = None) -> OmbraPaths:
    root = Path(workspace or "ombra-workspace").expanduser().resolve()
    memoria = root / "memoria"
    colas = root / "colas"
    salidas = root / "salidas"
    return OmbraPaths(
        root=root,
        config_file=root / "ombra.json",
        brief_file=root / "brief.md",
        roadmap_file=root / "ROADMAP.md",
        memoria_dir=memoria,
        voz_file=memoria / "voz.md",
        huella_file=memoria / "huella.json",
        pilares_file=memoria / "pilares.md",
        pruebas_file=memoria / "pruebas.md",
        circulo_file=memoria / "circulo.json",
        aprendizajes_file=memoria / "aprendizajes.md",
        colas_dir=colas,
        posts_queue_file=colas / "posts.json",
        comments_queue_file=colas / "comentarios.json",
        metrics_file=colas / "metricas.json",
        dms_file=colas / "bandeja_dms.json",
        salidas_dir=salidas,
        studio_html_file=salidas / "Studio-Ombra.html",
        cockpit_html_file=salidas / "Comment-Cockpit-Ombra.html",
        carousels_dir=salidas / "carruseles",
        seo_dir=salidas / "seo-notas",
        llms_txt_file=salidas / "llms.txt",
        respaldo_dir=root / ".respaldo",
    )


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = copy.deepcopy(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k] = deep_merge(merged[k], v)
        else:
            merged[k] = copy.deepcopy(v)
    return merged


def validate_config(cfg: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(cfg, dict):
        return ["La raíz de la configuración debe ser un objeto JSON."]

    identity = cfg.get("identity", {})
    if not str(identity.get("full_name", "")).strip():
        errors.append("identity.full_name es obligatorio.")

    obj = cfg.get("objective", {})
    primary = obj.get("primary")
    if primary not in VALID_OBJECTIVES:
        errors.append(f"objective.primary debe ser uno de {VALID_OBJECTIVES}, recibido {primary!r}.")

    cadence = cfg.get("cadence", {})
    speed = cadence.get("speed")
    if speed not in VALID_SPEEDS:
        errors.append(f"cadence.speed debe ser uno de {VALID_SPEEDS}, recibido {speed!r}.")

    voices = cfg.get("voices", [])
    if not isinstance(voices, list) or not voices:
        errors.append("voices debe ser una lista no vacía de definiciones de voz.")
    else:
        for idx, v in enumerate(voices):
            if not isinstance(v, dict) or not str(v.get("id", "")).strip():
                errors.append(f"voices[{idx}].id es obligatorio.")
            if v.get("type") not in ("personal", "company"):
                errors.append(f"voices[{idx}].type debe ser 'personal' o 'company'.")

    policy = cfg.get("policy", {})
    ratio = policy.get("max_comment_question_ratio", 0.4)
    if not isinstance(ratio, (int, float)) or not (0.0 <= float(ratio) <= 1.0):
        errors.append("policy.max_comment_question_ratio debe estar entre 0.0 y 1.0.")

    return errors


def _check_schema_version(raw: dict[str, Any]) -> None:
    ver = str(raw.get("schema_version", "1.0.0")).strip()
    major_token = ver.split(".", 1)[0]
    try:
        major = int(major_token)
    except ValueError:
        print(
            f"Advertencia: schema_version {ver!r} no tiene formato semántico válido; "
            "se intentará cargar con valores por defecto.",
            file=sys.stderr,
        )
        return

    if major > 1:
        raise ValueError(
            f"schema_version {ver!r} no es compatible con esta versión de linkedin-ombra "
            "(máximo soportado: 1.x)."
        )
    if ver != "1.0.0":
        print(
            f"Advertencia: schema_version {ver!r} difiere de 1.0.0; "
            "se aplicará compatibilidad mediante deep_merge.",
            file=sys.stderr,
        )


def load_config(workspace: str | Path | None = None) -> dict[str, Any]:
    paths = resolve_paths(workspace)
    if not paths.config_file.exists():
        raise FileNotFoundError(
            f"No existe configuración en {paths.config_file}. Ejecuta 'ombra init' primero."
        )
    raw = json.loads(paths.config_file.read_text(encoding="utf-8"))
    if isinstance(raw, dict):
        _check_schema_version(raw)
    return deep_merge(DEFAULT_CONFIG, raw)


def save_config(cfg: dict[str, Any], workspace: str | Path | None = None) -> Path:
    paths = resolve_paths(workspace)
    paths.root.mkdir(parents=True, exist_ok=True)
    merged = deep_merge(DEFAULT_CONFIG, cfg)
    errs = validate_config(merged)
    if errs:
        raise ValueError("Configuración inválida: " + "; ".join(errs))
    paths.config_file.write_text(
        json.dumps(merged, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return paths.config_file
