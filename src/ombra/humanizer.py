# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Deterministic quality and hygiene evaluator for LinkedIn posts."""

from __future__ import annotations

import re
from typing import Any

from .config import DEFAULT_CONFIG
from .fingerprint import compare_to_fingerprint
from .text_utils import strip_accents

ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\ufeff\u2060]")
EM_DASH = "\u2014"
DASH_CHARS: tuple[str, ...] = ("\u2012", "\u2013", "\u2014", "\u2015")
DOUBLE_HYPHEN_RE = re.compile(r"\s--\s")
RAW_BOLD_RE = re.compile(r"\*\*[^*\n]+\*\*")
URL_RE = re.compile(r"(?:https?://\S+|www\.\S+)", re.IGNORECASE)
HASHTAG_TOKEN_RE = re.compile(r"(?<!\w)#([A-Za-z0-9_\u00C0-\u024F]+)")
GLUED_HASHTAG_RE = re.compile(
    r"(?:\w#[A-Za-z0-9_\u00C0-\u024F]+|#[A-Za-z0-9_\u00C0-\u024F]+[\u00a1\u00bf!?][A-Za-z\u00C0-\u024F]+)"
)
MISSING_MARKER_RE = re.compile(r"\[FALTA_EVIDENCIA:\s*[^\]]*\]", re.IGNORECASE)
NUMERIC_CLAIM_RE = re.compile(
    r"(?:"
    r"\b\d+(?:[.,]\d+)?\s*%"
    r"|\$\s*\d+(?:[.,]\d+)?(?:\s*[kKmM]\b)?"
    r"|\b\d+(?:[.,]\d+)?\s*(?:USD|EUR|[kKmM]|x)\b"
    r"|\b\d+(?:[.,]\d+)?\s*(?:clientes?|leads?|proyectos?|horas?|d[ií]as?|semanas?|meses|a[ñn]os?|puntos?|veces)\b"
    r")",
    re.IGNORECASE,
)
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]",
    flags=re.UNICODE,
)
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
WORD_RE = re.compile(r"[A-Za-z0-9\u00C0-\u024F']+")

_SUFFIX_RE = (
    r"(?:ar|er|ir|s|es|a|as|o|os|e|mente|ando|iendo|ado|ada|ados|adas|"
    r"amiento|imiento|acion|aciones|icion|iciones)?"
)

SIGNAL_WEIGHTS: dict[str, float] = {
    "huellas_ia": 0.12,
    "lexico_slop": 0.13,
    "ritmo": 0.10,
    "evidencia": 0.20,
    "pliegue_movil": 0.25,
    "higiene_alcance": 0.20,
}

SIGNAL_VALUE: dict[str, int] = {
    "verde": 100,
    "amarillo": 55,
    "rojo": 25,
}

SLOP_PHRASES_ES: tuple[str, ...] = (
    "sinergia",
    "en el mundo actual",
    "hoy m\u00e1s que nunca",
    "hoy mas que nunca",
    "cabe destacar",
    "sin lugar a dudas",
    "potenciar",
    "disruptivo",
    "disruptiva",
    "valor a\u00f1adido",
    "valor anadido",
    "cambiar las reglas del juego",
    "cambia las reglas del juego",
    "en definitiva",
    "ecosistema integral",
    "paradigma",
    "crucial destacar",
    "no se trata solo de",
    "a d\u00eda de hoy",
    "en la era digital",
)

SLOP_PHRASES_EN: tuple[str, ...] = (
    "delve into",
    "in today's fast-paced",
    "game-changer",
    "game changer",
    "testament to",
    "leverage",
    "unlock the power",
    "ever-evolving landscape",
    "foster innovation",
    "seamlessly",
    "cutting-edge",
    "elevate your",
    "at the end of the day",
    "needless to say",
)

ENGAGEMENT_BAIT_RE = re.compile(
    r"(?:"
    r"comenta\s+[\"\u201c'][^\"\u201d'\n]{1,24}[\"\u201d']"
    r"|dale\s+like\s+si"
    r"|s\u00edgueme\s+para\s+m\u00e1s"
    r"|sigueme\s+para\s+mas"
    r"|repostea\s+si"
    r"|comment\s+[\"\u201c'][^\"\u201d'\n]{1,24}[\"\u201d']"
    r"|follow\s+me\s+for\s+more"
    r"|like\s+if\s+you\s+agree"
    r")",
    re.IGNORECASE,
)

GENERIC_OPENING_PATTERNS: tuple[str, ...] = (
    "todos dicen",
    "la inteligencia artificial est\u00e1 transformando",
    "la inteligencia artificial esta transformando",
    "have you ever wondered",
    "en la era de la ia",
    "in the age of ai",
    "nadie te habla de",
    "alguna vez te has preguntado",
)

FLAT_OPENING_PATTERNS: tuple[str, ...] = (
    "hoy termin\u00e9",
    "hoy termine",
    "over the past year",
    "me complace compartir",
    "quiero compartirles",
    "en este post",
    "hoy les quiero hablar",
)

NUMBERED_ITEM_RE = re.compile(r"^\s*\d+\.\s+\S", re.MULTILINE)
TENSION_SCENE_RE = re.compile(
    r"\b(?:"
    r"ayer|la\s+semana\s+pasada|fall[o\u00f3]|error|se\s+rompi[o\u00f3]|perdimos|"
    r"me\s+equivoqu[e\u00e9]|el\s+problema\s+no\s+era|choque|discusi[o\u00f3]n|"
    r"revis[e\u00e9]|con\s+un\s+cliente|en\s+producci[o\u00f3]n|me\s+cost[o\u00f3]|"
    r"yesterday|last\s+week|broke|failed|lost|mistake|caught|the\s+real\s+problem|"
    r"cost\s+us|confession|pushed\s+back"
    r")\b",
    re.IGNORECASE,
)

HOOK_ANCHOR_RE = re.compile(
    r"(?:"
    r"\b(?:yo|mi|mis|nuestro|nuestra|ayer|hoy|hace|cuando|constru\u00ed|construi|"
    r"prob\u00e9|probe|aprend\u00ed|aprendi|err\u00e9|erre|med\u00ed|medi|"
    r"i|my|we|yesterday|last week|built|shipped|tested|learned)\b"
    r"|\d+"
    r")",
    re.IGNORECASE,
)

CLOSING_TRIGGER_RE = re.compile(
    r"(?:\?\s*$"
    r"|\b(?:cu\u00e9ntame|cuentame|dime|escr\u00edbeme|escribeme|comparte|"
    r"c\u00f3mo\s+lo\s+hacen|como\s+lo\s+hacen|tell\s+me|share|drop\s+your|how\s+do\s+you)\b)",
    re.IGNORECASE,
)


def clean_text(text: str) -> dict[str, Any]:
    """Strip zero-width characters, normalize line endings, and count Unicode dash chars."""
    raw = text or ""
    normalized = raw.replace("\r\n", "\n").replace("\r", "\n")
    zero_width_matches = ZERO_WIDTH_RE.findall(normalized)
    dash_count = 0
    dash_chars_found: list[str] = []
    for ch in normalized:
        if ch in DASH_CHARS:
            dash_count += 1
            code = f"U+{ord(ch):04X}"
            if code not in dash_chars_found:
                dash_chars_found.append(code)
    cleaned = ZERO_WIDTH_RE.sub("", normalized)
    return {
        "cleaned": cleaned,
        "removed_zero_width": len(zero_width_matches),
        "em_dashes_found": dash_count,
        "dash_chars_found": dash_chars_found,
    }


def _make_signal(label: str, errors: list[str], warnings: list[str]) -> dict[str, Any]:
    if errors:
        status = "rojo"
    elif warnings:
        status = "amarillo"
    else:
        status = "verde"
    return {
        "status": status,
        "label": label,
        "findings": list(errors) + list(warnings),
    }


def _resolve_policy(config: dict[str, Any] | None) -> dict[str, Any]:
    base = dict(DEFAULT_CONFIG["policy"])
    if not config:
        return base
    override = config.get("policy", config)
    if isinstance(override, dict):
        base.update(override)
    return base


def _normalize_for_match(text: str) -> str:
    norm = strip_accents(text).lower()
    norm = re.sub(r"(\d),(\d)", r"\1.\2", norm)
    return re.sub(r"\s+", " ", norm).strip()


def _stem_pattern(token: str) -> str:
    if len(token) < 4:
        return re.escape(token)
    if token.endswith(("ar", "er", "ir")) and len(token) >= 5:
        stem = token[:-2]
        return re.escape(stem) + _SUFFIX_RE
    if token[-1] in "aeiou" and len(token) >= 4:
        stem = token[:-1]
        if len(stem) >= 3:
            return re.escape(stem) + _SUFFIX_RE
    return re.escape(token) + _SUFFIX_RE


def _phrase_present(phrase: str, lower_text: str) -> bool:
    p_norm = strip_accents(phrase).strip().lower()
    if not p_norm:
        return False
    t_norm = strip_accents(lower_text).lower()
    tokens = p_norm.split()
    if len(tokens) == 1:
        tok = tokens[0]
        if len(tok) <= 3:
            pattern = r"(?<!\w)" + re.escape(tok) + r"(?!\w)"
        else:
            pattern = r"(?<!\w)" + _stem_pattern(tok) + r"(?!\w)"
    else:
        escaped_parts = [re.escape(tok) for tok in tokens[:-1]]
        last_tok = tokens[-1]
        if len(last_tok) <= 3:
            escaped_parts.append(re.escape(last_tok))
        else:
            escaped_parts.append(_stem_pattern(last_tok))
        pattern = r"(?<!\w)" + r"\s+".join(escaped_parts) + r"(?!\w)"
    return bool(re.search(pattern, t_norm, re.IGNORECASE))


def _sentence_spread(lengths: list[int]) -> float:
    if len(lengths) < 2:
        return 0.0
    mean = sum(lengths) / len(lengths)
    variance = sum((x - mean) ** 2 for x in lengths) / len(lengths)
    return variance ** 0.5


def evaluate_post(
    text: str,
    config: dict[str, Any] | None = None,
    proofs_text: str = "",
    fingerprint: dict[str, Any] | None = None,
    allow_missing_evidence: bool = False,
    strict: bool = False,
    has_motion_asset: bool | None = None,
) -> dict[str, Any]:
    """Evaluate a LinkedIn draft against the 6 canonical deterministic quality signals."""
    policy = _resolve_policy(config)
    cleaned_info = clean_text(text)
    raw = (text or "").replace("\r\n", "\n").replace("\r", "\n")
    body = cleaned_info["cleaned"].strip()
    lower_body = body.lower()

    chars = len(body)
    words_list = WORD_RE.findall(body)
    words = len(words_list)
    fold_chars = int(policy.get("fold_chars", 210))
    fold_preview = body[:fold_chars]

    errors: list[str] = []
    warnings: list[str] = []
    notes: list[str] = []
    missing_markers = MISSING_MARKER_RE.findall(body)

    # 1. huellas_ia
    s1_err: list[str] = []
    s1_warn: list[str] = []
    if cleaned_info["removed_zero_width"] > 0:
        s1_err.append(
            f"Se detectaron {cleaned_info['removed_zero_width']} caracteres invisibles (zero-width)."
        )
    if cleaned_info["em_dashes_found"] > 0:
        codes = ", ".join(cleaned_info["dash_chars_found"])
        s1_err.append(
            f"Se detectaron {cleaned_info['em_dashes_found']} rayas tipográficas ({codes}). "
            "Reescribe con coma, punto o dos puntos."
        )
    if DOUBLE_HYPHEN_RE.search(body):
        s1_err.append("Se detectó doble guion (' -- ') como sustituto de raya.")
    if not bool(policy.get("allow_markdown", False)) and RAW_BOLD_RE.search(body):
        s1_err.append(
            "LinkedIn no interpreta Markdown: pega el texto sin asteriscos (**texto**)."
        )

    # 2. lexico_slop
    s2_err: list[str] = []
    s2_warn: list[str] = []
    allowed_jargon = {
        str(x).strip().lower()
        for x in policy.get("allowed_jargon", [])
        if str(x).strip()
    }
    custom_banned = [
        str(x).strip()
        for x in policy.get("custom_banned_phrases", [])
        if str(x).strip()
    ]

    slop_hits: list[str] = []
    for phrase in SLOP_PHRASES_ES + SLOP_PHRASES_EN:
        if phrase.lower() in allowed_jargon:
            continue
        if _phrase_present(phrase, lower_body):
            slop_hits.append(phrase)
    for phrase in custom_banned:
        if _phrase_present(phrase, lower_body):
            slop_hits.append(phrase)

    if slop_hits:
        unique_hits = list(dict.fromkeys(slop_hits))
        s2_err.append("Léxico IA / cliché detectado: " + ", ".join(unique_hits[:6]) + ".")

    bait_match = ENGAGEMENT_BAIT_RE.search(body)
    if bait_match:
        s2_err.append(f"Gancho engagement-bait detectado: '{bait_match.group(0)}'.")

    # 3. ritmo
    s3_err: list[str] = []
    s3_warn: list[str] = []
    raw_sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(body) if WORD_RE.search(s)]
    sent_lengths = [len(WORD_RE.findall(s)) for s in raw_sentences]
    if len(sent_lengths) >= 5:
        spread = _sentence_spread(sent_lengths)
        if spread < 2.2:
            s3_warn.append(
                f"Ritmo monótono de frases (desviación {spread:.1f} palabras). "
                "Alterna frases cortas y largas."
            )

    blocks = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    lines = [ln.strip() for ln in body.split("\n") if ln.strip()]
    consecutive_short = 0
    max_consecutive_short = 0
    for ln in lines:
        if len(ln) <= 70:
            consecutive_short += 1
            max_consecutive_short = max(max_consecutive_short, consecutive_short)
        else:
            consecutive_short = 0
    if max_consecutive_short >= 6:
        s3_err.append(
            f"Efecto broetry: {max_consecutive_short} líneas cortas consecutivas (máximo 70 chars)."
        )
    elif max_consecutive_short >= 4:
        s3_warn.append(
            f"Ritmo fragmentado: {max_consecutive_short} líneas cortas seguidas."
        )

    numbered_items = NUMBERED_ITEM_RE.findall(body)
    if len(numbered_items) >= 3 and not TENSION_SCENE_RE.search(body):
        s3_warn.append(
            "Estructura de manual 1-2-3: suena a clase corporativa. Cuenta la escena o el choque real antes de listar puntos."
        )

    if fingerprint:
        for drift in compare_to_fingerprint(body, fingerprint):
            s3_warn.append(drift)

    # 4. evidencia
    s4_err: list[str] = []
    s4_warn: list[str] = []
    has_blocked_topic = False
    if missing_markers:
        msg = f"Hay {len(missing_markers)} marcador(es) [FALTA_EVIDENCIA: ...] sin resolver."
        if allow_missing_evidence:
            s4_warn.append(msg)
        else:
            s4_err.append(msg)

    blocked_topics = [
        str(t).strip() for t in policy.get("blocked_topics", []) if str(t).strip()
    ]
    blocked_hits = [t for t in blocked_topics if _phrase_present(t, lower_body)]
    if blocked_hits:
        has_blocked_topic = True
        s4_err.append(
            "FAIL_BLOCKED_TOPIC: se encontró tema confidencial/bloqueado: "
            + ", ".join(blocked_hits)
            + "."
        )

    numeric_claims = NUMERIC_CLAIM_RE.findall(body)
    if numeric_claims:
        proofs_norm = _normalize_for_match(proofs_text or "")
        unmatched = [
            claim.strip()
            for claim in numeric_claims
            if not proofs_norm or _normalize_for_match(claim) not in proofs_norm
        ]
        if unmatched and not proofs_norm:
            s4_warn.append(
                f"Hay {len(unmatched)} cifra(s) dura(s) ({', '.join(unmatched[:3])}) "
                "sin archivo de pruebas asociado."
            )
        elif unmatched:
            s4_warn.append(
                f"Cifra(s) sin coincidencia directa en pruebas: {', '.join(unmatched[:3])}."
            )

    # 5. pliegue_movil
    s5_err: list[str] = []
    s5_warn: list[str] = []
    fold_lower = fold_preview.lower()
    for opening in GENERIC_OPENING_PATTERNS:
        if opening in fold_lower:
            s5_err.append(f"Apertura genérica de ensayo en el pliegue móvil: '{opening}'.")
            break
    opening_140 = body[:140].lower()
    for flat_open in FLAT_OPENING_PATTERNS:
        if flat_open in opening_140:
            s5_warn.append(
                "Arranque tibio de anuncio: abre con un choque, una escena concreta o una confesión directa que frene el scroll."
            )
            break
    if body and not HOOK_ANCHOR_RE.search(fold_preview):
        s5_warn.append(
            "El pliegue móvil no muestra ancla concreta en primera persona, escena o cifra."
        )

    max_para_chars = int(policy.get("max_paragraph_chars", 320))
    long_paras = [idx + 1 for idx, p in enumerate(blocks) if len(p) > max_para_chars]
    if long_paras:
        s5_err.append(
            f"Párrafo(s) exceden {max_para_chars} caracteres: {long_paras}."
        )

    min_chars = int(policy.get("min_post_chars", 280))
    if len(blocks) < 3 and chars >= min_chars:
        notes.append(
            f"El post tiene {len(blocks)} bloque(s); considera dividirlo en al menos 3 para mejor legibilidad móvil."
        )

    # 6. higiene_alcance
    s6_err: list[str] = []
    s6_warn: list[str] = []
    max_chars = int(policy.get("max_post_chars", 2800))
    if chars < min_chars:
        notes.append(f"Post corto ({chars} caracteres; referencia estándar: {min_chars}).")
    if chars > max_chars:
        s6_err.append(f"Post demasiado largo ({chars} caracteres; máximo {max_chars}).")

    allow_links = bool(policy.get("allow_outbound_links_in_body", False))
    urls = URL_RE.findall(body)
    if urls and not allow_links:
        s6_err.append(
            f"Enlace saliente en el cuerpo del post ({urls[0]}). Muévelo al primer comentario."
        )

    glued_tags = GLUED_HASHTAG_RE.findall(body)
    if glued_tags:
        s6_err.append(f"Hashtag mal formateado o pegado al texto: {glued_tags[0]}.")

    max_hashtags = int(policy.get("max_hashtags", 0))
    hashtags = HASHTAG_TOKEN_RE.findall(body)
    if len(hashtags) > max_hashtags:
        s6_err.append(
            f"Demasiados hashtags ({len(hashtags)}; máximo permitido {max_hashtags})."
        )

    max_emojis = int(policy.get("max_emojis_post", 2))
    emoji_count = len(EMOJI_RE.findall(raw))
    if emoji_count > max_emojis:
        s6_warn.append(
            f"Exceso de emojis ({emoji_count}; máximo recomendado {max_emojis})."
        )

    if bool(policy.get("require_closing_trigger", True)) and blocks:
        last_para = EMOJI_RE.sub("", blocks[-1]).strip()
        if last_para and not CLOSING_TRIGGER_RE.search(last_para):
            s6_warn.append(
                "El cierre no incluye pregunta concreta ni invitación clara a conversar."
            )

    if has_motion_asset is False and bool(policy.get("require_visual_motion", True)):
        notes.append(
            "Retención visual: este borrador aún no tiene pieza animada asociada. "
            "Genera una con 'python run.py build-visual' (line_finding, bar_mass, ring_gauge o step_sequence)."
        )

    signals = {
        "huellas_ia": _make_signal("Huellas IA y formato", s1_err, s1_warn),
        "lexico_slop": _make_signal("Léxico slop y bait", s2_err, s2_warn),
        "ritmo": _make_signal("Ritmo y voz", s3_err, s3_warn),
        "evidencia": _make_signal("Evidencia y bloqueos", s4_err, s4_warn),
        "pliegue_movil": _make_signal("Pliegue móvil", s5_err, s5_warn),
        "higiene_alcance": _make_signal("Higiene de alcance", s6_err, s6_warn),
    }

    for sig in (s1_err, s2_err, s3_err, s4_err, s5_err, s6_err):
        errors.extend(sig)
    for sig in (s1_warn, s2_warn, s3_warn, s4_warn, s5_warn, s6_warn):
        warnings.extend(sig)

    red_signals = sum(1 for s in signals.values() if s["status"] == "rojo")
    score = round(
        sum(SIGNAL_WEIGHTS[k] * SIGNAL_VALUE[signals[k]["status"]] for k in SIGNAL_WEIGHTS)
    )
    if red_signals == 1:
        score = min(score, 79)
    elif red_signals >= 2:
        score = min(score, 59)
    if has_blocked_topic:
        score = min(score, 39)

    core_warnings = any(
        signals[k]["status"] == "amarillo"
        for k in ("evidencia", "pliegue_movil", "higiene_alcance")
    )
    if has_blocked_topic or red_signals >= 2 or score < 60:
        verdict = "rehacer"
    elif red_signals >= 1 or core_warnings or score < 85:
        verdict = "revisar"
    else:
        verdict = "pasa"

    ok = (verdict == "pasa") if strict else (red_signals == 0 and not has_blocked_topic)

    return {
        "ok": ok,
        "score": score,
        "verdict": verdict,
        "red_signals": red_signals,
        "chars": chars,
        "words": words,
        "fold_preview": fold_preview,
        "signals": signals,
        "errors": errors,
        "warnings": warnings,
        "notes": notes,
        "missing_markers": missing_markers,
    }
