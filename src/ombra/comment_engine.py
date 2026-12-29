"""Deterministic comment linter with stem-based Semantic Echo Meter."""

from __future__ import annotations

import re
from typing import Any

from .config import DEFAULT_CONFIG
from .humanizer import EM_DASH, EMOJI_RE, HASHTAG_TOKEN_RE, URL_RE, ZERO_WIDTH_RE

PLAYS: tuple[str, ...] = (
    "experiencia_directa",
    "matiz_tecnico",
    "dato_o_caso",
    "pregunta_especifica",
    "traduccion_a_terreno",
    "reconocimiento_puntual",
)

WORD_RE = re.compile(r"[A-Za-z\u00C0-\u024F0-9']+")
LIST_LINE_RE = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+", re.MULTILINE)

BANNED_OPENERS: tuple[str, ...] = (
    "excelente post",
    "gran aporte",
    "totalmente de acuerdo",
    "gracias por compartir",
    "muy buen post",
    "great post",
    "thanks for sharing",
    "couldn't agree more",
    "spot on",
    "well said",
    "love this",
    "100% agree",
    "this resonates",
)

GENERIC_CLOSING_QUESTIONS: tuple[str, ...] = (
    "\u00bfqu\u00e9 opinas?",
    "que opinas?",
    "\u00bfest\u00e1s de acuerdo?",
    "estas de acuerdo?",
    "thoughts?",
    "what do you think?",
    "agree?",
)

SALES_SPAM_RE = re.compile(
    r"(?:"
    r"\bescr\u00edbeme\s+al\s+dm\b"
    r"|\bescribeme\s+al\s+dm\b"
    r"|\bte\s+mando\s+mi\s+link\b"
    r"|\bagenda\s+una\s+llamada\b"
    r"|\bdm\s+me\b"
    r"|\bbook\s+a\s+call\b"
    r"|\bcheck\s+out\s+my\b"
    r")",
    re.IGNORECASE,
)

SINGULAR_VOICE_RE = re.compile(
    r"\b(?:yo|mi\s+proyecto|mi\s+experiencia|me\s+toc\u00f3|me\s+toco|me\s+di\s+cuenta|i\s+built|my\s+project)\b",
    re.IGNORECASE,
)

ECHO_STOPWORDS: frozenset[str] = frozenset(
    {
        "para", "como", "pero", "sobre", "entre", "desde", "hasta", "todo", "toda",
        "todos", "todas", "este", "esta", "estos", "estas", "aqui", "solo", "algo",
        "mucho", "poco", "cuando", "donde", "porque", "tiene", "tienen", "puede",
        "pueden", "hacer", "hace", "tambien", "tambi\u00e9n", "esta", "est\u00e1",
        "the", "and", "for", "that", "this", "with", "from", "your", "have", "what",
        "when", "about", "more", "just", "into", "than", "them", "they", "their",
        "will", "been", "some", "would", "could", "should", "very", "like",
    }
)


def _stem(word: str) -> str:
    w = word.lower().strip("'")
    if len(w) <= 4:
        return w
    for suffix in (
        "aciones", "iciones", "amiento", "imiento", "mente", "acion", "icion",
        "ando", "iendo", "ados", "idos", "amos", "emos", "imos", "ing", "tion",
        "ment", "ness", "ers", "ies", "ed", "es", "s",
    ):
        if w.endswith(suffix) and len(w) - len(suffix) >= 4:
            w = w[: -len(suffix)]
            break
    return w[:6]


def _content_stems(text: str) -> set[str]:
    tokens = WORD_RE.findall(text.lower())
    out: set[str] = set()
    for t in tokens:
        if len(t) < 4 or t in ECHO_STOPWORDS or t.isdigit():
            continue
        out.add(_stem(t))
    return out


def _compute_echo_ratio(comment: str, target_post: str) -> float | None:
    if not target_post or len(WORD_RE.findall(target_post)) < 15:
        return None
    c_stems = _content_stems(comment)
    t_stems = _content_stems(target_post)
    if not c_stems or not t_stems:
        return None
    overlap = c_stems & t_stems
    return round(len(overlap) / len(c_stems), 3)


def lint_comment(
    comment: str,
    target_post: str = "",
    voice_type: str = "personal",
    play: str | None = None,
    policy: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate a single LinkedIn comment for craft, hygiene, and semantic echo."""
    pol = dict(DEFAULT_CONFIG["policy"])
    if isinstance(policy, dict):
        pol.update(policy)

    raw = (comment or "").replace("\r\n", "\n").replace("\r", "\n")
    body = ZERO_WIDTH_RE.sub("", raw).strip()
    lower = body.lower()
    chars = len(body)
    words = len(WORD_RE.findall(body))
    ends_with_question = body.endswith("?")

    errors: list[str] = []
    warnings: list[str] = []

    if ZERO_WIDTH_RE.search(raw):
        errors.append("Se detectaron caracteres invisibles (zero-width).")
    if EM_DASH in body:
        errors.append("Se detecto raya tipografica (em-dash). Sustituyela por coma o punto.")
    if chars < 55:
        errors.append(f"Comentario demasiado corto ({chars} chars; minimo 55).")
    if chars > 420:
        errors.append(f"Comentario demasiado largo ({chars} chars; maximo 420).")
    if LIST_LINE_RE.search(body):
        errors.append("No uses listas con vinetas ni numeradas en comentarios.")

    for phrase in BANNED_OPENERS:
        if phrase in lower:
            errors.append(f"Apertura vacia o slop detectada: '{phrase}'.")
            break

    if URL_RE.search(body):
        errors.append("No incluyas enlaces salientes en comentarios.")
    if HASHTAG_TOKEN_RE.search(body):
        errors.append("No incluyas hashtags en comentarios.")
    if SALES_SPAM_RE.search(body):
        errors.append("Tono de venta directa / spam detectado en el comentario.")

    max_emojis = int(pol.get("max_emojis_comment", 1))
    emoji_count = len(EMOJI_RE.findall(raw))
    if emoji_count > max_emojis:
        errors.append(f"Demasiados emojis ({emoji_count}; maximo {max_emojis}).")

    if body.count("?") > 1:
        errors.append("Maximo una pregunta (?) por comentario.")

    for q in GENERIC_CLOSING_QUESTIONS:
        if lower.endswith(q):
            errors.append(f"Pregunta de cierre generica detectada: '{q}'.")
            break

    if voice_type == "company" and SINGULAR_VOICE_RE.search(body):
        warnings.append(
            "Voz de empresa usando primera persona singular ('yo'/'mi proyecto'). Ajusta a plural de equipo."
        )

    if play is not None and play not in PLAYS:
        warnings.append(f"Jugada desconocida '{play}'. Validas: {', '.join(PLAYS)}.")

    echo_ratio = _compute_echo_ratio(body, target_post)
    if echo_ratio is not None:
        if echo_ratio >= 0.62:
            errors.append(
                f"Eco semantico muy alto ({echo_ratio:.2f} >= 0.62): estas parafraseando el post en lugar de aportar."
            )
        elif echo_ratio < 0.06:
            warnings.append(
                f"Eco semantico muy bajo ({echo_ratio:.2f} < 0.06): el comentario parece desconectado del post."
            )

    score = max(0, min(100, 100 - len(errors) * 20 - len(warnings) * 8))
    return {
        "ok": len(errors) == 0,
        "score": score,
        "chars": chars,
        "words": words,
        "ends_with_question": ends_with_question,
        "echo_ratio": echo_ratio,
        "play": play,
        "errors": errors,
        "warnings": warnings,
    }


def lint_comment_batch(
    items: list[dict[str, Any]],
    policy: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Lint a batch of comments and enforce the maximum question ratio."""
    pol = dict(DEFAULT_CONFIG["policy"])
    if isinstance(policy, dict):
        pol.update(policy)

    max_q_ratio = float(pol.get("max_comment_question_ratio", 0.4))
    results: list[dict[str, Any]] = []
    passed = 0
    question_count = 0

    for item in items:
        res = lint_comment(
            comment=str(item.get("comment", item.get("text", ""))),
            target_post=str(item.get("target_post", "")),
            voice_type=str(item.get("voice_type", "personal")),
            play=item.get("play"),
            policy=pol,
        )
        results.append(res)
        if res["ok"]:
            passed += 1
        if res["ends_with_question"]:
            question_count += 1

    total = len(items)
    q_ratio = round(question_count / total, 3) if total else 0.0
    batch_errors: list[str] = []
    if total >= 3 and q_ratio > max_q_ratio:
        batch_errors.append(
            f"Demasiados comentarios cerrando con pregunta ({question_count}/{total} = {q_ratio:.0%}; maximo {max_q_ratio:.0%})."
        )

    return {
        "ok": passed == total and not batch_errors,
        "passed": passed,
        "total": total,
        "question_ratio": q_ratio,
        "max_question_ratio": max_q_ratio,
        "batch_errors": batch_errors,
        "results": results,
    }
