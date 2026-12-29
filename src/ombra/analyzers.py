# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Deterministic analyzers for profile SEO, DMs, metrics, and transcripts."""

from __future__ import annotations

import csv
import io
import json
import re
import statistics
from typing import Any

from .humanizer import (
    EM_DASH,
    EMOJI_RE,
    SLOP_PHRASES_EN,
    SLOP_PHRASES_ES,
    URL_RE,
    ZERO_WIDTH_RE,
)

WORD_RE = re.compile(r"[A-Za-z\u00C0-\u024F0-9']+")
METRIC_RE = re.compile(
    r"(?:"
    r"\$\s*\d+(?:[.,]\d+)?(?:\s*[kKmM]\b)?"
    r"|\b\d+(?:[.,]\d+)?\s*(?:%|x\b|k\b|M\b|USD\b|EUR\b|\$)"
    r"|\b\d+(?:[.,]\d+)?\s*(?:clientes?|leads?|proyectos?|horas?|d[ií]as?|semanas?|meses|equipos?|empresas?|plantas?|unidades?)\b"
    r")",
    re.IGNORECASE,
)
ACRONYM_TITLE_RE = re.compile(
    r"\b(?:MBA|PhD|Ph\.D|CPA|PMP|CEO|CTO|CFO|COO|CMO|Dr\.|Dra\.|Ing\.|Lic\.)\b"
)
ACCENT_RE = re.compile(r"[^\x00-\x7F]")
TRAILING_RANDOM_DIGITS_RE = re.compile(r"-[a-f0-9]{6,}$|-\d{5,}$")
FIRST_PERSON_RE = re.compile(
    r"\b(?:yo|construyo|ayudo|trabajo|empec\u00e9|empece|fund\u00e9|funde|i\s+build|i\s+help|my)\b",
    re.IGNORECASE,
)
VALUE_PROOF_RE = re.compile(
    r"(?:\d+|clientes|equipos|empresas|revenue|teams|founders|b2b|saas|ia|ai)",
    re.IGNORECASE,
)

SRT_TIME_RE = re.compile(r"^(\d{2}:\d{2}:\d{2})[.,]\d{3}\s*-->\s*\d{2}:\d{2}:\d{2}[.,]\d{3}")
VTT_TIME_RE = re.compile(r"^(\d{2}:\d{2}(?::\d{2})?)\.\d{3}\s*-->")
THOUSANDS_DOT_RE = re.compile(r"^-?\d{1,3}(?:\.\d{3})+$")
THOUSANDS_COMMA_RE = re.compile(r"^-?\d{1,3}(?:,\d{3})+$")


def _contains_slop(text: str) -> list[str]:
    low = (text or "").lower()
    hits = [p for p in SLOP_PHRASES_ES + SLOP_PHRASES_EN if p in low]
    return list(dict.fromkeys(hits))


def score_profile(
    profile_data: dict[str, Any],
    partial_source: str | None = None,
) -> dict[str, Any]:
    """Score a LinkedIn profile deterministically across 10 criteria (100 pts max).

    When ``partial_source`` is given or ``profile_data.get("_partial_oauth")`` is truthy,
    criteria that depend on fields absent from an OAuth-only payload (``about``,
    ``featured``, ``experience``, ``languages``) are marked ``missing_data`` with
    ``points=None`` / ``passed=None`` and excluded from ``max_evaluable`` so the grade
    reflects ``evaluable_pct`` instead of penalizing API limitations.
    """
    is_partial = bool(partial_source) or bool(profile_data.get("_partial_oauth"))

    first_n = str(profile_data.get("first_name", "")).strip()
    last_n = str(profile_data.get("last_name", "")).strip()
    name = str(profile_data.get("full_name") or f"{first_n} {last_n}").strip()
    slug = str(profile_data.get("linkedin_slug") or profile_data.get("vanity_slug") or "").strip()
    headline = str(profile_data.get("headline", "")).strip()
    about = str(profile_data.get("about", "")).strip()
    featured = profile_data.get("featured", [])
    if not featured and int(profile_data.get("featured_count", 0) or 0) > 0:
        featured = ["featured_item"] * int(profile_data.get("featured_count", 0))
    has_cta_url = bool(
        str(profile_data.get("booking_url", "")).strip()
        or str(profile_data.get("website_url", "")).strip()
    )
    experience = profile_data.get("experience") or profile_data.get("experiences") or []
    languages = profile_data.get("languages", [])
    has_en_version = (
        bool(profile_data.get("has_english_version", False))
        or bool(profile_data.get("has_secondary_language", False))
        or (isinstance(languages, list) and len({str(x).lower() for x in languages if str(x).strip()}) >= 2)
    )
    has_language_data = (
        (isinstance(languages, list) and len([x for x in languages if str(x).strip()]) > 0)
        or bool(profile_data.get("has_english_version", False))
        or bool(profile_data.get("has_secondary_language", False))
    )

    exp_text = ""
    if isinstance(experience, list):
        exp_text = " ".join(
            str(item.get("summary", item.get("description", ""))) if isinstance(item, dict) else str(item)
            for item in experience
        ).strip()
    else:
        exp_text = str(experience).strip()

    all_copy = f"{name}\n{headline}\n{about}\n{exp_text}"
    criteria: list[dict[str, Any]] = []
    missing_fields: list[str] = []

    def add(
        key: str,
        label: str,
        passed: bool,
        fix: str,
        depends_on: list[str] | None = None,
        is_missing: bool = False,
    ) -> None:
        if is_partial and is_missing:
            for field in depends_on or []:
                if field not in missing_fields:
                    missing_fields.append(field)
            criteria.append(
                {
                    "id": key,
                    "label": label,
                    "status": "missing_data",
                    "points": None,
                    "passed": None,
                    "fix": fix,
                }
            )
            return
        criteria.append(
            {
                "id": key,
                "label": label,
                "status": "passed" if passed else "failed",
                "points": 10 if passed else 0,
                "passed": passed,
                "fix": "" if passed else fix,
            }
        )

    # 1. Clean exact-match name
    has_allcaps_acronym = bool(re.search(r"\b[A-Z]{3,}\b", name))
    name_ok = bool(name) and not ACRONYM_TITLE_RE.search(name) and not has_allcaps_acronym and not EMOJI_RE.search(name)
    add(
        "nombre_limpio",
        "Nombre exacto sin títulos, acrónimos ni emojis",
        name_ok,
        "Deja solo nombre y apellido en el campo Nombre (mueve títulos al titular).",
    )

    # 2. Clean vanity slug
    slug_ok = (
        bool(slug)
        and " " not in slug
        and not ACCENT_RE.search(slug)
        and not TRAILING_RANDOM_DIGITS_RE.search(slug)
    )
    add(
        "slug_limpio",
        "URL personalizada limpia sin tildes ni dígitos aleatorios",
        slug_ok,
        "Personaliza el slug de LinkedIn a nombre-apellido sin sufijos numéricos.",
    )

    # 3. Mobile 70-char headline clarity
    head_70 = headline[:70]
    head_70_ok = 25 <= len(headline) <= 220 and bool(VALUE_PROOF_RE.search(head_70))
    add(
        "titular_movil_70",
        "Claridad en los primeros 70 caracteres del titular (vista móvil)",
        head_70_ok,
        "Coloca tu propuesta concreta (a quién ayudas o qué construyes) en los primeros 70 chars.",
    )

    # 4. Value + proof without buzzwords
    head_slop = _contains_slop(headline)
    head_value_ok = bool(headline) and not head_slop and len(WORD_RE.findall(headline)) >= 6
    add(
        "titular_valor_prueba",
        "Titular orientado a valor sin buzzwords ni slop",
        head_value_ok,
        "Elimina clichés del titular y añade una prueba o resultado verificable.",
    )

    # 5. About hook & first-person narrative
    about_fold = about[:220]
    about_hook_ok = len(about) >= 180 and bool(FIRST_PERSON_RE.search(about_fold))
    add(
        "acerca_gancho_persona",
        "Acerca de con gancho en primera persona",
        about_hook_ok,
        "Abre tu Acerca de en primera persona con un problema real o resultado en las primeras 2 líneas.",
        depends_on=["about"],
        is_missing=not bool(about),
    )

    # 6. Verifiable proofs in About/Experience
    proofs_ok = len(METRIC_RE.findall(f"{about} {exp_text}")) >= 2
    add(
        "pruebas_verificables",
        "Pruebas y cifras verificables en Acerca de o Experiencia",
        proofs_ok,
        "Agrega al menos 2 métricas concretas (clientes, ahorro, alcance, proyectos entregados).",
        depends_on=["about", "experience"],
        is_missing=not bool(about) and not bool(exp_text),
    )

    # 7. Featured CTA readiness
    featured_ok = (isinstance(featured, list) and len(featured) >= 1) or has_cta_url
    add(
        "destacados_cta",
        "Sección Destacados o CTA lista para convertir visitas",
        featured_ok,
        "Configura al menos un recurso destacado con llamado a la acción claro (web, caso o agenda).",
        depends_on=["featured"],
        is_missing=not featured_ok,
    )

    # 8. Experience outcome metrics vs duties
    exp_ok = bool(exp_text.strip()) and bool(re.search(r"\b\d+", exp_text))
    add(
        "experiencia_metricas",
        "Experiencia redactada con resultados medibles y no solo tareas",
        exp_ok,
        "Convierte cada rol en logros medibles (antes/después, impacto, escala).",
        depends_on=["experience"],
        is_missing=not bool(exp_text),
    )

    # 9. Bilingual ES/EN readiness
    add(
        "listo_bilingue",
        "Perfil preparado para audiencia bilingüe (ES/EN)",
        has_en_version,
        "Activa una segunda versión de idioma (ES/EN) o declara idiomas en el perfil.",
        depends_on=["languages"],
        is_missing=not has_language_data,
    )

    # 10. Zero slop / zero em-dash / zero-width
    hygiene_ok = (
        not _contains_slop(all_copy)
        and EM_DASH not in all_copy
        and not ZERO_WIDTH_RE.search(all_copy)
    )
    add(
        "cero_slop_higiene",
        "Higiene limpia: cero slop, cero em-dash, cero caracteres invisibles",
        hygiene_ok,
        "Limpia rayas em-dash, clichés de IA y caracteres invisibles del texto del perfil.",
    )

    # Advisory notes from optional fields (K-04) without changing the 100-point rubric
    profile_notes: list[str] = []
    if "has_custom_banner" in profile_data:
        if not bool(profile_data.get("has_custom_banner")):
            profile_notes.append(
                "Banner personalizado pendiente: agrega un encabezado visual con tu propuesta de valor y CTA."
            )
    if "posts_last_30d" in profile_data and profile_data.get("posts_last_30d") is not None:
        try:
            recent_posts = int(profile_data.get("posts_last_30d") or 0)
        except (TypeError, ValueError):
            recent_posts = -1
        if recent_posts == 0:
            profile_notes.append(
                "Sin publicaciones registradas en los últimos 30 días: activa tu cadencia mínima viable."
            )
        elif recent_posts > 0:
            profile_notes.append(
                f"Actividad reciente detectada: {recent_posts} publicación(es) en los últimos 30 días."
            )

    evaluable = [c for c in criteria if c["points"] is not None]
    score = sum(int(c["points"]) for c in evaluable)
    max_evaluable = len(evaluable) * 10
    evaluable_pct = round((score / max_evaluable) * 100) if max_evaluable > 0 else 0
    grade_basis = evaluable_pct if is_partial else score

    if grade_basis >= 90:
        grade = "A"
    elif grade_basis >= 80:
        grade = "B"
    elif grade_basis >= 65:
        grade = "C"
    elif grade_basis >= 50:
        grade = "D"
    else:
        grade = "F"

    top_fixes = [c["fix"] for c in criteria if c["passed"] is False][:3]
    return {
        "score": score,
        "max_score": 100,
        "max_evaluable": max_evaluable,
        "evaluable_pct": evaluable_pct,
        "partial": is_partial,
        "missing_fields": missing_fields,
        "grade": grade,
        "criteria": criteria,
        "top_fixes": top_fixes,
        "profile_notes": profile_notes,
    }


SCAM_RE = re.compile(
    r"\b(?:crypto|bitcoin|usdt|forex|airdrop|whatsapp\s+only|guaranteed\s+returns|inversion\s+garantizada|seed\s+phrase|verify\s+your\s+account)\b",
    re.IGNORECASE,
)
TEMPLATE_RE = re.compile(
    r"(?:espero\s+que\s+est[eé]s\s+muy\s+bien|hope\s+this\s+message\s+finds\s+you\s+well|i\s+noticed\s+your\s+profile|vi\s+tu\s+perfil\s+y\s+me\s+pareci[oó]\s+muy\s+interesante|quick\s+question\s+for\s+you)",
    re.IGNORECASE,
)
LEAD_B2B_RE = re.compile(
    r"\b(?:presupuesto|cotizaci[oó]n|implementar|servicio|contratar|equipo|reuni[oó]n|demo|project|proposal|budget|quote|hire|consulting)\b",
    re.IGNORECASE,
)
ALIANZA_RE = re.compile(
    r"\b(?:alianza|colaborar|colaboraci[oó]n|podcast|invitar|charla|evento|partner|partnership|collab|webinar|panel)\b",
    re.IGNORECASE,
)
TALENTO_RE = re.compile(
    r"\b(?:cv|curr[ií]culum|vacante|oportunidad\s+laboral|entrevista|role|hiring|job|resume|position|recruiter)\b",
    re.IGNORECASE,
)
VENDOR_RE = re.compile(
    r"\b(?:ofrecemos|nuestros\s+servicios|generamos\s+leads|lead\s+gen|cold\s+email|seo\s+agency|outsource|staff\s+augmentation|agencia)\b",
    re.IGNORECASE,
)


def triage_dms(messages: list[dict[str, Any]]) -> dict[str, Any]:
    """Classify incoming LinkedIn DMs into actionable buckets."""
    categories = ("lead_b2b", "alianza_peer", "talento_empleo", "vendor_pitch", "spam_riesgo")
    counts = {c: 0 for c in categories}
    items: list[dict[str, Any]] = []

    for msg in messages:
        sender = str(msg.get("sender", msg.get("from", "Desconocido"))).strip()
        text = str(msg.get("text", msg.get("body", ""))).strip()
        flags: list[str] = []

        if SCAM_RE.search(text):
            category = "spam_riesgo"
            flags.append("scam_or_crypto_signal")
        elif TEMPLATE_RE.search(text):
            flags.append("mass_template_signal")
            if VENDOR_RE.search(text):
                category = "vendor_pitch"
            elif LEAD_B2B_RE.search(text):
                category = "lead_b2b"
            else:
                category = "vendor_pitch"
        elif VENDOR_RE.search(text):
            category = "vendor_pitch"
        elif LEAD_B2B_RE.search(text):
            category = "lead_b2b"
        elif ALIANZA_RE.search(text):
            category = "alianza_peer"
        elif TALENTO_RE.search(text):
            category = "talento_empleo"
        else:
            category = "alianza_peer"

        counts[category] += 1
        items.append(
            {
                "sender": sender,
                "category": category,
                "flags": flags,
                "preview": text[:120],
            }
        )

    return {
        "total": len(items),
        "counts": counts,
        "items": items,
    }


def validate_outreach(text: str, kind: str = "dm") -> dict[str, Any]:
    """Validate an outreach invite or DM before sending manually."""
    body = ZERO_WIDTH_RE.sub("", text or "").strip()
    chars = len(body)
    max_chars = 300 if kind == "invite" else 420
    errors: list[str] = []
    warnings: list[str] = []

    if chars == 0:
        errors.append("El mensaje está vacío.")
    if chars > max_chars:
        errors.append(f"Excede el límite para '{kind}' ({chars}/{max_chars} chars).")
    if EM_DASH in body:
        errors.append("Contiene raya tipográfica (em-dash).")
    if ZERO_WIDTH_RE.search(text or ""):
        errors.append("Contiene caracteres invisibles (zero-width).")

    slop = _contains_slop(body)
    if slop:
        errors.append("Contiene clichés/slop: " + ", ".join(slop[:4]) + ".")

    if kind == "invite" and URL_RE.search(body):
        errors.append("No incluyas enlaces en una invitación en frío.")

    if TEMPLATE_RE.search(body):
        warnings.append("Suena a plantilla masiva; personaliza con un detalle real.")

    return {
        "ok": len(errors) == 0,
        "kind": kind,
        "chars": chars,
        "max_chars": max_chars,
        "errors": errors,
        "warnings": warnings,
    }


def _to_float(val: Any) -> float:
    if val is None or isinstance(val, bool):
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).strip().replace("%", "").replace(" ", "")
    if not s:
        return 0.0

    has_dot = "." in s
    has_comma = "," in s
    if has_dot and has_comma:
        if s.rfind(",") > s.rfind("."):
            # Spanish format: 1.234,56
            s = s.replace(".", "").replace(",", ".")
        else:
            # US format: 1,234.56
            s = s.replace(",", "")
    elif has_comma:
        if THOUSANDS_COMMA_RE.fullmatch(s):
            s = s.replace(",", "")
        else:
            s = s.replace(",", ".")
    elif has_dot and THOUSANDS_DOT_RE.fullmatch(s):
        s = s.replace(".", "")

    try:
        return float(s)
    except ValueError:
        return 0.0


def _parse_metrics_rows(raw_text: str) -> tuple[list[dict[str, Any]], list[str]]:
    stripped = (raw_text or "").strip()
    warnings: list[str] = []
    if not stripped:
        return [], warnings
    if stripped.startswith("[") or stripped.startswith("{"):
        parsed = json.loads(stripped)
        if isinstance(parsed, dict):
            return list(parsed.get("posts", parsed.get("rows", []))), warnings
        if isinstance(parsed, list):
            return [r for r in parsed if isinstance(r, dict)], warnings
        return [], warnings

    reader = csv.DictReader(io.StringIO(stripped))
    rows: list[dict[str, Any]] = []
    warned_decimal_comma = False
    for raw_row in reader:
        row = dict(raw_row)
        extra = row.pop(None, None)
        if extra and not warned_decimal_comma:
            warnings.append(
                "El CSV parece usar comas decimales sin comillas: revisa las columnas numéricas."
            )
            warned_decimal_comma = True
        rows.append(row)
    return rows, warnings


def analyze_metrics_csv(
    raw_text: str,
    posts_history: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Analyze exported LinkedIn metrics (CSV or JSON) into repeat/drop/test actions."""
    rows, warnings = _parse_metrics_rows(raw_text)
    if not rows and posts_history:
        rows = list(posts_history)

    normalized: list[dict[str, Any]] = []
    for row in rows:
        impressions = _to_float(
            row.get("impressions", row.get("impresiones", row.get("views", 0)))
        )
        reactions = _to_float(row.get("reactions", row.get("reacciones", row.get("likes", 0))))
        comments = _to_float(row.get("comments", row.get("comentarios", 0)))
        reposts = _to_float(row.get("reposts", row.get("compartidos", 0)))
        eng_rate = row.get("engagement_rate", row.get("tasa_engagement"))
        if eng_rate is not None and str(eng_rate).strip() != "":
            er = _to_float(eng_rate)
            if er > 1.0:
                er = er / 100.0
        elif impressions > 0:
            er = (reactions + comments + reposts) / impressions
        else:
            er = 0.0

        normalized.append(
            {
                "title": str(row.get("title", row.get("post", row.get("hook", "Sin título")))).strip(),
                "pillar": str(row.get("pillar", row.get("pilar", "general"))).strip() or "general",
                "impressions": int(round(impressions)),
                "reactions": int(round(reactions)),
                "comments": int(round(comments)),
                "reposts": int(round(reposts)),
                "engagement_rate": round(er, 4),
            }
        )

    if not normalized:
        return {
            "total_posts": 0,
            "median_impressions": 0.0,
            "median_engagement_rate": 0.0,
            "top_posts": [],
            "repeat": [],
            "drop": [],
            "test": ["Publica y registra al menos 3 posts para detectar patrones."],
            "warnings": warnings,
        }

    med_imp = float(statistics.median(p["impressions"] for p in normalized))
    med_er = round(float(statistics.median(p["engagement_rate"] for p in normalized)), 4)

    top_posts = sorted(
        normalized,
        key=lambda p: (p["engagement_rate"], p["impressions"]),
        reverse=True,
    )[:3]

    by_pillar: dict[str, list[dict[str, Any]]] = {}
    for p in normalized:
        by_pillar.setdefault(p["pillar"], []).append(p)

    repeat: list[str] = []
    drop: list[str] = []
    for pillar, items in by_pillar.items():
        avg_er = sum(i["engagement_rate"] for i in items) / len(items)
        if avg_er >= med_er and avg_er > 0:
            repeat.append(f"Repetir pilar '{pillar}' (ER medio {avg_er:.2%}).")
        elif avg_er < med_er * 0.7:
            drop.append(f"Recortar o replantear pilar '{pillar}' (ER medio {avg_er:.2%}).")

    test = [
        "Probar un gancho de apertura con cifra verificable en los primeros 70 caracteres.",
        "Alternar formato entre caso práctico y criterio técnico en el siguiente ciclo.",
    ]

    return {
        "total_posts": len(normalized),
        "median_impressions": round(med_imp, 1),
        "median_engagement_rate": med_er,
        "top_posts": top_posts,
        "repeat": repeat[:5],
        "drop": drop[:5],
        "test": test,
        "warnings": warnings,
    }


def chunk_and_verify_transcript(
    text: str,
    quotes: list[str] | None = None,
    max_chunk_words: int = 180,
) -> dict[str, Any]:
    """Chunk SRT/VTT or plain-text transcripts and verify verbatim quote presence."""
    raw = (text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not raw:
        return {"ok": True, "chunks": [], "verified_quotes": []}

    lines = raw.split("\n")
    is_timed = any(SRT_TIME_RE.match(ln.strip()) or VTT_TIME_RE.match(ln.strip()) for ln in lines)

    chunks: list[dict[str, Any]] = []
    if is_timed:
        cur_stamp = "00:00:00"
        cur_words: list[str] = []
        for ln in lines:
            s = ln.strip()
            if not s or s.upper() == "WEBVTT" or s.isdigit():
                continue
            m_srt = SRT_TIME_RE.match(s)
            m_vtt = VTT_TIME_RE.match(s)
            if m_srt or m_vtt:
                stamp = (m_srt or m_vtt).group(1)
                if len(stamp) == 5:
                    stamp = f"00:{stamp}"
                if cur_words:
                    chunks.append(
                        {
                            "marker": f"[{cur_stamp}]",
                            "words": len(cur_words),
                            "text": " ".join(cur_words),
                        }
                    )
                    cur_words = []
                cur_stamp = stamp
                continue
            cur_words.extend(s.split())
            if len(cur_words) >= max_chunk_words:
                chunks.append(
                    {
                        "marker": f"[{cur_stamp}]",
                        "words": len(cur_words),
                        "text": " ".join(cur_words),
                    }
                )
                cur_words = []
        if cur_words:
            chunks.append(
                {
                    "marker": f"[{cur_stamp}]",
                    "words": len(cur_words),
                    "text": " ".join(cur_words),
                }
            )
    else:
        all_words = raw.split()
        section = 1
        for i in range(0, len(all_words), max(1, max_chunk_words)):
            slice_w = all_words[i : i + max_chunk_words]
            chunks.append(
                {
                    "marker": f"[\u00a7{section}]",
                    "words": len(slice_w),
                    "text": " ".join(slice_w),
                }
            )
            section += 1

    norm_source = re.sub(r"\s+", " ", " ".join(c["text"] for c in chunks)).lower()
    verified_quotes: list[dict[str, Any]] = []
    for q in quotes or []:
        qs = re.sub(r"\s+", " ", str(q).strip())
        found = bool(qs) and qs.lower() in norm_source
        marker = ""
        if found:
            for c in chunks:
                if qs.lower() in re.sub(r"\s+", " ", c["text"]).lower():
                    marker = c["marker"]
                    break
        verified_quotes.append(
            {
                "quote": qs,
                "verified": found,
                "marker": marker,
            }
        )

    return {
        "ok": True,
        "chunks": chunks,
        "verified_quotes": verified_quotes,
    }
