# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Writing-style fingerprint extraction and drift detection."""

from __future__ import annotations

import collections
import re
from typing import Any

WORD_RE = re.compile(r"[A-Za-z\u00C0-\u024F0-9']+")
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]",
    flags=re.UNICODE,
)

STOPWORDS: frozenset[str] = frozenset(
    {
        # Spanish
        "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del", "al",
        "a", "en", "por", "para", "con", "sin", "sobre", "entre", "que", "es", "son",
        "fue", "ser", "estar", "esta", "este", "estos", "estas", "ese", "esa", "eso",
        "y", "o", "u", "ni", "no", "si", "pero", "mas", "m\u00e1s", "muy", "ya", "como",
        "c\u00f3mo", "cuando", "donde", "su", "sus", "tu", "tus", "mi", "mis", "nos",
        "lo", "le", "les", "se", "me", "te", "ti", "yo", "hay", "todo", "toda", "todos",
        "tambien", "tambi\u00e9n", "porque", "solo", "s\u00f3lo", "hacer", "hace", "esto",
        "cada", "algo", "mucho", "poco", "desde", "hasta", "puede", "pueden", "tiene",
        # English
        "the", "and", "for", "that", "this", "with", "from", "your", "you", "are",
        "was", "were", "have", "has", "had", "not", "but", "all", "can", "will",
        "one", "our", "out", "about", "what", "when", "who", "how", "more", "just",
        "into", "than", "them", "they", "their", "then", "also", "been", "some",
        "would", "could", "should", "there", "very", "like",
    }
)

TU_MARKERS = re.compile(r"\b(?:t\u00fa|tu|te|ti|tuyo|tuya|puedes|tienes|haz|escr\u00edbeme|escribeme|cu\u00e9ntame|cuentame)\b", re.IGNORECASE)
USTED_MARKERS = re.compile(r"\b(?:usted|ustedes|su|sus|puede|tienen|haga|escr\u00edbame|escribame|cu\u00e9nteme|cuenteme)\b", re.IGNORECASE)
VOS_MARKERS = re.compile(r"\b(?:vos|pod\u00e9s|podes|ten\u00e9s|tenes|hac\u00e9|hacele|escribime|contame|mir\u00e1|sab\u00e9s)\b", re.IGNORECASE)
EN_MARKERS = re.compile(r"\b(?:the|and|with|your|you|that|this|from|have|are|for|not|but)\b", re.IGNORECASE)
ES_MARKERS = re.compile(r"\b(?:que|para|con|una|los|las|del|por|pero|como|este|esta|es|son|no)\b", re.IGNORECASE)


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return float(sorted_vals[0])
    pos = (len(sorted_vals) - 1) * pct
    low = int(pos)
    high = min(low + 1, len(sorted_vals) - 1)
    frac = pos - low
    return sorted_vals[low] + (sorted_vals[high] - sorted_vals[low]) * frac


def _detect_pronoun_style(text: str) -> str:
    en_count = len(EN_MARKERS.findall(text))
    es_count = len(ES_MARKERS.findall(text))
    if en_count > es_count * 1.4 and en_count >= 5:
        return "en"

    vos_count = len(VOS_MARKERS.findall(text))
    usted_count = len(USTED_MARKERS.findall(text))
    tu_count = len(TU_MARKERS.findall(text))

    if vos_count >= 2 and vos_count >= tu_count:
        return "vos"
    if usted_count >= 3 and usted_count > tu_count * 1.2:
        return "usted"
    return "tu"


def extract_fingerprint(texts: list[str]) -> dict[str, Any]:
    """Extract a statistical voice fingerprint from sample author texts."""
    non_empty = [str(t).strip() for t in texts if str(t).strip()]
    joined = "\n\n".join(non_empty)
    words = WORD_RE.findall(joined)
    word_count = len(words)

    if word_count < 80:
        raise ValueError(
            f"Se necesitan al menos 80 palabras para extraer la huella de voz (recibidas: {word_count}). "
            "Recomendado: >= 150 palabras."
        )

    sentence_lengths: list[float] = []
    paragraph_lengths: list[int] = []
    for sample in non_empty:
        paras = [p.strip() for p in re.split(r"\n\s*\n", sample) if p.strip()]
        for p in paras:
            paragraph_lengths.append(len(p))
        for raw_sent in SENTENCE_SPLIT_RE.split(sample):
            sw = len(WORD_RE.findall(raw_sent))
            if sw > 0:
                sentence_lengths.append(float(sw))

    sorted_s = sorted(sentence_lengths)
    median_s = round(_percentile(sorted_s, 0.5), 2)
    q1 = _percentile(sorted_s, 0.25)
    q3 = _percentile(sorted_s, 0.75)
    iqr_s = round(q3 - q1, 2)

    emoji_count = len(EMOJI_RE.findall(joined))
    question_count = joined.count("?")
    emojis_per_100w = round((emoji_count / word_count) * 100.0, 2)
    questions_per_100w = round((question_count / word_count) * 100.0, 2)
    avg_para = round(
        sum(paragraph_lengths) / len(paragraph_lengths), 1
    ) if paragraph_lengths else 0.0

    term_counts: collections.Counter[str] = collections.Counter()
    for w in words:
        lw = w.lower()
        if len(lw) >= 4 and lw not in STOPWORDS and not lw.isdigit():
            term_counts[lw] += 1
    top_terms = [term for term, _ in term_counts.most_common(12)]

    return {
        "word_count": word_count,
        "sentence_count": len(sentence_lengths),
        "median_sentence_words": median_s,
        "sentence_iqr": iqr_s,
        "pronoun_style": _detect_pronoun_style(joined),
        "emojis_per_100w": emojis_per_100w,
        "questions_per_100w": questions_per_100w,
        "avg_paragraph_chars": avg_para,
        "top_terms": top_terms,
    }


def _as_float(value: Any, default: float = 0.0) -> float:
    if value is None or isinstance(value, bool):
        return default
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if not text:
        return default
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return default


def compare_to_fingerprint(text: str, fingerprint: dict[str, Any]) -> list[str]:
    """Compare a draft against a stored author fingerprint and return drift warnings."""
    body = (text or "").strip()
    if not body or not isinstance(fingerprint, dict):
        return []

    warnings: list[str] = []
    words = WORD_RE.findall(body)
    word_count = len(words)
    if word_count < 20:
        return warnings

    base_pronoun = str(fingerprint.get("pronoun_style", "")).strip().lower()
    if base_pronoun in ("tu", "usted", "vos"):
        draft_pronoun = _detect_pronoun_style(body)
        if draft_pronoun in ("tu", "usted", "vos") and draft_pronoun != base_pronoun:
            warnings.append(
                f"Deriva de trato: tu huella usa '{base_pronoun}', pero este borrador suena a '{draft_pronoun}'."
            )

    base_emojis = _as_float(fingerprint.get("emojis_per_100w"), 0.0)
    draft_emojis = (len(EMOJI_RE.findall(body)) / word_count) * 100.0
    if draft_emojis > max(base_emojis * 2.5, base_emojis + 1.5) and len(EMOJI_RE.findall(body)) >= 2:
        warnings.append(
            f"Deriva de emojis: {draft_emojis:.1f}/100p frente a tu base de {base_emojis:.1f}/100p."
        )

    sent_lengths = [
        float(len(WORD_RE.findall(s)))
        for s in SENTENCE_SPLIT_RE.split(body)
        if WORD_RE.search(s)
    ]
    base_median = _as_float(fingerprint.get("median_sentence_words"), 0.0)
    if len(sent_lengths) >= 3 and base_median >= 4.0:
        draft_median = _percentile(sorted(sent_lengths), 0.5)
        diff = abs(draft_median - base_median)
        if diff >= max(6.0, base_median * 0.55):
            warnings.append(
                f"Deriva de longitud de frase: mediana {draft_median:.1f}p vs tu base {base_median:.1f}p."
            )

    return warnings
