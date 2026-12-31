# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Niche Benchmark & Anti-Corporate Unlock Engine for linkedin-ombra (v0.9.0).

Solves the #1 beginner blocker on LinkedIn ("LinkedIn feels too corporate, I don't know where to start"):
- Takes 1-3 user niches + main psychological blocker.
- Validates real niche benchmark references (requires real LinkedIn URL + anti-cloning fields).
- Auto-seeds `memoria/circulo.json` so Comment Cockpit works on Day 1.
- Generates `memoria/benchmark-nicho.md` with a low-friction Week 1 Unlock Plan.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

VALID_BLOCKERS = {
    "muy_profesional": {
        "label": "Siento que LinkedIn es muy formal o corporativo",
        "antidote": "Habla como en un café técnico con un colega, nunca como comunicado de prensa. Los perfiles que más crecen cuentan errores reales y aprendizajes concretos, no títulos vacíos.",
        "week1_posts": [
            "Por qué me metí en {niche_0} (y qué mito del sector descubrí que era falso)",
            "Un error real que cometí trabajando en {niche_0} y cómo lo corregí",
            "Una herramienta, plantilla o hábito concreto que me ahorra horas cada semana en {niche_0}",
        ],
    },
    "no_se_que_decir": {
        "label": "No sé por dónde empezar ni qué publicar",
        "antidote": "No inventes temas: empieza comentando 5 posts diarios de tus referentes durante 3 días. Cada pregunta o desacuerdo honesto que te salga en un comentario es tu próximo post.",
        "week1_posts": [
            "3 cosas que nadie te explica cuando arrancas en {niche_0}",
            "Lo que aprendí esta semana leyendo a referentes de {niche_0} (y en qué discrepo)",
            "Mi checklist real de 3 pasos para resolver un problema común en {niche_0}",
        ],
    },
    "miedo_vender": {
        "label": "Me da pena promocionarme o sonar vendedor",
        "antidote": "Nunca vendas en el cuerpo del post. Enseña cómo resuelves un problema real con transparencia; el enlace o invitación va solo en el primer comentario.",
        "week1_posts": [
            "Cómo resolví un cuello de botella real en {niche_0} paso a paso",
            "Qué pregunta me hacen siempre sobre {niche_0} y mi respuesta sin filtros",
            "Un recurso gratuito que armé para ordenar {niche_0} (link en 1er comentario)",
        ],
    },
    "falta_tiempo": {
        "label": "No tengo tiempo para crear contenido todos los días",
        "antidote": "No necesitas publicar a diario. Con 2 a 3 posts por semana + 15 minutos diarios comentando en tu círculo de referentes ya superas al 95% de tu nicho.",
        "week1_posts": [
            "El sistema mínimo de 20 minutos que uso para mantener foco en {niche_0}",
            "Una decisión que tomé esta semana en {niche_0} para hacer menos pero mejor",
            "Resumen práctico: 1 aprendizaje de mi semana real en {niche_0}",
        ],
    },
}

LINKEDIN_URL_RE = re.compile(r"^https://(www\.)?linkedin\.com/(in|company|school)/[A-Za-z0-9._%-]+/?$", re.IGNORECASE)


def validate_benchmark_spec(spec: dict[str, Any]) -> list[str]:
    """Validate niche benchmark JSON before syncing to workspace memory."""
    errors: list[str] = []
    niches = spec.get("niches")
    if not isinstance(niches, list) or not [str(n).strip() for n in niches if str(n).strip()]:
        errors.append("Debes indicar al menos 1 nicho en 'niches' (ej. ['educacion', 'innovacion', 'tecnologia']).")

    blocker = str(spec.get("blocker") or "muy_profesional").strip()
    if blocker not in VALID_BLOCKERS:
        errors.append(f"Blocker inválido '{blocker}'. Usa uno de: {sorted(VALID_BLOCKERS)}.")

    refs = spec.get("references")
    if not isinstance(refs, list) or len(refs) < 3:
        errors.append("Incluye al menos 3 referentes reales en 'references' (ej. 1 global, 1 regional, 1 cercano).")
        return errors

    for idx, ref in enumerate(refs, start=1):
        if not isinstance(ref, dict):
            errors.append(f"references[{idx}] debe ser un objeto JSON.")
            continue
        name = str(ref.get("name") or "").strip()
        url = str(ref.get("url") or "").strip()
        if not name:
            errors.append(f"references[{idx}] requiere 'name'.")
        if not url or not LINKEDIN_URL_RE.match(url):
            errors.append(
                f"references[{idx}] ('{name or idx}') requiere una URL real de LinkedIn "
                "(https://www.linkedin.com/in/... o /company/...). Nunca inventes perfiles."
            )
        if not str(ref.get("what_works") or "").strip():
            errors.append(f"references[{idx}] ('{name or idx}') requiere 'what_works' (qué patrón real funciona).")
        if not str(ref.get("your_angle") or "").strip():
            errors.append(
                f"references[{idx}] ('{name or idx}') requiere 'your_angle' "
                "(cómo te diferencias tú para no clonar al referente)."
            )
    return errors


def apply_niche_benchmark(
    spec: dict[str, Any],
    workspace_dir: str | Path,
) -> dict[str, Any]:
    """Validate niche benchmark, save memoria/referentes.json, seed memoria/circulo.json, and write benchmark-nicho.md."""
    errors = validate_benchmark_spec(spec)
    if errors:
        return {"ok": False, "errors": errors}

    ws = Path(workspace_dir)
    mem_dir = ws / "memoria"
    mem_dir.mkdir(parents=True, exist_ok=True)

    niches = [str(n).strip() for n in spec["niches"] if str(n).strip()]
    blocker_key = str(spec.get("blocker") or "muy_profesional").strip()
    blocker_info = VALID_BLOCKERS[blocker_key]
    refs = spec["references"]

    # 1. Save canonical memoria/referentes.json
    refs_file = mem_dir / "referentes.json"
    payload = {
        "schema_version": "1.0.0",
        "niches": niches,
        "blocker": blocker_key,
        "blocker_label": blocker_info["label"],
        "antidote": blocker_info["antidote"],
        "references": refs,
    }
    refs_file.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. Merge verified references into memoria/circulo.json without duplicating URLs
    circle_file = mem_dir / "circulo.json"
    circle_data: dict[str, Any] = {"schema_version": "1.0.0", "accounts": []}
    if circle_file.exists():
        try:
            loaded = json.loads(circle_file.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("accounts"), list):
                circle_data = loaded
        except json.JSONDecodeError:
            pass

    existing_urls = {str(a.get("url") or "").rstrip("/").lower() for a in circle_data["accounts"] if isinstance(a, dict)}
    added_to_circle = 0
    for ref in refs:
        norm_url = str(ref["url"]).rstrip("/").lower()
        if norm_url not in existing_urls:
            circle_data["accounts"].append(
                {
                    "name": str(ref["name"]).strip(),
                    "url": str(ref["url"]).strip(),
                    "tier": str(ref.get("tier") or "tier_2"),
                    "niche": str(ref.get("niche") or niches[0]),
                    "why": str(ref["what_works"]).strip(),
                }
            )
            existing_urls.add(norm_url)
            added_to_circle += 1
    circle_file.write_text(json.dumps(circle_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Render memoria/benchmark-nicho.md with Week 1 Unlock Plan
    n0 = niches[0]
    w1_lines = "\n".join(f"{i}. {tpl.format(niche_0=n0)}" for i, tpl in enumerate(blocker_info["week1_posts"], start=1))
    rows = "\n".join(
        f"| {r['name']} | {r.get('niche', n0)} | {r['what_works']} | {r.get('what_not_to_copy', 'No copiar tono ajeno')} | {r['your_angle']} |"
        for r in refs
    )
    md = (
        f"# Benchmark de Nicho y Desbloqueo Semana 1\n\n"
        f"- **Nichos elegidos:** {', '.join(niches)}\n"
        f"- **Freno principal detectado:** {blocker_info['label']}\n"
        f"- **Antídoto Ombra:** {blocker_info['antidote']}\n\n"
        f"## Mapa de Referentes Reales (Diferenciación sin Clonar)\n\n"
        f"| Referente | Nicho | Qué funciona | Qué NO copiar | Tu ángulo propio |\n"
        f"|---|---|---|---|---|\n"
        f"{rows}\n\n"
        f"## Semana 1 Sin Miedo (arranca comentando, luego publica)\n\n"
        f"- **Días 1 a 3:** comenta en 5 posts de estos referentes usando el Comment Cockpit (cero presión de publicar todavía).\n"
        f"- **Tus primeros 3 posts de baja fricción:**\n"
        f"{w1_lines}\n"
    )
    md_file = mem_dir / "benchmark-nicho.md"
    md_file.write_text(md, encoding="utf-8")

    return {
        "ok": True,
        "niches": niches,
        "blocker": blocker_key,
        "references_count": len(refs),
        "added_to_circle": added_to_circle,
        "referentes_file": str(refs_file),
        "circulo_file": str(circle_file),
        "benchmark_md_file": str(md_file),
    }
