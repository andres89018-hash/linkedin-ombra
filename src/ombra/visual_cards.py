# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Zero-Slop Visual Card & Animated Data System for carousels and 6s HTML5 data pieces."""

from __future__ import annotations

import colorsys
import datetime as dt
import html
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

ALLOWED_PATTERNS: tuple[str, ...] = (
    "metric_series",
    "dual_metric",
    "qualitative_pill",
    "deck",
    "evidence_insert",
)

CANVAS_FORMATS: dict[str, dict[str, int]] = {
    "1:1": {
        "width": 1080,
        "height": 1080,
        "margin": 80,
        "header_y": 98,
        "label_y": 215,
        "number_y": 382,
        "unit_y": 446,
        "chart_top": 528,
        "chart_bottom": 938,
        "xaxis_y": 1002,
        "pill_y": 291,
        "pill_h": 65,
        "number_base": 180,
        "number_mid": 140,
        "number_small": 110,
    },
    "4:5": {
        "width": 1080,
        "height": 1350,
        "margin": 80,
        "header_y": 98,
        "label_y": 215,
        "number_y": 382,
        "unit_y": 446,
        "chart_top": 560,
        "chart_bottom": 1190,
        "xaxis_y": 1254,
        "pill_y": 291,
        "pill_h": 65,
        "number_base": 180,
        "number_mid": 140,
        "number_small": 110,
    },
    "9:16": {
        "width": 1080,
        "height": 1920,
        "margin": 80,
        "header_y": 98,
        "label_y": 215,
        "number_y": 362,
        "unit_y": 426,
        "chart_top": 640,
        "chart_bottom": 1620,
        "xaxis_y": 1690,
        "pill_y": 490,
        "pill_h": 65,
        "number_base": 150,
        "number_mid": 125,
        "number_small": 105,
    },
}

_HEX_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
_US_NUMBER_RE = re.compile(r"\b\d{1,3}(?:,\d{3})+\.\d+\b")
_PCT_RE = re.compile(r"([+-]?\d+(?:[.,]\d+)?)\s*%")
_DURATION_RE = re.compile(
    r"^(?:en\s+)?\d+\s*(?:d[ií]as?|semanas?|mes(?:es)?|a[ñn]os?|horas?|min(?:utos?)?|days?|weeks?|months?|years?)$",
    re.IGNORECASE,
)
_MONTHS_ES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
_MONTHS_EN = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
_DATE_LABEL_RE = re.compile(
    r"^\s*(?:(?:\d{1,2}\s+(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec))|"
    r"(?:(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+\d{1,2})|"
    r"(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec))\s*$",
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


def derive_monochrome_palette(accent_hex: str = "#0062FD") -> dict[str, str]:
    """Derive a WCAG-verified single-hue monochrome palette from one accent hex."""
    raw = str(accent_hex or "#0062FD").strip().upper()
    if not _HEX_RE.match(raw):
        raw = "#0062FD"

    if raw == "#0062FD":
        return {
            "bg_accent": "#0062FD",
            "bg_dark": "#000910",
            "ink": "#FFFFFF",
            "ink_2": "rgba(255,255,255,0.70)",
            "ink_3": "rgba(255,255,255,0.60)",
            "tint": "#C9DEFC",
        }

    r, g, b = _hex_to_rgb(raw)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)

    # Ensure white ink has >= 4.5:1 contrast over bg_accent
    cur_l = l
    bg_accent = raw
    for _ in range(100):
        if contrast_ratio(bg_accent, "#FFFFFF") >= 4.5:
            break
        cur_l = max(0.05, cur_l - 0.015)
        nr, ng, nb = colorsys.hls_to_rgb(h, cur_l, s)
        bg_accent = _rgb_to_hex(int(round(nr * 255)), int(round(ng * 255)), int(round(nb * 255)))

    # 4% of bg_accent RGB mixed over #000000
    ar, ag, ab = _hex_to_rgb(bg_accent)
    bg_dark = _rgb_to_hex(
        int(round(ar * 0.04)),
        int(round(ag * 0.04)),
        int(round(ab * 0.04)),
    )

    # Same-hue pastel tint (L >= 0.85) with guaranteed >= 4.5:1 contrast against dark backgrounds
    tint_l = max(0.85, l)
    tint_s = min(0.85, max(0.45, s))
    tint = "#FFFFFF"
    for _ in range(30):
        tr, tg, tb = colorsys.hls_to_rgb(h, min(0.97, tint_l), tint_s)
        candidate = _rgb_to_hex(int(round(tr * 255)), int(round(tg * 255)), int(round(tb * 255)))
        if contrast_ratio(candidate, bg_dark) >= 4.5 and contrast_ratio(candidate, "#000910") >= 4.5:
            tint = candidate
            break
        tint_l = min(0.97, tint_l + 0.02)

    return {
        "bg_accent": bg_accent,
        "bg_dark": bg_dark,
        "ink": "#FFFFFF",
        "ink_2": "rgba(255,255,255,0.70)",
        "ink_3": "rgba(255,255,255,0.60)",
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


def _compute_series_delta_pct(series: list[float]) -> int | None:
    if len(series) < 2:
        return None
    start = float(series[0])
    end = float(series[-1])
    if start == 0:
        return None
    return int(round(((end - start) / abs(start)) * 100.0))


def _format_delta_pill(delta_pct: int, locale: str = "es") -> str:
    sign = "+" if delta_pct >= 0 else ""
    arrow = "↗" if delta_pct >= 0 else "↘"
    num_str = format_locale_number(abs(delta_pct), locale=locale, decimals=0)
    if delta_pct < 0:
        return f"{arrow} -{num_str}%"
    return f"{arrow} {sign}{num_str}%"


def _normalize_cards(spec: dict[str, Any]) -> tuple[list[dict[str, Any]], str, str, str, str]:
    fmt = str(spec.get("format") or "1:1").strip()
    locale = str(spec.get("locale") or "es").strip().lower()
    accent_hex = str(spec.get("accent_hex") or "#0062FD").strip().upper()
    pattern = str(spec.get("pattern") or "metric_series").strip().lower()

    if pattern == "deck" or (isinstance(spec.get("cards"), list) and spec.get("cards")):
        cards = []
        for idx, card in enumerate(spec.get("cards", [])):
            if not isinstance(card, dict):
                cards.append({})
                continue
            merged = dict(card)
            merged.setdefault("pattern", "metric_series" if merged.get("series") else "dual_metric")
            merged.setdefault("variant", "accent" if idx % 2 == 0 else "dark")
            merged.setdefault("wordmark", spec.get("wordmark", ""))
            merged.setdefault("period", spec.get("period", ""))
            merged.setdefault("locale", locale)
            cards.append(merged)
        return cards, fmt, locale, accent_hex, "deck"

    single = dict(spec)
    single.setdefault("pattern", pattern)
    single.setdefault("variant", str(spec.get("variant") or "accent").strip().lower())
    return [single], fmt, locale, accent_hex, pattern


def _resolve_card_pill(card: dict[str, Any], locale: str) -> tuple[str, str]:
    """Return (pill_text, direction) where direction is 'up', 'down', or 'neutral'."""
    raw_series = card.get("series") or []
    series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
    explicit_pill = str(card.get("pill_text") or "").strip()
    duration = str(card.get("pill_duration") or "").strip()

    if explicit_pill:
        direction = "down" if "-" in explicit_pill or "↘" in explicit_pill else ("up" if "%" in explicit_pill else "neutral")
        return explicit_pill, direction

    if card.get("pattern") == "qualitative_pill" and duration:
        return duration, "neutral"

    if duration and not series:
        return duration, "neutral"

    if len(series) >= 2:
        delta = _compute_series_delta_pct(series)
        if delta is not None:
            return _format_delta_pill(delta, locale=locale), ("up" if delta >= 0 else "down")

    if duration:
        return duration, "neutral"

    return "", "neutral"


def _estimate_whitespace_ratio(card: dict[str, Any], layout: dict[str, int], num_text: str, pill_text: str) -> float:
    w = layout["width"]
    h = layout["height"]
    total_area = float(w * h)
    margin = layout["margin"]
    content_w = w - 2 * margin

    used_area = 0.0
    # Header line
    used_area += content_w * 36.0
    # Label
    label = str(card.get("label") or "")
    used_area += min(content_w, len(label) * 28.0) * 58.0
    # Number
    num_px = _choose_number_px(num_text, layout)
    used_area += min(content_w, len(num_text) * num_px * 0.56) * (num_px * 0.85)
    # Unit
    unit = str(card.get("unit") or "")
    if unit:
        used_area += min(content_w, len(unit) * 16.0) * 34.0
    # Pill
    if pill_text:
        pill_w = min(content_w, max(180.0, len(pill_text) * 22.0 + 70.0))
        used_area += pill_w * layout["pill_h"]
    # Chart ink + subtle area (only approximate occupied band, not full empty box)
    series = card.get("series") or []
    if len(series) >= 2:
        chart_h = layout["chart_bottom"] - layout["chart_top"]
        used_area += content_w * chart_h * 0.32
        used_area += content_w * 34.0  # x-axis dates
    elif card.get("pattern") == "evidence_insert":
        chart_h = layout["chart_bottom"] - layout["chart_top"]
        used_area += content_w * chart_h * 0.55

    return max(0.0, min(1.0, (total_area - used_area) / total_area))


def _is_sentence_case(text: str) -> bool:
    words = [w for w in str(text or "").split() if re.search(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", w)]
    if not words:
        return True
    # Reject ALL CAPS multi-word strings (allow short acronyms <= 4 chars)
    alpha_only = re.sub(r"[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", "", text)
    if len(alpha_only) > 4 and text == text.upper():
        return False
    return True


def _validate_single_card(
    card: dict[str, Any],
    idx: int,
    layout: dict[str, int],
    locale: str,
    palette: dict[str, str],
) -> list[str]:
    errors: list[str] = []
    prefix = f"Tarjeta {idx}: "
    pattern = str(card.get("pattern") or "metric_series").strip().lower()
    if pattern not in ALLOWED_PATTERNS or pattern == "deck":
        errors.append(f"{prefix}patrón inválido '{pattern}'. Usa: metric_series, dual_metric, qualitative_pill o evidence_insert.")
        return errors

    # 1. Font family override guard
    if card.get("fonts"):
        fonts = card["fonts"]
        if not isinstance(fonts, list) or len(fonts) > 2:
            errors.append(f"{prefix}regla tipográfica: se permiten exactamente 2 familias (1 grotesca + 1 monoespaciada).")

    # 2 & 5. Text sizes guard
    if card.get("font_sizes"):
        sizes = card["font_sizes"]
        if isinstance(sizes, list):
            distinct = sorted({int(s) for s in sizes if isinstance(s, (int, float))})
            if len(distinct) > 4:
                errors.append(f"{prefix}se detectaron {len(distinct)} tamaños de texto (máximo 4).")
            if any(s < 24 for s in distinct):
                errors.append(f"{prefix}hay texto menor a 24px (mínimo permitido: 24px).")

    # 7. Zero shadows / bevels / background gradients / glassmorphism
    for forbidden_key in ("shadow", "bevel", "bg_gradient", "glassmorphism", "emoji", "icon", "flag", "avatar"):
        if card.get(forbidden_key):
            errors.append(f"{prefix}propiedad prohibida por estética anti-slop: '{forbidden_key}'.")

    # 6. Zero emojis / photos inside data cards
    text_fields = {
        "label": str(card.get("label") or "").strip(),
        "unit": str(card.get("unit") or "").strip(),
        "wordmark": str(card.get("wordmark") or "").strip(),
        "period": str(card.get("period") or "").strip(),
        "pill_text": str(card.get("pill_text") or "").strip(),
        "pill_duration": str(card.get("pill_duration") or "").strip(),
    }
    for field_name, val in text_fields.items():
        if val and _EMOJI_RE.search(val):
            errors.append(f"{prefix}el campo '{field_name}' contiene emojis prohibidos en tarjetas de datos.")
        if locale.startswith("es") and val and _US_NUMBER_RE.search(val):
            errors.append(f"{prefix}formato numérico estadounidense en '{field_name}' ('{val}'); usa '.' para miles y ',' para decimales.")

    if pattern != "evidence_insert" and card.get("image_path"):
        errors.append(f"{prefix}las tarjetas de datos no pueden mezclar fotos ni capturas (usa pattern='evidence_insert').")

    if pattern == "evidence_insert" and card.get("series"):
        errors.append(f"{prefix}una tarjeta 'evidence_insert' no puede mezclar gráficos de datos.")

    # 8. WCAG contrast check
    variant = str(card.get("variant") or "accent").strip().lower()
    bg_hex = palette["bg_dark"] if variant == "dark" else palette["bg_accent"]
    if contrast_ratio(bg_hex, palette["ink"]) < 4.5:
        errors.append(f"{prefix}contraste insuficiente (< 4.5:1) entre fondo {bg_hex} y texto {palette['ink']}.")

    # 9. Gridline rules
    grid_alpha = card.get("grid_alpha")
    if grid_alpha is not None and float(grid_alpha) > 0.15:
        errors.append(f"{prefix}gridlines con opacidad {grid_alpha} > 0.15 máximo permitido.")
    for chart_ban in ("show_y_axis", "chart_border", "show_legend"):
        if card.get(chart_ban):
            errors.append(f"{prefix}propiedad prohibida en gráfico minimalista: '{chart_ban}'.")

    # 12. Content constraints
    label = text_fields["label"]
    if not label:
        errors.append(f"{prefix}falta 'label' (título corto de hasta 4 palabras).")
    else:
        if len(label.split()) > 4:
            errors.append(f"{prefix}'label' demasiado largo ({len(label.split())} palabras; máximo 4).")
        if label.endswith("."):
            errors.append(f"{prefix}'label' no debe terminar en punto final.")
        if not _is_sentence_case(label):
            errors.append(f"{prefix}'label' debe escribirse en sentence case (sin MAYÚSCULAS sostenidas).")

    unit = text_fields["unit"]
    if unit:
        parts = [p.strip() for p in unit.split("·") if p.strip()]
        if len(parts) > 2:
            errors.append(f"{prefix}'unit' admite máximo 2 elementos separados por ' · '.")
        for part in parts:
            if len(part.split()) > 3:
                errors.append(f"{prefix}segmento de 'unit' ('{part}') excede 3 palabras.")

    wordmark = text_fields["wordmark"]
    if wordmark and len(wordmark.split()) > 4:
        errors.append(f"{prefix}'wordmark' demasiado largo ({len(wordmark.split())} palabras; máximo 4).")

    # Series & delta integrity
    raw_series = card.get("series") or []
    if not isinstance(raw_series, list):
        errors.append(f"{prefix}'series' debe ser una lista numérica.")
        series: list[float] = []
    else:
        series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
        if len(series) == 1:
            errors.append(f"{prefix}'series' no puede tener solo 1 punto (usa 0 o >= 2 puntos).")

    # 3. Pill validation & delta math integrity
    pill_text = text_fields["pill_text"]
    pill_duration = text_fields["pill_duration"]
    combined_pill = pill_text or pill_duration
    if combined_pill:
        lower_pill = combined_pill.lower()
        for ow in _OPINION_WORDS:
            if re.search(rf"\b{re.escape(ow)}\b", lower_pill):
                errors.append(f"{prefix}la píldora no admite juicios de opinión ('{ow}'); usa solo % delta o duración.")
                break

    if pill_text:
        m_pct = _PCT_RE.search(pill_text)
        if m_pct:
            if len(series) >= 2:
                expected = _compute_series_delta_pct(series)
                claimed_raw = m_pct.group(1).replace(",", ".")
                claimed = int(round(float(claimed_raw)))
                if expected is not None and claimed != expected:
                    errors.append(
                        f"{prefix}el delta declarado ({claimed:+d}%) no coincide con la serie ({series[0]} -> {series[-1]} = {expected:+d}%)."
                    )
        elif not _DURATION_RE.match(pill_text.strip()):
            errors.append(f"{prefix}la píldora '{pill_text}' debe ser un porcentaje calculado o una duración (ej. 'en 4 meses').")

    if card.get("pill_delta_pct") is not None and len(series) >= 2:
        expected = _compute_series_delta_pct(series)
        claimed_pct = int(round(float(card["pill_delta_pct"])))
        if expected is not None and claimed_pct != expected:
            errors.append(
                f"{prefix}pill_delta_pct ({claimed_pct:+d}%) no coincide con la serie ({series[0]} -> {series[-1]} = {expected:+d}%)."
            )

    # 10. X-axis dates validation
    dates = card.get("dates") or []
    if dates:
        if not isinstance(dates, list) or len(dates) < 2 or len(dates) > 6:
            errors.append(f"{prefix}'dates' debe tener entre 2 y 6 etiquetas equidistantes.")
        else:
            for dlabel in dates:
                if not _DATE_LABEL_RE.match(str(dlabel or "")):
                    errors.append(f"{prefix}etiqueta de fecha inválida en eje X: '{dlabel}' (usa mes de 3 letras, ej. '13 ago').")

    # 4. Whitespace >= 30%
    if card.get("value") is not None:
        val_num = card["value"]
        num_text = str(val_num) if isinstance(val_num, str) else format_locale_number(val_num, locale=locale, decimals=int(card.get("decimals") or 0))
    elif series:
        num_text = format_locale_number(series[-1], locale=locale, decimals=int(card.get("decimals") or 0))
    else:
        num_text = ""

    resolved_pill, _ = _resolve_card_pill(card, locale)
    ws_ratio = _estimate_whitespace_ratio(card, layout, num_text, resolved_pill)
    if ws_ratio < 0.30:
        errors.append(f"{prefix}espacio vacío insuficiente ({round(ws_ratio * 100, 1)}%; mínimo 30%).")

    return errors


def validate_visual_spec(spec: dict[str, Any]) -> list[str]:
    """Run all 12 hard anti-slop build validators on a visual card/deck specification."""
    if not isinstance(spec, dict):
        return ["La especificación visual debe ser un objeto JSON."]

    cards, fmt, locale, accent_hex, pattern = _normalize_cards(spec)
    errors: list[str] = []

    if fmt not in CANVAS_FORMATS:
        errors.append(f"Formato de lienzo inválido: '{fmt}'. Usa '1:1', '4:5' o '9:16'.")
        return errors

    if not _HEX_RE.match(accent_hex):
        errors.append(f"accent_hex inválido: '{accent_hex}'. Usa formato #RRGGBB.")

    if not cards:
        errors.append("No se encontraron tarjetas para renderizar.")
        return errors

    if spec.get("fonts"):
        fonts = spec["fonts"]
        if not isinstance(fonts, list) or len(fonts) > 2:
            errors.append("Se permiten exactamente 2 familias tipográficas (1 grotesca + 1 monoespaciada).")

    if pattern == "deck" and len(cards) > 10:
        errors.append(f"El deck visual admite máximo 10 tarjetas (recibido: {len(cards)}).")

    palette = derive_monochrome_palette(accent_hex if _HEX_RE.match(accent_hex) else "#0062FD")
    layout = CANVAS_FORMATS[fmt]

    for idx, card in enumerate(cards, start=1):
        errors.extend(_validate_single_card(card, idx, layout, locale, palette))

    return errors


def _series_points(series: list[float], x_left: int, x_right: int, y_top: int, y_bottom: int) -> list[tuple[float, float]]:
    if len(series) < 2:
        return []
    mn = min(series)
    mx = max(series)
    span = mx - mn
    pad = (y_bottom - y_top) * 0.08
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


def _card_display_value(card: dict[str, Any], locale: str) -> tuple[str, float | None]:
    decimals = int(card.get("decimals") or 0)
    raw_val = card.get("value")
    if raw_val is not None:
        if isinstance(raw_val, (int, float)) and not isinstance(raw_val, bool):
            return format_locale_number(raw_val, locale=locale, decimals=decimals), float(raw_val)
        return str(raw_val).strip(), None
    raw_series = card.get("series") or []
    series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
    if series:
        return format_locale_number(series[-1], locale=locale, decimals=decimals), series[-1]
    return "", None


def _render_card_svg(
    card: dict[str, Any],
    idx: int,
    layout: dict[str, int],
    palette: dict[str, str],
    locale: str,
    fmt: str,
) -> str:
    w = layout["width"]
    h = layout["height"]
    m = layout["margin"]
    x_right = w - m
    variant = str(card.get("variant") or "accent").strip().lower()
    bg = palette["bg_dark"] if variant == "dark" else palette["bg_accent"]
    accent_stroke = palette["tint"] if variant == "dark" else "#FFFFFF"
    pill_bg = palette["tint"] if variant == "dark" else "#FFFFFF"
    pill_fg = palette["bg_dark"] if variant == "dark" else palette["bg_accent"]

    wordmark = str(card.get("wordmark") or "linkedin-ombra").strip()
    period = str(card.get("period") or "").strip()
    label = str(card.get("label") or "").strip()
    unit = str(card.get("unit") or "").strip()
    num_text, _ = _card_display_value(card, locale)
    num_px = _choose_number_px(num_text, layout)
    pill_text, pill_dir = _resolve_card_pill(card, locale)

    raw_series = card.get("series") or []
    series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
    dates = [str(d).strip() for d in (card.get("dates") or [])]

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(label)}">',
        "<defs>",
        f'  <linearGradient id="areaGrad{idx}" x1="0" y1="0" x2="0" y2="1">',
        f'    <stop offset="0%" stop-color="{accent_stroke}" stop-opacity="0.15"/>',
        f'    <stop offset="100%" stop-color="{accent_stroke}" stop-opacity="0.0"/>',
        "  </linearGradient>",
        f'  <filter id="lineGlow{idx}" x="-10%" y="-10%" width="120%" height="120%">',
        '    <feGaussianBlur stdDeviation="3.5" result="blur"/>',
        '    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>',
        "  </filter>",
        "</defs>",
        f'<rect width="{w}" height="{h}" fill="{bg}"/>',
        # Header: wordmark (left) + period (right) — size 30
        f'<text x="{m}" y="{layout["header_y"]}" fill="{palette["ink_2"]}" font-family="{FONT_MONO}" font-size="30" font-weight="500">{html.escape(wordmark)}</text>',
    ]
    if period:
        parts.append(
            f'<text x="{x_right}" y="{layout["header_y"]}" text-anchor="end" fill="{palette["ink_3"]}" font-family="{FONT_MONO}" font-size="30" font-weight="400">{html.escape(period)}</text>'
        )

    # Label — size 50
    parts.append(
        f'<text x="{m}" y="{layout["label_y"]}" fill="{palette["ink_2"]}" font-family="{FONT_SANS}" font-size="50" font-weight="500" letter-spacing="-0.015em">{html.escape(label)}</text>'
    )

    # Hero number — size num_px
    if num_text:
        parts.append(
            f'<text x="{m}" y="{layout["number_y"]}" fill="{palette["ink"]}" font-family="{FONT_SANS}" font-size="{num_px}" font-weight="700" letter-spacing="-0.03em" font-variant-numeric="tabular-nums">{html.escape(num_text)}</text>'
        )

    # Unit — size 26
    if unit:
        parts.append(
            f'<text x="{m}" y="{layout["unit_y"]}" fill="{palette["ink_3"]}" font-family="{FONT_MONO}" font-size="26" font-weight="400">{html.escape(unit)}</text>'
        )

    # Inverted Pill — size 30 + crisp 20px 2px-stroke arrow
    if pill_text:
        display_label = pill_text.lstrip("↗↘ ").strip()
        has_arrow = pill_dir in ("up", "down")
        text_w = max(90, int(len(display_label) * 19.5))
        pill_w = text_w + (78 if has_arrow else 48)
        pill_h = layout["pill_h"]
        pill_x = m if fmt == "9:16" else (x_right - pill_w)
        pill_y = layout["pill_y"]
        parts.append(
            f'<rect x="{pill_x}" y="{pill_y}" width="{pill_w}" height="{pill_h}" rx="12" fill="{pill_bg}"/>'
        )
        text_x = pill_x + (54 if has_arrow else 24)
        text_y = pill_y + int(pill_h * 0.66)
        if has_arrow:
            ax = pill_x + 22
            ay = pill_y + (pill_h // 2)
            if pill_dir == "up":
                parts.append(
                    f'<path d="M{ax} {ay + 8} L{ax + 16} {ay - 8} M{ax + 5} {ay - 8} L{ax + 16} {ay - 8} L{ax + 16} {ay + 3}" '
                    f'fill="none" stroke="{pill_fg}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
                )
            else:
                parts.append(
                    f'<path d="M{ax} {ay - 8} L{ax + 16} {ay + 8} M{ax + 16} {ay - 3} L{ax + 16} {ay + 8} L{ax + 5} {ay + 8}" '
                    f'fill="none" stroke="{pill_fg}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
                )
        parts.append(
            f'<text x="{text_x}" y="{text_y}" fill="{pill_fg}" font-family="{FONT_SANS}" font-size="30" font-weight="700" font-variant-numeric="tabular-nums">{html.escape(display_label)}</text>'
        )

    # Chart area (5 dotted gridlines + polyline + area + glow + endpoint dot)
    chart_top = layout["chart_top"]
    chart_bottom = layout["chart_bottom"]
    if len(series) >= 2:
        for gi in range(5):
            gy = round(chart_top + (chart_bottom - chart_top) * (gi / 4.0), 2)
            parts.append(
                f'<line x1="{m}" y1="{gy}" x2="{x_right}" y2="{gy}" stroke="#FFFFFF" stroke-opacity="0.14" stroke-width="1.5" stroke-dasharray="3 7"/>'
            )
        pts = _series_points(series, m, x_right, chart_top, chart_bottom)
        poly_str = " ".join(f"{px},{py}" for px, py in pts)
        area_d = f"M {pts[0][0]},{chart_bottom} " + " ".join(f"L {px},{py}" for px, py in pts) + f" L {pts[-1][0]},{chart_bottom} Z"
        parts.append(f'<path d="{area_d}" fill="url(#areaGrad{idx})"/>')
        parts.append(
            f'<polyline points="{poly_str}" fill="none" stroke="{accent_stroke}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" filter="url(#lineGlow{idx})"/>'
        )
        ex, ey = pts[-1]
        parts.append(f'<circle cx="{ex}" cy="{ey}" r="11" fill="{accent_stroke}" fill-opacity="0.22"/>')
        parts.append(f'<circle cx="{ex}" cy="{ey}" r="6" fill="{accent_stroke}"/>')

        # X-axis labels — size 26
        if dates:
            n_dates = len(dates)
            for di, dlabel in enumerate(dates):
                if n_dates == 1:
                    dx = m
                    anchor = "start"
                elif di == 0:
                    dx = m
                    anchor = "start"
                elif di == n_dates - 1:
                    dx = x_right
                    anchor = "end"
                else:
                    dx = round(m + (x_right - m) * (di / float(n_dates - 1)), 2)
                    anchor = "middle"
                parts.append(
                    f'<text x="{dx}" y="{layout["xaxis_y"]}" text-anchor="{anchor}" fill="{palette["ink_3"]}" font-family="{FONT_MONO}" font-size="26">{html.escape(dlabel)}</text>'
                )
    elif str(card.get("pattern") or "") == "evidence_insert":
        frame_h = chart_bottom - chart_top
        parts.append(
            f'<rect x="{m}" y="{chart_top}" width="{x_right - m}" height="{frame_h}" rx="8" fill="none" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="1"/>'
        )
        img_label = Path(str(card.get("image_path") or "evidencia.png")).name
        parts.append(
            f'<text x="{w // 2}" y="{chart_top + frame_h // 2}" text-anchor="middle" fill="{palette["ink_3"]}" font-family="{FONT_MONO}" font-size="26">{html.escape(img_label)}</text>'
        )

    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _build_animated_html(
    title: str,
    cards: list[dict[str, Any]],
    layout: dict[str, int],
    palette: dict[str, str],
    locale: str,
    fmt: str,
) -> str:
    """Build a self-contained offline HTML5 player with exact 6.0s @ 30fps choreography."""
    w = layout["width"]
    h = layout["height"]
    m = layout["margin"]
    x_right = w - m

    payload_cards: list[dict[str, Any]] = []
    for card in cards:
        variant = str(card.get("variant") or "accent").strip().lower()
        bg = palette["bg_dark"] if variant == "dark" else palette["bg_accent"]
        accent_stroke = palette["tint"] if variant == "dark" else "#FFFFFF"
        pill_bg = palette["tint"] if variant == "dark" else "#FFFFFF"
        pill_fg = palette["bg_dark"] if variant == "dark" else palette["bg_accent"]
        num_text, num_target = _card_display_value(card, locale)
        num_px = _choose_number_px(num_text, layout)
        pill_text, pill_dir = _resolve_card_pill(card, locale)
        raw_series = card.get("series") or []
        series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
        pts = _series_points(series, m, x_right, layout["chart_top"], layout["chart_bottom"])
        payload_cards.append(
            {
                "bg": bg,
                "accent_stroke": accent_stroke,
                "pill_bg": pill_bg,
                "pill_fg": pill_fg,
                "wordmark": str(card.get("wordmark") or "linkedin-ombra").strip(),
                "period": str(card.get("period") or "").strip(),
                "label": str(card.get("label") or "").strip(),
                "unit": str(card.get("unit") or "").strip(),
                "num_text": num_text,
                "num_target": num_target,
                "decimals": int(card.get("decimals") or 0),
                "num_px": num_px,
                "pill_text": pill_text.lstrip("↗↘ ").strip(),
                "pill_dir": pill_dir,
                "pts": pts,
                "dates": [str(d).strip() for d in (card.get("dates") or [])],
            }
        )

    import json

    cards_json = json.dumps(payload_cards, ensure_ascii=False)
    layout_json = json.dumps(layout)
    palette_json = json.dumps(palette)
    safe_title = html.escape(title)
    scale_hint = min(1.0, round(680.0 / h, 4))

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title} - Pieza animada 6s</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; min-height:100vh; background:#07090D; color:#F5F7FA; font-family:{FONT_SANS}; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:20px; gap:16px; }}
  .controls {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; justify-content:center; font-family:{FONT_MONO}; font-size:13px; }}
  button {{ background:#141923; color:#F5F7FA; border:1px solid #2A3242; border-radius:8px; padding:8px 14px; cursor:pointer; font-family:{FONT_MONO}; font-size:13px; }}
  button:hover {{ border-color:{palette["bg_accent"]}; }}
  button.active {{ background:{palette["bg_accent"]}; border-color:{palette["bg_accent"]}; color:#fff; }}
  .stage-wrap {{ width:{int(round(w * scale_hint))}px; height:{int(round(h * scale_hint))}px; position:relative; overflow:hidden; border-radius:6px; }}
  svg.stage {{ width:{w}px; height:{h}px; transform:scale({scale_hint}); transform-origin:top left; display:block; }}
  .meta {{ font-family:{FONT_MONO}; font-size:12px; color:#8A94A6; }}
</style>
</head>
<body>
<div class="controls" aria-label="Controles de reproducción">
  <button id="replayBtn" type="button">Replay 6s</button>
  <span id="slideButtons"></span>
  <span class="meta" id="phaseLabel">0.0s / 6.0s</span>
</div>
<div class="stage-wrap">
  <svg id="stage" class="stage" viewBox="0 0 {w} {h}" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg"></svg>
</div>
<script>
const CARDS = {cards_json};
const L = {layout_json};
const PAL = {palette_json};
const LOCALE = {json.dumps(locale)};
const FMT = {json.dumps(fmt)};
const FONT_SANS = {json.dumps(FONT_SANS)};
const FONT_MONO = {json.dumps(FONT_MONO)};

let activeIdx = 0;
let rafId = null;

function esc(s) {{
  return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}}

function fmtNum(val, decimals) {{
  const fixed = Number(val).toFixed(decimals || 0);
  const parts = fixed.split(".");
  if (LOCALE.startsWith("es")) {{
    parts[0] = parts[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ".");
    return parts.length > 1 ? parts[0] + "," + parts[1] : parts[0];
  }}
  parts[0] = parts[0].replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, ",");
  return parts.join(".");
}}

function easeOutCubic(t) {{
  return 1 - Math.pow(1 - t, 3);
}}

function renderSlide(idx) {{
  activeIdx = idx;
  const c = CARDS[idx];
  const m = L.margin;
  const xr = L.width - m;
  const svg = document.getElementById("stage");
  const hasPts = c.pts && c.pts.length >= 2;
  const hasArrow = c.pill_dir === "up" || c.pill_dir === "down";
  const textW = Math.max(90, Math.round(c.pill_text.length * 19.5));
  const pillW = textW + (hasArrow ? 78 : 48);
  const pillX = FMT === "9:16" ? m : (xr - pillW);
  const pillY = L.pill_y;
  const pillH = L.pill_h;
  const pillCx = pillX + pillW / 2;
  const pillCy = pillY + pillH / 2;

  let gridHtml = "";
  let lineHtml = "";
  let datesHtml = "";

  if (hasPts) {{
    for (let i = 0; i < 5; i++) {{
      const gy = (L.chart_top + (L.chart_bottom - L.chart_top) * (i / 4)).toFixed(2);
      gridHtml += `<line x1="${{m}}" y1="${{gy}}" x2="${{xr}}" y2="${{gy}}" stroke="#FFFFFF" stroke-opacity="0.14" stroke-width="1.5" stroke-dasharray="3 7"/>`;
    }}
    const poly = c.pts.map(p => `${{p[0]}},${{p[1]}}`).join(" ");
    const areaD = `M ${{c.pts[0][0]}},${{L.chart_bottom}} ` + c.pts.map(p => `L ${{p[0]}},${{p[1]}}`).join(" ") + ` L ${{c.pts[c.pts.length - 1][0]}},${{L.chart_bottom}} Z`;
    const last = c.pts[c.pts.length - 1];
    lineHtml = `
      <path id="areaPath" d="${{areaD}}" fill="url(#areaGrad)" opacity="0"/>
      <polyline id="mainLine" points="${{poly}}" fill="none" stroke="${{c.accent_stroke}}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" filter="url(#glow)"/>
      <circle id="endGlow" cx="${{last[0]}}" cy="${{last[1]}}" r="11" fill="${{c.accent_stroke}}" opacity="0"/>
      <circle id="endDot" cx="${{last[0]}}" cy="${{last[1]}}" r="6" fill="${{c.accent_stroke}}" opacity="0"/>
    `;
    const nd = c.dates.length;
    c.dates.forEach((d, di) => {{
      const dx = nd === 1 || di === 0 ? m : (di === nd - 1 ? xr : m + (xr - m) * (di / (nd - 1)));
      const anchor = di === 0 ? "start" : (di === nd - 1 ? "end" : "middle");
      datesHtml += `<text x="${{dx.toFixed(2)}}" y="${{L.xaxis_y}}" text-anchor="${{anchor}}" fill="${{PAL.ink_3}}" font-family="${{esc(FONT_MONO)}}" font-size="26">${{esc(d)}}</text>`;
    }});
  }}

  let pillHtml = "";
  if (c.pill_text) {{
    const ax = pillX + 22;
    const ay = pillY + pillH / 2;
    const arrowPath = c.pill_dir === "up"
      ? `M${{ax}} ${{ay + 8}} L${{ax + 16}} ${{ay - 8}} M${{ax + 5}} ${{ay - 8}} L${{ax + 16}} ${{ay - 8}} L${{ax + 16}} ${{ay + 3}}`
      : `M${{ax}} ${{ay - 8}} L${{ax + 16}} ${{ay + 8}} M${{ax + 16}} ${{ay - 3}} L${{ax + 16}} ${{ay + 8}} L${{ax + 5}} ${{ay + 8}}`;
    const arrowEl = hasArrow ? `<path d="${{arrowPath}}" fill="none" stroke="${{c.pill_fg}}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>` : "";
    const tx = pillX + (hasArrow ? 54 : 24);
    const ty = pillY + Math.round(pillH * 0.66);
    pillHtml = `<g id="pillGroup" opacity="0" transform="translate(${{pillCx}},${{pillCy}}) scale(0.9) translate(${{-pillCx}},${{-pillCy}})">
      <rect x="${{pillX}}" y="${{pillY}}" width="${{pillW}}" height="${{pillH}}" rx="12" fill="${{c.pill_bg}}"/>
      ${{arrowEl}}
      <text x="${{tx}}" y="${{ty}}" fill="${{c.pill_fg}}" font-family="${{esc(FONT_SANS)}}" font-size="30" font-weight="700">${{esc(c.pill_text)}}</text>
    </g>`;
  }}

  svg.innerHTML = `
    <defs>
      <linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${{c.accent_stroke}}" stop-opacity="0.15"/>
        <stop offset="100%" stop-color="${{c.accent_stroke}}" stop-opacity="0.0"/>
      </linearGradient>
      <filter id="glow" x="-10%" y="-10%" width="120%" height="120%">
        <feGaussianBlur stdDeviation="3.5" result="blur"/>
        <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
      </filter>
    </defs>
    <rect width="${{L.width}}" height="${{L.height}}" fill="${{c.bg}}"/>
    <text x="${{m}}" y="${{L.header_y}}" fill="${{PAL.ink_2}}" font-family="${{esc(FONT_MONO)}}" font-size="30" font-weight="500">${{esc(c.wordmark)}}</text>
    ${{c.period ? `<text x="${{xr}}" y="${{L.header_y}}" text-anchor="end" fill="${{PAL.ink_3}}" font-family="${{esc(FONT_MONO)}}" font-size="30">${{esc(c.period)}}</text>` : ""}}
    <text x="${{m}}" y="${{L.label_y}}" fill="${{PAL.ink_2}}" font-family="${{esc(FONT_SANS)}}" font-size="50" font-weight="500">${{esc(c.label)}}</text>
    <text id="heroNum" x="${{m}}" y="${{L.number_y}}" fill="${{PAL.ink}}" font-family="${{esc(FONT_SANS)}}" font-size="${{c.num_px}}" font-weight="700" letter-spacing="-0.03em">${{c.num_target !== null ? esc(fmtNum(0, c.decimals)) : esc(c.num_text)}}</text>
    ${{c.unit ? `<text x="${{m}}" y="${{L.unit_y}}" fill="${{PAL.ink_3}}" font-family="${{esc(FONT_MONO)}}" font-size="26">${{esc(c.unit)}}</text>` : ""}}
    ${{pillHtml}}
    ${{gridHtml}}
    ${{lineHtml}}
    ${{datesHtml}}
  `;

  document.querySelectorAll("#slideButtons button").forEach((b, bi) => {{
    b.classList.toggle("active", bi === idx);
  }});
  play6s(c, pillCx, pillCy);
}}

function play6s(c, pillCx, pillCy) {{
  if (rafId) cancelAnimationFrame(rafId);
  const line = document.getElementById("mainLine");
  const area = document.getElementById("areaPath");
  const endDot = document.getElementById("endDot");
  const endGlow = document.getElementById("endGlow");
  const pill = document.getElementById("pillGroup");
  const hero = document.getElementById("heroNum");
  const phase = document.getElementById("phaseLabel");
  const totalLen = line ? line.getTotalLength() : 0;
  if (line) {{
    line.style.strokeDasharray = `${{totalLen}}`;
    line.style.strokeDashoffset = `${{totalLen}}`;
  }}

  const start = performance.now();
  function tick(now) {{
    const t = Math.min(6.0, (now - start) / 1000);
    phase.textContent = `${{t.toFixed(1)}}s / 6.0s`;

    // 0.0 - 0.5s: grid still, number at 0
    // 0.5 - 4.5s: ease-out draw + numeric count-up
    const pDraw = Math.max(0, Math.min(1, (t - 0.5) / 4.0));
    const eDraw = easeOutCubic(pDraw);
    if (line) line.style.strokeDashoffset = `${{totalLen * (1 - eDraw)}}`;
    if (area) area.setAttribute("opacity", `${{(eDraw * 1.0).toFixed(3)}}`);
    if (hero && c.num_target !== null) {{
      hero.textContent = fmtNum(c.num_target * eDraw, c.decimals);
    }}

    // 4.5 - 5.0s: endpoint light-up
    const pDot = Math.max(0, Math.min(1, (t - 4.5) / 0.5));
    if (endDot) endDot.setAttribute("opacity", `${{pDot.toFixed(3)}}`);
    if (endGlow) endGlow.setAttribute("opacity", `${{(pDot * 0.22).toFixed(3)}}`);

    // 5.0 - 5.3s: pill scale(0.9 -> 1) + 200ms fade
    if (pill) {{
      const pScale = Math.max(0, Math.min(1, (t - 5.0) / 0.3));
      const pFade = Math.max(0, Math.min(1, (t - 5.0) / 0.2));
      const sc = 0.9 + 0.1 * easeOutCubic(pScale);
      pill.setAttribute("opacity", `${{pFade.toFixed(3)}}`);
      pill.setAttribute("transform", `translate(${{pillCx}},${{pillCy}}) scale(${{sc.toFixed(4)}}) translate(${{-pillCx}},${{-pillCy}})`);
    }}

    if (t < 6.0) {{
      rafId = requestAnimationFrame(tick);
    }}
  }}
  rafId = requestAnimationFrame(tick);
}}

const btnWrap = document.getElementById("slideButtons");
if (CARDS.length > 1) {{
  CARDS.forEach((_, idx) => {{
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = `Slide ${{idx + 1}}`;
    btn.onclick = () => renderSlide(idx);
    btnWrap.appendChild(btn);
  }});
}}
document.getElementById("replayBtn").onclick = () => renderSlide(activeIdx);
renderSlide(0);
</script>
</body>
</html>
"""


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


def _pdf_rounded_rect_ops(x: float, y: float, w: float, h: float, r: float) -> str:
    k = 0.55228475
    rk = r * k
    return (
        f"{x + r:.2f} {y:.2f} m "
        f"{x + w - r:.2f} {y:.2f} l "
        f"{x + w - r + rk:.2f} {y:.2f} {x + w:.2f} {y + r - rk:.2f} {x + w:.2f} {y + r:.2f} c "
        f"{x + w:.2f} {y + h - r:.2f} l "
        f"{x + w:.2f} {y + h - r + rk:.2f} {x + w - r + rk:.2f} {y + h:.2f} {x + w - r:.2f} {y + h:.2f} c "
        f"{x + r:.2f} {y + h:.2f} l "
        f"{x + r - rk:.2f} {y + h:.2f} {x:.2f} {y + h - r + rk:.2f} {x:.2f} {y + h - r:.2f} c "
        f"{x:.2f} {y + r:.2f} l "
        f"{x:.2f} {y + r - rk:.2f} {x + r - rk:.2f} {y:.2f} {x + r:.2f} {y:.2f} c h"
    )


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
    palette: dict[str, str],
    locale: str,
    fmt: str,
    author: str,
) -> bytes:
    """Build a zero-dependency vector PDF 1.4 matching exact @1080 coordinates."""
    w = layout["width"]
    h = layout["height"]
    m = layout["margin"]
    x_right = w - m

    objects: dict[int, bytes] = {}
    page_ids: list[int] = []

    for idx, card in enumerate(cards, start=1):
        page_id = 5 + (idx - 1) * 2
        content_id = page_id + 1
        page_ids.append(page_id)

        variant = str(card.get("variant") or "accent").strip().lower()
        bg_hex = palette["bg_dark"] if variant == "dark" else palette["bg_accent"]
        line_hex = palette["tint"] if variant == "dark" else "#FFFFFF"
        pill_bg_hex = palette["tint"] if variant == "dark" else "#FFFFFF"
        pill_fg_hex = palette["bg_dark"] if variant == "dark" else palette["bg_accent"]

        bg = _rgb_norm(bg_hex)
        lc = _rgb_norm(line_hex)
        pbg = _rgb_norm(pill_bg_hex)
        pfg = _rgb_norm(pill_fg_hex)

        wordmark = str(card.get("wordmark") or "linkedin-ombra").strip()
        period = str(card.get("period") or "").strip()
        label = str(card.get("label") or "").strip()
        unit = str(card.get("unit") or "").strip()
        num_text, _ = _card_display_value(card, locale)
        num_px = _choose_number_px(num_text, layout)
        pill_text, pill_dir = _resolve_card_pill(card, locale)
        raw_series = card.get("series") or []
        series = [float(x) for x in raw_series if isinstance(x, (int, float)) and not isinstance(x, bool)]
        dates = [str(d).strip() for d in (card.get("dates") or [])]

        ops: list[str | bytes] = []
        # Full-bleed background
        ops.append(f"{bg[0]} {bg[1]} {bg[2]} rg 0 0 {w} {h} re f")

        # Header wordmark & period (PDF y = h - svg_y)
        hy = h - layout["header_y"]
        ops.append(f"BT /F3 30 Tf 0.90 0.92 0.96 rg 1 0 0 1 {m} {hy} Tm")
        ops.append(b"(" + _pdf_escape_winansi(wordmark) + b") Tj ET")
        if period:
            est_w = len(period) * 18.0
            ops.append(f"BT /F3 30 Tf 0.80 0.84 0.90 rg 1 0 0 1 {x_right - est_w:.1f} {hy} Tm")
            ops.append(b"(" + _pdf_escape_winansi(period) + b") Tj ET")

        # Label (50px)
        ly = h - layout["label_y"]
        ops.append(f"BT /F2 50 Tf 0.92 0.94 0.98 rg 1 0 0 1 {m} {ly} Tm")
        ops.append(b"(" + _pdf_escape_winansi(label) + b") Tj ET")

        # Hero number
        if num_text:
            ny = h - layout["number_y"]
            ops.append(f"BT /F2 {num_px} Tf 1 1 1 rg 1 0 0 1 {m} {ny} Tm")
            ops.append(b"(" + _pdf_escape_winansi(num_text) + b") Tj ET")

        # Unit (26px)
        if unit:
            uy = h - layout["unit_y"]
            ops.append(f"BT /F3 26 Tf 0.80 0.84 0.90 rg 1 0 0 1 {m} {uy} Tm")
            ops.append(b"(" + _pdf_escape_winansi(unit) + b") Tj ET")

        # Rounded inverted pill + vector 2px arrow
        if pill_text:
            display_label = pill_text.lstrip("↗↘ ").strip()
            has_arrow = pill_dir in ("up", "down")
            text_w = max(90, int(len(display_label) * 19.5))
            pill_w = text_w + (78 if has_arrow else 48)
            pill_h = layout["pill_h"]
            pill_x = m if fmt == "9:16" else (x_right - pill_w)
            pill_y_pdf = h - (layout["pill_y"] + pill_h)
            ops.append(f"{pbg[0]} {pbg[1]} {pbg[2]} rg " + _pdf_rounded_rect_ops(pill_x, pill_y_pdf, pill_w, pill_h, 12) + " f")
            if has_arrow:
                ax = pill_x + 22
                ay = pill_y_pdf + pill_h * 0.5
                ops.append(f"{pfg[0]} {pfg[1]} {pfg[2]} RG 2.2 w 1 J 1 j")
                if pill_dir == "up":
                    ops.append(f"{ax:.1f} {ay - 8:.1f} m {ax + 16:.1f} {ay + 8:.1f} l S")
                    ops.append(f"{ax + 5:.1f} {ay + 8:.1f} m {ax + 16:.1f} {ay + 8:.1f} l {ax + 16:.1f} {ay - 3:.1f} l S")
                else:
                    ops.append(f"{ax:.1f} {ay + 8:.1f} m {ax + 16:.1f} {ay - 8:.1f} l S")
                    ops.append(f"{ax + 16:.1f} {ay + 3:.1f} m {ax + 16:.1f} {ay - 8:.1f} l {ax + 5:.1f} {ay - 8:.1f} l S")
            tx = pill_x + (54 if has_arrow else 24)
            ty = pill_y_pdf + pill_h * 0.34
            ops.append(f"BT /F2 30 Tf {pfg[0]} {pfg[1]} {pfg[2]} rg 1 0 0 1 {tx:.1f} {ty:.1f} Tm")
            ops.append(b"(" + _pdf_escape_winansi(display_label) + b") Tj ET")

        # Dotted gridlines + vector polyline + endpoint circle
        if len(series) >= 2:
            ops.append("q [2 6] 0 d 1.2 w 0.45 0.55 0.72 RG")
            for gi in range(5):
                gy_svg = layout["chart_top"] + (layout["chart_bottom"] - layout["chart_top"]) * (gi / 4.0)
                gy_pdf = h - gy_svg
                ops.append(f"{m} {gy_pdf:.2f} m {x_right} {gy_pdf:.2f} l S")
            ops.append("Q")

            pts = _series_points(series, m, x_right, layout["chart_top"], layout["chart_bottom"])
            ops.append(f"{lc[0]} {lc[1]} {lc[2]} RG 2 w 1 J 1 j")
            first_x, first_y = pts[0]
            path_cmds = [f"{first_x:.2f} {h - first_y:.2f} m"]
            for px, py in pts[1:]:
                path_cmds.append(f"{px:.2f} {h - py:.2f} l")
            ops.append(" ".join(path_cmds) + " S")

            ex, ey = pts[-1]
            ops.append(f"{lc[0]} {lc[1]} {lc[2]} rg " + _pdf_circle_ops(ex, h - ey, 6.5) + " f")

            if dates:
                nd = len(dates)
                xy_pdf = h - layout["xaxis_y"]
                for di, dlabel in enumerate(dates):
                    est = len(dlabel) * 15.6
                    if di == 0:
                        dx = float(m)
                    elif di == nd - 1:
                        dx = float(x_right) - est
                    else:
                        dx = m + (x_right - m) * (di / float(nd - 1)) - est * 0.5
                    ops.append(f"BT /F3 26 Tf 0.80 0.84 0.90 rg 1 0 0 1 {dx:.1f} {xy_pdf:.1f} Tm")
                    ops.append(b"(" + _pdf_escape_winansi(dlabel) + b") Tj ET")

        stream_parts: list[bytes] = []
        for op in ops:
            stream_parts.append((op if isinstance(op, bytes) else op.encode("latin-1")) + b"\n")
        stream_data = b"".join(stream_parts)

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

    # Patch F3 object reference in each page dict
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
    """Validate spec and write static SVGs, 6s animated HTML5 player, and vector PDF 1.4."""
    merged_spec = dict(spec) if isinstance(spec, dict) else {}
    if config and isinstance(config, dict):
        vis_cfg = config.get("visual", {}) if isinstance(config.get("visual"), dict) else {}
        if not merged_spec.get("accent_hex") and vis_cfg.get("accent_hex"):
            merged_spec["accent_hex"] = vis_cfg["accent_hex"]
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
        }

    cards, fmt, locale, accent_hex, _ = _normalize_cards(merged_spec)
    layout = CANVAS_FORMATS[fmt]
    palette = derive_monochrome_palette(accent_hex)
    title = str(merged_spec.get("title") or cards[0].get("label") or "pieza-visual").strip()
    slug = slugify(str(merged_spec.get("slug") or title), fallback="pieza-visual")
    author = str(merged_spec.get("author") or "linkedin-ombra").strip()

    target_dir = Path(out_dir).expanduser().resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    svg_paths: list[str] = []
    for idx, card in enumerate(cards, start=1):
        svg_text = _render_card_svg(card, idx, layout, palette, locale, fmt)
        svg_path = target_dir / f"slide-{idx:02d}.svg"
        svg_path.write_text(svg_text, encoding="utf-8")
        svg_paths.append(str(svg_path))

    html_path = target_dir / f"{slug}-animado-6s.html"
    html_text = _build_animated_html(title, cards, layout, palette, locale, fmt)
    html_path.write_text(html_text, encoding="utf-8")

    pdf_path = target_dir / f"{slug}-visual.pdf"
    pdf_bytes = _build_visual_pdf_bytes(title, cards, layout, palette, locale, fmt, author)
    pdf_path.write_bytes(pdf_bytes)

    return {
        "ok": True,
        "errors": [],
        "slug": slug,
        "format": fmt,
        "locale": locale,
        "card_count": len(cards),
        "palette": palette,
        "svg_paths": svg_paths,
        "html_path": str(html_path),
        "pdf_path": str(pdf_path),
        "pdf_bytes": len(pdf_bytes),
    }
