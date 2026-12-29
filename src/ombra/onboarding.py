# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Interactive and non-interactive workspace onboarding for linkedin-ombra."""

from __future__ import annotations

import datetime as dt
import json
import shutil
from pathlib import Path
from typing import Any

from .analyzers import score_profile
from .config import (
    SPEED_DEFAULTS,
    VALID_OBJECTIVES,
    VALID_PRESETS,
    VALID_SPEEDS,
    deep_merge,
    resolve_paths,
    save_config,
)
from .presets import get_preset_bundle
from .roadmap import generate_roadmap_md
from .ui_builders import build_cockpit_html, build_studio_html


def _backup_if_exists(paths_to_backup: list[Path], respaldo_dir: Path) -> list[str]:
    existing = [p for p in paths_to_backup if p.exists()]
    if not existing:
        return []
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest_dir = respaldo_dir / stamp
    dest_dir.mkdir(parents=True, exist_ok=True)
    backed_up: list[str] = []
    for src in existing:
        dst = dest_dir / src.name
        shutil.copy2(src, dst)
        backed_up.append(str(dst))
    return backed_up


def _prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    try:
        val = input(f"{label}{suffix}: ").strip()
    except EOFError:
        return default
    return val or default


def _run_interactive_interview(default_preset: str) -> tuple[str, dict[str, Any]]:
    print("\n=== Bienvenido a linkedin-ombra (Configuración inicial) ===")
    preset = _prompt(
        f"Preset ({' / '.join(VALID_PRESETS)})",
        default_preset,
    )
    if preset not in VALID_PRESETS:
        preset = default_preset

    full_name = _prompt("Tu nombre completo")
    role = _prompt("Tu rol o negocio")
    obj = _prompt(
        f"Objetivo en LinkedIn ({' / '.join(VALID_OBJECTIVES)})",
        "clientes_b2b" if preset == "executive-founder-b2b" else "autoridad_tecnica",
    )
    if obj not in VALID_OBJECTIVES:
        obj = "clientes_b2b"

    audience = _prompt("Audiencia principal")
    speed = _prompt(
        f"Velocidad semanal ({' / '.join(VALID_SPEEDS)})",
        "sostenible",
    )
    if speed not in VALID_SPEEDS:
        speed = "sostenible"

    website = _prompt("Sitio web o portafolio (opcional)")
    booking = _prompt("Enlace de reserva / CTA principal (opcional)")

    overrides: dict[str, Any] = {
        "identity": {},
        "objective": {"primary": obj},
        "cadence": {
            "speed": speed,
            "posts_per_week": SPEED_DEFAULTS[speed]["posts_per_week"],
            "comment_batch_size": SPEED_DEFAULTS[speed]["comment_batch_size"],
        },
    }
    if full_name:
        overrides["identity"]["full_name"] = full_name
    if role:
        overrides["identity"]["role_or_business"] = role
    if website:
        overrides["identity"]["website_url"] = website
    if booking:
        overrides["identity"]["booking_url"] = booking
        overrides["identity"]["first_comment_cta"] = f"Más contexto y enlace aquí: {booking}"
    if audience:
        overrides["objective"]["audience"] = audience

    return preset, overrides


def _write_if_allowed(path: Path, content: str, force: bool, written: list[str], skipped: list[str]) -> None:
    if path.exists() and not force:
        skipped.append(str(path))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    written.append(str(path))


def _build_brief_md(config: dict[str, Any], preset: str, answers: dict[str, Any]) -> str:
    identity = config.get("identity", {})
    objective = config.get("objective", {})
    cadence = config.get("cadence", {})
    diagnostic = config.get("diagnostic", {})
    languages = config.get("languages", {})
    proofs = answers.get("proofs", []) if isinstance(answers.get("proofs"), list) else []

    full_name = str(identity.get("full_name") or "Sin definir").strip()
    role = str(identity.get("role_or_business") or "Sin definir").strip()
    obj_primary = str(objective.get("primary") or "clientes_b2b").strip()
    stage = str(objective.get("starting_stage") or "perfil_base").strip()
    audience = str(objective.get("audience") or "Sin definir").strip()
    pain_point = str(objective.get("pain_point") or "Sin definir").strip()
    speed = str(cadence.get("speed") or "sostenible").strip()
    primary_lang = str(languages.get("primary") or "es").strip()
    secondary_lang = str(languages.get("secondary") or "").strip()
    lang_label = f"{primary_lang}/{secondary_lang}" if secondary_lang else primary_lang

    baseline_score = diagnostic.get("baseline_profile_score")
    top_fixes = diagnostic.get("top_fixes") or []
    source = str(diagnostic.get("source") or "manual").strip()

    lines = [
        "# Brief Inicial de Workspace (linkedin-ombra)",
        "",
        f"- **Fecha de creación:** {dt.date.today().isoformat()}",
        f"- **Preset base:** `{preset}`",
        f"- **Nombre:** {full_name}",
        f"- **Rol o negocio:** {role}",
        f"- **Objetivo principal:** `{obj_primary}`",
        f"- **Etapa de partida:** `{stage}`",
        f"- **Audiencia objetivo:** {audience}",
        f"- **Dolor principal:** {pain_point}",
        f"- **Velocidad semanal:** `{speed}`",
        f"- **Idioma(s):** `{lang_label}`",
        f"- **Pruebas cargadas al iniciar:** {len(proofs)}",
        "",
        "## Diagnóstico base del perfil",
        "",
    ]

    if baseline_score is not None:
        lines.append(f"- **Puntaje base:** {baseline_score} / 100 (fuente: `{source}`)")
        if top_fixes:
            lines.append("- **Correcciones prioritarias:**")
            for fix in top_fixes:
                lines.append(f"  - {fix}")
    else:
        lines.append("- Aún sin puntaje base automático. Ejecuta `ombra score-profile` o `ombra sync-composio` para evaluarlo.")

    return "\n".join(lines) + "\n"


def initialize_workspace(
    workspace: str | Path | None = None,
    preset: str = "executive-founder-b2b",
    answers: dict[str, Any] | None = None,
    interactive: bool = False,
    force: bool = False,
    regenerate_roadmap: bool = False,
) -> dict[str, Any]:
    """Initialize an isolated linkedin-ombra workspace safely with backups."""
    chosen_preset = preset
    overrides: dict[str, Any] = dict(answers) if isinstance(answers, dict) else {}

    if interactive:
        chosen_preset, interactive_overrides = _run_interactive_interview(preset)
        overrides = deep_merge(interactive_overrides, overrides)

    bundle = get_preset_bundle(chosen_preset, overrides=overrides)
    config = bundle["config"]

    # Automatic baseline scoring when profile_snapshot is provided in answers.
    snapshot = overrides.get("profile_snapshot")
    if isinstance(snapshot, dict):
        audit = score_profile(snapshot)
        config["diagnostic"] = {
            "baseline_profile_score": audit["score"],
            "top_fixes": list(audit.get("top_fixes", [])),
            "source": "profile_snapshot",
        }
        explicit_stage = bool(str(overrides.get("starting_stage") or "").strip()) or bool(
            isinstance(overrides.get("objective"), dict)
            and str(overrides["objective"].get("starting_stage") or "").strip()
        )
        if not explicit_stage:
            inferred_stage = "perfil_base" if audit["score"] < 65 else "traccion_contenido"
            config.setdefault("objective", {})["starting_stage"] = inferred_stage

    paths = resolve_paths(workspace)
    paths.memoria_dir.mkdir(parents=True, exist_ok=True)
    paths.colas_dir.mkdir(parents=True, exist_ok=True)
    paths.salidas_dir.mkdir(parents=True, exist_ok=True)

    backup_targets = [paths.config_file]
    if force or regenerate_roadmap:
        backup_targets.append(paths.roadmap_file)
    backed_up = _backup_if_exists(backup_targets, paths.respaldo_dir)

    save_config(config, paths.root)

    written: list[str] = [str(paths.config_file)]
    skipped: list[str] = []

    brief_md = _build_brief_md(config, chosen_preset, overrides)
    _write_if_allowed(paths.brief_file, brief_md, force, written, skipped)

    roadmap_md = generate_roadmap_md(config)
    _write_if_allowed(paths.roadmap_file, roadmap_md, force or regenerate_roadmap, written, skipped)

    _write_if_allowed(paths.voz_file, bundle["voz_md"], force, written, skipped)
    _write_if_allowed(paths.pilares_file, bundle["pilares_md"], force, written, skipped)
    _write_if_allowed(paths.pruebas_file, bundle["pruebas_md"], force, written, skipped)
    _write_if_allowed(
        paths.circulo_file,
        json.dumps(bundle["circulo_json"], indent=2, ensure_ascii=False) + "\n",
        force,
        written,
        skipped,
    )
    _write_if_allowed(
        paths.aprendizajes_file,
        "# Aprendizajes Editoriales\n\nAnota aquí patrones ganadores, objeciones reales y ajustes semanales.\n",
        force,
        written,
        skipped,
    )
    _write_if_allowed(
        paths.huella_file,
        json.dumps({"schema_version": "1.0.0", "samples": 0, "style": {}}, indent=2, ensure_ascii=False) + "\n",
        force,
        written,
        skipped,
    )

    posts_payload = bundle["starter_posts"]
    comments_payload = bundle["starter_comments"]

    _write_if_allowed(
        paths.posts_queue_file,
        json.dumps(posts_payload, indent=2, ensure_ascii=False) + "\n",
        force,
        written,
        skipped,
    )
    _write_if_allowed(
        paths.comments_queue_file,
        json.dumps(comments_payload, indent=2, ensure_ascii=False) + "\n",
        force,
        written,
        skipped,
    )
    _write_if_allowed(
        paths.metrics_file,
        json.dumps({"schema_version": "1.0.0", "entries": []}, indent=2, ensure_ascii=False) + "\n",
        force,
        written,
        skipped,
    )
    _write_if_allowed(
        paths.dms_file,
        json.dumps({"schema_version": "1.0.0", "messages": []}, indent=2, ensure_ascii=False) + "\n",
        force,
        written,
        skipped,
    )

    # Load actual posts/comments on disk (respects preserved user files when force=False)
    active_posts = json.loads(paths.posts_queue_file.read_text(encoding="utf-8"))
    active_comments = json.loads(paths.comments_queue_file.read_text(encoding="utf-8"))
    active_proofs = paths.pruebas_file.read_text(encoding="utf-8") if paths.pruebas_file.exists() else ""
    active_roadmap_md = paths.roadmap_file.read_text(encoding="utf-8") if paths.roadmap_file.exists() else roadmap_md

    studio_html = build_studio_html(
        config,
        active_posts,
        proofs_text=active_proofs,
        comments_data=active_comments,
        roadmap_md=active_roadmap_md,
    )
    paths.studio_html_file.write_text(studio_html, encoding="utf-8")
    written.append(str(paths.studio_html_file))

    cockpit_html = build_cockpit_html(config, active_comments)
    paths.cockpit_html_file.write_text(cockpit_html, encoding="utf-8")
    written.append(str(paths.cockpit_html_file))

    return {
        "ok": True,
        "workspace": str(paths.root),
        "preset": chosen_preset,
        "config_file": str(paths.config_file),
        "brief_file": str(paths.brief_file),
        "roadmap_file": str(paths.roadmap_file),
        "studio_html_file": str(paths.studio_html_file),
        "cockpit_html_file": str(paths.cockpit_html_file),
        "backed_up": backed_up,
        "written": written,
        "skipped": skipped,
    }
