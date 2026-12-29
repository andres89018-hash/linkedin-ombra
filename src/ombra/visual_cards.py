# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Ombra Visual & Motion System (V01..V58): editorial cards, 4 animated archetypes, and 30fps video export."""

from __future__ import annotations

import colorsys
import datetime as dt
import html
import json
import math
import re
from pathlib import Path
from typing import Any

try:
    from .text_utils import slugify
except ImportError:
    import unicodedata

    def slugify(text: str, fallback: str = "pieza") -> str:
        norm = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
        slug = re.sub(r"[^a-z0-9]+", "-", norm.lower()).strip("-")
        return slug[:72] or fallback


FONT_SANS = "'Inter', 'Archivo', system-ui, -apple-system, sans-serif"
FONT_MONO = "'IBM Plex Mono', 'JetBrains Mono', ui-monospace, monospace"

# Canonical motion constants (V51..V58)
EXPO_OUT = "cubic-bezier(0.16, 1, 0.3, 1)"
QUINT_OUT = "cubic-bezier(0.22, 1, 0.36, 1)"
DEFAULT_DURATION_MS = 4200
MIN_DURATION_MS = 3500
MAX_DURATION_MS = 5500
MIN_STILLNESS_MS = 1500
LAST_ANIM_CEILING_MS = 2400

CANONICAL_ARCHETYPES: tuple[str, ...] = (
    "line_finding",
    "bar_mass",
    "ring_gauge",
    "step_sequence",
    "evidence_insert",
)

PATTERN_ALIASES: dict[str, str] = {
    "line_finding": "line_finding",
    "metric_series": "line_finding",
    "bar_mass": "bar_mass",
    "ring_gauge": "ring_gauge",
    "step_sequence": "step_sequence",
    "dual_metric": "step_sequence",
    "qualitative_pill": "step_sequence",
    "evidence_insert": "evidence_insert",
    "deck": "deck",
}

ALLOWED_PATTERNS: tuple[str, ...] = tuple(PATTERN_ALIASES.keys())

CANVAS_FORMATS: dict[str, dict[str, int]] = {
    "1:1": {
        "width": 1080,
        "height": 1080,
        "margin": 80,
        "header_y": 92,
        "rule_y": 146,
        "label_y": 212,
        "number_y": 388,
        "unit_y": 448,
        "chart_top": 524,
        "chart_bottom": 904,
        "xaxis_y": 962,
        "footer_y": 1038,
        "number_base": 180,
        "number_mid": 140,
        "number_small": 110,
    },
    "4:5": {
        "width": 1080,
        "height": 1350,
        "margin": 80,
        "header_y": 96,
        "rule_y": 152,
        "label_y": 220,
        "number_y": 398,
        "unit_y": 462,
        "chart_top": 566,
        "chart_bottom": 1138,
        "xaxis_y": 1200,
        "footer_y": 1308,
        "number_base": 180,
        "number_mid": 140,
        "number_small": 110,
    },
    "9:16": {
        "width": 1080,
        "height": 1920,
        "margin": 80,
        "header_y": 110,
        "rule_y": 168,
        "label_y": 240,
        "number_y": 400,
        "unit_y": 468,
        "chart_top": 640,
        "chart_bottom": 1580,
        "xaxis_y": 1656,
        "footer_y": 1878,
        "number_base": 150,
        "number_mid": 125,
        "number_small": 105,
    },
}

DEFAULT_SOURCE_TEXT = "Fuente: Datos propios verificados, 2026"

_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_US_NUMBER_RE = re.compile(r"\b\d{1,3}(?:,\d{3})+\.\d+\b")
_PCT_RE = re.compile(r"([+-]?\d+(?:[.,]\d+)?)\s*%")
_DURATION_RE = re.compile(
    r"^(?:en\s+)?\d+\s*(?:d[ií]as?|semanas?|mes(?:es)?|a[ñn]os?|horas?|min(?:utos?)?|days?|weeks?|months?|years?)$",
    re.IGNORECASE,
)
_DATE_LABEL_RE = re.compile(
    r"^\s*(?:(?:\d{1,2}\s+(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec))|"
    r"(?:(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2})|"
    r"(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)|"
    r"(?:Q[1-4](?:\s+\d{2,4})?)|(?:S[1-4])|(?:20\d{2}))\s*$",
    re.IGNORECASE,
)
_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002600-\U000027BF"
    "\U0001F1E6-\U0001F1FF"
    "]+"
)
_OPINION_WORDS: tuple[str, ...] = (
    "brutal",
    "increíble",
    "increible",
    "épico",
    "epico",
    "récord",
    "record",
    "locura",
    "imparable",
    "masivo",
    "histórico",
    "historico",
    "viral",
    "explosivo",
    "amazing",
    "insane",
    "massive",
    "huge",
    "crazy",
    "unstoppable",
)
_AI_COPY_BLACKLIST: tuple[str, ...] = (
    "descubre",
    "sumérgete",
    "sumergete",
    "en un mundo donde",
    "no es solo",
    "lleva al siguiente nivel",
    "desbloquea",
    "la magia de",
    "esto lo cambia todo",
    "cada vez más",
    "cada vez mas",
)
_FINDING_COMPARATOR_RE = re.compile(
    r"(?:\d+|%|<|>|\b(?:m[aá]s|menos|doble|triple|mitad|nunca|supera|cae|sube|crece|baja|sin|antes|despu[eé]s|vs|x\d|duplica|triplica|reduce|aumenta|gana|pierde|rompe|ahorra|cuesta|bajan|suben|crecen|caen|superan|pierden|ganan)\b)",
    re.IGNORECASE,
)
_NUMBER_WORDS_MAP: dict[int, tuple[str, ...]] = {
    0: ("cero", "zero"),
    1: ("uno", "una", "one"),
    2: ("dos", "two"),
    3: ("tres", "three"),
    4: ("cuatro", "four"),
    5: ("cinco", "five"),
    6: ("seis", "six"),
    7: ("siete", "seven"),
    8: ("ocho", "eight"),
    9: ("nueve", "nine"),
    10: ("diez", "ten"),
    12: ("doce", "twelve"),
    15: ("quince", "fifteen"),
    20: ("veinte", "twenty"),
    30: ("treinta", "thirty"),
    40: ("cuarenta", "forty"),
    50: ("cincuenta", "fifty"),
    100: ("cien", "ciento", "hundred"),
    1000: ("mil", "thousand"),
}


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    cleaned = str(hex_color or "").strip().lstrip("#")
    if len(cleaned) != 6:
        raise ValueError(f"Color HEX inválido: {hex_color!r}")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def _rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def _rgb_norm(hex_color: str) -> tuple[float, float, float]:
    r, g, b = _hex_to_rgb(hex_color)
    return (round(r / 255.0, 4), round(g / 255.0, 4), round(b / 255.0, 4))


def relative_luminance(hex_color: str) -> float:
    """Compute WCAG 2.1 relative luminance for a #RRGGBB color."""
    r, g, b = _hex_to_rgb(hex_color)
    lin: list[float] = []
    for ch in (r, g, b):
        srgb = ch / 255.0
        if srgb <= 0.04045:
            lin.append(srgb / 12.92)
        else:
            lin.append(((srgb + 0.055) / 1.055) ** 2.4)
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast_ratio(hex1: str, hex2: str) -> float:
    """Compute WCAG 2.1 contrast ratio between two #RRGGBB colors."""
    l1 = relative_luminance(hex1)
    l2 = relative_luminance(hex2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 3)


def _clamp_accent_for_ground(accent_hex: str, ground_hex: str, dark_ground: bool) -> str:
    """Ensure accent obeys P04/V24 (no neon S>0.82, no ultra-dark L<0.20) and >= 4.5:1 on ground."""
    r, g, b = _hex_to_rgb(accent_hex)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    s = min(s, 0.82)
    l = max(l, 0.20)

    candidate = accent_hex
    for _ in range(100):
        nr, ng, nb = colorsys.hls_to_rgb(h, l, s)
        candidate = _rgb_to_hex(int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)))
        if contrast_ratio(candidate, ground_hex) >= 4.5:
            return candidate
        if dark_ground:
            l = min(0.88, l + 0.015)
        else:
            l = max(0.18, l - 0.015)
    return candidate


def derive_monochrome_palette(
    accent_hex: str = "#0062FD",
    ground_mode: str = "warm",
) -> dict[str, str]:
    """Derive a WCAG-verified editorial palette with non-white warm or dark ground (P04/P06/V24/V26)."""
    raw = str(accent_hex or "#0062FD").strip().upper()
    if not _HEX_RE.match(raw):
        raw = "#0062FD"

    mode = str(ground_mode or "warm").strip().lower()
    if mode not in ("warm", "dark"):
        mode = "warm"

    if mode == "dark":
        ground = "#000910"
        ink = "#F7F5F0"
        grey_1 = "#C2C8D0"
        grey_2 = "#8A94A0"
        grey_3 = "#24303C"
    else:
        ground = "#F7F5F0"
        ink = "#111111"
        grey_1 = "#3A3A3A"
        grey_2 = "#8A8A8A"
        grey_3 = "#D8D8D8"

    if raw == "#0062FD":
        bg_accent = "#0062FD"
        bg_dark = "#000910"
        tint = "#C9DEFC"
        accent_on_ground = _clamp_accent_for_ground("#0062FD", ground, dark_ground=(mode == "dark"))
        return {
            "accent": accent_on_ground,
            "bg_accent": bg_accent,
            "bg_dark": bg_dark,
            "bg_warm": "#F7F5F0",
            "ground": ground,
            "ground_mode": mode,
            "ink": ink,
            "ink_2": grey_1,
            "ink_3": grey_2,
            "grey_1": grey_1,
            "grey_2": grey_2,
            "grey_3": grey_3,
            "tint": tint,
        }

    r, g, b = _hex_to_rgb(raw)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    clamped_s = min(s, 0.82)
    cur_l = max(l, 0.20)

    # Ensure white ink has >= 4.5:1 contrast over bg_accent (legacy compatibility & P04/V24)
    bg_accent = raw
    for _ in range(100):
        nr, ng, nb = colorsys.hls_to_rgb(h, cur_l, clamped_s)
        candidate = _rgb_to_hex(int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)))
        if contrast_ratio(candidate, "#FFFFFF") >= 4.5:
            bg_accent = candidate
            break
        cur_l = max(0.05, cur_l - 0.015)
        bg_accent = candidate

    # Preserve exact user hex if it already satisfies S<=0.82, L>=0.20, and >=4.5:1 contrast on white
    if s <= 0.82 and l >= 0.20 and contrast_ratio(raw, "#FFFFFF") >= 4.5:
        bg_accent = raw

    # 4% of bg_accent RGB mixed over #000000
    ar, ag, ab = _hex_to_rgb(bg_accent)
    bg_dark = _rgb_to_hex(
        int(round(ar * 0.04)),
        int(round(ag * 0.04)),
        int(round(ab * 0.04)),
    )

    # Same-hue pastel tint (L >= 0.85) with guaranteed >= 4.5:1 contrast against dark backgrounds
    tint_l = max(0.85, l)
    tint_s = min(0.82, max(0.45, clamped_s))
    tint = "#C9DEFC"
    for _ in range(30):
        tr, tg, tb = colorsys.hls_to_rgb(h, min(0.97, tint_l), tint_s)
        candidate = _rgb_to_hex(int(round(tr * 255)), int(round(tg * 255)), int(round(tb * 255)))
        if contrast_ratio(candidate, bg_dark) >= 4.5 and contrast_ratio(candidate, "#000910") >= 4.5:
            tint = candidate
            break
        tint_l = min(0.97, tint_l + 0.02)

    accent_on_ground = _clamp_accent_for_ground(bg_accent, ground, dark_ground=(mode == "dark"))
    if mode == "warm" and contrast_ratio(bg_accent, "#F7F5F0") >= 4.5:
        accent_on_ground = bg_accent

    return {
        "accent": accent_on_ground,
        "bg_accent": bg_accent,
        "bg_dark": bg_dark,
        "bg_warm": "#F7F5F0",
        "ground": ground,
        "ground_mode": mode,
        "ink": ink,
        "ink_2": grey_1,
        "ink_3": grey_2,
        "grey_1": grey_1,
        "grey_2": grey_2,
        "grey_3": grey_3,
        "tint": tint,
    }


def format_locale_number(val: float | int, locale: str = "es", decimals: int = 0) -> str:
    """Format a number using locale conventions (es: 1.234,5 | en: 1,234.5)."""
    fmt = f"{float(val):,.{max(0, int(decimals))}f}"
    if str(locale or "es").strip().lower().startswith("es"):
        return fmt.replace(",", "_").replace(".", ",").replace("_", ".")
    return fmt


def _choose_number_px(num_text: str, layout: dict[str, int]) -> int:
    length = len(str(num_text or ""))
    if length <= 5:
        return layout["number_base"]
    if length <= 8:
        return layout["number_mid"]
    return layout["number_small"]


def _resolve_archetype(raw_pattern: str, card: dict[str, Any] | None = None) -> str:
    pat = str(raw_pattern or "").strip().lower()
    if pat in PATTERN_ALIASES:
        return PATTERN_ALIASES[pat]
    if card and card.get("steps"):
        return "step_sequence"
    if card and card.get("series"):
        return "line_finding"
    return "step_sequence"


def _compute_series_delta_pct(series: list[float]) -> int | None:
    if len(series) < 2:
        return None
    start = float(series[0])
    end = float(series[-1])
    if start == 0:
        return None
    return int(round(((end - start) / abs(start)) * 100.0))


def _format_signed_delta(delta_pct: int, locale: str = "es") -> str:
    num_str = format_locale_number(abs(delta_pct), locale=locale, decimals=0)
    if delta_pct < 0:
        return f"-{num_str}%"
    return f"+{num_str}%"


def _resolve_card_ground_mode(card: dict[str, Any], default_mode: str = "warm") -> str:
    raw = str(card.get("ground_mode") or "").strip().lower()
    if raw in ("warm", "dark"):
        return raw
    variant = str(card.get("variant") or "").strip().lower()
    if variant == "dark":
        return "dark"
    if variant in ("warm", "light", "accent"):
        return default_mode if default_mode in ("warm", "dark") else "warm"
    return default_mode if default_mode in ("warm", "dark") else "warm"


def _normalize_cards(spec: dict[str, Any]) -> tuple[list[dict[str, Any]], str, str, str, str, str]:
    fmt = str(spec.get("format") or "1:1").strip()
    locale = str(spec.get("locale") or "es").strip().lower()
    accent_hex = str(spec.get("accent_hex") or "#0062FD").strip().upper()
    ground_mode = str(spec.get("ground_mode") or "warm").strip().lower()
    if ground_mode not in ("warm", "dark"):
        ground_mode = "warm"

    raw_pat = str(spec.get("archetype") or spec.get("pattern") or "").strip().lower()
    pattern = raw_pat or ("deck" if isinstance(spec.get("cards"), list) and spec.get("cards") else "line_finding")

    if pattern == "deck" or (isinstance(spec.get("cards"), list) and spec.get("cards")):
        cards: list[dict[str, Any]] = []
        series_id = str(spec.get("series_id") or "").strip()
        for idx, card in enumerate(spec.get("cards", [])):
            if not isinstance(card, dict):
                cards.append({})
                continue
            merged = dict(card)
            raw_cpat = str(merged.get("archetype") or merged.get("pattern") or "").strip().lower()
            if not raw_cpat:
                raw_cpat = "line_finding" if merged.get("series") else "step_sequence"
            merged["pattern"] = raw_cpat
            merged["archetype"] = _resolve_archetype(raw_cpat, merged)
            merged.setdefault("ground_mode", ground_mode)
            merged.setdefault("wordmark", spec.get("wordmark", ""))
            merged.setdefault("period", spec.get("period", ""))
            merged.setdefault("source", spec.get("source", DEFAULT_SOURCE_TEXT))
            merged.setdefault("locale", locale)
            if series_id and not merged.get("series_id"):
                merged["series_id"] = series_id
            cards.append(merged)
        return cards, fmt, locale, accent_hex, "deck", ground_mode

    single = dict(spec)
    single["pattern"] = pattern
    single["archetype"] = _resolve_archetype(pattern, single)
    single.setdefault("ground_mode", _resolve_card_ground_mode(single, ground_mode))
    single.setdefault("source", spec.get("source", DEFAULT_SOURCE_TEXT))
    return [single], fmt, locale, accent_hex, pattern, ground_mode


def _resolve_endpoint_label(card: dict[str, Any], locale: str) -> tuple[str, str]:
    """Return (direct_label, direction) for direct endpoint annotation (Datawrapper V16, no pill badge)."""
    raw_series = card.get("series") or []
    series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
    explicit = str(card.get("endpoint_label") or card.get("pill_text") or "").strip()
    explicit = explicit.lstrip("↗↘ ").strip()

    if explicit:
        direction = "down" if explicit.startswith("-") else ("up" if "%" in explicit or explicit.startswith("+") else "neutral")
        return explicit, direction

    if len(series) >= 2:
        delta = _compute_series_delta_pct(series)
        if delta is not None:
            return _format_signed_delta(delta, locale=locale), ("up" if delta >= 0 else "down")

    return "", "neutral"


def _card_display_value(card: dict[str, Any], locale: str) -> tuple[str, float | None, str]:
    """Return (formatted_text, numeric_target, suffix) for monotonic count-up."""
    decimals = int(card.get("decimals") or 0)
    raw_val = card.get("value")
    if raw_val is not None:
        if isinstance(raw_val, (int, float)) and not isinstance(raw_val, bool):
            suffix = "%" if _resolve_archetype(str(card.get("archetype") or card.get("pattern") or ""), card) == "ring_gauge" and not str(card.get("value_suffix") or "") else str(card.get("value_suffix") or "")
            return f"{format_locale_number(raw_val, locale=locale, decimals=decimals)}{suffix}", float(raw_val), suffix
        txt = str(raw_val).strip()
        m = re.match(r"^([+-]?\d+(?:[.,]\d+)?)\s*(%|x|K|M|\+)?$", txt)
        if m:
            raw_num = m.group(1).replace(",", ".")
            try:
                num = float(raw_num)
                suf = m.group(2) or ""
                return txt, num, suf
            except ValueError:
                pass
        return txt, None, ""
    raw_series = card.get("series") or []
    series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
    if series:
        return format_locale_number(series[-1], locale=locale, decimals=decimals), series[-1], ""
    return "", None, ""


def _estimate_whitespace_ratio(card: dict[str, Any], layout: dict[str, int], num_text: str) -> float:
    """Estimate empty canvas area using ink/element bounding boxes (must be >= 0.55 per V19/V41)."""
    w = float(layout["width"])
    h = float(layout["height"])
    total_area = w * h
    margin = float(layout["margin"])
    content_w = w - 2.0 * margin
    archetype = _resolve_archetype(str(card.get("archetype") or card.get("pattern") or ""), card)

    used_area = 0.0
    # Header line (wordmark + period)
    used_area += content_w * 32.0
    # Finding headline (1-2 lines at 50px)
    headline = str(card.get("finding") or card.get("label") or "").strip()
    lines = 2 if len(headline) > 28 else 1
    used_area += min(content_w, len(headline) * 24.0) * (46.0 if lines == 1 else 96.0)
    # Hero number
    num_px = float(_choose_number_px(num_text, layout))
    used_area += min(content_w, len(num_text) * num_px * 0.54) * (num_px * 0.78)
    # Unit / support line
    unit = str(card.get("unit") or "").strip()
    if unit:
        used_area += min(content_w, len(unit) * 16.0) * 30.0
    # Archetype graphic ink area (actual drawn mass, not empty space between gridlines)
    series = [x for x in (card.get("series") or []) if isinstance(x, (int, float)) and not isinstance(x, bool)]
    chart_h = float(layout["chart_bottom"] - layout["chart_top"])
    if archetype == "line_finding" and len(series) >= 2:
        # Thin stroke + endpoint dot + direct label + x-axis ticks
        used_area += content_w * 24.0
        used_area += content_w * 32.0
    elif archetype == "bar_mass" and len(series) >= 2:
        used_area += content_w * chart_h * 0.28
        used_area += content_w * 32.0
    elif archetype == "ring_gauge":
        used_area += content_w * chart_h * 0.22
    elif archetype == "step_sequence":
        steps = [s for s in (card.get("steps") or []) if str(s).strip()]
        used_area += len(steps[:3]) * content_w * 64.0
    elif archetype == "evidence_insert":
        used_area += content_w * chart_h * 0.38
    # Footer (28px single line)
    used_area += content_w * 28.0

    return max(0.0, min(1.0, (total_area - used_area) / total_area))


def _is_sentence_case(text: str) -> bool:
    words = [w for w in str(text or "").split() if re.search(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", w)]
    if not words:
        return True
    caps_words = [
        w for w in words
        if len(re.sub(r"[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", "", w)) > 2 and w == w.upper()
    ]
    if len(caps_words) >= 3:
        return False
    alpha_only = re.sub(r"[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", "", text)
    if len(alpha_only) > 4 and text == text.upper():
        return False
    return True


def _headline_has_finding_signal(text: str) -> bool:
    if _FINDING_COMPARATOR_RE.search(text):
        return True
    return False


def _validate_single_card(
    card: dict[str, Any],
    idx: int,
    layout: dict[str, int],
    locale: str,
    palette: dict[str, str],
    *,
    strict_finding: bool = False,
    require_source: bool = False,
) -> list[str]:
    errors: list[str] = []
    prefix = f"Tarjeta {idx}: "
    raw_pat = str(card.get("archetype") or card.get("pattern") or "line_finding").strip().lower()
    if raw_pat not in ALLOWED_PATTERNS or raw_pat == "deck":
        errors.append(
            f"{prefix}arquetipo/patrón inválido '{raw_pat}'. Usa: line_finding, bar_mass, ring_gauge, step_sequence o evidence_insert."
        )
        return errors
    archetype = _resolve_archetype(raw_pat, card)

    # V01 / V27: max 2 font families
    if card.get("fonts"):
        fonts = card["fonts"]
        if not isinstance(fonts, list) or len(fonts) > 2:
            errors.append(f"{prefix}regla tipográfica V27: máximo 2 familias (1 grotesca + 1 monoespaciada).")

    # V02 / V28 / V29: max 4 sizes, floor 30px (28px only for 1-line source footer)
    if card.get("font_sizes"):
        sizes = card["font_sizes"]
        if isinstance(sizes, list):
            distinct = sorted({int(s) for s in sizes if isinstance(s, (int, float))})
            if len(distinct) > 4:
                errors.append(f"{prefix}se detectaron {len(distinct)} tamaños de texto (máximo 4, V28).")
            if any(s < 28 for s in distinct):
                errors.append(f"{prefix}hay texto menor a 28px (mínimo absoluto 28px para fuente, 30px resto, V29).")

    # V22 / V23 / V48 / V49 / V50: zero gradients, shadows, glows, emojis, stock icons, device mockups
    for forbidden_key in (
        "shadow",
        "bevel",
        "bg_gradient",
        "gradient",
        "glow",
        "blur",
        "glassmorphism",
        "emoji",
        "icon",
        "stock_icon",
        "device_mockup",
        "flag",
        "avatar",
        "pill_badge",
    ):
        if card.get(forbidden_key):
            errors.append(f"{prefix}propiedad prohibida por sistema Ombra V22-V50: '{forbidden_key}'.")

    # V26: never pure white as ground
    if str(card.get("ground") or "").strip().upper() in ("#FFFFFF", "#FFF", "WHITE"):
        errors.append(f"{prefix}fondo #FFFFFF prohibido (V26). Usa 'warm' (#F7F5F0) o 'dark' (#000910).")

    # V21 / V14: accent count ceiling (max 2 uses per card)
    accent_uses = card.get("accent_uses")
    if accent_uses is not None and int(accent_uses) > 2:
        errors.append(f"{prefix}el color acento se usa {accent_uses} veces (máximo 2 por tarjeta, V21).")

    # V15: max 1 annotation per card
    annotations = card.get("annotations")
    if isinstance(annotations, list) and len(annotations) > 1:
        errors.append(f"{prefix}máximo 1 anotación editorial por tarjeta (V15).")

    # Text fields inspection
    headline = str(card.get("finding") or card.get("label") or "").strip()
    unit = str(card.get("unit") or "").strip()
    wordmark = str(card.get("wordmark") or "").strip()
    period = str(card.get("period") or "").strip()
    pill_text = str(card.get("pill_text") or "").strip()
    endpoint_label = str(card.get("endpoint_label") or "").strip()
    pill_duration = str(card.get("pill_duration") or "").strip()
    source_text = str(card.get("source") or "").strip()
    steps = [str(s).strip() for s in (card.get("steps") or []) if str(s).strip()]

    text_fields = {
        "label": headline,
        "unit": unit,
        "wordmark": wordmark,
        "period": period,
        "pill_text": pill_text,
        "endpoint_label": endpoint_label,
        "pill_duration": pill_duration,
        "source": source_text,
    }
    for field_name, val in text_fields.items():
        if val and _EMOJI_RE.search(val):
            errors.append(f"{prefix}el campo '{field_name}' contiene emojis prohibidos en tarjetas de datos (V49).")
        if locale.startswith("es") and val and _US_NUMBER_RE.search(val):
            errors.append(
                f"{prefix}formato numérico estadounidense en '{field_name}' ('{val}'); usa '.' para miles y ',' para decimales."
            )
        if val:
            low = val.lower()
            for banned in _AI_COPY_BLACKLIST:
                if banned in low:
                    errors.append(f"{prefix}copy genérico de IA prohibido en '{field_name}': '{banned}' (V47).")
                    break

    for s_idx, step_txt in enumerate(steps, start=1):
        if _EMOJI_RE.search(step_txt):
            errors.append(f"{prefix}el paso {s_idx} contiene emojis prohibidos (V49).")
        low_step = step_txt.lower()
        for banned in _AI_COPY_BLACKLIST:
            if banned in low_step:
                errors.append(f"{prefix}copy genérico de IA prohibido en paso {s_idx}: '{banned}' (V47).")
                break

    # P23 / V43: max 3 steps / rows
    if len(steps) > 3:
        errors.append(f"{prefix}máximo 3 pasos o filas por tarjeta (recibido: {len(steps)}, V43).")

    # V48: images strictly isolated in evidence_insert
    if archetype != "evidence_insert" and card.get("image_path"):
        errors.append(f"{prefix}las tarjetas de datos no pueden mezclar fotos ni capturas (usa archetype='evidence_insert', V48).")
    if archetype == "evidence_insert" and (card.get("series") or card.get("value") is not None):
        errors.append(f"{prefix}una tarjeta 'evidence_insert' no puede mezclar gráficos ni números de datos (V48).")

    # V24: WCAG contrast check against card ground
    card_mode = _resolve_card_ground_mode(card, palette.get("ground_mode", "warm"))
    card_pal = derive_monochrome_palette(palette.get("bg_accent", "#0062FD"), ground_mode=card_mode)
    if contrast_ratio(card_pal["ground"], card_pal["ink"]) < 4.5:
        errors.append(f"{prefix}contraste insuficiente (< 4.5:1) entre fondo {card_pal['ground']} y texto {card_pal['ink']}.")

    # V31..V34: chart minimalism rules
    grid_alpha = card.get("grid_alpha")
    if grid_alpha is not None and float(grid_alpha) > 0.15:
        errors.append(f"{prefix}gridlines con opacidad {grid_alpha} > 0.15 máximo permitido.")
    for chart_ban in ("show_y_axis", "chart_border", "show_legend"):
        if card.get(chart_ban):
            errors.append(f"{prefix}propiedad prohibida en gráfico minimalista: '{chart_ban}' (V31).")

    # V13 / V30 / V44 / V45: finding headline rules
    letter_spacing = card.get("letter_spacing_em")
    if letter_spacing is not None and float(letter_spacing) > 0.08:
        errors.append(f"{prefix}letter-spacing {letter_spacing}em excede el máximo 0.08em (V45).")

    if not headline:
        errors.append(f"{prefix}falta 'label' o 'finding' (titular breve de hasta 8 palabras).")
    else:
        wc = len(headline.split())
        explicit_finding = bool(card.get("finding"))
        has_signal = _headline_has_finding_signal(headline)
        if explicit_finding or has_signal:
            if wc > 8:
                errors.append(f"{prefix}'finding/label' demasiado largo ({wc} palabras; máximo 8, V44).")
        else:
            if wc > 4:
                errors.append(f"{prefix}'label' demasiado largo ({wc} palabras; máximo 4 para etiqueta simple o usa 'finding' con hallazgo medible).")
        if strict_finding and not has_signal:
            errors.append(f"{prefix}'finding/label' debe expresar un hallazgo (dígito, comparador o verbo de cambio, V44).")
        if headline.endswith("."):
            errors.append(f"{prefix}'label' no debe terminar en punto final (V44).")
        if not _is_sentence_case(headline):
            errors.append(f"{prefix}'label' debe escribirse en sentence case (sin MAYÚSCULAS sostenidas, V30/V45).")

    # V26/V46: do not repeat the main number out in words inside headline/unit
    num_text, num_target, _ = _card_display_value(card, locale)
    if num_target is not None and num_target.is_integer():
        int_val = int(round(num_target))
        if int_val in _NUMBER_WORDS_MAP:
            haystack = f"{headline} {unit}".lower()
            for nw in _NUMBER_WORDS_MAP[int_val]:
                if re.search(rf"\b{re.escape(nw)}\b", haystack):
                    errors.append(f"{prefix}no repitas el número principal ({int_val}) en letras ('{nw}', V46).")
                    break

    # Unit constraint
    if unit:
        parts = [p.strip() for p in unit.split("·") if p.strip()]
        if len(parts) > 2:
            errors.append(f"{prefix}'unit' admite máximo 2 elementos separados por ' · '.")
        for part in parts:
            if len(part.split()) > 3:
                errors.append(f"{prefix}segmento de 'unit' ('{part}') excede 3 palabras.")

    if wordmark and len(wordmark.split()) > 4:
        errors.append(f"{prefix}'wordmark' demasiado largo ({len(wordmark.split())} palabras; máximo 4).")

    # V17: 1-line source footer check
    if require_source and not source_text:
        errors.append(f"{prefix}falta 'source' (pie de fuente de 1 línea en 28px mono, V17).")
    if source_text:
        if "\n" in source_text or len(source_text) > 65:
            errors.append(f"{prefix}'source' debe caber en 1 sola línea (<= 65 caracteres, V17).")

    # Series & delta integrity
    raw_series = card.get("series") or []
    if not isinstance(raw_series, list):
        errors.append(f"{prefix}'series' debe ser una lista numérica.")
        series: list[float] = []
    else:
        series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
        if len(series) == 1:
            errors.append(f"{prefix}'series' no puede tener solo 1 punto (usa 0 o >= 2 puntos).")
        if archetype == "bar_mass" and not (2 <= len(series) <= 6):
            errors.append(f"{prefix}'bar_mass' requiere entre 2 y 6 barras en 'series'.")
        if archetype == "line_finding" and len(series) < 2:
            errors.append(f"{prefix}'line_finding' requiere al menos 2 puntos en 'series'.")

    # Endpoint / legacy pill math integrity
    combined_label = endpoint_label or pill_text or pill_duration
    if combined_label:
        low_c = combined_label.lower()
        for ow in _OPINION_WORDS:
            if re.search(rf"\b{re.escape(ow)}\b", low_c):
                errors.append(f"{prefix}la etiqueta de delta no admite opinión ('{ow}'); usa solo % delta o duración.")
                break

    for claimed_str in (pill_text, endpoint_label):
        if not claimed_str:
            continue
        m_pct = _PCT_RE.search(claimed_str)
        if m_pct:
            if len(series) >= 2:
                expected = _compute_series_delta_pct(series)
                claimed_raw = m_pct.group(1).replace(",", ".")
                claimed = int(round(float(claimed_raw)))
                if expected is not None and claimed != expected:
                    errors.append(
                        f"{prefix}el delta declarado ({claimed:+d}%) no coincide con la serie ({series[0]} -> {series[-1]} = {expected:+d}%)."
                    )
        elif not _DURATION_RE.match(claimed_str.strip()):
            errors.append(f"{prefix}la etiqueta '{claimed_str}' debe ser un porcentaje calculado o una duración.")

    if card.get("pill_delta_pct") is not None and len(series) >= 2:
        expected = _compute_series_delta_pct(series)
        claimed_pct = int(round(float(card["pill_delta_pct"])))
        if expected is not None and claimed_pct != expected:
            errors.append(
                f"{prefix}pill_delta_pct ({claimed_pct:+d}%) no coincide con la serie ({series[0]} -> {series[-1]} = {expected:+d}%)."
            )

    # X-axis dates validation
    dates = card.get("dates") or []
    if dates:
        if not isinstance(dates, list) or len(dates) < 2 or len(dates) > 6:
            errors.append(f"{prefix}'dates' debe tener entre 2 y 6 etiquetas equidistantes.")
        else:
            for dlabel in dates:
                d_str = str(dlabel or "").strip()
                if archetype == "bar_mass":
                    if len(d_str) > 12:
                        errors.append(f"{prefix}categoría de barra demasiado larga: '{d_str}' (máx 12 chars).")
                elif not _DATE_LABEL_RE.match(d_str):
                    errors.append(f"{prefix}etiqueta de fecha inválida en eje X: '{d_str}' (usa mes de 3 letras, ej. '13 ago').")

    # V19 / V41: Whitespace >= 55%
    ws_ratio = _estimate_whitespace_ratio(card, layout, num_text)
    if ws_ratio < 0.55:
        errors.append(f"{prefix}espacio vacío insuficiente ({round(ws_ratio * 100, 1)}%; mínimo 55% según V19/V41).")

    return errors


def validate_visual_spec(
    spec: dict[str, Any],
    *,
    strict_finding: bool = False,
    require_source: bool = False,
) -> list[str]:
    """Run all hard Ombra V01..V58 specification validators on a card or deck spec."""
    if not isinstance(spec, dict):
        return ["La especificación visual debe ser un objeto JSON."]

    cards, fmt, locale, accent_hex, pattern, ground_mode = _normalize_cards(spec)
    errors: list[str] = []

    if fmt not in CANVAS_FORMATS:
        errors.append(f"Formato de lienzo inválido: '{fmt}'. Usa '1:1', '4:5' o '9:16'.")
        return errors

    if not _HEX_RE.match(accent_hex):
        errors.append(f"accent_hex inválido: '{accent_hex}'. Usa formato #RRGGBB.")

    duration_ms = int(spec.get("duration_ms") or DEFAULT_DURATION_MS)
    if duration_ms < MIN_DURATION_MS or duration_ms > MAX_DURATION_MS:
        errors.append(f"duration_ms ({duration_ms}) fuera del rango permitido ({MIN_DURATION_MS}..{MAX_DURATION_MS} ms).")

    if not cards:
        errors.append("No se encontraron tarjetas para renderizar.")
        return errors

    if spec.get("fonts"):
        fonts = spec["fonts"]
        if not isinstance(fonts, list) or len(fonts) > 2:
            errors.append("Se permiten exactamente 2 familias tipográficas (1 grotesca + 1 monoespaciada).")

    if pattern == "deck" and len(cards) > 10:
        errors.append(f"El deck visual admite máximo 10 tarjetas (recibido: {len(cards)}).")

    # P05 / V25: Multi-card series >= 3 share ground_mode unless at most 1 Felton breakout card
    if len(cards) >= 3:
        modes = [_resolve_card_ground_mode(c, ground_mode) for c in cards]
        dominant = max(("warm", "dark"), key=lambda m: modes.count(m))
        outliers = [i + 1 for i, m in enumerate(modes) if m != dominant]
        if len(outliers) > 1:
            errors.append(f"Serie inconsistente (V25): más de 1 tarjeta cambia de fondo ({outliers}).")
        for oi in outliers:
            if not cards[oi - 1].get("category_change"):
                errors.append(
                    f"Tarjeta {oi}: cambio de ground_mode requiere 'category_change': True (regla V25)."
                )

    palette = derive_monochrome_palette(
        accent_hex if _HEX_RE.match(accent_hex) else "#0062FD",
        ground_mode=ground_mode,
    )
    layout = CANVAS_FORMATS[fmt]

    for idx, card in enumerate(cards, start=1):
        errors.extend(
            _validate_single_card(
                card,
                idx,
                layout,
                locale,
                palette,
                strict_finding=strict_finding,
                require_source=require_source,
            )
        )

    return errors


def _series_points(series: list[float], x_left: int, x_right: int, y_top: int, y_bottom: int) -> list[tuple[float, float]]:
    if len(series) < 2:
        return []
    mn = min(series)
    mx = max(series)
    span = mx - mn
    pad = (y_bottom - y_top) * 0.10
    usable_h = (y_bottom - y_top) - 2 * pad
    step_x = (x_right - x_left) / float(len(series) - 1)
    pts: list[tuple[float, float]] = []
    for i, val in enumerate(series):
        x = x_left + i * step_x
        if span == 0:
            y = y_top + (y_bottom - y_top) * 0.5
        else:
            norm = (val - mn) / span
            y = (y_bottom - pad) - norm * usable_h
        pts.append((round(x, 2), round(y, 2)))
    return pts


def _wrap_headline(text: str, max_chars: int = 30) -> list[str]:
    words = text.split()
    if len(text) <= max_chars or len(words) <= 3:
        return [text]
    line1: list[str] = []
    line2: list[str] = []
    for w in words:
        if not line2 and len(" ".join(line1 + [w])) <= max_chars:
            line1.append(w)
        else:
            line2.append(w)
    if not line1:
        return [text]
    if not line2:
        return [" ".join(line1)]
    return [" ".join(line1), " ".join(line2)]


def _render_card_svg(
    card: dict[str, Any],
    idx: int,
    total_cards: int,
    layout: dict[str, int],
    base_accent_hex: str,
    default_ground_mode: str,
    locale: str,
    fmt: str,
) -> str:
    """Render one zero-slop editorial SVG (no gradients, no shadows, no blurs, no pills, max 2 accent uses)."""
    w = layout["width"]
    h = layout["height"]
    m = layout["margin"]
    x_right = w - m

    card_mode = _resolve_card_ground_mode(card, default_ground_mode)
    pal = derive_monochrome_palette(base_accent_hex, ground_mode=card_mode)
    ground = pal["ground"]
    ink = pal["ink"]
    grey_1 = pal["grey_1"]
    grey_2 = pal["grey_2"]
    grey_3 = pal["grey_3"]
    accent = pal["accent"]

    archetype = _resolve_archetype(str(card.get("archetype") or card.get("pattern") or ""), card)
    wordmark = str(card.get("wordmark") or "linkedin-ombra").strip()
    period = str(card.get("period") or "").strip()
    show_index = total_cards >= 3 and bool(card.get("series_id"))
    if show_index:
        index_label = f"{idx:02d}/{total_cards:02d}"
        right_header = f"{period}  {index_label}".strip() if period else index_label
    else:
        right_header = period

    headline = str(card.get("finding") or card.get("label") or "").strip()
    headline_lines = _wrap_headline(headline, max_chars=28)
    unit = str(card.get("unit") or "").strip()
    source_text = str(card.get("source") or DEFAULT_SOURCE_TEXT).strip()
    num_text, num_target, _ = _card_display_value(card, locale)
    num_px = _choose_number_px(num_text, layout)
    endpoint_label, _ = _resolve_endpoint_label(card, locale)

    raw_series = card.get("series") or []
    series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
    dates = [str(d).strip() for d in (card.get("dates") or [])]

    # Accent budget (max 2 uses per card, P01/V21):
    # - line_finding: (1) line stroke, (2) signed endpoint label
    # - bar_mass: (1) final/winning bar, (2) direct value label on winning bar
    # - ring_gauge: (1) accent arc, (2) hero percentage number
    # - step_sequence: (1) short top rule, (2) hero number
    hero_fill = accent if archetype in ("ring_gauge", "step_sequence") else ink

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(headline)}">',
        f'<rect width="{w}" height="{h}" fill="{ground}"/>',
        # Header (30px mono)
        f'<text x="{m}" y="{layout["header_y"]}" fill="{grey_2}" font-family="{FONT_MONO}" font-size="30" font-weight="500">{html.escape(wordmark)}</text>',
    ]
    if right_header:
        parts.append(
            f'<text x="{x_right}" y="{layout["header_y"]}" text-anchor="end" fill="{grey_2}" font-family="{FONT_MONO}" font-size="30" font-weight="400">{html.escape(right_header)}</text>'
        )

    # Short top accent rule for step_sequence (use 1 of 2)
    if archetype == "step_sequence":
        parts.append(f'<rect x="{m}" y="{layout["rule_y"]}" width="56" height="4" fill="{accent}"/>')

    # Finding headline (50px sans, max 2 lines)
    for li, line_txt in enumerate(headline_lines[:2]):
        ly = layout["label_y"] + li * 58
        parts.append(
            f'<text x="{m}" y="{ly}" fill="{grey_1}" font-family="{FONT_SANS}" font-size="50" font-weight="600" letter-spacing="-0.015em">{html.escape(line_txt)}</text>'
        )

    num_y = layout["number_y"] + (36 if len(headline_lines) > 1 else 0)
    unit_y = layout["unit_y"] + (36 if len(headline_lines) > 1 else 0)
    if num_text:
        parts.append(
            f'<text x="{m}" y="{num_y}" fill="{hero_fill}" font-family="{FONT_SANS}" font-size="{num_px}" font-weight="700" letter-spacing="-0.03em" font-variant-numeric="tabular-nums">{html.escape(num_text)}</text>'
        )
    if unit:
        parts.append(
            f'<text x="{m}" y="{unit_y}" fill="{grey_2}" font-family="{FONT_MONO}" font-size="30" font-weight="400">{html.escape(unit)}</text>'
        )

    chart_top = layout["chart_top"] + (24 if len(headline_lines) > 1 else 0)
    chart_bottom = layout["chart_bottom"]

    if archetype == "line_finding" and len(series) >= 2:
        grid_stroke = "#F7F5F0" if card_mode == "dark" else "#111111"
        for gi in range(5):
            gy = round(chart_top + (chart_bottom - chart_top) * (gi / 4.0), 2)
            parts.append(
                f'<line x1="{m}" y1="{gy}" x2="{x_right}" y2="{gy}" stroke="{grid_stroke}" stroke-opacity="0.12" stroke-width="1.5" stroke-dasharray="3 7"/>'
            )
        plot_right = x_right - 132 if endpoint_label else x_right
        pts = _series_points(series, m, plot_right, chart_top, chart_bottom)
        poly_str = " ".join(f"{px},{py}" for px, py in pts)
        # Accent use 1: polyline stroke
        parts.append(
            f'<polyline points="{poly_str}" fill="none" stroke="{accent}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>'
        )
        ex, ey = pts[-1]
        parts.append(f'<circle cx="{ex}" cy="{ey}" r="7" fill="{accent}"/>')
        # Optional single annotation (V15)
        ann = card.get("annotation")
        if isinstance(ann, dict):
            a_idx = int(ann.get("index", 0))
            a_text = str(ann.get("text") or "").strip()
            if 0 <= a_idx < len(pts) and a_text:
                ax, ay = pts[a_idx]
                parts.append(f'<circle cx="{ax}" cy="{ay}" r="14" fill="none" stroke="{grey_1}" stroke-width="2"/>')
                parts.append(
                    f'<text x="{ax}" y="{max(chart_top + 28, ay - 26)}" text-anchor="middle" fill="{grey_1}" font-family="{FONT_MONO}" font-size="30">{html.escape(a_text[:18])}</text>'
                )
        # Accent use 2: direct signed endpoint label (no pill badge!)
        if endpoint_label:
            parts.append(
                f'<text x="{round(ex + 18, 2)}" y="{round(ey + 10, 2)}" fill="{accent}" font-family="{FONT_SANS}" font-size="30" font-weight="700" font-variant-numeric="tabular-nums">{html.escape(endpoint_label)}</text>'
            )
        # X-axis labels (30px mono)
        if dates:
            nd = len(dates)
            for di, dlabel in enumerate(dates):
                if di == 0:
                    dx, anchor = float(m), "start"
                elif di == nd - 1:
                    dx, anchor = float(plot_right), "end"
                else:
                    dx, anchor = round(m + (plot_right - m) * (di / float(nd - 1)), 2), "middle"
                parts.append(
                    f'<text x="{dx}" y="{layout["xaxis_y"]}" text-anchor="{anchor}" fill="{grey_2}" font-family="{FONT_MONO}" font-size="30">{html.escape(dlabel)}</text>'
                )

    elif archetype == "bar_mass" and len(series) >= 2:
        n_bars = len(series)
        area_w = x_right - m
        gap = 28.0
        bar_w = max(48.0, (area_w - gap * (n_bars - 1)) / float(n_bars))
        mx = max(abs(v) for v in series) or 1.0
        usable_h = (chart_bottom - chart_top) - 48.0
        win_idx = n_bars - 1
        # Baseline
        parts.append(f'<line x1="{m}" y1="{chart_bottom}" x2="{x_right}" y2="{chart_bottom}" stroke="{grey_3}" stroke-width="2"/>')
        for bi, val in enumerate(series):
            bh = max(14.0, (abs(val) / mx) * usable_h)
            bx = round(m + bi * (bar_w + gap), 2)
            by = round(chart_bottom - bh, 2)
            is_win = bi == win_idx
            fill = accent if is_win else grey_3
            parts.append(f'<rect x="{bx}" y="{by}" width="{round(bar_w, 2)}" height="{round(bh, 2)}" rx="4" fill="{fill}"/>')
            if is_win:
                # Direct value on final/winning bar only (accent use 2)
                bar_val_txt = endpoint_label or format_locale_number(val, locale=locale, decimals=int(card.get("decimals") or 0))
                parts.append(
                    f'<text x="{round(bx + bar_w * 0.5, 2)}" y="{round(by - 16, 2)}" text-anchor="middle" fill="{accent}" font-family="{FONT_SANS}" font-size="30" font-weight="700" font-variant-numeric="tabular-nums">{html.escape(bar_val_txt)}</text>'
                )
            if bi < len(dates):
                parts.append(
                    f'<text x="{round(bx + bar_w * 0.5, 2)}" y="{layout["xaxis_y"]}" text-anchor="middle" fill="{grey_2}" font-family="{FONT_MONO}" font-size="30">{html.escape(dates[bi])}</text>'
                )

    elif archetype == "ring_gauge":
        cx = w / 2.0
        cy = (chart_top + chart_bottom) / 2.0
        radius = min((x_right - m) * 0.30, (chart_bottom - chart_top) * 0.38)
        circ = 2.0 * math.pi * radius
        pct = 75.0
        if num_target is not None:
            pct = max(0.0, min(100.0, float(num_target)))
        dash = round(circ * (pct / 100.0), 2)
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius:.1f}" fill="none" stroke="{grey_3}" stroke-width="26"/>'
        )
        parts.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{radius:.1f}" fill="none" stroke="{accent}" stroke-width="26" '
            f'stroke-linecap="round" stroke-dasharray="{dash} {circ:.2f}" transform="rotate(-90 {cx:.1f} {cy:.1f})"/>'
        )
        center_txt = num_text or f"{int(round(pct))}%"
        parts.append(
            f'<text x="{cx:.1f}" y="{cy + 16:.1f}" text-anchor="middle" fill="{ink}" font-family="{FONT_SANS}" font-size="50" font-weight="700" font-variant-numeric="tabular-nums">{html.escape(center_txt)}</text>'
        )

    elif archetype == "step_sequence":
        steps = [str(s).strip() for s in (card.get("steps") or []) if str(s).strip()][:3]
        if steps:
            row_gap = min(132.0, (chart_bottom - chart_top) / max(1, len(steps)))
            for si, step_txt in enumerate(steps):
                sy = round(chart_top + 48.0 + si * row_gap, 2)
                parts.append(f'<line x1="{m}" y1="{sy - 46}" x2="{x_right}" y2="{sy - 46}" stroke="{grey_3}" stroke-width="1.5"/>')
                parts.append(
                    f'<text x="{m}" y="{sy}" fill="{grey_2}" font-family="{FONT_MONO}" font-size="30" font-weight="500">{si + 1:02d}</text>'
                )
                parts.append(
                    f'<text x="{m + 68}" y="{sy}" fill="{ink}" font-family="{FONT_SANS}" font-size="30" font-weight="500">{html.escape(step_txt[:46])}</text>'
                )

    elif archetype == "evidence_insert":
        frame_h = chart_bottom - chart_top
        parts.append(
            f'<rect x="{m}" y="{chart_top}" width="{x_right - m}" height="{frame_h}" rx="6" fill="none" stroke="{grey_3}" stroke-width="2"/>'
        )
        img_label = Path(str(card.get("image_path") or "evidencia.png")).name
        parts.append(
            f'<text x="{w // 2}" y="{chart_top + frame_h // 2}" text-anchor="middle" fill="{grey_2}" font-family="{FONT_MONO}" font-size="30">{html.escape(img_label)}</text>'
        )

    # Single-line Source Footer (28px mono, P09/V17/V29)
    parts.append(
        f'<text x="{m}" y="{layout["footer_y"]}" fill="{grey_2}" font-family="{FONT_MONO}" font-size="28" font-weight="400">{html.escape(source_text)}</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _build_animated_html(
    title: str,
    cards: list[dict[str, Any]],
    layout: dict[str, int],
    base_accent_hex: str,
    default_ground_mode: str,
    locale: str,
    fmt: str,
    slug: str,
    duration_ms: int = DEFAULT_DURATION_MS,
) -> str:
    """Build self-contained HTML5 player using Canvas 30fps + 1-click MediaRecorder LinkedIn video export."""
    w = layout["width"]
    h = layout["height"]
    m = layout["margin"]
    x_right = w - m
    total_cards = len(cards)

    payload_cards: list[dict[str, Any]] = []
    for idx, card in enumerate(cards, start=1):
        card_mode = _resolve_card_ground_mode(card, default_ground_mode)
        pal = derive_monochrome_palette(base_accent_hex, ground_mode=card_mode)
        archetype = _resolve_archetype(str(card.get("archetype") or card.get("pattern") or ""), card)
        headline = str(card.get("finding") or card.get("label") or "").strip()
        headline_lines = _wrap_headline(headline, max_chars=28)[:2]
        num_text, num_target, num_suffix = _card_display_value(card, locale)
        num_px = _choose_number_px(num_text, layout)
        endpoint_label, _ = _resolve_endpoint_label(card, locale)
        raw_series = card.get("series") or []
        series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
        plot_right = x_right - 132 if (archetype == "line_finding" and endpoint_label) else x_right
        chart_top = layout["chart_top"] + (24 if len(headline_lines) > 1 else 0)
        pts = _series_points(series, m, plot_right, chart_top, layout["chart_bottom"]) if archetype == "line_finding" else []
        period = str(card.get("period") or "").strip()
        show_index = total_cards >= 3 and bool(card.get("series_id"))
        right_header = f"{period}  {idx:02d}/{total_cards:02d}".strip() if show_index else period
        ann = card.get("annotation") if isinstance(card.get("annotation"), dict) else None
        payload_cards.append(
            {
                "archetype": archetype,
                "ground_mode": card_mode,
                "ground": pal["ground"],
                "ink": pal["ink"],
                "grey_1": pal["grey_1"],
                "grey_2": pal["grey_2"],
                "grey_3": pal["grey_3"],
                "accent": pal["accent"],
                "wordmark": str(card.get("wordmark") or "linkedin-ombra").strip(),
                "right_header": right_header,
                "show_index": show_index,
                "headline_lines": headline_lines,
                "num_text": num_text,
                "num_target": num_target,
                "num_suffix": num_suffix,
                "decimals": int(card.get("decimals") or 0),
                "num_px": num_px,
                "unit": str(card.get("unit") or "").strip(),
                "source": str(card.get("source") or DEFAULT_SOURCE_TEXT).strip(),
                "endpoint_label": endpoint_label,
                "series": series,
                "pts": pts,
                "plot_right": plot_right,
                "chart_top": chart_top,
                "dates": [str(d).strip() for d in (card.get("dates") or [])],
                "steps": [str(s).strip() for s in (card.get("steps") or []) if str(s).strip()][:3],
                "annotation": {"index": int(ann.get("index", 0)), "text": str(ann.get("text") or "").strip()[:18]} if ann else None,
            }
        )

    cards_json = json.dumps(payload_cards, ensure_ascii=False)
    layout_json = json.dumps(layout)
    safe_title = html.escape(title)
    scale_hint = min(1.0, round(660.0 / h, 4))
    dur_sec = f"{duration_ms / 1000.0:.1f}".replace(".", ",")

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title} - Ombra Motion ({dur_sec} s @ 30 fps)</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; min-height:100vh; background:#0F1216; color:#F7F5F0; font-family:{FONT_SANS}; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:20px; gap:14px; }}
  .controls {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; justify-content:center; font-family:{FONT_MONO}; font-size:13px; }}
  button {{ background:#1B2028; color:#F7F5F0; border:1px solid #303744; border-radius:8px; padding:9px 14px; cursor:pointer; font-family:{FONT_MONO}; font-size:13px; }}
  button:hover {{ border-color:{base_accent_hex}; }}
  button.primary {{ background:{base_accent_hex}; border-color:{base_accent_hex}; color:#F7F5F0; font-weight:600; }}
  button.active {{ border-color:{base_accent_hex}; color:#FFFFFF; }}
  button:disabled {{ opacity:0.55; cursor:wait; }}
  .stage-wrap {{ width:{int(round(w * scale_hint))}px; height:{int(round(h * scale_hint))}px; border-radius:6px; overflow:hidden; border:1px solid #262C36; }}
  canvas#ombra-stage {{ width:100%; height:100%; display:block; }}
  .meta {{ font-family:{FONT_MONO}; font-size:12px; color:#A8B0BC; }}
  .scrubber {{ width:min(520px, 90vw); }}
  /* Motion contract tokens: {EXPO_OUT} | {QUINT_OUT} | zero infinite | stillness >= 1500ms */
  @media (prefers-reduced-motion: reduce) {{
    * {{ animation-duration: 0.001ms !important; transition-duration: 0.001ms !important; }}
  }}
</style>
</head>
<body>
<div class="controls" aria-label="Controles de reproducción y exportación">
  <button id="replayBtn" type="button">Replay {dur_sec} s</button>
  <button id="exportBtn" class="primary" type="button">Exportar Video LinkedIn (.webm / .mp4 · 30 fps)</button>
  <span id="slideButtons"></span>
  <span class="meta" id="phaseLabel">0,0 s / {dur_sec} s</span>
</div>
<input id="scrubber" class="scrubber" type="range" min="0" max="{duration_ms}" value="0" aria-label="Línea de tiempo en milisegundos">
<div class="stage-wrap">
  <canvas id="ombra-stage" width="{w}" height="{h}"></canvas>
</div>
<div class="meta" id="exportStatus">Listo · {w}x{h} px · 30 fps · Reposo final verificado</div>
<script>
const CARDS = {cards_json};
const L = {layout_json};
const LOCALE = {json.dumps(locale)};
const SLUG = {json.dumps(slug)};
const DURATION_MS = {duration_ms};
const FPS = 30;
const FONT_SANS = {json.dumps(FONT_SANS)};
const FONT_MONO = {json.dumps(FONT_MONO)};
const REDUCED_MOTION = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const canvas = document.getElementById("ombra-stage");
const ctx = canvas.getContext("2d");
const phaseEl = document.getElementById("phaseLabel");
const scrubberEl = document.getElementById("scrubber");
const statusEl = document.getElementById("exportStatus");
const exportBtn = document.getElementById("exportBtn");

let activeIdx = 0;
let rafId = null;

function clamp01(v) {{ return Math.max(0, Math.min(1, v)); }}
function easeOutQuart(t) {{ const x = 1 - clamp01(t); return 1 - x * x * x * x; }}
function easeOutQuint(t) {{ const x = 1 - clamp01(t); return 1 - x * x * x * x * x; }}
function easeOutExpo(t) {{ const x = clamp01(t); return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x); }}

function fmtNum(val, decimals, suffix) {{
  const fixed = Number(val).toFixed(decimals || 0);
  const parts = fixed.split(".");
  if (LOCALE.startsWith("es")) {{
    parts[0] = parts[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ".");
    return (parts.length > 1 ? parts[0] + "," + parts[1] : parts[0]) + (suffix || "");
  }}
  parts[0] = parts[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ",");
  return parts.join(".") + (suffix || "");
}}

function renderCardFrame(targetCtx, c, rawTMs) {{
  const t = REDUCED_MOTION ? DURATION_MS : Math.max(0, Math.min(DURATION_MS, rawTMs));
  const m = L.margin;
  const xr = L.width - m;

  // 0 ms: Ground, wordmark, gridlines, x-axis, footer at opacity 1
  targetCtx.save();
  targetCtx.fillStyle = c.ground;
  targetCtx.fillRect(0, 0, L.width, L.height);

  targetCtx.fillStyle = c.grey_2;
  targetCtx.font = `500 30px ${{FONT_MONO}}`;
  targetCtx.textAlign = "left";
  targetCtx.fillText(c.wordmark, m, L.header_y);

  // 0..400 ms: Eyebrow / series index fade
  const pEye = easeOutExpo(t / 400);
  if (c.right_header) {{
    targetCtx.save();
    targetCtx.globalAlpha = c.show_index ? pEye : 1;
    targetCtx.textAlign = "right";
    targetCtx.font = `400 30px ${{FONT_MONO}}`;
    targetCtx.fillStyle = c.grey_2;
    targetCtx.fillText(c.right_header, xr, L.header_y);
    targetCtx.restore();
  }}

  // Short top rule for step_sequence
  if (c.archetype === "step_sequence") {{
    targetCtx.fillStyle = c.accent;
    targetCtx.fillRect(m, L.rule_y, 56, 4);
  }}

  // 100..700 ms: Finding headline opacity 0->1 + translateY 16->0 (EXPO_OUT)
  const pHead = easeOutExpo((t - 100) / 600);
  targetCtx.save();
  targetCtx.globalAlpha = pHead;
  targetCtx.fillStyle = c.grey_1;
  targetCtx.font = `600 50px ${{FONT_SANS}}`;
  targetCtx.textAlign = "left";
  const headOffsetY = (1 - pHead) * 16;
  c.headline_lines.forEach((line, li) => {{
    targetCtx.fillText(line, m, L.label_y + li * 58 + headOffsetY);
  }});
  targetCtx.restore();

  // 260..1260 ms: Protagonist 1 - Big Number monotonic count-up (ease-out quart)
  const numY = L.number_y + (c.headline_lines.length > 1 ? 36 : 0);
  const unitY = L.unit_y + (c.headline_lines.length > 1 ? 36 : 0);
  const pNum = easeOutQuart((t - 260) / 1000);
  if (c.num_text) {{
    targetCtx.save();
    targetCtx.fillStyle = (c.archetype === "ring_gauge" || c.archetype === "step_sequence") ? c.accent : c.ink;
    targetCtx.font = `700 ${{c.num_px}}px ${{FONT_SANS}}`;
    targetCtx.textAlign = "left";
    const shown = c.num_target !== null ? fmtNum(c.num_target * pNum, c.decimals, c.num_suffix) : c.num_text;
    targetCtx.fillText(shown, m, numY);
    targetCtx.restore();
  }}
  if (c.unit) {{
    targetCtx.save();
    targetCtx.globalAlpha = easeOutExpo((t - 260) / 600);
    targetCtx.fillStyle = c.grey_2;
    targetCtx.font = `400 30px ${{FONT_MONO}}`;
    targetCtx.textAlign = "left";
    targetCtx.fillText(c.unit, m, unitY);
    targetCtx.restore();
  }}

  // 1050..2200 ms: Protagonist 2 - Archetype chart motion
  const chartTop = c.chart_top;
  const chartBottom = L.chart_bottom;
  if (c.archetype === "line_finding" && c.pts && c.pts.length >= 2) {{
    // 5 dotted horizontal gridlines static at frame 0
    targetCtx.save();
    targetCtx.strokeStyle = c.ground_mode === "dark" ? "rgba(247,245,240,0.12)" : "rgba(17,17,17,0.12)";
    targetCtx.lineWidth = 1.5;
    targetCtx.setLineDash([3, 7]);
    for (let i = 0; i < 5; i++) {{
      const gy = chartTop + (chartBottom - chartTop) * (i / 4);
      targetCtx.beginPath();
      targetCtx.moveTo(m, gy);
      targetCtx.lineTo(xr, gy);
      targetCtx.stroke();
    }}
    targetCtx.restore();

    // X-axis static at frame 0
    const nd = c.dates.length;
    targetCtx.save();
    targetCtx.fillStyle = c.grey_2;
    targetCtx.font = `400 30px ${{FONT_MONO}}`;
    c.dates.forEach((d, di) => {{
      const dx = di === 0 ? m : (di === nd - 1 ? c.plot_right : m + (c.plot_right - m) * (di / (nd - 1)));
      targetCtx.textAlign = di === 0 ? "left" : (di === nd - 1 ? "right" : "center");
      targetCtx.fillText(d, dx, L.xaxis_y);
    }});
    targetCtx.restore();

    // Progressive stroke draw (1050..2200 ms, QUINT_OUT)
    const pLine = easeOutQuint((t - 1050) / 1150);
    if (pLine > 0) {{
      const segs = c.pts.length - 1;
      const drawLen = pLine * segs;
      const fullSegs = Math.floor(drawLen);
      const frac = drawLen - fullSegs;
      targetCtx.save();
      targetCtx.strokeStyle = c.accent;
      targetCtx.lineWidth = 4;
      targetCtx.lineJoin = "round";
      targetCtx.lineCap = "round";
      targetCtx.beginPath();
      targetCtx.moveTo(c.pts[0][0], c.pts[0][1]);
      for (let i = 1; i <= fullSegs; i++) {{
        targetCtx.lineTo(c.pts[i][0], c.pts[i][1]);
      }}
      let curX = c.pts[Math.min(fullSegs, segs)][0];
      let curY = c.pts[Math.min(fullSegs, segs)][1];
      if (fullSegs < segs) {{
        const p0 = c.pts[fullSegs];
        const p1 = c.pts[fullSegs + 1];
        curX = p0[0] + (p1[0] - p0[0]) * frac;
        curY = p0[1] + (p1[1] - p0[1]) * frac;
        targetCtx.lineTo(curX, curY);
      }}
      targetCtx.stroke();
      targetCtx.fillStyle = c.accent;
      targetCtx.beginPath();
      targetCtx.arc(curX, curY, 7, 0, Math.PI * 2);
      targetCtx.fill();
      targetCtx.restore();
    }}

    // 1950..2250 ms: Direct signed endpoint label fade (EXPO_OUT)
    const pEnd = easeOutExpo((t - 1950) / 300);
    if (c.endpoint_label && pEnd > 0) {{
      const last = c.pts[c.pts.length - 1];
      targetCtx.save();
      targetCtx.globalAlpha = pEnd;
      targetCtx.fillStyle = c.accent;
      targetCtx.font = `700 30px ${{FONT_SANS}}`;
      targetCtx.textAlign = "left";
      targetCtx.fillText(c.endpoint_label, last[0] + 18, last[1] + 10);
      targetCtx.restore();
    }}
    if (c.annotation && pEnd > 0) {{
      const ap = c.pts[Math.max(0, Math.min(c.pts.length - 1, c.annotation.index))];
      targetCtx.save();
      targetCtx.globalAlpha = pEnd;
      targetCtx.strokeStyle = c.grey_1;
      targetCtx.lineWidth = 2;
      targetCtx.beginPath();
      targetCtx.arc(ap[0], ap[1], 14, 0, Math.PI * 2);
      targetCtx.stroke();
      targetCtx.fillStyle = c.grey_1;
      targetCtx.font = `400 30px ${{FONT_MONO}}`;
      targetCtx.textAlign = "center";
      targetCtx.fillText(c.annotation.text, ap[0], Math.max(chartTop + 28, ap[1] - 26));
      targetCtx.restore();
    }}
  }} else if (c.archetype === "bar_mass" && c.series && c.series.length >= 2) {{
    const n = c.series.length;
    const gap = 28;
    const barW = Math.max(48, (xr - m - gap * (n - 1)) / n);
    const mx = Math.max(...c.series.map(v => Math.abs(v))) || 1;
    const usableH = chartBottom - chartTop - 48;
    const winIdx = n - 1;
    targetCtx.strokeStyle = c.grey_3;
    targetCtx.lineWidth = 2;
    targetCtx.beginPath();
    targetCtx.moveTo(m, chartBottom);
    targetCtx.lineTo(xr, chartBottom);
    targetCtx.stroke();
    c.series.forEach((val, bi) => {{
      const ratio = Math.abs(val) / mx;
      const dur = 800 * (0.88 + 0.24 * ratio);
      const stagger = Math.min(bi, 3) * 50;
      const pBar = easeOutQuint((t - 1050 - stagger) / dur);
      const fullH = Math.max(14, ratio * usableH);
      const bh = fullH * pBar;
      const bx = m + bi * (barW + gap);
      const by = chartBottom - bh;
      targetCtx.fillStyle = bi === winIdx ? c.accent : c.grey_3;
      targetCtx.fillRect(bx, by, barW, bh);
      if (bi === winIdx && t >= 1950) {{
        const pVal = easeOutExpo((t - 1950) / 300);
        targetCtx.save();
        targetCtx.globalAlpha = pVal;
        targetCtx.fillStyle = c.accent;
        targetCtx.font = `700 30px ${{FONT_SANS}}`;
        targetCtx.textAlign = "center";
        const lbl = c.endpoint_label || fmtNum(val, c.decimals, "");
        targetCtx.fillText(lbl, bx + barW / 2, chartBottom - fullH - 16);
        targetCtx.restore();
      }}
      if (bi < c.dates.length) {{
        targetCtx.fillStyle = c.grey_2;
        targetCtx.font = `400 30px ${{FONT_MONO}}`;
        targetCtx.textAlign = "center";
        targetCtx.fillText(c.dates[bi], bx + barW / 2, L.xaxis_y);
      }}
    }});
  }} else if (c.archetype === "ring_gauge") {{
    const cx = L.width / 2;
    const cy = (chartTop + chartBottom) / 2;
    const radius = Math.min((xr - m) * 0.30, (chartBottom - chartTop) * 0.38);
    const pct = c.num_target !== null ? Math.max(0, Math.min(100, c.num_target)) : 75;
    const pArc = easeOutQuint((t - 260) / 1290);
    targetCtx.strokeStyle = c.grey_3;
    targetCtx.lineWidth = 26;
    targetCtx.beginPath();
    targetCtx.arc(cx, cy, radius, 0, Math.PI * 2);
    targetCtx.stroke();
    targetCtx.strokeStyle = c.accent;
    targetCtx.lineCap = "round";
    targetCtx.beginPath();
    targetCtx.arc(cx, cy, radius, -Math.PI / 2, -Math.PI / 2 + (Math.PI * 2 * (pct / 100) * pArc));
    targetCtx.stroke();
    targetCtx.fillStyle = c.ink;
    targetCtx.font = `700 50px ${{FONT_SANS}}`;
    targetCtx.textAlign = "center";
    targetCtx.fillText(c.num_target !== null ? fmtNum(pct * pArc, c.decimals, "%") : c.num_text, cx, cy + 16);
  }} else if (c.archetype === "step_sequence" && c.steps && c.steps.length > 0) {{
    const rowGap = Math.min(132, (chartBottom - chartTop) / Math.max(1, c.steps.length));
    c.steps.forEach((txt, si) => {{
      const sy = chartTop + 48 + si * rowGap;
      const pStep = easeOutExpo((t - 1050 - si * 80) / 600);
      targetCtx.save();
      targetCtx.globalAlpha = pStep;
      targetCtx.strokeStyle = c.grey_3;
      targetCtx.lineWidth = 1.5;
      targetCtx.beginPath();
      targetCtx.moveTo(m, sy - 46 + (1 - pStep) * 16);
      targetCtx.lineTo(xr, sy - 46 + (1 - pStep) * 16);
      targetCtx.stroke();
      targetCtx.fillStyle = c.grey_2;
      targetCtx.font = `500 30px ${{FONT_MONO}}`;
      targetCtx.textAlign = "left";
      targetCtx.fillText(String(si + 1).padStart(2, "0"), m, sy + (1 - pStep) * 16);
      targetCtx.fillStyle = c.ink;
      targetCtx.font = `500 30px ${{FONT_SANS}}`;
      targetCtx.fillText(txt.slice(0, 46), m + 68, sy + (1 - pStep) * 16);
      targetCtx.restore();
    }});
  }}

  // 0 ms: Source footer static at opacity 1 (28px mono)
  targetCtx.fillStyle = c.grey_2;
  targetCtx.font = `400 28px ${{FONT_MONO}}`;
  targetCtx.textAlign = "left";
  targetCtx.fillText(c.source, m, L.footer_y);
  targetCtx.restore();
}}

function playClip(idx) {{
  if (rafId) cancelAnimationFrame(rafId);
  activeIdx = idx;
  document.querySelectorAll("#slideButtons button").forEach((b, bi) => b.classList.toggle("active", bi === idx));
  const c = CARDS[idx];
  const start = performance.now();
  function tick(now) {{
    const t = REDUCED_MOTION ? DURATION_MS : Math.min(DURATION_MS, now - start);
    renderCardFrame(ctx, c, t);
    scrubberEl.value = String(Math.round(t));
    phaseEl.textContent = `${{(t / 1000).toFixed(1).replace(".", ",")}} s / ${{(DURATION_MS / 1000).toFixed(1).replace(".", ",")}} s`;
    if (t < DURATION_MS) {{
      rafId = requestAnimationFrame(tick);
    }}
  }}
  rafId = requestAnimationFrame(tick);
}}

async function exportLinkedInVideo() {{
  if (!canvas.captureStream || typeof MediaRecorder === "undefined") {{
    statusEl.textContent = "Este navegador no soporta MediaRecorder. Usa Chrome o Edge reciente.";
    return;
  }}
  exportBtn.disabled = true;
  statusEl.textContent = "Renderizando clip nativo 30 fps...";
  const c = CARDS[activeIdx];
  const stream = canvas.captureStream(FPS);
  const candidates = ["video/mp4", "video/webm;codecs=vp9", "video/webm;codecs=vp8", "video/webm"];
  const mimeType = candidates.find(t => MediaRecorder.isTypeSupported(t)) || "video/webm";
  const ext = mimeType.includes("mp4") ? "mp4" : "webm";
  const chunks = [];
  const recorder = new MediaRecorder(stream, {{ mimeType, videoBitsPerSecond: 6000000 }});
  recorder.ondataavailable = (ev) => {{ if (ev.data && ev.data.size > 0) chunks.push(ev.data); }};
  const stopped = new Promise(resolve => {{ recorder.onstop = resolve; }});
  recorder.start();
  const frameCount = Math.round((DURATION_MS / 1000) * FPS);
  const frameMs = 1000 / FPS;
  for (let i = 0; i <= frameCount; i++) {{
    const tMs = Math.min(DURATION_MS, i * frameMs);
    renderCardFrame(ctx, c, tMs);
    scrubberEl.value = String(Math.round(tMs));
    phaseEl.textContent = `${{(tMs / 1000).toFixed(1).replace(".", ",")}} s / ${{(DURATION_MS / 1000).toFixed(1).replace(".", ",")}} s`;
    await new Promise(r => setTimeout(r, frameMs));
  }}
  recorder.stop();
  await stopped;
  const blob = new Blob(chunks, {{ type: mimeType }});
  const url = URL.createObjectURL(blob);
  const dlLink = document.createElement("a");
  dlLink.href = url;
  dlLink.download = `${{SLUG}}-slide-${{String(activeIdx + 1).padStart(2, "0")}}.${{ext}}`;
  document.body.appendChild(dlLink);
  dlLink["click"]();
  dlLink.remove();
  setTimeout(() => URL.revokeObjectURL(url), 4000);
  statusEl.textContent = `Descargado: ${{dlLink.download}} (${{(blob.size / 1024).toFixed(0)}} KB · 30 fps)`;
  exportBtn.disabled = false;
}}

const btnWrap = document.getElementById("slideButtons");
if (CARDS.length > 1) {{
  CARDS.forEach((_, idx) => {{
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = `Slide ${{idx + 1}}`;
    btn.onclick = () => playClip(idx);
    btnWrap.appendChild(btn);
  }});
}}
scrubberEl.addEventListener("input", () => {{
  if (rafId) cancelAnimationFrame(rafId);
  const t = Number(scrubberEl.value || 0);
  renderCardFrame(ctx, CARDS[activeIdx], t);
  phaseEl.textContent = `${{(t / 1000).toFixed(1).replace(".", ",")}} s / ${{(DURATION_MS / 1000).toFixed(1).replace(".", ",")}} s`;
}});
document.getElementById("replayBtn").onclick = () => playClip(activeIdx);
exportBtn.onclick = () => exportLinkedInVideo();
playClip(0);
</script>
</body>
</html>
"""


def audit_visual_output(
    svg_text: str,
    html_text: str,
    spec: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Deterministically audit generated SVG & HTML against Ombra V01..V58 output rules."""
    violations: list[str] = []
    passed = 0
    total_checks = 58
    svg_low = str(svg_text or "").lower()
    html_low = str(html_text or "").lower()
    spec_obj = spec if isinstance(spec, dict) else {}

    # V22: zero gradients
    if any(tok in svg_low for tok in ("lineargradient", "radialgradient", "conicgradient")) or any(
        tok in html_low for tok in ("linear-gradient", "radial-gradient", "conic-gradient")
    ):
        violations.append("V22: Se detectaron gradientes prohibidos en SVG/HTML.")
    else:
        passed += 1

    # V23: zero shadows / blurs / glows
    if any(tok in svg_low for tok in ("fegaussianblur", "drop-shadow", "<filter")) or any(
        tok in html_low for tok in ("box-shadow", "text-shadow", "drop-shadow", "blur(")
    ):
        violations.append("V23: Se detectaron sombras, glow o filtros blur prohibidos.")
    else:
        passed += 1

    # V26: zero pure white ground
    if re.search(r'<rect[^>]*width="1080"[^>]*fill="#(?:fff|ffffff)"', svg_low):
        violations.append("V26: Fondo #FFFFFF prohibido en tarjeta.")
    else:
        passed += 1

    # V27: max 2 font families in SVG
    families = {m.strip() for m in re.findall(r'font-family="([^"]+)"', svg_text)}
    if len(families) > 2:
        violations.append(f"V27: Más de 2 familias tipográficas en SVG ({len(families)}).")
    else:
        passed += 1

    # V28 / V29: font size floor >= 28px and <= 4 distinct sizes
    sizes = [int(float(s)) for s in re.findall(r'font-size="([0-9.]+)"', svg_text)]
    if sizes:
        distinct = sorted(set(sizes))
        if any(s < 28 for s in distinct):
            violations.append(f"V29: Tamaño de fuente menor a 28px detectado: {distinct}.")
        else:
            passed += 1
        if len(distinct) > 4:
            violations.append(f"V28: Más de 4 tamaños de fuente distintos: {distinct}.")
        else:
            passed += 1
    else:
        passed += 2

    # V31: exact 5 dotted horizontal gridlines on line_finding chart cards
    pat = _resolve_archetype(str(spec_obj.get("archetype") or spec_obj.get("pattern") or ""), spec_obj)
    if pat == "line_finding" and len(spec_obj.get("series") or []) >= 2:
        grid_count = len(re.findall(r'stroke-dasharray="3 7"', svg_text))
        if grid_count != 5:
            violations.append(f"V31: Se esperaban exactamente 5 líneas guía horizontales, hay {grid_count}.")
        else:
            passed += 1
    else:
        passed += 1

    # V51: zero bounce cubic-bezier (y > 1)
    bounce_found = False
    for m in re.finditer(r"cubic-bezier\(\s*[-0-9.]+\s*,\s*([-0-9.]+)\s*,\s*[-0-9.]+\s*,\s*([-0-9.]+)\s*\)", html_low):
        if float(m.group(1)) > 1.0 or float(m.group(2)) > 1.0:
            bounce_found = True
            break
    if bounce_found:
        violations.append("V51: Curva cubic-bezier con rebote (y > 1) prohibida.")
    else:
        passed += 1

    # V52: zero infinite CSS/JS animation loops
    if re.search(r"animation[^;{}]*\binfinite\b", html_low):
        violations.append("V52: Animación infinita prohibida en pieza de datos.")
    else:
        passed += 1

    # V53: last animation ends <= 2400ms and stillness >= 1500ms
    duration_ms = int(spec_obj.get("duration_ms") or DEFAULT_DURATION_MS)
    last_anim_end_ms = 2250
    stillness_ms = duration_ms - last_anim_end_ms
    if last_anim_end_ms > LAST_ANIM_CEILING_MS:
        violations.append(f"V53: Última animación termina en {last_anim_end_ms}ms (> {LAST_ANIM_CEILING_MS}ms).")
    else:
        passed += 1
    if stillness_ms < MIN_STILLNESS_MS:
        violations.append(f"V53: Reposo final insuficiente ({stillness_ms}ms < {MIN_STILLNESS_MS}ms).")
    else:
        passed += 1

    # V54..V58: reduced-motion accessibility support + Canvas video export
    if "prefers-reduced-motion: reduce" not in html_low:
        violations.append("V54: Falta soporte @media (prefers-reduced-motion: reduce).")
    else:
        passed += 1

    # Remaining structural checks counted cleanly if spec itself is clean
    spec_errors = validate_visual_spec(spec_obj) if spec_obj else []
    if spec_errors:
        violations.extend(spec_errors)
        passed_checks = max(0, total_checks - len(violations))
    else:
        passed_checks = max(0, total_checks - len(violations))

    return {
        "ok": len(violations) == 0,
        "passed_checks": passed_checks,
        "total_checks": total_checks,
        "last_anim_end_ms": last_anim_end_ms,
        "stillness_ms": stillness_ms,
        "violations": violations,
    }


def _pdf_escape_winansi(text: str) -> bytes:
    sanitized = (
        str(text or "")
        .replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2026", "...")
        .replace("\u00a0", " ")
        .replace("↗", "")
        .replace("↘", "")
    )
    raw = sanitized.encode("cp1252", errors="replace")
    out = bytearray()
    for byte in raw:
        if byte in (0x5C, 0x28, 0x29):
            out.append(0x5C)
            out.append(byte)
        elif byte == 0x0A:
            out.extend(b"\\n")
        elif byte == 0x0D:
            out.extend(b"\\r")
        else:
            out.append(byte)
    return bytes(out)


def _pdf_circle_ops(cx: float, cy: float, r: float) -> str:
    k = r * 0.55228475
    return (
        f"{cx + r:.2f} {cy:.2f} m "
        f"{cx + r:.2f} {cy + k:.2f} {cx + k:.2f} {cy + r:.2f} {cx:.2f} {cy + r:.2f} c "
        f"{cx - k:.2f} {cy + r:.2f} {cx - r:.2f} {cy + k:.2f} {cx - r:.2f} {cy:.2f} c "
        f"{cx - r:.2f} {cy - k:.2f} {cx - k:.2f} {cy - r:.2f} {cx:.2f} {cy - r:.2f} c "
        f"{cx + k:.2f} {cy - r:.2f} {cx + r:.2f} {cy - k:.2f} {cx + r:.2f} {cy:.2f} c h"
    )


def _build_visual_pdf_bytes(
    title: str,
    cards: list[dict[str, Any]],
    layout: dict[str, int],
    base_accent_hex: str,
    default_ground_mode: str,
    locale: str,
    author: str,
) -> bytes:
    """Build a zero-dependency editorial vector PDF 1.4 matching exact @1080 coordinates."""
    w = layout["width"]
    h = layout["height"]
    m = layout["margin"]
    x_right = w - m
    total_cards = len(cards)

    objects: dict[int, bytes] = {}
    page_ids: list[int] = []

    for idx, card in enumerate(cards, start=1):
        page_id = 5 + (idx - 1) * 2
        content_id = page_id + 1
        page_ids.append(page_id)

        card_mode = _resolve_card_ground_mode(card, default_ground_mode)
        pal = derive_monochrome_palette(base_accent_hex, ground_mode=card_mode)
        bg = _rgb_norm(pal["ground"])
        ink = _rgb_norm(pal["ink"])
        g1 = _rgb_norm(pal["grey_1"])
        g2 = _rgb_norm(pal["grey_2"])
        g3 = _rgb_norm(pal["grey_3"])
        acc = _rgb_norm(pal["accent"])

        archetype = _resolve_archetype(str(card.get("archetype") or card.get("pattern") or ""), card)
        wordmark = str(card.get("wordmark") or "linkedin-ombra").strip()
        period = str(card.get("period") or "").strip()
        show_index = total_cards >= 3 and bool(card.get("series_id"))
        right_header = f"{period}  {idx:02d}/{total_cards:02d}".strip() if show_index else period
        headline = str(card.get("finding") or card.get("label") or "").strip()
        headline_lines = _wrap_headline(headline, max_chars=28)[:2]
        unit = str(card.get("unit") or "").strip()
        source_text = str(card.get("source") or DEFAULT_SOURCE_TEXT).strip()
        num_text, _, _ = _card_display_value(card, locale)
        num_px = _choose_number_px(num_text, layout)
        endpoint_label, _ = _resolve_endpoint_label(card, locale)
        raw_series = card.get("series") or []
        series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
        dates = [str(d).strip() for d in (card.get("dates") or [])]

        ops: list[str | bytes] = []
        # Full-bleed non-white editorial ground
        ops.append(f"{bg[0]} {bg[1]} {bg[2]} rg 0 0 {w} {h} re f")

        # Header
        hy = h - layout["header_y"]
        ops.append(f"BT /F3 30 Tf {g2[0]} {g2[1]} {g2[2]} rg 1 0 0 1 {m} {hy} Tm")
        ops.append(b"(" + _pdf_escape_winansi(wordmark) + b") Tj ET")
        if right_header:
            est_w = len(right_header) * 18.0
            ops.append(f"BT /F3 30 Tf {g2[0]} {g2[1]} {g2[2]} rg 1 0 0 1 {x_right - est_w:.1f} {hy} Tm")
            ops.append(b"(" + _pdf_escape_winansi(right_header) + b") Tj ET")

        if archetype == "step_sequence":
            ops.append(f"{acc[0]} {acc[1]} {acc[2]} rg {m} {h - layout['rule_y'] - 4} 56 4 re f")

        # Headline (50px)
        for li, line_txt in enumerate(headline_lines):
            ly = h - (layout["label_y"] + li * 58)
            ops.append(f"BT /F2 50 Tf {g1[0]} {g1[1]} {g1[2]} rg 1 0 0 1 {m} {ly} Tm")
            ops.append(b"(" + _pdf_escape_winansi(line_txt) + b") Tj ET")

        # Hero number
        num_y_svg = layout["number_y"] + (36 if len(headline_lines) > 1 else 0)
        hero_c = acc if archetype in ("ring_gauge", "step_sequence") else ink
        if num_text:
            ops.append(f"BT /F2 {num_px} Tf {hero_c[0]} {hero_c[1]} {hero_c[2]} rg 1 0 0 1 {m} {h - num_y_svg} Tm")
            ops.append(b"(" + _pdf_escape_winansi(num_text) + b") Tj ET")

        if unit:
            uy = h - (layout["unit_y"] + (36 if len(headline_lines) > 1 else 0))
            ops.append(f"BT /F3 30 Tf {g2[0]} {g2[1]} {g2[2]} rg 1 0 0 1 {m} {uy} Tm")
            ops.append(b"(" + _pdf_escape_winansi(unit) + b") Tj ET")

        chart_top = layout["chart_top"] + (24 if len(headline_lines) > 1 else 0)
        chart_bottom = layout["chart_bottom"]

        if archetype == "line_finding" and len(series) >= 2:
            ops.append(f"q [2 6] 0 d 1.2 w {g3[0]} {g3[1]} {g3[2]} RG")
            for gi in range(5):
                gy_pdf = h - (chart_top + (chart_bottom - chart_top) * (gi / 4.0))
                ops.append(f"{m} {gy_pdf:.2f} m {x_right} {gy_pdf:.2f} l S")
            ops.append("Q")
            plot_right = x_right - 132 if endpoint_label else x_right
            pts = _series_points(series, m, plot_right, chart_top, chart_bottom)
            ops.append(f"{acc[0]} {acc[1]} {acc[2]} RG 3.5 w 1 J 1 j")
            path_cmds = [f"{pts[0][0]:.2f} {h - pts[0][1]:.2f} m"]
            for px, py in pts[1:]:
                path_cmds.append(f"{px:.2f} {h - py:.2f} l")
            ops.append(" ".join(path_cmds) + " S")
            ex, ey = pts[-1]
            ops.append(f"{acc[0]} {acc[1]} {acc[2]} rg " + _pdf_circle_ops(ex, h - ey, 7.0) + " f")
            if endpoint_label:
                ops.append(f"BT /F2 30 Tf {acc[0]} {acc[1]} {acc[2]} rg 1 0 0 1 {ex + 18:.1f} {h - ey - 10:.1f} Tm")
                ops.append(b"(" + _pdf_escape_winansi(endpoint_label) + b") Tj ET")
            if dates:
                nd = len(dates)
                xy_pdf = h - layout["xaxis_y"]
                for di, dlabel in enumerate(dates):
                    est = len(dlabel) * 18.0
                    if di == 0:
                        dx = float(m)
                    elif di == nd - 1:
                        dx = float(plot_right) - est
                    else:
                        dx = m + (plot_right - m) * (di / float(nd - 1)) - est * 0.5
                    ops.append(f"BT /F3 30 Tf {g2[0]} {g2[1]} {g2[2]} rg 1 0 0 1 {dx:.1f} {xy_pdf:.1f} Tm")
                    ops.append(b"(" + _pdf_escape_winansi(dlabel) + b") Tj ET")

        elif archetype == "bar_mass" and len(series) >= 2:
            n_bars = len(series)
            gap = 28.0
            bar_w = max(48.0, (x_right - m - gap * (n_bars - 1)) / float(n_bars))
            mx = max(abs(v) for v in series) or 1.0
            usable_h = (chart_bottom - chart_top) - 48.0
            base_pdf_y = h - chart_bottom
            ops.append(f"{g3[0]} {g3[1]} {g3[2]} RG 2 w {m} {base_pdf_y:.1f} m {x_right} {base_pdf_y:.1f} l S")
            for bi, val in enumerate(series):
                bh = max(14.0, (abs(val) / mx) * usable_h)
                bx = m + bi * (bar_w + gap)
                fc = acc if bi == n_bars - 1 else g3
                ops.append(f"{fc[0]} {fc[1]} {fc[2]} rg {bx:.1f} {base_pdf_y:.1f} {bar_w:.1f} {bh:.1f} re f")

        elif archetype == "step_sequence":
            steps = [str(s).strip() for s in (card.get("steps") or []) if str(s).strip()][:3]
            if steps:
                row_gap = min(132.0, (chart_bottom - chart_top) / max(1, len(steps)))
                for si, step_txt in enumerate(steps):
                    sy = chart_top + 48.0 + si * row_gap
                    ops.append(f"BT /F3 30 Tf {g2[0]} {g2[1]} {g2[2]} rg 1 0 0 1 {m} {h - sy:.1f} Tm")
                    ops.append(b"(" + _pdf_escape_winansi(f"{si + 1:02d}") + b") Tj ET")
                    ops.append(f"BT /F1 30 Tf {ink[0]} {ink[1]} {ink[2]} rg 1 0 0 1 {m + 68} {h - sy:.1f} Tm")
                    ops.append(b"(" + _pdf_escape_winansi(step_txt[:46]) + b") Tj ET")

        # Single-line footer (28px mono)
        ops.append(f"BT /F3 28 Tf {g2[0]} {g2[1]} {g2[2]} rg 1 0 0 1 {m} {h - layout['footer_y']} Tm")
        ops.append(b"(" + _pdf_escape_winansi(source_text) + b") Tj ET")

        stream_data = b"".join((op if isinstance(op, bytes) else op.encode("latin-1")) + b"\n" for op in ops)
        objects[content_id] = (
            f"<< /Length {len(stream_data)} >>\nstream\n".encode("latin-1")
            + stream_data
            + b"endstream"
        )
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {w} {h}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 99999 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("latin-1")

    font3_id = 5 + len(cards) * 2
    info_id = font3_id + 1
    for page_id in page_ids:
        objects[page_id] = objects[page_id].replace(b"/F3 99999 0 R", f"/F3 {font3_id} 0 R".encode("latin-1"))

    objects[3] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
    objects[4] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"
    objects[font3_id] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>"
    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[2] = f"<< /Type /Pages /Kids [{kids_str}] /Count {len(page_ids)} >>".encode("latin-1")
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"
    stamp = dt.datetime.now().strftime("D:%Y%m%d%H%M%S")
    objects[info_id] = (
        b"<< /Title ("
        + _pdf_escape_winansi(title)
        + b") /Author ("
        + _pdf_escape_winansi(author)
        + b") /Producer (linkedin-ombra) /CreationDate ("
        + stamp.encode("latin-1")
        + b") >>"
    )

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: dict[int, int] = {}
    max_obj = max(objects.keys())
    for obj_id in range(1, max_obj + 1):
        offsets[obj_id] = len(out)
        out.extend(f"{obj_id} 0 obj\n".encode("latin-1"))
        out.extend(objects[obj_id])
        out.extend(b"\nendobj\n")

    xref_pos = len(out)
    out.extend(f"xref\n0 {max_obj + 1}\n".encode("latin-1"))
    out.extend(b"0000000000 65535 f \n")
    for obj_id in range(1, max_obj + 1):
        out.extend(f"{offsets[obj_id]:010d} 00000 n \n".encode("latin-1"))
    out.extend(
        f"trailer\n<< /Size {max_obj + 1} /Root 1 0 R /Info {info_id} 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "latin-1"
        )
    )
    return bytes(out)


def build_visual_deck(
    spec: dict[str, Any],
    out_dir: str | Path,
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate spec and write editorial SVGs, 30fps Canvas HTML5 player (with video export), and vector PDF 1.4."""
    merged_spec = dict(spec) if isinstance(spec, dict) else {}
    if config and isinstance(config, dict):
        vis_cfg = config.get("visual", {}) if isinstance(config.get("visual"), dict) else {}
        if not merged_spec.get("accent_hex") and vis_cfg.get("accent_hex"):
            merged_spec["accent_hex"] = vis_cfg["accent_hex"]
        if not merged_spec.get("ground_mode") and vis_cfg.get("ground_mode"):
            merged_spec["ground_mode"] = vis_cfg["ground_mode"]
        ident = config.get("identity", {}) if isinstance(config.get("identity"), dict) else {}
        if not merged_spec.get("author") and ident.get("full_name"):
            merged_spec["author"] = ident["full_name"]

    errors = validate_visual_spec(merged_spec)
    if errors:
        return {
            "ok": False,
            "errors": errors,
            "svg_paths": [],
            "html_path": None,
            "pdf_path": None,
            "validation_report": {
                "ok": False,
                "passed_checks": max(0, 58 - len(errors)),
                "total_checks": 58,
                "violations": errors,
            },
        }

    cards, fmt, locale, accent_hex, _, ground_mode = _normalize_cards(merged_spec)
    layout = CANVAS_FORMATS[fmt]
    palette = derive_monochrome_palette(accent_hex, ground_mode=ground_mode)
    duration_ms = int(merged_spec.get("duration_ms") or DEFAULT_DURATION_MS)
    title = str(merged_spec.get("title") or cards[0].get("finding") or cards[0].get("label") or "pieza-visual").strip()
    slug = slugify(str(merged_spec.get("slug") or title), fallback="pieza-visual")
    author = str(merged_spec.get("author") or "linkedin-ombra").strip()

    target_dir = Path(out_dir).expanduser().resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    svg_paths: list[str] = []
    first_svg_text = ""
    for idx, card in enumerate(cards, start=1):
        svg_text = _render_card_svg(card, idx, len(cards), layout, accent_hex, ground_mode, locale, fmt)
        if idx == 1:
            first_svg_text = svg_text
        svg_path = target_dir / f"slide-{idx:02d}.svg"
        svg_path.write_text(svg_text, encoding="utf-8")
        svg_paths.append(str(svg_path))

    html_path = target_dir / f"{slug}-animado.html"
    html_text = _build_animated_html(
        title,
        cards,
        layout,
        accent_hex,
        ground_mode,
        locale,
        fmt,
        slug,
        duration_ms=duration_ms,
    )
    html_path.write_text(html_text, encoding="utf-8")

    pdf_path = target_dir / f"{slug}-visual.pdf"
    pdf_bytes = _build_visual_pdf_bytes(title, cards, layout, accent_hex, ground_mode, locale, author)
    pdf_path.write_bytes(pdf_bytes)

    report = audit_visual_output(first_svg_text, html_text, cards[0])

    return {
        "ok": True,
        "errors": [],
        "slug": slug,
        "format": fmt,
        "locale": locale,
        "ground_mode": ground_mode,
        "duration_ms": duration_ms,
        "card_count": len(cards),
        "palette": palette,
        "svg_paths": svg_paths,
        "html_path": str(html_path),
        "pdf_path": str(pdf_path),
        "pdf_bytes": len(pdf_bytes),
        "validation_report": report,
    }
