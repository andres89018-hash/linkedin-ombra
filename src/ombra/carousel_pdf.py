# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Zero-dependency vertical 4:5 (or square 1:1) carousel PDF 1.4 and HTML preview builder."""

from __future__ import annotations

import datetime as dt
import html
import re
import textwrap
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

_MISSING_EVIDENCE_RE = re.compile(r"\[FALTA_EVIDENCIA\s*:", re.IGNORECASE)

_SLIDE_TYPE_META: dict[str, dict[str, str]] = {
    "cover": {"kicker": "GUIA PRACTICA", "accent": ""},
    "problem": {"kicker": "EL PROBLEMA", "accent": "#FB7185"},
    "step": {"kicker": "PASO", "accent": ""},
    "proof": {"kicker": "EVIDENCIA", "accent": "#2DD4BF"},
    "cta": {"kicker": "SIGUIENTE PASO", "accent": ""},
}


def _hex_to_rgb_norm(color: str, fallback: tuple[float, float, float]) -> tuple[float, float, float]:
    raw = str(color or "").strip().lstrip("#")
    if len(raw) == 6:
        try:
            r = int(raw[0:2], 16) / 255.0
            g = int(raw[2:4], 16) / 255.0
            b = int(raw[4:6], 16) / 255.0
            return (round(r, 4), round(g, 4), round(b, 4))
        except ValueError:
            pass
    return fallback


def _pdf_escape_winansi(text: str) -> bytes:
    """Encode text to Windows-1252 (WinAnsiEncoding) and escape PDF literal string chars."""
    sanitized = (
        text.replace("\u2014", "-")
        .replace("\u2013", "-")
        .replace("\u2018", "'")
        .replace("\u2019", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2026", "...")
        .replace("\u00a0", " ")
    )
    raw = sanitized.encode("cp1252", errors="replace")
    out = bytearray()
    for byte in raw:
        if byte in (0x5C, 0x28, 0x29):  # \, (, )
            out.append(0x5C)
            out.append(byte)
        elif byte == 0x0A:
            out.extend(b"\\n")
        elif byte == 0x0D:
            out.extend(b"\\r")
        else:
            out.append(byte)
    return bytes(out)


def _slide_text_parts(slide: dict[str, Any], idx: int) -> tuple[str, str, str, str, str]:
    """Return (slide_type, kicker, title, body, step_num) normalized for rendering."""
    stype = str(slide.get("type") or "").strip().lower()
    if stype not in _SLIDE_TYPE_META:
        if idx == 1:
            stype = "cover"
        else:
            stype = "step"

    title = str(slide.get("title") or "").strip()
    body = str(slide.get("body") or slide.get("subtitle") or "").strip()
    raw_kicker = str(slide.get("kicker") or "").strip()
    if raw_kicker:
        kicker = raw_kicker.upper()
    else:
        kicker = _SLIDE_TYPE_META[stype]["kicker"]

    step_num = ""
    if stype == "step":
        m = re.match(r"^\s*(\d{1,2})[.)\-:]\s*", title)
        if m:
            step_num = f"{int(m.group(1)):02d}"
            title = title[m.end():].strip() or title
        else:
            explicit_num = str(slide.get("number") or slide.get("step") or "").strip()
            step_num = f"{int(explicit_num):02d}" if explicit_num.isdigit() else f"{idx:02d}"
        if not raw_kicker:
            kicker = f"PASO {step_num}"

    return stype, kicker, title, body, step_num


def _resolve_slide_accent_hex(stype: str, base_accent_hex: str) -> str:
    override = _SLIDE_TYPE_META.get(stype, {}).get("accent", "")
    return override if override else base_accent_hex


def _validate_slides_spec(spec: dict[str, Any], allow_missing: bool) -> list[str]:
    errors: list[str] = []
    if not isinstance(spec, dict):
        return ["slides_spec debe ser un objeto JSON."]

    slides = spec.get("slides", [])
    if not isinstance(slides, list):
        return ["slides_spec['slides'] debe ser una lista."]

    if len(slides) < 4 or len(slides) > 10:
        errors.append(f"El carrusel debe tener entre 4 y 10 láminas (recibido: {len(slides)}).")

    for idx, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict):
            errors.append(f"Lámina {idx}: debe ser un objeto JSON.")
            continue
        title = str(slide.get("title", "")).strip()
        body = str(slide.get("body", slide.get("subtitle", ""))).strip()
        kicker = str(slide.get("kicker", "")).strip()
        combined = " ".join(p for p in (kicker, title, body) if p)

        if not title:
            errors.append(f"Lámina {idx}: falta el título.")
        else:
            title_words = len(title.split())
            if title_words > 10:
                errors.append(f"Lámina {idx}: título demasiado largo ({title_words} palabras; máx 10).")
            title_lines = textwrap.wrap(title, width=22)
            if len(title_lines) > 5:
                errors.append(
                    f"Lámina {idx}: título excede las líneas permitidas ({len(title_lines)} líneas envueltas; máx 5)."
                )
        if body:
            body_words = len(body.split())
            if body_words > 45:
                errors.append(f"Lámina {idx}: cuerpo demasiado largo ({body_words} palabras; máx 45).")
            body_lines = textwrap.wrap(body, width=35)
            if len(body_lines) > 11:
                errors.append(
                    f"Lámina {idx}: cuerpo excede las líneas permitidas ({len(body_lines)} líneas envueltas; máx 11)."
                )
        if not allow_missing and _MISSING_EVIDENCE_RE.search(combined):
            errors.append(
                f"Lámina {idx}: contiene marcador sin resolver [FALTA_EVIDENCIA: ...]."
            )

    return errors


def _build_pdf_bytes(
    slides: list[dict[str, Any]],
    width: int,
    height: int,
    author: str,
    accent_hex: str,
    footer_default: str = "",
    title: str = "carrusel-ombra",
) -> tuple[bytes, list[str]]:
    """Create a valid PDF 1.4 document with editorial card layouts and zero external dependencies."""
    warnings: list[str] = []
    bg = (0.043, 0.051, 0.067)          # #0B0D11
    card = (0.075, 0.090, 0.125)        # #131720
    panel = (0.098, 0.118, 0.165)       # #191E2A
    border = (0.145, 0.173, 0.231)      # #252C3B
    track = (0.125, 0.149, 0.200)       # #202633
    text_main = (0.95, 0.96, 0.98)
    text_muted = (0.66, 0.72, 0.81)
    default_accent = _hex_to_rgb_norm(accent_hex, (0.655, 0.545, 0.980))

    objects: dict[int, bytes] = {}
    page_ids: list[int] = []

    card_x = 64
    card_bottom = 72
    card_top = height - 72
    card_w = width - card_x * 2
    card_h = card_top - card_bottom
    pad_x = card_x + 48
    inner_w = card_w - 96
    total = len(slides)

    for idx, slide in enumerate(slides, start=1):
        page_id = 5 + (idx - 1) * 2
        content_id = page_id + 1
        page_ids.append(page_id)

        stype, kicker, title, body, step_num = _slide_text_parts(slide, idx)
        slide_accent_hex = _resolve_slide_accent_hex(stype, accent_hex)
        accent = _hex_to_rgb_norm(slide_accent_hex, default_accent)
        footer_left = str(slide.get("footer") or footer_default or author or "linkedin-ombra").strip()
        counter_label = f"{idx:02d} / {total:02d}"

        ops: list[str | bytes] = []

        # 1. Full-bleed dark editorial background
        ops.append(f"{bg[0]} {bg[1]} {bg[2]} rg 0 0 {width} {height} re f")

        # 2. Card border + card surface
        ops.append(f"{border[0]} {border[1]} {border[2]} rg {card_x - 2} {card_bottom - 2} {card_w + 4} {card_h + 4} re f")
        ops.append(f"{card[0]} {card[1]} {card[2]} rg {card_x} {card_bottom} {card_w} {card_h} re f")

        # 3. Top progress bar track + proportional accent fill
        bar_h = 10
        ops.append(f"{track[0]} {track[1]} {track[2]} rg {card_x} {card_top - bar_h} {card_w} {bar_h} re f")
        fill_w = max(40, int(round(card_w * (idx / max(1, total)))))
        ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {card_x} {card_top - bar_h} {fill_w} {bar_h} re f")

        # 4. Left vertical accent rail
        ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {card_x} {card_bottom} 8 {card_h - bar_h} re f")

        # 5. Top-left kicker chip + top-right slide counter badge
        ops.append(f"{panel[0]} {panel[1]} {panel[2]} rg {pad_x} {card_top - 102} 10 28 re f")
        ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x} {card_top - 102} 8 28 re f")
        ops.append("BT")
        ops.append("/F2 21 Tf")
        ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg")
        ops.append(f"1 0 0 1 {pad_x + 22} {card_top - 96} Tm")
        ops.append(b"(" + _pdf_escape_winansi(kicker[:28]) + b") Tj")
        ops.append("ET")

        badge_w = 132
        badge_h = 46
        badge_x = card_x + card_w - 48 - badge_w
        badge_y = card_top - 110
        ops.append(f"{border[0]} {border[1]} {border[2]} rg {badge_x - 1} {badge_y - 1} {badge_w + 2} {badge_h + 2} re f")
        ops.append(f"{panel[0]} {panel[1]} {panel[2]} rg {badge_x} {badge_y} {badge_w} {badge_h} re f")
        ops.append("BT")
        ops.append("/F2 20 Tf")
        ops.append(f"{text_main[0]} {text_main[1]} {text_main[2]} rg")
        ops.append(f"1 0 0 1 {badge_x + 26} {badge_y + 15} Tm")
        ops.append(b"(" + _pdf_escape_winansi(counter_label) + b") Tj")
        ops.append("ET")

        # 6. Structured body per slide type
        y_cursor = card_top - 220

        if stype == "cover":
            title_size = 62 if width >= 1000 else 50
            title_lines = textwrap.wrap(title, width=18)[:5]
            y_cursor = card_top - 250
            for line in title_lines:
                ops.append("BT")
                ops.append(f"/F2 {title_size} Tf")
                ops.append(f"{text_main[0]} {text_main[1]} {text_main[2]} rg")
                ops.append(f"1 0 0 1 {pad_x} {y_cursor} Tm")
                ops.append(b"(" + _pdf_escape_winansi(line) + b") Tj")
                ops.append("ET")
                y_cursor -= int(title_size * 1.18)

            div_y = max(card_bottom + 360, y_cursor - 18)
            ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x} {div_y} 180 6 re f")

            if body:
                sub_lines = textwrap.wrap(body, width=36)[:4]
                box_h = 64 + len(sub_lines) * 44
                box_y = max(card_bottom + 150, div_y - 54 - box_h)
                ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x - 2} {box_y - 2} {inner_w + 4} {box_h + 4} re f")
                ops.append(f"{panel[0]} {panel[1]} {panel[2]} rg {pad_x} {box_y} {inner_w} {box_h} re f")
                ty = box_y + box_h - 48
                for line in sub_lines:
                    ops.append("BT")
                    ops.append("/F1 31 Tf")
                    ops.append(f"{text_main[0]} {text_main[1]} {text_main[2]} rg")
                    ops.append(f"1 0 0 1 {pad_x + 30} {ty} Tm")
                    ops.append(b"(" + _pdf_escape_winansi(line) + b") Tj")
                    ops.append("ET")
                    ty -= 44

        elif stype == "step":
            # Large step badge box
            box_sz = 112
            badge_top_y = card_top - 165
            ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x} {badge_top_y - box_sz} {box_sz} {box_sz} re f")
            ops.append("BT")
            ops.append("/F2 52 Tf")
            ops.append(f"{bg[0]} {bg[1]} {bg[2]} rg")
            ops.append(f"1 0 0 1 {pad_x + 24} {badge_top_y - 76} Tm")
            ops.append(b"(" + _pdf_escape_winansi(step_num or f"{idx:02d}") + b") Tj")
            ops.append("ET")

            title_size = 50 if width >= 1000 else 42
            title_lines = textwrap.wrap(title, width=22)[:4]
            y_cursor = badge_top_y - box_sz - 68
            for line in title_lines:
                ops.append("BT")
                ops.append(f"/F2 {title_size} Tf")
                ops.append(f"{text_main[0]} {text_main[1]} {text_main[2]} rg")
                ops.append(f"1 0 0 1 {pad_x} {y_cursor} Tm")
                ops.append(b"(" + _pdf_escape_winansi(line) + b") Tj")
                ops.append("ET")
                y_cursor -= int(title_size * 1.2)

            if body:
                b_lines = textwrap.wrap(body, width=36)[:8]
                card_bh = 68 + len(b_lines) * 44
                card_by = max(card_bottom + 140, y_cursor - 20 - card_bh)
                ops.append(f"{border[0]} {border[1]} {border[2]} rg {pad_x - 2} {card_by - 2} {inner_w + 4} {card_bh + 4} re f")
                ops.append(f"{panel[0]} {panel[1]} {panel[2]} rg {pad_x} {card_by} {inner_w} {card_bh} re f")
                ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x} {card_by} 6 {card_bh} re f")
                ty = card_by + card_bh - 50
                for line in b_lines:
                    ops.append("BT")
                    ops.append("/F1 31 Tf")
                    ops.append(f"{text_muted[0]} {text_muted[1]} {text_muted[2]} rg")
                    ops.append(f"1 0 0 1 {pad_x + 30} {ty} Tm")
                    ops.append(b"(" + _pdf_escape_winansi(line) + b") Tj")
                    ops.append("ET")
                    ty -= 44

        else:
            # problem / proof / cta structured card
            title_size = 52 if width >= 1000 else 44
            title_lines = textwrap.wrap(title, width=21)[:4]
            y_cursor = card_top - 220
            for line in title_lines:
                ops.append("BT")
                ops.append(f"/F2 {title_size} Tf")
                ops.append(f"{text_main[0]} {text_main[1]} {text_main[2]} rg")
                ops.append(f"1 0 0 1 {pad_x} {y_cursor} Tm")
                ops.append(b"(" + _pdf_escape_winansi(line) + b") Tj")
                ops.append("ET")
                y_cursor -= int(title_size * 1.2)

            div_y = max(card_bottom + 360, y_cursor - 14)
            ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x} {div_y} 130 5 re f")

            if body:
                b_lines = textwrap.wrap(body, width=35)[:8]
                box_h = 74 + len(b_lines) * 44
                box_y = max(card_bottom + 145, div_y - 44 - box_h)
                ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x - 2} {box_y - 2} {inner_w + 4} {box_h + 4} re f")
                ops.append(f"{panel[0]} {panel[1]} {panel[2]} rg {pad_x} {box_y} {inner_w} {box_h} re f")
                # Top mini strip on CTA / Proof cards
                if stype in ("proof", "cta"):
                    ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x} {box_y + box_h - 8} {inner_w} 8 re f")
                else:
                    ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg {pad_x} {box_y} 8 {box_h} re f")
                ty = box_y + box_h - 54
                for line in b_lines:
                    ops.append("BT")
                    ops.append("/F1 31 Tf")
                    text_color = text_main if stype in ("proof", "cta") else text_muted
                    ops.append(f"{text_color[0]} {text_color[1]} {text_color[2]} rg")
                    ops.append(f"1 0 0 1 {pad_x + 32} {ty} Tm")
                    ops.append(b"(" + _pdf_escape_winansi(line) + b") Tj")
                    ops.append("ET")
                    ty -= 44

        # 7. Footer rule + signature + slide counter
        ops.append(f"{border[0]} {border[1]} {border[2]} rg {pad_x} {card_bottom + 90} {inner_w} 2 re f")
        ops.append("BT")
        ops.append("/F1 20 Tf")
        ops.append(f"{text_muted[0]} {text_muted[1]} {text_muted[2]} rg")
        ops.append(f"1 0 0 1 {pad_x} {card_bottom + 42} Tm")
        ops.append(b"(" + _pdf_escape_winansi(footer_left[:46]) + b") Tj")
        ops.append("ET")

        ops.append("BT")
        ops.append("/F2 20 Tf")
        ops.append(f"{accent[0]} {accent[1]} {accent[2]} rg")
        ops.append(f"1 0 0 1 {card_x + card_w - 48 - 90} {card_bottom + 42} Tm")
        ops.append(b"(" + _pdf_escape_winansi(counter_label) + b") Tj")
        ops.append("ET")

        stream_parts: list[bytes] = []
        for op in ops:
            if isinstance(op, bytes):
                stream_parts.append(op + b"\n")
            else:
                stream_parts.append(op.encode("latin-1") + b"\n")
        stream_data = b"".join(stream_parts)

        objects[content_id] = (
            f"<< /Length {len(stream_data)} >>\nstream\n".encode("latin-1")
            + stream_data
            + b"endstream"
        )
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {width} {height}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> "
            f"/Contents {content_id} 0 R >>"
        ).encode("latin-1")

    objects[3] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>"
    objects[4] = b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"
    kids_str = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[2] = f"<< /Type /Pages /Kids [{kids_str}] /Count {len(page_ids)} >>".encode("latin-1")
    objects[1] = b"<< /Type /Catalog /Pages 2 0 R >>"

    info_id = max(objects.keys()) + 1
    creation_stamp = dt.datetime.now().strftime("D:%Y%m%d%H%M%S")
    objects[info_id] = (
        b"<< /Title ("
        + _pdf_escape_winansi(title)
        + b") /Author ("
        + _pdf_escape_winansi(author or "linkedin-ombra")
        + b") /Producer (linkedin-ombra) /CreationDate ("
        + creation_stamp.encode("latin-1")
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
    return bytes(out), warnings


def _build_preview_html(
    title: str,
    slides: list[dict[str, Any]],
    author: str,
    accent_hex: str,
    aspect: str,
    footer_default: str = "",
) -> str:
    ratio_css = "1 / 1" if aspect == "1:1" else "4 / 5"
    total = len(slides)
    cards: list[str] = []

    for idx, slide in enumerate(slides, start=1):
        stype, kicker_raw, stitle_raw, body_raw, step_num = _slide_text_parts(slide, idx)
        slide_accent = html.escape(_resolve_slide_accent_hex(stype, accent_hex), quote=True)
        progress_pct = round((idx / max(1, total)) * 100, 1)
        kicker = html.escape(kicker_raw)
        stitle = html.escape(stitle_raw)
        body_html = "".join(
            f"<p>{html.escape(p.strip())}</p>" for p in body_raw.split("\n") if p.strip()
        )
        footer_left = html.escape(str(slide.get("footer") or footer_default or author or "linkedin-ombra"))
        counter_label = f"{idx:02d} / {total:02d}"

        if stype == "cover":
            content_html = f"""
  <h2 class="title-cover">{stitle}</h2>
  <div class="divider"></div>
  <div class="cover-pill">{body_html or f"<p>{footer_left}</p>"}</div>"""
        elif stype == "step":
            badge = html.escape(step_num or f"{idx:02d}")
            content_html = f"""
  <div class="step-badge">{badge}</div>
  <h2 class="title-step">{stitle}</h2>
  <div class="body-card">{body_html}</div>"""
        elif stype == "problem":
            content_html = f"""
  <h2 class="title-std">{stitle}</h2>
  <div class="divider"></div>
  <div class="body-card problem-card">{body_html}</div>"""
        elif stype == "proof":
            content_html = f"""
  <h2 class="title-std">{stitle}</h2>
  <div class="divider"></div>
  <div class="body-card proof-card">{body_html}</div>"""
        else:  # cta
            content_html = f"""
  <h2 class="title-std">{stitle}</h2>
  <div class="divider"></div>
  <div class="body-card cta-card">{body_html}</div>"""

        cards.append(
            f"""<article class="slide slide-{stype}" style="aspect-ratio:{ratio_css};--slide-accent:{slide_accent};">
  <div class="progress-track"><div class="progress-fill" style="width:{progress_pct}%;"></div></div>
  <div class="rail"></div>
  <div class="slide-head">
    <span class="kicker">{kicker}</span>
    <span class="counter-badge">{counter_label}</span>
  </div>
  <div class="slide-main">{content_html}
  </div>
  <footer><span>{footer_left}</span><strong>{counter_label}</strong></footer>
</article>"""
        )

    safe_title = html.escape(title)
    safe_accent = html.escape(accent_hex, quote=True)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_title} - Vista previa</title>
<style>
  :root {{ --bg:#0B0D11; --surface:#131720; --panel:#191E2A; --border:#252C3B; --ink:#F3F5F8; --muted:#A6B3C8; --accent:{safe_accent}; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:32px 24px 64px; background:var(--bg); color:var(--ink); font-family:'Plus Jakarta Sans',system-ui,sans-serif; }}
  header {{ max-width:1280px; margin:0 auto 28px; display:flex; justify-content:space-between; align-items:center; gap:16px; flex-wrap:wrap; }}
  h1 {{ font-size:22px; margin:0; }}
  .meta {{ color:var(--muted); font-size:13px; }}
  .grid {{ max-width:1280px; margin:0 auto; display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:24px; }}
  .slide {{ position:relative; background:var(--surface); border:1px solid var(--border); border-radius:16px; padding:26px 24px 20px 30px; display:flex; flex-direction:column; overflow:hidden; page-break-inside:avoid; box-shadow:0 18px 40px rgba(0,0,0,0.32); }}
  .progress-track {{ position:absolute; top:0; left:0; right:0; height:6px; background:#202633; }}
  .progress-fill {{ height:100%; background:var(--slide-accent); }}
  .rail {{ position:absolute; top:6px; bottom:0; left:0; width:6px; background:var(--slide-accent); }}
  .slide-head {{ display:flex; justify-content:space-between; align-items:center; gap:10px; margin-bottom:18px; }}
  .kicker {{ font-size:10.5px; letter-spacing:0.12em; font-weight:700; color:var(--slide-accent); padding-left:10px; border-left:3px solid var(--slide-accent); }}
  .counter-badge {{ font-size:11px; font-weight:700; color:var(--ink); background:var(--panel); border:1px solid var(--border); border-radius:999px; padding:4px 10px; }}
  .slide-main {{ flex:1; display:flex; flex-direction:column; justify-content:center; gap:12px; }}
  .title-cover {{ font-size:30px; line-height:1.12; margin:0; letter-spacing:-0.015em; }}
  .title-step {{ font-size:24px; line-height:1.18; margin:0; }}
  .title-std {{ font-size:25px; line-height:1.16; margin:0; }}
  .divider {{ width:64px; height:4px; background:var(--slide-accent); border-radius:99px; }}
  .step-badge {{ width:54px; height:54px; border-radius:12px; background:var(--slide-accent); color:#0B0D11; font-size:24px; font-weight:800; display:flex; align-items:center; justify-content:center; }}
  .cover-pill {{ background:var(--panel); border:1px solid var(--slide-accent); border-radius:12px; padding:14px 16px; color:var(--ink); font-size:14.5px; line-height:1.45; }}
  .body-card {{ background:var(--panel); border:1px solid var(--border); border-left:4px solid var(--slide-accent); border-radius:12px; padding:14px 16px; font-size:14px; line-height:1.5; color:var(--muted); }}
  .problem-card {{ border-left-color:#FB7185; }}
  .proof-card {{ border-left:1px solid #2DD4BF; border-top:4px solid #2DD4BF; color:var(--ink); }}
  .cta-card {{ border:1px solid var(--slide-accent); border-top:4px solid var(--slide-accent); color:var(--ink); }}
  .cover-pill p, .body-card p {{ margin:0 0 8px; }}
  .cover-pill p:last-child, .body-card p:last-child {{ margin-bottom:0; }}
  footer {{ margin-top:16px; padding-top:12px; border-top:1px solid var(--border); display:flex; justify-content:space-between; font-size:11.5px; color:var(--muted); }}
  footer strong {{ color:var(--slide-accent); }}
  @media print {{ body {{ background:#fff; padding:0; }} header {{ display:none; }} .grid {{ display:block; }} .slide {{ margin:0 auto 12px; max-width:460px; break-after:page; box-shadow:none; }} }}
</style>
</head>
<body>
<header>
  <h1>{safe_title}</h1>
  <span class="meta">{total} láminas ({aspect}) · linkedin-ombra</span>
</header>
<main class="grid">
{chr(10).join(cards)}
</main>
</body>
</html>
"""


def build_carousel(
    slides_spec: dict[str, Any],
    out_dir: str | Path,
    allow_missing: bool = False,
) -> dict[str, Any]:
    """Validate slides spec and write both a zero-dep PDF 1.4 and HTML preview."""
    errors = _validate_slides_spec(slides_spec, allow_missing=allow_missing)
    if errors:
        return {
            "ok": False,
            "errors": errors,
            "slide_count": len(slides_spec.get("slides", [])) if isinstance(slides_spec, dict) else 0,
            "pdf_path": None,
            "html_path": None,
        }

    slides = slides_spec["slides"]
    title = str(slides_spec.get("title") or "carrusel-ombra").strip()
    slug = slugify(title, fallback="carrusel-ombra")
    author = str(slides_spec.get("author") or "linkedin-ombra").strip()
    footer_default = str(slides_spec.get("footer") or author).strip()
    accent_hex = str(slides_spec.get("accent_hex") or "#A78BFA").strip()
    aspect = str(slides_spec.get("aspect") or "4:5").strip()
    width, height = (1080, 1080) if aspect == "1:1" else (1080, 1350)

    target_dir = Path(out_dir).expanduser().resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    pdf_path = target_dir / f"{slug}.pdf"
    html_path = target_dir / f"{slug}-preview.html"

    pdf_bytes, warnings = _build_pdf_bytes(
        slides,
        width=width,
        height=height,
        author=author,
        accent_hex=accent_hex,
        footer_default=footer_default,
        title=title,
    )
    pdf_path.write_bytes(pdf_bytes)

    preview_html = _build_preview_html(
        title=title,
        slides=slides,
        author=author,
        accent_hex=accent_hex,
        aspect=aspect,
        footer_default=footer_default,
    )
    html_path.write_text(preview_html, encoding="utf-8")

    return {
        "ok": True,
        "errors": [],
        "warnings": warnings,
        "truncated": bool(warnings),
        "slide_count": len(slides),
        "aspect": aspect,
        "width": width,
        "height": height,
        "pdf_path": str(pdf_path),
        "pdf_bytes": len(pdf_bytes),
        "html_path": str(html_path),
    }
