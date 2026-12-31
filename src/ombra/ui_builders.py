# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""High-craft single-file Dark Editorial HTML dashboards for Studio and Comment Cockpit."""

from __future__ import annotations

import html
import json
import re
from typing import Any

from .comment_engine import lint_comment, lint_comment_batch
from .config import SPEED_DEFAULTS
from .humanizer import evaluate_post


_FORMAT_LABELS: dict[str, str] = {
    "text": "Solo Texto",
    "texto": "Solo Texto",
    "image_4x5": "Imagen 4:5",
    "imagen_4x5": "Imagen 4:5",
    "image": "Imagen 4:5",
    "imagen": "Imagen 4:5",
    "carousel_pdf": "Carrusel PDF",
    "carrusel": "Carrusel PDF",
    "carousel": "Carrusel PDF",
    "video_short": "Video 30-60s",
    "video": "Video 30-60s",
    "visual_data": "Tarjeta de Datos",
    "visual_anim": "Tarjeta Animada 6s",
}

_FORMAT_KEYS: dict[str, str] = {
    "text": "text",
    "texto": "text",
    "image_4x5": "image_4x5",
    "imagen_4x5": "image_4x5",
    "image": "image_4x5",
    "imagen": "image_4x5",
    "carousel_pdf": "carousel_pdf",
    "carrusel": "carousel_pdf",
    "carousel": "carousel_pdf",
    "video_short": "video_short",
    "video": "video_short",
    "visual_data": "visual_data",
    "visual_anim": "visual_anim",
}


def _format_label(raw_fmt: str) -> str:
    clean = str(raw_fmt or "texto").strip()
    return _FORMAT_LABELS.get(clean.lower(), clean or "Solo Texto")


def _format_key(raw_fmt: str) -> str:
    clean = str(raw_fmt or "texto").strip().lower()
    return _FORMAT_KEYS.get(clean, clean or "text")


def _initials(name: str) -> str:
    parts = [p for p in re.split(r"\s+", str(name or "").strip()) if p]
    if not parts:
        return "LO"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def _storage_slug(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", str(name or "default").lower()).strip("-")
    return slug or "default"


def _safe_js_json(data: Any) -> str:
    """Serialize JSON safely for inline script context."""
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


def _fold_split_html(text: str, fold_chars: int = 210) -> tuple[str, str]:
    raw = str(text or "")
    if len(raw) <= fold_chars:
        return html.escape(raw).replace("\n", "<br>"), ""
    above = raw[:fold_chars]
    below = raw[fold_chars:]
    return (
        html.escape(above).replace("\n", "<br>"),
        html.escape(below).replace("\n", "<br>"),
    )


def _inline_md(text: str) -> str:
    """Escape text and apply lightweight inline Markdown formatting safely."""
    escaped = html.escape(text)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


def _render_markdown_html(md_text: str) -> str:
    """Render safe, clean HTML from simple Markdown without external dependencies."""
    raw = str(md_text or "").strip()
    if not raw:
        return '<div class="empty-state">Aún no hay una hoja de ruta generada. Ejecuta <code>ombra roadmap --regenerate</code> para construir tu Ruta 30/60/90.</div>'

    lines = raw.splitlines()
    out: list[str] = []
    in_code = False
    code_buf: list[str] = []
    list_type: str | None = None
    in_table = False
    table_rows: list[list[str]] = []

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None

    def close_table() -> None:
        nonlocal in_table, table_rows
        if not in_table:
            return
        if table_rows:
            out.append('<div class="md-table-wrap"><table class="md-table"><thead><tr>')
            for cell in table_rows[0]:
                out.append(f"<th>{_inline_md(cell)}</th>")
            out.append("</tr></thead><tbody>")
            for row in table_rows[1:]:
                if all(re.fullmatch(r"[:\-\s]+", c.strip()) for c in row if c.strip()):
                    continue
                out.append("<tr>")
                for cell in row:
                    out.append(f"<td>{_inline_md(cell)}</td>")
                out.append("</tr>")
            out.append("</tbody></table></div>")
        in_table = False
        table_rows = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("```"):
            close_list()
            close_table()
            if in_code:
                out.append(f"<pre class=\"md-code\"><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_buf.append(line)
            continue

        if stripped.startswith("|") and stripped.endswith("|") and len(stripped) > 2:
            close_list()
            in_table = True
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            table_rows.append(cells)
            continue
        elif in_table:
            close_table()

        if not stripped:
            close_list()
            continue

        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            close_list()
            out.append('<hr class="md-hr">')
            continue

        m_head = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m_head:
            close_list()
            lvl = len(m_head.group(1))
            tag = f"h{min(lvl + 1, 5)}"
            out.append(f"<{tag} class=\"md-h{lvl}\">{_inline_md(m_head.group(2))}</{tag}>")
            continue

        m_bq = re.match(r"^>\s?(.*)$", stripped)
        if m_bq:
            close_list()
            out.append(f"<blockquote class=\"md-quote\">{_inline_md(m_bq.group(1))}</blockquote>")
            continue

        m_ul = re.match(r"^[-*]\s+(.*)$", stripped)
        if m_ul:
            if list_type != "ul":
                close_list()
                out.append('<ul class="md-list">')
                list_type = "ul"
            out.append(f"<li>{_inline_md(m_ul.group(1))}</li>")
            continue

        m_ol = re.match(r"^\d+\.\s+(.*)$", stripped)
        if m_ol:
            if list_type != "ol":
                close_list()
                out.append('<ol class="md-list">')
                list_type = "ol"
            out.append(f"<li>{_inline_md(m_ol.group(1))}</li>")
            continue

        close_list()
        out.append(f"<p class=\"md-p\">{_inline_md(stripped)}</p>")

    if in_code and code_buf:
        out.append(f"<pre class=\"md-code\"><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
    close_list()
    close_table()
    return "\n".join(out)


def _render_media_frame(
    post: dict[str, Any],
    title_esc: str,
    fmt_label_esc: str,
    visual_prompt_esc: str,
    full_name_esc: str,
    accent_esc: str,
    idx: int,
) -> str:
    """Render 4:5 media frame prioritizing real .mp4 video, then animated HTML card, image preview, pair grid, selectable options, or typographic fallback."""
    video_src = str(post.get("video_path") or "").strip()
    if video_src and not video_src.lower().startswith(("javascript:", "data:", "vbscript:")):
        safe_v = html.escape(video_src, quote=True)
        return (
            f'<div class="frame-45 has-media" style="border-color:#4ADE8066;">'
            f'<video class="frame-video" controls autoplay loop muted playsinline preload="metadata" src="{safe_v}"></video>'
            f"</div>"
        )

    image_preview_override = str(post.get("image_path") or post.get("media_preview") or "").strip()
    visual_html_src = str(post.get("visual_html_path") or "").strip()
    if visual_html_src and not image_preview_override:
        lower_src = visual_html_src.lower()
        if not lower_src.startswith(("javascript:", "data:", "vbscript:")):
            embed_src = f"{visual_html_src}&embed=1" if "?" in visual_html_src else f"{visual_html_src}?embed=1"
            safe_iframe = html.escape(embed_src, quote=True)
            return (
                f'<div class="frame-45 has-media" style="border-color:{accent_esc}44;">'
                f'<iframe class="frame-iframe" src="{safe_iframe}" title="{title_esc}" loading="lazy"></iframe>'
                f"</div>"
            )

    raw_items = post.get("media_items")
    if isinstance(raw_items, list):
        items = [str(it).strip() for it in raw_items if str(it or "").strip()]
        if len(items) >= 2:
            imgs = "".join(
                f'<button type="button" class="zoom-btn" onclick="zoomImg(this.querySelector(\'img\').src, this)" '
                f'aria-label="Ampliar imagen: {title_esc} ({i})">'
                f'<img class="frame-img" src="{html.escape(src, quote=True)}" alt="{title_esc} ({i})" '
                f'loading="lazy" /></button>'
                for i, src in enumerate(items[:4], start=1)
            )
            return (
                f'<div class="frame-45 has-media frame-pair" style="border-color:{accent_esc}44;">'
                f"{imgs}</div>"
            )

    raw_options = post.get("media_options")
    if isinstance(raw_options, list):
        options = [
            {"label": str(o.get("label") or f"Opción {i}"), "src": str(o.get("src") or "").strip()}
            for i, o in enumerate(raw_options, start=1)
            if isinstance(o, dict) and str(o.get("src") or "").strip()
        ]
        if options:
            first_src = html.escape(options[0]["src"], quote=True)
            btns = "".join(
                f'<button type="button" class="media-opt-btn{" active" if i == 0 else ""}" '
                f'data-target="opt-img-{idx}" data-src="{html.escape(opt["src"], quote=True)}">'
                f'{html.escape(opt["label"])}</button>'
                for i, opt in enumerate(options)
            )
            return (
                f'<div class="media-opt-wrap">'
                f'<div class="media-opt-bar">{btns}</div>'
                f'<div class="frame-45 has-media" style="border-color:{accent_esc}44;">'
                f'<button type="button" class="zoom-btn" onclick="zoomImg(this.querySelector(\'img\').src, this)" '
                f'aria-label="Ampliar imagen: {title_esc}">'
                f'<img id="opt-img-{idx}" class="frame-img" src="{first_src}" alt="{title_esc}" '
                f'loading="lazy" /></button>'
                f"</div></div>"
            )

    image_src = str(post.get("image_path") or post.get("media_preview") or "").strip()
    if image_src:
        safe_img_src = html.escape(image_src, quote=True)
        return (
            f'<div class="frame-45 has-media" style="border-color:{accent_esc}44;">'
            f'<button type="button" class="zoom-btn" onclick="zoomImg(this.querySelector(\'img\').src, this)" '
            f'aria-label="Ampliar imagen: {title_esc}">'
            f'<img class="frame-img" src="{safe_img_src}" alt="{title_esc}" '
            f'loading="lazy" /></button>'
            f"</div>"
        )

    return (
        f'<div class="frame-45" style="border-color:{accent_esc}44;">'
        f'<div class="frame-kicker" style="color:{accent_esc};">VISTA 4:5 · {fmt_label_esc.upper()}</div>'
        f'<div class="frame-title">{title_esc}</div>'
        f'<div class="frame-hint">{visual_prompt_esc}</div>'
        f'<div class="frame-foot">{full_name_esc}</div>'
        f"</div>"
    )


def _prepare_comments_section(
    config: dict[str, Any],
    comments_data: dict[str, Any] | None,
    id_prefix: str = "cmt",
) -> dict[str, Any]:
    """Evaluate comment batch and build reusable HTML cards + filter buttons."""
    policy = config.get("policy", {})
    voices = config.get("voices", [])
    voice_map = {str(v.get("id")): v for v in voices if isinstance(v, dict)}
    comments = (
        (comments_data.get("comments") or comments_data.get("items") or [])
        if isinstance(comments_data, dict)
        else []
    )
    valid_comments = [c for c in comments if isinstance(c, dict)]

    batch_items = []
    for c in valid_comments:
        vid = str(c.get("voice") or "personal")
        vtype = str(voice_map.get(vid, {}).get("type") or "personal")
        batch_items.append(
            {
                "comment": str(c.get("text") or c.get("comment") or ""),
                "target_post": str(c.get("post_summary") or ""),
                "voice_type": vtype,
                "play": c.get("play"),
            }
        )

    batch_report = lint_comment_batch(batch_items, policy=policy) if valid_comments else {
        "question_ratio": 0.0,
        "max_question_ratio": float(policy.get("max_question_ratio", 0.4)),
        "ok": True,
    }
    q_ratio_pct = round(float(batch_report.get("question_ratio", 0.0)) * 100)
    max_q_pct = round(float(batch_report.get("max_question_ratio", 0.4)) * 100)
    batch_ok = bool(batch_report.get("ok"))
    if not valid_comments:
        batch_badge_cls = ""
        batch_badge_text = "Sin ronda cargada"
    else:
        batch_badge_cls = "good" if batch_ok else "bad"
        batch_badge_text = f"{'PASS' if batch_ok else 'BLOCK'} · Preguntas {q_ratio_pct}% (máx {max_q_pct}%)"

    voice_tabs = ['<button type="button" class="chip cmt-chip active" data-cmt-filter="all">Todas</button>']
    for v in voices:
        if isinstance(v, dict) and v.get("id"):
            vid = html.escape(str(v["id"]), quote=True)
            vlabel = html.escape(str(v.get("label") or vid))
            voice_tabs.append(
                f'<button type="button" class="chip cmt-chip" data-cmt-filter="{vid}">{vlabel}</button>'
            )

    cards_html: list[str] = []
    for idx, c in enumerate(valid_comments, start=1):
        cid_raw = str(c.get("id") or f"CMT-{idx:03d}")
        cid = html.escape(cid_raw)
        cid_attr = html.escape(cid_raw, quote=True)
        vid = str(c.get("voice") or "personal")
        vinfo = voice_map.get(vid, {"label": vid, "type": "personal", "accent_hex": "#A78BFA"})
        vlabel = html.escape(str(vinfo.get("label") or vid))
        vtype = str(vinfo.get("type") or "personal")
        accent = html.escape(str(vinfo.get("accent_hex") or "#A78BFA"), quote=True)
        play = html.escape(str(c.get("play") or "aporte_directo"))
        author = html.escape(str(c.get("target_author") or "Contacto"))
        raw_url = str(c.get("target_url") or "").strip()
        safe_url = raw_url if raw_url.startswith(("https://", "http://")) else "https://www.linkedin.com/feed/"
        url = html.escape(safe_url, quote=True)
        summary = html.escape(str(c.get("post_summary") or ""))
        reply_to = html.escape(str(c.get("reply_to") or "Hilo principal"))
        text_raw = str(c.get("text") or "")
        sent_checked = "checked" if c.get("sent") else ""

        lint_res = lint_comment(
            text_raw,
            target_post=str(c.get("post_summary") or ""),
            voice_type=vtype,
            play=c.get("play"),
            policy=policy,
        )
        ok = bool(lint_res.get("ok"))
        score = int(lint_res.get("score", 0))
        slop_label = "0% SLOP" if ok and score >= 85 else f"SCORE {score}"
        slop_cls = "good" if ok else "bad"

        raw_play = str(c.get("play") or "aporte_directo")
        play_low = raw_play.lower()
        is_urgent = any(k in play_low for k in ("post propio", "dm privado", "urgente", "respuesta pendiente"))
        cmt_cat = "urgente" if is_urgent else "nicho"
        cat_badge = (
            '<span class="pill" style="border-color:#F8717166;color:#F87171;background:#F8717114;">URGENTE · TU RED</span>'
            if is_urgent
            else '<span class="pill" style="border-color:#38BDF866;color:#38BDF8;background:#38BDF814;">CRECIMIENTO NICHO</span>'
        )
        has_q = "?" in text_raw
        q_indicator = '<span class="pill" style="border-color:#FBBF2455;color:#FBBF24;">Con ?</span>' if has_q else '<span class="pill">Cierre seco</span>'

        cards_html.append(
            f"""<article class="cmt-card" data-voice="{html.escape(vid, quote=True)}" data-cat="{cmt_cat}" data-cmt-id="{cid_attr}">
  <div class="card-top">
    <div class="meta-pills">
      {cat_badge}
      <span class="pill" style="border-color:{accent};color:{accent};">{vlabel}</span>
      <span class="pill teal">{play}</span>
      {q_indicator}
    </div>
    <span class="score-badge {slop_cls}">{slop_label}</span>
  </div>
  <div class="target-row">
    <div>
      <h3 class="cmt-author">{author}</h3>
      <p class="summary">{summary}</p>
      <div class="reply-hint">Dónde comentar: <strong>{reply_to}</strong></div>
    </div>
    <a class="btn-link" href="{url}" target="_blank" rel="noopener noreferrer">Abrir post ↗</a>
  </div>
  <label class="field-label" for="{id_prefix}-{idx}">Comentario #{idx} · <span class="cmt-len" id="clen-{id_prefix}-{idx}">{len(text_raw)} chars</span></label>
  <textarea id="{id_prefix}-{idx}" class="cmt-input" data-len-target="clen-{id_prefix}-{idx}" rows="3">{html.escape(text_raw)}</textarea>
  <div class="card-foot">
    <label class="sent-label"><input type="checkbox" class="sent-toggle" data-cmt-id="{cid_attr}" {sent_checked}> Marcar enviado ✓</label>
    <div class="action-group">
      <button type="button" class="btn-mini copy-btn" data-copy-target="{id_prefix}-{idx}" aria-live="polite">Solo copiar</button>
      <button type="button" class="btn-teal copy-open-btn" data-copy-target="{id_prefix}-{idx}" data-open-url="{url}" aria-live="polite">Copiar y Abrir LinkedIn ↗</button>
    </div>
  </div>
</article>"""
        )

    if not cards_html:
        cards_block = (
            '<div class="empty-state">No hay comentarios cargados en la ronda actual. '
            "Agrega borradores en <code>colas/comentarios.json</code> y ejecuta "
            "<code>ombra build-ui</code> para poblar el Comment Cockpit.</div>"
        )
    else:
        cards_block = "".join(cards_html)

    return {
        "total": len(valid_comments),
        "batch_badge_cls": batch_badge_cls,
        "batch_badge_text": batch_badge_text,
        "voice_tabs_html": "".join(voice_tabs),
        "cards_html": cards_block,
    }


def _lightbox_html_and_css() -> tuple[str, str]:
    css = """
  .lightbox { position:fixed; inset:0; background:rgba(5,7,11,0.92); display:none; align-items:center; justify-content:center; z-index:9999; padding:24px; cursor:zoom-out; }
  .lightbox.open { display:flex; }
  .lightbox img { max-width:94vw; max-height:92vh; border-radius:14px; border:1px solid var(--border); box-shadow:0 24px 80px rgba(0,0,0,0.65); cursor:default; }
  .lightbox-close { position:fixed; top:18px; right:22px; background:var(--card); color:var(--ink); border:1px solid var(--border); border-radius:999px; width:40px; height:40px; font-size:22px; line-height:1; cursor:pointer; }
  .lightbox-close:focus-visible { outline:2px solid var(--violet); outline-offset:2px; }
  .sr-only { position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); white-space:nowrap; border:0; }"""
    markup = """<div id="img-lightbox" class="lightbox" onclick="if(event.target===this) closeZoom()" role="dialog" aria-modal="true" aria-label="Vista ampliada">
  <button type="button" id="lightbox-close" class="lightbox-close" onclick="closeZoom()" aria-label="Cerrar">&times;</button>
  <img id="img-lightbox-target" src="" alt="Imagen ampliada" />
</div>
<div id="copy-live-status" class="sr-only" aria-live="polite"></div>"""
    return css, markup


def _lightbox_js() -> str:
    return """
  let lastZoomTrigger = null;
  window.zoomImg = function(src, triggerEl) {
    const lb = document.getElementById('img-lightbox');
    const img = document.getElementById('img-lightbox-target');
    const closeBtn = document.getElementById('lightbox-close');
    if (!lb || !img || !src) return;
    lastZoomTrigger = triggerEl || document.activeElement;
    img.src = src;
    lb.classList.add('open');
    if (closeBtn) closeBtn.focus();
  };
  window.closeZoom = function() {
    const lb = document.getElementById('img-lightbox');
    const img = document.getElementById('img-lightbox-target');
    if (!lb) return;
    lb.classList.remove('open');
    if (img) img.removeAttribute('src');
    if (lastZoomTrigger && typeof lastZoomTrigger.focus === 'function') {
      lastZoomTrigger.focus();
      lastZoomTrigger = null;
    }
  };
  document.addEventListener('keydown', (e) => {
    const lb = document.getElementById('img-lightbox');
    if (!lb || !lb.classList.contains('open')) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      window.closeZoom();
      return;
    }
    if (e.key === 'Tab') {
      const focusables = Array.from(lb.querySelectorAll('button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'));
      if (!focusables.length) return;
      const first = focusables[0];
      const last = focusables[focusables.length - 1];
      if (e.shiftKey) {
        if (document.activeElement === first || !lb.contains(document.activeElement)) {
          e.preventDefault();
          last.focus();
        }
      } else {
        if (document.activeElement === last || !lb.contains(document.activeElement)) {
          e.preventDefault();
          first.focus();
        }
      }
    }
  });"""


def _render_growth_sections(metrics_data: dict[str, Any] | None) -> tuple[str, str]:
    """Build (top_exec_banner_html, full_growth_dashboard_html) from colas/metricas.json."""
    if not isinstance(metrics_data, dict) or not isinstance(metrics_data.get("summary"), dict):
        return ("", "")

    s = metrics_data["summary"]
    period_lbl = html.escape(str(metrics_data.get("period_label") or "Últimos 90 días"))
    plan_lbl = html.escape(str(metrics_data.get("plan_label") or "Plan de Crecimiento Sostenible"))

    def _fmt_int(val: Any) -> str:
        try:
            return f"{int(val):,}".replace(",", ".")
        except (TypeError, ValueError):
            return html.escape(str(val or "0"))

    followers = _fmt_int(s.get("followers", 0))
    f_pct = _fmt_int(s.get("followers_growth_90d_pct", 0))
    imps = _fmt_int(s.get("impressions_90d", 0))
    i_pct = _fmt_int(s.get("impressions_growth_90d_pct", 0))
    reached = _fmt_int(s.get("members_reached_90d", 0))
    oon = _fmt_int(s.get("out_of_network_pct", 0))
    apps7d = _fmt_int(s.get("all_appearances_7d", 0))
    vw_sec = s.get("video_watch_avg_sec")
    vd_sec = s.get("video_duration_sec")
    video_stat_html = ""
    if isinstance(vw_sec, (int, float)) and isinstance(vd_sec, (int, float)) and vd_sec > 0:
        ret_pct = round((float(vw_sec) / float(vd_sec)) * 100)
        video_stat_html = (
            f'<div class="gstrip-item"><span class="gstrip-k">Retención Video MP4</span>'
            f'<span class="gstrip-v" style="color:var(--green);">{int(vw_sec)} s / {int(vd_sec)} s ({ret_pct}%)</span></div>'
        )

    banner_html = f"""
  <section class="growth-strip" id="growth-strip" aria-label="Resumen de crecimiento y rutina diaria">
    <div class="gstrip-left">
      <div class="gstrip-eyebrow">{period_lbl} · {plan_lbl}</div>
      <div class="gstrip-metrics">
        <div class="gstrip-item"><span class="gstrip-k">Seguidores</span><span class="gstrip-v">{followers} <small class="pos">+{f_pct}%</small></span></div>
        <div class="gstrip-item"><span class="gstrip-k">Impresiones 90d</span><span class="gstrip-v">{imps} <small class="pos">+{i_pct}%</small></span></div>
        <div class="gstrip-item"><span class="gstrip-k">Miembros</span><span class="gstrip-v">{reached} <small>{oon}% fuera de red</small></span></div>
        <div class="gstrip-item"><span class="gstrip-k">Apariciones 7d</span><span class="gstrip-v" style="color:var(--violet);">{apps7d}</span></div>
        {video_stat_html}
      </div>
      <div class="ignitor-bar" aria-label="Checklist diario de 30 minutos">
        <span class="ignitor-lbl">HOY EN 30 MIN:</span>
        <label class="ign-chk"><input type="checkbox" class="daily-chk" data-chk="cta"> 1er comentario CTA (min 1)</label>
        <label class="ign-chk"><input type="checkbox" class="daily-chk" data-chk="round"> Ronda 5 comentarios</label>
        <label class="ign-chk"><input type="checkbox" class="daily-chk" data-chk="reply"> Responder en &lt;15 min</label>
      </div>
    </div>
    <button type="button" class="btn-teal jump-tab-btn" data-jump-tab="diagnostic">Ver Auditoría 90d y Plan de Enero →</button>
  </section>"""

    # 1. Goals Progress Grid
    goals = metrics_data.get("goals") if isinstance(metrics_data.get("goals"), list) else []
    goals_cards = []
    for g in goals:
        if not isinstance(g, dict):
            continue
        cur = float(g.get("current") or 0)
        tgt = max(1.0, float(g.get("target") or 1))
        pct = max(6, min(100, round((cur / tgt) * 100)))
        g_lbl = html.escape(str(g.get("label") or ""))
        g_tdisp = html.escape(str(g.get("target_display") or _fmt_int(tgt)))
        g_note = html.escape(str(g.get("note") or ""))
        goals_cards.append(
            f'<div class="goal-card">'
            f'<div class="goal-top"><span class="goal-lbl">{g_lbl}</span><span class="goal-pct">{pct}% del piso</span></div>'
            f'<div class="goal-nums"><span class="goal-cur">{_fmt_int(cur)}</span><span class="goal-arrow">→</span><span class="goal-tgt">{g_tdisp}</span></div>'
            f'<div class="goal-bar"><div class="goal-fill" style="width:{pct}%;"></div></div>'
            f'<div class="goal-note">{g_note}</div>'
            f"</div>"
        )
    goals_html = f'<div class="goals-grid">{"".join(goals_cards)}</div>' if goals_cards else ""

    # 2. Top 5 Posts Visual Bars + Audience/Bottlenecks
    entries = metrics_data.get("entries") if isinstance(metrics_data.get("entries"), list) else []
    max_imp = max([int(e.get("impressions") or 1) for e in entries if isinstance(e, dict)] or [1])
    bars_html_list = []
    for e in entries[:6]:
        if not isinstance(e, dict):
            continue
        imp = int(e.get("impressions") or 0)
        w_pct = max(8, min(100, round((imp / max_imp) * 100)))
        t_esc = html.escape(str(e.get("title") or ""))
        d_esc = html.escape(str(e.get("date") or ""))
        f_esc = html.escape(str(e.get("format") or ""))
        reac = int(e.get("reactions") or 0)
        cmts = int(e.get("comments") or 0)
        bars_html_list.append(
            f'<div class="top-row">'
            f'<div class="top-meta"><strong>{t_esc}</strong><span>{d_esc} · {f_esc} · {reac} reacc · {cmts} coment</span></div>'
            f'<div class="top-bar-wrap"><div class="top-bar" style="width:{w_pct}%;"></div><span class="top-val">{_fmt_int(imp)} imp</span></div>'
            f"</div>"
        )

    aud_list = "".join(
        f"<li>{html.escape(str(x))}</li>"
        for x in (metrics_data.get("audience_highlights") or [])
    )
    bot_list = "".join(
        f"<li>{html.escape(str(x))}</li>"
        for x in (metrics_data.get("bottlenecks") or [])
    )

    # 3. Operating System (How January works day by day)
    ops = metrics_data.get("operating_system") if isinstance(metrics_data.get("operating_system"), list) else []
    ops_cards = "".join(
        f'<div class="op-card">'
        f'<div class="op-day">{html.escape(str(o.get("day") or ""))}</div>'
        f'<div class="op-role">{html.escape(str(o.get("role") or ""))}</div>'
        f'<div class="op-fmt">{html.escape(str(o.get("format") or ""))}</div>'
        f"</div>"
        for o in ops
        if isinstance(o, dict)
    )
    ops_section = (
        f'<div class="dash-panel" style="margin-top:18px;">'
        f'<div class="brand">Sistema Operativo Sostenible · 30 min al día</div>'
        f'<h3 class="dash-h">Cómo se ejecuta Enero sin quemarte ni canibalizar alcance</h3>'
        f'<div class="ops-grid">{ops_cards}</div>'
        f"</div>"
        if ops_cards
        else ""
    )

    # 4. 4-Week January Kanban Board
    weeks = metrics_data.get("weeks") if isinstance(metrics_data.get("weeks"), list) else []
    week_cols = []
    for w in weeks:
        if not isinstance(w, dict):
            continue
        w_items = []
        for it in (w.get("items") or []):
            if not isinstance(it, dict):
                continue
            st = str(it.get("state") or "")
            st_cls = "good" if ("PUBLICADO" in st or "PROGRAMADO" in st) else ("warn" if "PULIR" in st else "plan")
            w_items.append(
                f'<div class="wk-item">'
                f'<div class="wk-top"><span class="wk-when">{html.escape(str(it.get("when") or ""))}</span>'
                f'<span class="wk-badge {st_cls}">{html.escape(st)}</span></div>'
                f'<div class="wk-topic">{html.escape(str(it.get("topic") or ""))}</div>'
                f"</div>"
            )
        week_cols.append(
            f'<div class="wk-col">'
            f'<div class="wk-head"><strong>{html.escape(str(w.get("title") or ""))}</strong>'
            f'<span>{html.escape(str(w.get("focus") or ""))}</span></div>'
            f'<div class="wk-list">{"".join(w_items)}</div>'
            f"</div>"
        )
    weeks_section = (
        f'<div class="dash-panel" style="margin-top:18px;">'
        f'<div class="brand">Calendario Escalable · 4 Semanas</div>'
        f'<h3 class="dash-h">Tablero de Producción de Enero 2027</h3>'
        f'<div class="weeks-grid">{"".join(week_cols)}</div>'
        f"</div>"
        if week_cols
        else ""
    )

    dash_html = f"""
    <div class="dash-panel" style="margin-bottom:18px;">
      <div class="brand">{period_lbl} → {plan_lbl}</div>
      <h2 class="dash-title">Objetivos Medibles al 31 de Enero 2027</h2>
      {goals_html}
    </div>
    <div class="dash-two-col">
      <div class="dash-panel">
        <div class="brand">Evidencia de 90 días</div>
        <h3 class="dash-h">Top Posts por Impresiones Reales</h3>
        <div class="top-bars">{"".join(bars_html_list)}</div>
      </div>
      <div class="dash-panel">
        <div class="brand">Radiografía de Audiencia y Frenos</div>
        <h3 class="dash-h">Quién te lee hoy (547 seguidores)</h3>
        <ul class="dash-list">{aud_list}</ul>
        <h3 class="dash-h" style="margin-top:16px;color:var(--amber);">3 Cuellos de Botella a Corregir en Enero</h3>
        <ul class="dash-list">{bot_list}</ul>
      </div>
    </div>
    {ops_section}
    {weeks_section}
    """
    return (banner_html, dash_html)


def build_studio_html(
    config: dict[str, Any],
    posts_data: dict[str, Any],
    proofs_text: str = "",
    comments_data: dict[str, Any] | None = None,
    roadmap_md: str = "",
    metrics_data: dict[str, Any] | None = None,
) -> str:
    """Build Unified 3-Tab Studio-Ombra.html with Feed Mockup, Comment Cockpit, and Diagnostic Roadmap."""
    identity = config.get("identity", {})
    objective = config.get("objective", {})
    cadence = config.get("cadence", {})
    policy = config.get("policy", {})
    diagnostic = config.get("diagnostic", {}) if isinstance(config.get("diagnostic"), dict) else {}
    voices = config.get("voices", [])

    full_name = str(identity.get("full_name") or "Tu Perfil")
    role = str(identity.get("role_or_business") or "")
    obj_key = str(objective.get("primary") or "clientes_b2b")
    speed_key = str(cadence.get("speed") or "sostenible")
    speed_label = SPEED_DEFAULTS.get(speed_key, SPEED_DEFAULTS["sostenible"])["label"]
    fold_chars = int(policy.get("fold_chars", 210))
    posts_per_week = int(cadence.get("posts_per_week", 3))
    store_key = f"ombra-studio-v4-{_storage_slug(full_name)}"
    author_initials = html.escape(_initials(full_name))

    voice_map = {str(v.get("id")): v for v in voices if isinstance(v, dict)}
    posts = posts_data.get("posts", []) if isinstance(posts_data, dict) else []

    evaluated: list[tuple[dict[str, Any], dict[str, Any]]] = []
    for p in posts:
        if not isinstance(p, dict):
            continue
        res = evaluate_post(str(p.get("body") or ""), config=config, proofs_text=proofs_text)
        evaluated.append((p, res))

    total_posts = len(evaluated)
    approved_count = sum(
        1 for p, _ in evaluated if str(p.get("status", "")).lower() in ("approved", "published")
    )
    avg_score = (
        round(sum(int(r.get("score", 0)) for _, r in evaluated) / total_posts)
        if total_posts
        else 0
    )
    pass_count = sum(1 for _, r in evaluated if bool(r.get("ok")))

    baseline_raw = diagnostic.get("baseline_profile_score")
    baseline_max = diagnostic.get("max_evaluable")
    is_partial_diag = bool(diagnostic.get("partial")) or (
        isinstance(baseline_max, (int, float)) and int(baseline_max) < 100
    )
    if isinstance(baseline_raw, (int, float)):
        if is_partial_diag and isinstance(baseline_max, (int, float)):
            baseline_display = f"{int(baseline_raw)}/{int(baseline_max)} (OAuth)"
        else:
            baseline_display = f"{int(baseline_raw)}/100"
    else:
        baseline_display = "N/D"
    baseline_kpi_label = "Perfil base (OAuth)" if is_partial_diag else "Perfil base (/100)"
    baseline_source = html.escape(str(diagnostic.get("source") or "sin evaluar"))
    top_fixes = diagnostic.get("top_fixes") if isinstance(diagnostic.get("top_fixes"), list) else []

    comments_sec = _prepare_comments_section(config, comments_data, id_prefix="scmt")
    total_comments = comments_sec["total"]

    voice_filter_btns = ['<button type="button" class="chip active" data-filter="all">Todas</button>']
    for v in voices:
        if isinstance(v, dict) and v.get("id"):
            vid = html.escape(str(v["id"]), quote=True)
            vlabel = html.escape(str(v.get("label") or vid))
            voice_filter_btns.append(f'<button type="button" class="chip" data-filter="{vid}">{vlabel}</button>')

    cards_html: list[str] = []
    for idx, (post, res) in enumerate(evaluated, start=1):
        pid_raw = str(post.get("id") or f"POST-{idx:03d}")
        pid = html.escape(pid_raw)
        pid_attr = html.escape(pid_raw, quote=True)
        title = html.escape(str(post.get("title") or "Sin título"))
        voice_id = str(post.get("voice") or "personal")
        voice_info = voice_map.get(voice_id, {"label": voice_id, "accent_hex": "#A78BFA"})
        voice_label = html.escape(str(voice_info.get("label") or voice_id))
        accent = html.escape(str(voice_info.get("accent_hex") or "#A78BFA"), quote=True)
        status = str(post.get("status") or "draft").lower()
        pillar = html.escape(str(post.get("pillar") or "general"))
        raw_fmt = str(post.get("format") or "texto")
        fmt_key = _format_key(raw_fmt)
        fmt_label = html.escape(_format_label(raw_fmt))
        scheduled_for = str(post.get("scheduled_for") or "").strip()
        window_raw = str(post.get("scheduled_window") or scheduled_for or "Por agendar")
        window = html.escape(window_raw)
        body_raw = str(post.get("body") or "")
        cta_raw = str(post.get("first_comment_cta") or "").strip()
        visual_prompt = html.escape(str(post.get("visual_prompt") or "Pieza visual 4:5 editorial."))

        scheduled_pill = (
            f'<span class="pill" style="border-color:#2DD4BF55;color:#2DD4BF;">{html.escape(scheduled_for)}</span>'
            if scheduled_for
            else ""
        )

        video_file_src = str(post.get("video_path") or "").strip()
        visual_html_src = str(post.get("visual_html_path") or "").strip()
        has_motion = bool(
            video_file_src
            or visual_html_src
            or str(post.get("format", "")).lower() in ("visual_anim", "video_short", "video")
        )
        if video_file_src and not video_file_src.lower().startswith(("javascript:", "data:", "vbscript:")):
            safe_mp4_href = html.escape(video_file_src, quote=True)
            motion_pill = (
                f'<span class="pill" style="border-color:#4ADE8088;background:#4ADE8018;color:#4ADE80;font-weight:600;">'
                f"✓ VIDEO MP4 REAL · 30 FPS</span>"
                f' <a class="btn-link" href="{safe_mp4_href}" download style="padding:4px 10px;font-size:11px;border-color:#4ADE8066;color:#4ADE80;">'
                f"⬇ Descargar .mp4</a>"
            )
            if visual_html_src and not visual_html_src.lower().startswith(("javascript:", "data:", "vbscript:")):
                safe_v_href = html.escape(visual_html_src, quote=True)
                motion_pill += (
                    f' <a class="btn-link" href="{safe_v_href}" target="_blank" '
                    f'rel="noopener noreferrer" style="padding:4px 10px;font-size:11px;">'
                    f"Lienzo editable ↗</a>"
                )
        elif has_motion:
            motion_pill = '<span class="pill" style="border-color:#4ADE8066;color:#4ADE80;">Animación activa · Retención (HTML)</span>'
            if visual_html_src and not visual_html_src.lower().startswith(("javascript:", "data:", "vbscript:")):
                safe_v_href = html.escape(visual_html_src, quote=True)
                motion_pill += (
                    f' <a class="btn-link" href="{safe_v_href}" target="_blank" '
                    f'rel="noopener noreferrer" style="padding:4px 10px;font-size:11px;">'
                    f"Abrir reproductor / Exportar video 30fps ↗</a>"
                )
        else:
            motion_pill = '<span class="pill" style="border-color:#FBBF2466;color:#FBBF24;">Falta animación (post quieto)</span>'

        frame_html = _render_media_frame(
            post=post,
            title_esc=title,
            fmt_label_esc=fmt_label,
            visual_prompt_esc=visual_prompt,
            full_name_esc=html.escape(full_name),
            accent_esc=accent,
            idx=idx,
        )

        score = int(res.get("score", 0))
        ok = bool(res.get("ok"))
        verdict = html.escape(str(res.get("verdict") or ("PASS" if ok else "REVISAR")))
        score_cls = "good" if ok and score >= 85 else ("warn" if score >= 65 else "bad")
        above_html, below_html = _fold_split_html(body_raw, fold_chars=fold_chars)

        errors = res.get("errors") or []
        warnings = res.get("warnings") or []
        notes_html = ""
        if errors or warnings:
            items = "".join(f'<li class="err">{html.escape(str(e))}</li>' for e in errors)
            items += "".join(f'<li class="wrn">{html.escape(str(w))}</li>' for w in warnings)
            notes_html = f'<ul class="lint-notes">{items}</ul>'

        vbrief = post.get("visual_brief") if isinstance(post.get("visual_brief"), dict) else None
        vbrief_section = ""
        if vbrief:
            vb_eng = html.escape(str(vbrief.get("engine") or "hybrid_14s"))
            vb_thm = html.escape(str(vbrief.get("theme") or "violet"))
            vb_photo = html.escape(str(vbrief.get("personal_photo_prompt") or ""))
            vb_a1 = html.escape(str(vbrief.get("act1_marco_3d") or ""))
            vb_a2 = html.escape(str(vbrief.get("act2_helen_2d") or ""))
            vbrief_section = (
                f'<div class="vbrief-box">'
                f'<div class="vbrief-head"><strong>Brief Visual (Foto Personal + Marco 3D + Helen 2D)</strong>'
                f'<span class="pill">{vb_eng} · {vb_thm}</span></div>'
                f'{f"<div class=\'vbrief-row\'><span>Foto personal recomendada:</span> {vb_photo}</div>" if vb_photo else ""}'
                f'{f"<div class=\'vbrief-row\'><span>Acto 1 (Marco 3D):</span> {vb_a1}</div>" if vb_a1 else ""}'
                f'{f"<div class=\'vbrief-row\'><span>Acto 2 (Helen 2D):</span> {vb_a2}</div>" if vb_a2 else ""}'
                f"</div>"
            )

        cta_section = ""
        if cta_raw:
            cta_section = f"""
      <div class="cta-box">
        <div class="cta-head">
          <label class="field-label" for="cta-{idx}" style="margin-bottom:0;color:var(--teal);">Primer comentario con enlace</label>
          <button type="button" class="btn-mini copy-btn" data-copy-target="cta-{idx}" aria-live="polite">Copiar CTA</button>
        </div>
        <textarea id="cta-{idx}" class="cta-input" rows="2">{html.escape(cta_raw)}</textarea>
      </div>"""

        fold_more_btn = (
            f'<span id="fold-ellipsis-{idx}" class="fold-ellipsis">...</span>'
            f'<span id="fold-below-{idx}" class="fold-below">{below_html}</span> '
            f'<button type="button" class="fold-toggle" data-card="{idx}" data-expanded="0">…ver más</button>'
            if below_html
            else f'<span id="fold-ellipsis-{idx}" class="fold-ellipsis" style="display:none;">...</span>'
            f'<span id="fold-below-{idx}" class="fold-below" style="display:none;"></span>'
            f'<button type="button" class="fold-toggle" data-card="{idx}" data-expanded="0" style="display:none;">…ver más</button>'
        )

        search_blob = html.escape(
            f"{pid_raw} {post.get('title') or ''} {post.get('pillar') or ''} {body_raw}".lower(),
            quote=True,
        )

        cards_html.append(
            f"""<article class="card" data-post-id="{pid_attr}" data-voice="{html.escape(voice_id, quote=True)}" data-status="{html.escape(status, quote=True)}" data-format="{html.escape(fmt_key, quote=True)}" data-search="{search_blob}">
  <div class="card-top">
    <div class="meta-pills">
      <span class="pill" style="border-color:{accent};color:{accent};">{voice_label}</span>
      <span class="pill">{pillar}</span>
      <span class="pill">{fmt_label}</span>
      {motion_pill}
      {scheduled_pill}
      <span class="pill status-{html.escape(status, quote=True)}">{html.escape({"published":"PUBLICADO","approved":"APROBADO","draft":"BORRADOR"}.get(status, status.upper()))}</span>
    </div>
    <div class="score-wrap">
      <div class="score-badge {score_cls}">Fidelidad {score}/100 · {verdict}</div>
      <span class="score-note">Score medido al generar · ejecuta <code>python run.py build-ui</code> tras editar</span>
    </div>
  </div>
  <h2 class="card-title">{title}</h2>
  <div class="card-sub">{pid} · Ventana sugerida: {window}</div>
  <div class="card-grid">
    <div class="li-mockup">
      <div class="li-head">
        <div class="li-avatar" style="border-color:{accent}88;color:{accent};">{author_initials}</div>
        <div class="li-meta">
          <div class="li-name">{html.escape(full_name)}</div>
          <div class="li-role">{html.escape(role or "Perfil profesional")}</div>
          <div class="li-time">{window} · Público</div>
        </div>
      </div>
      <div class="li-body" id="fold-box-{idx}" data-expanded="0">
        <span id="fold-above-{idx}" class="fold-above">{above_html}</span>{fold_more_btn}
      </div>
      {frame_html}
      <div class="li-footer">
        <span>Recomendar</span>
        <span>Comentar</span>
        <span>Compartir</span>
        <span>Enviar</span>
      </div>
    </div>
    <div class="editor-col">
      <label class="field-label" for="post-{idx}">Cuerpo editable del post (0 hashtags, 0 enlaces)</label>
      <textarea id="post-{idx}" class="post-input" data-fold="{fold_chars}" data-card="{idx}" data-original="{html.escape(body_raw, quote=True)}" rows="12">{html.escape(body_raw)}</textarea>
      <div class="editor-actions">
        <div class="meta-inline">
          <span class="char-meta" id="meta-{idx}">{len(body_raw)} / 2800 chars · {len(body_raw.split())} palabras</span>
          <span class="pill dirty-pill" id="dirty-{idx}" hidden>Borrador editado · sin volver a medir</span>
        </div>
        <div class="action-group">
          <label class="pick-label"><input type="checkbox" class="week-pick" data-post-id="{pid_attr}"> Elegido ({posts_per_week}/sem)</label>
          <button type="button" class="btn-mini reset-btn" data-reset-target="post-{idx}" data-card="{idx}">Restaurar</button>
          <button type="button" class="btn-primary copy-btn" data-copy-target="post-{idx}" aria-live="polite">Copiar post</button>
        </div>
      </div>
      {cta_section}
      {vbrief_section}
      {notes_html}
    </div>
  </div>
</article>"""
        )

    fixes_html = (
        "".join(f"<li>{html.escape(str(fx))}</li>" for fx in top_fixes)
        if top_fixes
        else "<li>Sin correcciones críticas registradas todavía. Ejecuta <code>ombra score-profile</code> o <code>ombra sync-composio</code>.</li>"
    )
    roadmap_html = _render_markdown_html(roadmap_md)
    growth_banner_html, growth_dash_html = _render_growth_sections(metrics_data)
    lightbox_css, lightbox_markup = _lightbox_html_and_css()

    obj_labels = {
        "autoridad_tecnica": "Autoridad técnica",
        "clientes_b2b": "Clientes B2B",
        "empleo_remoto": "Empleo remoto",
        "capital_y_alianzas": "Capital y alianzas",
    }
    status_labels = {
        "published": "PUBLICADO",
        "approved": "APROBADO",
        "draft": "BORRADOR",
    }
    safe_name = html.escape(full_name)
    safe_role = html.escape(role)
    safe_obj = html.escape(obj_labels.get(obj_key, obj_key))
    safe_speed = html.escape(speed_label)
    safe_store_key = _safe_js_json(store_key)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Studio Ombra Unificado | {safe_name}</title>
<style>
  :root {{
    --bg:#0B0D11; --card:#131720; --surface:#0F131B; --border:#232A38;
    --ink:#F3F5F8; --muted:#9BA7BE; --violet:#A78BFA; --teal:#2DD4BF; --green:#4ADE80; --amber:#FBBF24; --red:#F87171;
    --font-sans: 'Inter', 'Plus Jakarta Sans', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    --font-mono: 'IBM Plex Mono', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    --font-serif: 'Instrument Serif', Georgia, 'Times New Roman', serif;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:26px 22px 72px; background:var(--bg); color:var(--ink); font-family:var(--font-sans); }}
  .wrap {{ max-width:1320px; margin:0 auto; }}
  header {{ display:flex; justify-content:space-between; align-items:flex-end; gap:20px; flex-wrap:wrap; padding-bottom:20px; border-bottom:1px solid var(--border); }}
  .brand {{ font-family:var(--font-mono); font-size:12px; color:var(--violet); letter-spacing:0.12em; text-transform:uppercase; }}
  h1 {{ font-family:var(--font-serif); font-size:44px; font-weight:400; margin:6px 0 4px; letter-spacing:-0.01em; }}
  .subtitle {{ color:var(--muted); font-size:14px; margin:0; }}
  .header-badges {{ display:flex; gap:10px; flex-wrap:wrap; }}
  .hbadge {{ font-family:var(--font-mono); font-size:12px; padding:7px 12px; border-radius:999px; border:1px solid var(--border); background:var(--card); color:var(--ink); }}
  .hbadge.teal {{ border-color:#2DD4BF55; color:var(--teal); }}
  .hbadge.violet {{ border-color:#A78BFA55; color:var(--violet); }}
  .hbadge.good {{ color:var(--green); border-color:#4ADE8055; background:#4ADE8015; }}
  .hbadge.bad {{ color:var(--red); border-color:#F8717155; background:#F8717115; }}
  .kpis {{ display:grid; grid-template-columns:repeat(6,1fr); gap:10px; margin:14px 0 12px; }}
  @media (max-width:1020px) {{ .kpis {{ grid-template-columns:repeat(3,1fr); }} }}
  @media (max-width:600px) {{ .kpis {{ grid-template-columns:repeat(2,1fr); }} }}
  .kpi {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:11px 13px; }}
  .kpi-label {{ font-size:11px; color:var(--muted); margin-bottom:4px; }}
  .kpi-value {{ font-family:var(--font-mono); font-size:20px; font-weight:600; }}
  .tabs {{ display:flex; gap:8px; flex-wrap:wrap; border-bottom:1px solid var(--border); margin-bottom:14px; padding-bottom:10px; }}
  .tab-btn {{ background:var(--card); color:var(--muted); border:1px solid var(--border); border-radius:10px; padding:9px 15px; font-size:13.5px; font-weight:600; cursor:pointer; font-family:inherit; }}
  .tab-btn.active {{ background:#A78BFA22; color:var(--ink); border-color:var(--violet); }}
  .tab-panel {{ display:none; }}
  .tab-panel.active {{ display:block; }}
  .filters-sticky {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:10px 14px; margin-bottom:16px; display:flex; flex-direction:column; gap:8px; }}
  .filters-row {{ display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; align-items:center; }}
  .filter-group {{ display:flex; gap:6px; flex-wrap:wrap; align-items:center; }}
  .filter-label {{ font-family:var(--font-mono); font-size:11px; color:var(--muted); margin-right:4px; text-transform:uppercase; }}
  .chip {{ background:var(--card); color:var(--muted); border:1px solid var(--border); border-radius:999px; padding:6px 12px; font-size:12.5px; cursor:pointer; font-family:inherit; }}
  .chip.active {{ background:#A78BFA22; color:var(--violet); border-color:var(--violet); }}
  .chip.cmt-chip.active {{ background:#2DD4BF22; color:var(--teal); border-color:var(--teal); }}
  .search-input {{ background:var(--surface); color:var(--ink); border:1px solid var(--border); border-radius:999px; padding:7px 14px; font-size:13px; min-width:220px; font-family:inherit; }}
  .search-input:focus {{ outline:none; border-color:var(--violet); }}
  .cards {{ display:flex; flex-direction:column; gap:20px; }}
  .card, .cmt-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:22px; }}
  .card.hidden, .cmt-card.hidden {{ display:none; }}
  .cmt-card.is-sent {{ opacity:0.65; border-color:#4ADE8044; }}
  .card-top {{ display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; align-items:center; }}
  .meta-pills {{ display:flex; gap:8px; flex-wrap:wrap; }}
  .pill {{ font-family:var(--font-mono); font-size:11px; padding:4px 9px; border-radius:999px; border:1px solid var(--border); color:var(--muted); }}
  .pill.teal {{ color:var(--teal); border-color:#2DD4BF44; }}
  .pill.status-approved, .pill.status-published {{ color:var(--green); border-color:#4ADE8055; }}
  .dirty-pill {{ color:var(--amber); border-color:#FBBF2455; background:#FBBF2414; }}
  .score-wrap {{ display:flex; flex-direction:column; align-items:flex-end; gap:4px; }}
  .score-note {{ font-family:var(--font-mono); font-size:10.5px; color:var(--muted); }}
  .score-note code {{ color:var(--teal); }}
  .score-badge {{ font-family:var(--font-mono); font-size:12px; padding:5px 11px; border-radius:999px; font-weight:600; }}
  .score-badge.good {{ background:#4ADE801F; color:var(--green); border:1px solid #4ADE8044; }}
  .score-badge.warn {{ background:#FBBF241F; color:var(--amber); border:1px solid #FBBF2444; }}
  .score-badge.bad {{ background:#F871711F; color:var(--red); border:1px solid #F8717144; }}
  .card-title {{ font-family:var(--font-serif); font-size:30px; font-weight:400; margin:12px 0 4px; }}
  .card-sub {{ font-family:var(--font-mono); font-size:12px; color:var(--muted); margin-bottom:16px; }}
  .card-grid {{ display:grid; grid-template-columns:360px 1fr; gap:22px; align-items:start; }}
  @media (max-width:920px) {{ .card-grid {{ grid-template-columns:1fr; }} }}
  .li-mockup {{ background:var(--surface); border:1px solid var(--border); border-radius:14px; overflow:hidden; max-width:420px; width:100%; margin:0 auto; }}
  .li-head {{ display:flex; gap:10px; padding:12px 14px 8px; align-items:center; }}
  .li-avatar {{ width:40px; height:40px; border-radius:50%; border:1.5px solid var(--violet); background:#181D29; display:flex; align-items:center; justify-content:center; font-family:var(--font-mono); font-weight:600; font-size:13px; flex-shrink:0; }}
  .li-meta {{ min-width:0; }}
  .li-name {{ font-size:13.5px; font-weight:700; color:var(--ink); }}
  .li-role {{ font-size:11.5px; color:var(--muted); white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:270px; }}
  .li-time {{ font-family:var(--font-mono); font-size:10.5px; color:#6D7A92; margin-top:1px; }}
  .li-body {{ padding:4px 14px 12px; font-size:13px; line-height:1.48; color:var(--ink); word-break:break-word; }}
  .fold-below {{ display:none; color:#CBD5E1; }}
  .li-body[data-expanded="1"] .fold-below {{ display:inline; }}
  .li-body[data-expanded="1"] .fold-ellipsis {{ display:none; }}
  .fold-toggle {{ background:transparent; border:none; color:var(--teal); font-family:inherit; font-size:12.5px; font-weight:600; cursor:pointer; padding:0 0 0 4px; }}
  .frame-45 {{ aspect-ratio:4/5; background:linear-gradient(160deg,#161B26,#0E1118); border-top:1px solid var(--border); border-bottom:1px solid var(--border); padding:20px; display:flex; flex-direction:column; justify-content:space-between; overflow:hidden; }}
  .frame-45.has-media {{ padding:0; aspect-ratio:4/5; }}
  .frame-pair {{ display:grid; grid-template-columns:1fr 1fr; gap:3px; background:var(--border); }}
  .zoom-btn {{ padding:0; border:0; background:none; cursor:zoom-in; display:block; width:100%; height:100%; }}
  .zoom-btn:focus-visible {{ outline:2px solid var(--violet); outline-offset:-2px; }}
  .frame-img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .frame-iframe {{ width:100%; height:100%; border:0; display:block; background:var(--surface); }}
  .frame-video {{ width:100%; height:100%; object-fit:cover; display:block; background:#000; }}
  .media-opt-wrap {{ display:flex; flex-direction:column; }}
  .media-opt-bar {{ display:flex; gap:6px; flex-wrap:wrap; padding:8px 12px; border-top:1px solid var(--border); background:#0D1017; }}
  .media-opt-btn {{ background:var(--card); color:var(--muted); border:1px solid var(--border); border-radius:999px; padding:4px 10px; font-size:11.5px; cursor:pointer; font-family:inherit; }}
  .media-opt-btn.active {{ color:var(--violet); border-color:var(--violet); background:#A78BFA1F; }}
  .frame-kicker {{ font-family:var(--font-mono); font-size:10px; letter-spacing:0.12em; }}
  .frame-title {{ font-family:var(--font-serif); font-size:24px; line-height:1.18; margin:10px 0; }}
  .frame-hint {{ font-size:12px; line-height:1.45; color:var(--muted); flex:1; }}
  .frame-foot {{ font-family:var(--font-mono); font-size:11px; color:var(--muted); border-top:1px solid var(--border); padding-top:10px; }}
  .li-footer {{ display:grid; grid-template-columns:repeat(4,1fr); text-align:center; padding:9px 8px; font-size:11.5px; color:var(--muted); border-top:1px solid var(--border); background:#0D1017; }}
  .field-label {{ display:block; font-size:12px; color:var(--muted); margin-bottom:8px; }}
  .post-input, .cta-input, .cmt-input {{ width:100%; background:var(--surface); color:var(--ink); border:1px solid var(--border); border-radius:12px; padding:14px; font-family:var(--font-sans); font-size:14px; line-height:1.55; resize:vertical; }}
  .post-input:focus, .cta-input:focus, .cmt-input:focus {{ outline:none; border-color:var(--violet); }}
  .editor-actions {{ display:flex; justify-content:space-between; align-items:center; gap:12px; flex-wrap:wrap; margin-top:10px; }}
  .meta-inline {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; }}
  .char-meta {{ font-family:var(--font-mono); font-size:12px; color:var(--muted); }}
  .action-group {{ display:flex; align-items:center; gap:14px; flex-wrap:wrap; }}
  .pick-label, .sent-label {{ font-size:13px; color:var(--muted); display:flex; align-items:center; gap:6px; cursor:pointer; }}
  .sent-label {{ color:var(--green); }}
  .btn-primary {{ background:var(--violet); color:#0B0D11; border:none; border-radius:10px; padding:9px 15px; font-weight:700; font-size:13px; cursor:pointer; font-family:inherit; }}
  .btn-teal {{ background:var(--teal); color:#0B0D11; border:none; border-radius:10px; padding:9px 15px; font-weight:700; font-size:13px; cursor:pointer; font-family:inherit; }}
  .btn-mini {{ background:transparent; color:var(--teal); border:1px solid #2DD4BF55; border-radius:8px; padding:5px 10px; font-size:12px; cursor:pointer; font-family:inherit; }}
  .btn-link {{ color:var(--teal); text-decoration:none; border:1px solid #2DD4BF55; border-radius:10px; padding:8px 12px; font-size:13px; white-space:nowrap; }}
  .cta-box {{ margin-top:14px; padding:12px 14px; background:var(--surface); border:1px dashed #2DD4BF44; border-radius:12px; }}
  .vbrief-box {{ margin-top:12px; padding:11px 14px; background:#0D121D; border:1px solid #659DFF33; border-radius:12px; font-size:12.5px; }}
  .vbrief-head {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:6px; color:#93C5FD; }}
  .vbrief-row {{ color:var(--muted); line-height:1.45; margin-top:3px; }}
  .vbrief-row span {{ color:var(--ink); font-weight:600; }}
  .cmt-prog-wrap {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:12px 16px; margin-bottom:14px; display:flex; flex-direction:column; gap:10px; }}
  .cmt-prog-bar {{ height:7px; background:#1A202E; border-radius:999px; overflow:hidden; }}
  .cmt-prog-fill {{ height:100%; background:linear-gradient(90deg,var(--teal),var(--green)); width:0%; transition:width .2s ease; }}
  .cta-head {{ display:flex; justify-content:space-between; align-items:center; font-size:12px; color:var(--teal); margin-bottom:8px; }}
  .lint-notes {{ margin:12px 0 0; padding-left:18px; font-size:12.5px; }}
  .lint-notes .err {{ color:var(--red); }}
  .lint-notes .wrn {{ color:var(--amber); }}
  .target-row {{ display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; margin:14px 0 12px; }}
  .cmt-author {{ font-size:19px; margin:0 0 4px; }}
  .summary {{ margin:0 0 6px; font-size:13.5px; color:var(--muted); }}
  .reply-hint {{ font-family:var(--font-mono); font-size:11.5px; color:var(--violet); }}
  .card-foot {{ display:flex; justify-content:space-between; align-items:center; margin-top:12px; gap:12px; flex-wrap:wrap; }}
  .diag-grid {{ display:grid; grid-template-columns:320px 1fr; gap:20px; align-items:start; }}
  @media (max-width:900px) {{ .diag-grid {{ grid-template-columns:1fr; }} }}
  .diag-card, .roadmap-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:22px; }}
  .diag-score {{ font-family:var(--font-mono); font-size:42px; font-weight:600; color:var(--violet); margin:8px 0 4px; }}
  .diag-fixes {{ margin:14px 0 0; padding-left:18px; font-size:13.5px; line-height:1.55; color:var(--ink); }}
  .md-h1 {{ font-family:var(--font-serif); font-size:32px; font-weight:400; margin:6px 0 12px; }}
  .md-h2 {{ font-family:var(--font-serif); font-size:24px; font-weight:400; margin:20px 0 8px; color:var(--violet); }}
  .md-h3, .md-h4 {{ font-size:16px; font-weight:700; margin:14px 0 6px; color:var(--teal); }}
  .md-p {{ font-size:14px; line-height:1.6; color:var(--ink); margin:8px 0; }}
  .md-list {{ padding-left:20px; font-size:14px; line-height:1.55; margin:8px 0; }}
  .md-quote {{ margin:12px 0; padding:10px 14px; border-left:3px solid var(--teal); background:var(--surface); border-radius:0 10px 10px 0; font-size:13.5px; color:var(--muted); }}
  .md-code {{ background:var(--surface); border:1px solid var(--border); border-radius:10px; padding:12px; overflow-x:auto; font-family:var(--font-mono); font-size:12px; }}
  .md-table-wrap {{ overflow-x:auto; margin:12px 0; }}
  .md-table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  .md-table th, .md-table td {{ border:1px solid var(--border); padding:8px 10px; text-align:left; }}
  .md-table th {{ background:var(--surface); color:var(--teal); font-family:var(--font-mono); font-size:11.5px; }}
  .md-hr {{ border:none; border-top:1px solid var(--border); margin:18px 0; }}
  .empty-state {{ background:var(--surface); border:1px dashed var(--border); border-radius:14px; padding:22px; color:var(--muted); font-size:13.5px; text-align:center; }}
  .ombra-foot {{ margin-top:40px; padding-top:18px; border-top:1px solid var(--border); text-align:center; font-family:var(--font-mono); font-size:12px; color:var(--muted); }}
  .ombra-foot a {{ color:var(--violet); text-decoration:none; }}
  .ombra-foot a:hover {{ text-decoration:underline; }}
  .growth-strip {{ background:linear-gradient(135deg,#131926,#101B20); border:1px solid #2DD4BF44; border-radius:16px; padding:16px 20px; margin:0 0 20px; display:flex; justify-content:space-between; align-items:center; gap:18px; flex-wrap:wrap; }}
  .gstrip-eyebrow {{ font-family:var(--font-mono); font-size:11px; color:var(--teal); text-transform:uppercase; letter-spacing:0.08em; margin-bottom:8px; }}
  .gstrip-metrics {{ display:flex; gap:22px; flex-wrap:wrap; align-items:baseline; }}
  .gstrip-item {{ display:flex; flex-direction:column; gap:2px; }}
  .gstrip-k {{ font-size:11.5px; color:var(--muted); }}
  .gstrip-v {{ font-family:var(--font-mono); font-size:19px; font-weight:700; color:var(--ink); }}
  .gstrip-v small {{ font-size:11.5px; font-weight:500; color:var(--muted); margin-left:4px; }}
  .gstrip-v small.pos {{ color:var(--green); }}
  .dash-panel {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:22px; }}
  .dash-title {{ font-family:var(--font-serif); font-size:30px; font-weight:400; margin:6px 0 16px; }}
  .dash-h {{ font-family:var(--font-serif); font-size:23px; font-weight:400; margin:4px 0 14px; color:var(--ink); }}
  .goals-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; }}
  @media (max-width:1050px) {{ .goals-grid {{ grid-template-columns:repeat(2,1fr); }} }}
  @media (max-width:600px) {{ .goals-grid {{ grid-template-columns:1fr; }} }}
  .ignitor-bar {{ display:flex; gap:14px; flex-wrap:wrap; align-items:center; margin-top:10px; padding-top:10px; border-top:1px solid #232A38; font-size:12.5px; }}
  .ignitor-lbl {{ font-family:var(--font-mono); font-size:11px; color:var(--amber); font-weight:700; }}
  .ign-chk {{ display:flex; align-items:center; gap:6px; color:var(--ink); cursor:pointer; }}
  .roadmap-details {{ margin-top:18px; background:var(--card); border:1px solid var(--border); border-radius:16px; padding:14px 18px; }}
  .roadmap-details summary {{ cursor:pointer; font-family:var(--font-mono); font-size:13px; color:var(--teal); font-weight:600; list-style:none; }}
  .roadmap-details[open] summary {{ margin-bottom:16px; }}
  .goal-card {{ background:var(--surface); border:1px solid var(--border); border-radius:13px; padding:16px; }}
  .goal-top {{ display:flex; justify-content:space-between; font-size:12px; color:var(--muted); margin-bottom:8px; }}
  .goal-pct {{ font-family:var(--font-mono); color:var(--teal); font-weight:600; }}
  .goal-nums {{ display:flex; align-items:baseline; gap:8px; font-family:var(--font-mono); margin-bottom:10px; }}
  .goal-cur {{ font-size:24px; font-weight:700; color:var(--ink); }}
  .goal-arrow {{ color:var(--muted); }}
  .goal-tgt {{ font-size:17px; font-weight:600; color:var(--violet); }}
  .goal-bar {{ height:7px; background:#1A202E; border-radius:999px; overflow:hidden; margin-bottom:8px; }}
  .goal-fill {{ height:100%; background:linear-gradient(90deg,var(--violet),var(--teal)); border-radius:999px; }}
  .goal-note {{ font-size:12px; color:var(--muted); }}
  .dash-two-col {{ display:grid; grid-template-columns:1.15fr 1fr; gap:18px; }}
  @media (max-width:920px) {{ .dash-two-col {{ grid-template-columns:1fr; }} }}
  .top-bars {{ display:flex; flex-direction:column; gap:12px; }}
  .top-row {{ display:flex; flex-direction:column; gap:5px; }}
  .top-meta {{ display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; font-size:13px; }}
  .top-meta span {{ font-family:var(--font-mono); font-size:11.5px; color:var(--muted); }}
  .top-bar-wrap {{ display:flex; align-items:center; gap:10px; }}
  .top-bar {{ height:10px; background:linear-gradient(90deg,#7C3AED,#2DD4BF); border-radius:999px; }}
  .top-val {{ font-family:var(--font-mono); font-size:12px; color:var(--teal); white-space:nowrap; }}
  .dash-list {{ margin:0; padding-left:18px; font-size:13.5px; line-height:1.6; color:var(--ink); }}
  .ops-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:12px; }}
  .op-card {{ background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:14px; }}
  .op-day {{ font-family:var(--font-mono); font-size:12px; color:var(--teal); font-weight:700; margin-bottom:6px; }}
  .op-role {{ font-size:13.5px; font-weight:600; color:var(--ink); margin-bottom:6px; }}
  .op-fmt {{ font-family:var(--font-mono); font-size:11.5px; color:var(--violet); }}
  .weeks-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr)); gap:14px; }}
  .wk-col {{ background:var(--surface); border:1px solid var(--border); border-radius:13px; padding:15px; display:flex; flex-direction:column; gap:10px; }}
  .wk-head {{ display:flex; flex-direction:column; gap:2px; padding-bottom:10px; border-bottom:1px solid var(--border); }}
  .wk-head strong {{ font-size:14.5px; color:var(--ink); }}
  .wk-head span {{ font-size:12px; color:var(--teal); }}
  .wk-list {{ display:flex; flex-direction:column; gap:9px; }}
  .wk-item {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:10px 12px; }}
  .wk-top {{ display:flex; justify-content:space-between; align-items:center; gap:6px; margin-bottom:4px; }}
  .wk-when {{ font-family:var(--font-mono); font-size:11px; color:var(--muted); }}
  .wk-badge {{ font-family:var(--font-mono); font-size:10px; padding:2px 7px; border-radius:999px; font-weight:600; }}
  .wk-badge.good {{ background:#4ADE801F; color:var(--green); border:1px solid #4ADE8055; }}
  .wk-badge.warn {{ background:#FBBF241F; color:var(--amber); border:1px solid #FBBF2455; }}
  .wk-badge.plan {{ background:#A78BFA1A; color:var(--violet); border:1px solid #A78BFA44; }}
  .wk-topic {{ font-size:13px; color:var(--ink); line-height:1.4; }}
  {lightbox_css}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="brand">linkedin-ombra · Studio Unificado v0.8 (Helen UI + Marco 3D)</div>
      <h1>{safe_name}</h1>
      <p class="subtitle">{safe_role}</p>
    </div>
    <div class="header-badges">
      <span class="hbadge violet">Objetivo: {safe_obj}</span>
      <span class="hbadge teal">{safe_speed}</span>
    </div>
  </header>

  <section class="kpis">
    <div class="kpi"><div class="kpi-label">Total en inventario</div><div class="kpi-value">{total_posts}</div></div>
    <div class="kpi"><div class="kpi-label">Aprobados</div><div class="kpi-value" style="color:var(--green);">{approved_count}</div></div>
    <div class="kpi"><div class="kpi-label">Anti-Slop PASS</div><div class="kpi-value" style="color:var(--teal);">{pass_count}/{total_posts}</div></div>
    <div class="kpi"><div class="kpi-label">Score promedio</div><div class="kpi-value" style="color:var(--violet);">{avg_score}/100</div></div>
    <div class="kpi"><div class="kpi-label">Ronda comentarios</div><div class="kpi-value" id="kpi-comments">{total_comments}</div></div>
    <div class="kpi"><div class="kpi-label">{baseline_kpi_label}</div><div class="kpi-value" style="color:var(--amber);">{baseline_display}</div></div>
  </section>
  {growth_banner_html}

  <nav class="tabs" role="tablist" aria-label="Secciones del Studio">
    <button type="button" id="tabbtn-posts" class="tab-btn active" data-tab="posts" role="tab" aria-selected="true" aria-controls="tab-posts" tabindex="0">Posts &amp; Calendario · Videos MP4</button>
    <button type="button" id="tabbtn-cockpit" class="tab-btn" data-tab="cockpit" role="tab" aria-selected="false" aria-controls="tab-cockpit" tabindex="-1">Comment Cockpit</button>
    <button type="button" id="tabbtn-diagnostic" class="tab-btn" data-tab="diagnostic" role="tab" aria-selected="false" aria-controls="tab-diagnostic" tabindex="-1">Diagnóstico &amp; Ruta 30/60/90 · Métricas &amp; Plan Enero</button>
  </nav>

  <section id="tab-posts" class="tab-panel active" role="tabpanel" aria-labelledby="tabbtn-posts" tabindex="0">
    <div class="filters-sticky">
      <div class="filters-row">
        <div class="filter-group" id="voice-filters">
          <span class="filter-label">Voz</span>
          {"".join(voice_filter_btns)}
        </div>
        <div class="filter-group">
          <input type="search" id="post-search" class="search-input" placeholder="Buscar..." aria-label="Buscar posts">
          <span class="hbadge teal" id="week-counter" title="Posts elegidos para esta semana" aria-live="polite">0 / {posts_per_week}</span>
          <button type="button" class="btn-mini" id="export-posts-json" title="Descarga posts.json con tus ediciones de texto">⬇ Descargar posts.json</button>
        </div>
      </div>
      <div class="filters-row">
        <div class="filter-group" id="status-filters">
          <span class="filter-label">Estado</span>
          <button type="button" class="chip active" data-status="all">Todos</button>
          <button type="button" class="chip" data-status="approved">Aprobados</button>
          <button type="button" class="chip" data-status="draft">Borradores</button>
          <button type="button" class="chip" data-status="published">Publicados</button>
        </div>
        <div class="filter-group" id="format-filters">
          <span class="filter-label">Formato</span>
          <button type="button" class="chip active" data-format="all">Todos</button>
          <button type="button" class="chip" data-format="text">Solo Texto</button>
          <button type="button" class="chip" data-format="image_4x5">Imagen 4:5</button>
          <button type="button" class="chip" data-format="carousel_pdf">Carrusel PDF</button>
          <button type="button" class="chip" data-format="video_short">Video 30-60s</button>
          <button type="button" class="chip" data-format="visual_data">Tarjeta de Datos</button>
          <button type="button" class="chip" data-format="visual_anim">Tarjeta Animada 6s</button>
        </div>
      </div>
    </div>
    <main class="cards">
      {"".join(cards_html) if cards_html else '<div class="empty-state">No hay posts en la cola todavía.</div>'}
    </main>
  </section>

  <section id="tab-cockpit" class="tab-panel" role="tabpanel" aria-labelledby="tabbtn-cockpit" tabindex="0">
    <div class="cmt-prog-wrap">
      <div class="filters-row">
        <div class="filter-group" id="cmt-cat-tabs">
          <span class="filter-label">Enfoque</span>
          <button type="button" class="chip cmt-cat-chip active" data-cat-filter="all">Todos</button>
          <button type="button" class="chip cmt-cat-chip" data-cat-filter="pending">Solo pendientes</button>
          <button type="button" class="chip cmt-cat-chip" data-cat-filter="urgente">Urgentes (Mis posts / DMs)</button>
          <button type="button" class="chip cmt-cat-chip" data-cat-filter="nicho">Crecimiento en tu nicho</button>
        </div>
        <div class="filter-group">
          <span class="hbadge {comments_sec['batch_badge_cls']}">{comments_sec["batch_badge_text"]}</span>
          <span class="hbadge teal" id="sent-counter" aria-live="polite">0 / {total_comments}</span>
        </div>
      </div>
      <div class="cmt-prog-bar"><div class="cmt-prog-fill" id="cmt-prog-fill"></div></div>
      <div class="filter-group" id="cmt-voice-tabs">
        <span class="filter-label">Voz</span>
        {comments_sec["voice_tabs_html"]}
      </div>
    </div>
    <div class="cards">
      {comments_sec["cards_html"]}
    </div>
  </section>

  <section id="tab-diagnostic" class="tab-panel" role="tabpanel" aria-labelledby="tabbtn-diagnostic" tabindex="0">
    {growth_dash_html}
    {"<details class='roadmap-details'><summary>Ver documento fuente ROADMAP.md y diagnóstico OAuth completo ▾</summary>" if growth_dash_html else ""}
    <div class="diag-grid" style="margin-top:12px;">
      <div class="diag-card">
        <div class="brand">Diagnóstico base</div>
        <div class="diag-score">{baseline_display}</div>
        <div class="subtitle">Fuente: <code>{baseline_source}</code></div>
        <h3 class="md-h3" style="margin-top:18px;">Prioridades de mejora</h3>
        <ul class="diag-fixes">{fixes_html}</ul>
      </div>
      <div class="roadmap-card">
        {roadmap_html}
      </div>
    </div>
    {"</details>" if growth_dash_html else ""}
  </section>

  <footer class="ombra-foot">Generado con <strong>linkedin-ombra</strong> · Licencia MIT · <a href="https://soyandresvalero.com" target="_blank" rel="noopener">soyandresvalero.com</a></footer>
</div>
{lightbox_markup}
<script>
(function() {{
  const STORE_KEY = {safe_store_key};
  const targetWeek = {posts_per_week};
  const totalComments = {total_comments};
  const foldLimit = {fold_chars};

  function loadState() {{
    try {{
      const raw = localStorage.getItem(STORE_KEY);
      return raw ? JSON.parse(raw) : {{}};
    }} catch (_e) {{
      return {{}};
    }}
  }}

  function saveState(next) {{
    try {{
      localStorage.setItem(STORE_KEY, JSON.stringify(next));
    }} catch (_e) {{}}
  }}

  const state = loadState();
  state.weekPicks = state.weekPicks || {{}};
  state.sentComments = state.sentComments || {{}};

  // Tab navigation with ARIA state, ArrowLeft/ArrowRight keys, and localStorage persistence
  const tabBtns = Array.from(document.querySelectorAll('.tab-btn'));
  const tabPanels = Array.from(document.querySelectorAll('.tab-panel'));
  function activateTab(name, moveFocus) {{
    const valid = ['posts', 'cockpit', 'diagnostic'].includes(name) ? name : 'posts';
    tabBtns.forEach(b => {{
      const isAct = b.dataset.tab === valid;
      b.classList.toggle('active', isAct);
      b.setAttribute('aria-selected', isAct ? 'true' : 'false');
      b.setAttribute('tabindex', isAct ? '0' : '-1');
      if (isAct && moveFocus) b.focus();
    }});
    tabPanels.forEach(p => p.classList.toggle('active', p.id === 'tab-' + valid));
    const gstrip = document.getElementById('growth-strip');
    if (gstrip) gstrip.style.display = (valid === 'diagnostic') ? 'none' : '';
    state.activeTab = valid;
    saveState(state);
  }}
  tabBtns.forEach((btn, idx) => {{
    btn.addEventListener('click', () => activateTab(btn.dataset.tab, false));
    btn.addEventListener('keydown', (e) => {{
      let nextIdx = null;
      if (e.key === 'ArrowRight') nextIdx = (idx + 1) % tabBtns.length;
      else if (e.key === 'ArrowLeft') nextIdx = (idx - 1 + tabBtns.length) % tabBtns.length;
      else if (e.key === 'Home') nextIdx = 0;
      else if (e.key === 'End') nextIdx = tabBtns.length - 1;
      if (nextIdx !== null) {{
        e.preventDefault();
        activateTab(tabBtns[nextIdx].dataset.tab, true);
      }}
    }});
  }});
  const urlTab = new URLSearchParams(window.location.search).get('tab') || (window.location.hash || '').replace('#', '');
  activateTab(urlTab || state.activeTab || 'posts', false);
  document.querySelectorAll('.jump-tab-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      activateTab(btn.dataset.jumpTab, true);
      window.scrollTo({{ top: 0, behavior: 'smooth' }});
    }});
  }});

  // Post filters
  let activeVoice = 'all';
  let activeStatus = 'all';
  let activeFormat = 'all';
  let searchQuery = '';
  const postCards = Array.from(document.querySelectorAll('#tab-posts .card'));

  function applyPostFilters() {{
    const q = searchQuery.trim().toLowerCase();
    postCards.forEach(card => {{
      const matchV = activeVoice === 'all' || card.dataset.voice === activeVoice;
      const matchS = activeStatus === 'all' || card.dataset.status === activeStatus;
      const matchF = activeFormat === 'all' || card.dataset.format === activeFormat;
      const matchQ = !q || (card.dataset.search || '').includes(q);
      card.classList.toggle('hidden', !(matchV && matchS && matchF && matchQ));
    }});
  }}

  document.querySelectorAll('#voice-filters .chip').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#voice-filters .chip').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeVoice = btn.dataset.filter;
      applyPostFilters();
    }});
  }});

  document.querySelectorAll('#status-filters .chip').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#status-filters .chip').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeStatus = btn.dataset.status;
      applyPostFilters();
    }});
  }});

  document.querySelectorAll('#format-filters .chip').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#format-filters .chip').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeFormat = btn.dataset.format;
      applyPostFilters();
    }});
  }});

  const searchInput = document.getElementById('post-search');
  if (searchInput) {{
    searchInput.addEventListener('input', () => {{
      searchQuery = searchInput.value || '';
      applyPostFilters();
    }});
  }}

  // Week pick checkboxes persisted in localStorage
  function updateWeekCounter() {{
    const checked = document.querySelectorAll('.week-pick:checked').length;
    const el = document.getElementById('week-counter');
    if (el) el.textContent = checked + ' / ' + targetWeek;
  }}
  document.querySelectorAll('.week-pick').forEach(cb => {{
    const pid = cb.dataset.postId;
    if (pid && state.weekPicks[pid]) cb.checked = true;
    cb.addEventListener('change', () => {{
      if (pid) {{
        state.weekPicks[pid] = cb.checked;
        saveState(state);
      }}
      updateWeekCounter();
    }});
  }});
  updateWeekCounter();

  // Comment Cockpit v2: operational filters, progress bar, 1-click Copy + Open LinkedIn, live char count
  const cmtCards = Array.from(document.querySelectorAll('#tab-cockpit .cmt-card'));
  let activeCmtVoice = 'all';
  let activeCmtCat = 'all';

  function applyCmtFilters() {{
    cmtCards.forEach(card => {{
      const isDone = card.classList.contains('is-sent');
      const matchV = activeCmtVoice === 'all' || card.dataset.voice === activeCmtVoice;
      const matchC = activeCmtCat === 'all'
        || (activeCmtCat === 'pending' && !isDone)
        || (card.dataset.cat === activeCmtCat);
      card.classList.toggle('hidden', !(matchV && matchC));
    }});
  }}

  function updateSentCounter() {{
    let done = 0;
    cmtCards.forEach(card => {{
      const cb = card.querySelector('.sent-toggle');
      const isDone = cb && cb.checked;
      card.classList.toggle('is-sent', Boolean(isDone));
      if (isDone) done++;
    }});
    const el = document.getElementById('sent-counter');
    if (el) el.textContent = done + ' / ' + totalComments;
    const fill = document.getElementById('cmt-prog-fill');
    if (fill) fill.style.width = (totalComments ? Math.round((done / totalComments) * 100) : 0) + '%';
    applyCmtFilters();
  }}
  document.querySelectorAll('#tab-cockpit .sent-toggle').forEach(cb => {{
    const cid = cb.dataset.cmtId;
    if (cid && state.sentComments[cid]) cb.checked = true;
    cb.addEventListener('change', () => {{
      if (cid) {{
        state.sentComments[cid] = cb.checked;
        saveState(state);
      }}
      updateSentCounter();
    }});
  }});
  updateSentCounter();

  document.querySelectorAll('#cmt-voice-tabs .cmt-chip').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#cmt-voice-tabs .cmt-chip').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeCmtVoice = btn.dataset.cmtFilter;
      applyCmtFilters();
    }});
  }});

  document.querySelectorAll('#cmt-cat-tabs .cmt-cat-chip').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#cmt-cat-tabs .cmt-cat-chip').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      activeCmtCat = btn.dataset.catFilter;
      applyCmtFilters();
    }});
  }});

  document.querySelectorAll('.cmt-input').forEach(ta => {{
    ta.addEventListener('input', () => {{
      const lbl = document.getElementById(ta.dataset.lenTarget);
      if (lbl) lbl.textContent = ta.value.length + ' chars';
    }});
  }});

  document.querySelectorAll('.copy-open-btn').forEach(btn => {{
    btn.addEventListener('click', async () => {{
      const target = document.getElementById(btn.dataset.copyTarget);
      if (target) {{
        try {{ await navigator.clipboard.writeText(target.value); }} catch (_e) {{ target.select(); document.execCommand('copy'); }}
      }}
      const orig = btn.textContent;
      btn.textContent = 'Copiado · Abriendo...';
      if (btn.dataset.openUrl) window.open(btn.dataset.openUrl, '_blank', 'noopener,noreferrer');
      setTimeout(() => btn.textContent = orig, 1500);
    }});
  }});

  // Media option selectors
  document.querySelectorAll('.media-opt-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      const wrap = btn.closest('.media-opt-wrap');
      if (!wrap) return;
      wrap.querySelectorAll('.media-opt-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const img = document.getElementById(btn.dataset.target);
      if (img && btn.dataset.src) img.src = btn.dataset.src;
    }});
  }});

  // Interactive 210-char mobile fold toggle
  document.querySelectorAll('.fold-toggle').forEach(btn => {{
    btn.addEventListener('click', () => {{
      const box = document.getElementById('fold-box-' + btn.dataset.card);
      if (!box) return;
      const expanded = box.dataset.expanded === '1';
      box.dataset.expanded = expanded ? '0' : '1';
      btn.textContent = expanded ? '…ver más' : 'ver menos';
    }});
  }});

  // Live textarea char count + fold preview sync
  function escHtml(s) {{
    return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/\\n/g, '<br>');
  }}
  document.querySelectorAll('.post-input').forEach(ta => {{
    ta.addEventListener('input', () => {{
      const idx = ta.dataset.card;
      const limit = parseInt(ta.dataset.fold || String(foldLimit), 10) || 210;
      const val = ta.value;
      const words = val.trim() ? val.trim().split(/\\s+/).length : 0;
      const meta = document.getElementById('meta-' + idx);
      if (meta) meta.textContent = val.length + ' / 2800 chars · ' + words + ' palabras';
      const dirty = document.getElementById('dirty-' + idx);
      if (dirty) dirty.hidden = (val === ta.dataset.original);

      const aboveEl = document.getElementById('fold-above-' + idx);
      const belowEl = document.getElementById('fold-below-' + idx);
      const ellEl = document.getElementById('fold-ellipsis-' + idx);
      const togBtn = document.querySelector('.fold-toggle[data-card="' + idx + '"]');
      if (aboveEl && belowEl && ellEl && togBtn) {{
        if (val.length > limit) {{
          aboveEl.innerHTML = escHtml(val.slice(0, limit));
          belowEl.innerHTML = escHtml(val.slice(limit));
          belowEl.style.display = '';
          ellEl.style.display = '';
          togBtn.style.display = '';
        }} else {{
          aboveEl.innerHTML = escHtml(val);
          belowEl.innerHTML = '';
          belowEl.style.display = 'none';
          ellEl.style.display = 'none';
          togBtn.style.display = 'none';
        }}
      }}
    }});
  }});

  // Daily 30-min Ignitor checklist persisted in localStorage
  state.dailyIgnitor = state.dailyIgnitor || {{}};
  document.querySelectorAll('.daily-chk').forEach(cb => {{
    const k = cb.dataset.chk;
    if (k && state.dailyIgnitor[k]) cb.checked = true;
    cb.addEventListener('change', () => {{
      if (k) {{ state.dailyIgnitor[k] = cb.checked; saveState(state); }}
    }});
  }});

  // Restore original post copy button
  document.querySelectorAll('.reset-btn').forEach(btn => {{
    btn.addEventListener('click', () => {{
      const ta = document.getElementById(btn.dataset.resetTarget);
      if (!ta) return;
      ta.value = ta.dataset.original || '';
      ta.dispatchEvent(new Event('input'));
    }});
  }});

  // Export edited posts.json so browser edits can be saved to disk cleanly
  const expBtn = document.getElementById('export-posts-json');
  if (expBtn) {{
    expBtn.addEventListener('click', () => {{
      const exported = Array.from(document.querySelectorAll('#tab-posts .card')).map(card => {{
        const pid = card.dataset.postId || '';
        const ta = card.querySelector('.post-input');
        const cta = card.querySelector('.cta-input');
        const titleEl = card.querySelector('.card-title');
        return {{
          id: pid,
          title: titleEl ? titleEl.textContent : '',
          voice: card.dataset.voice || 'personal',
          status: card.dataset.status || 'draft',
          format: card.dataset.format || 'texto',
          body: ta ? ta.value : '',
          first_comment_cta: cta ? cta.value : '',
        }};
      }});
      const blob = new Blob([JSON.stringify({{ schema_version: '1.0.0', posts: exported }}, null, 2)], {{ type: 'application/json' }});
      const url = URL.createObjectURL(blob);
      const dl = document.createElement('a');
      dl.href = url;
      dl.download = 'posts-editados.json';
      dl.dispatchEvent(new MouseEvent('click'));
      setTimeout(() => URL.revokeObjectURL(url), 3000);
    }});
  }}

  // 1-click copy buttons with polite live announcement
  const liveStatus = document.getElementById('copy-live-status');
  document.querySelectorAll('.copy-btn').forEach(btn => {{
    btn.addEventListener('click', async () => {{
      const target = document.getElementById(btn.dataset.copyTarget);
      if (!target) return;
      try {{
        await navigator.clipboard.writeText(target.value);
        const orig = btn.textContent;
        btn.textContent = 'Copiado';
        if (liveStatus) liveStatus.textContent = 'Texto copiado al portapapeles';
        setTimeout(() => btn.textContent = orig, 1400);
      }} catch (_e) {{
        target.select();
        document.execCommand('copy');
        if (liveStatus) liveStatus.textContent = 'Texto copiado al portapapeles';
      }}
    }});
  }});
  {_lightbox_js()}
}})();
</script>
</body>
</html>
"""


def build_cockpit_html(
    config: dict[str, Any],
    comments_data: dict[str, Any],
) -> str:
    """Build Comment-Cockpit-Ombra.html with batch question-ratio guard, localStorage, and lightbox."""
    identity = config.get("identity", {})
    full_name = str(identity.get("full_name") or "Tu Perfil")
    store_key = f"ombra-cockpit-v4-{_storage_slug(full_name)}"
    sec = _prepare_comments_section(config, comments_data, id_prefix="cmt")
    total_comments = sec["total"]
    lightbox_css, lightbox_markup = _lightbox_html_and_css()
    safe_name = html.escape(full_name)
    safe_store_key = _safe_js_json(store_key)

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Comment Cockpit Ombra | {safe_name}</title>
<style>
  :root {{
    --bg:#0B0D11; --card:#131720; --surface:#0F131B; --border:#232A38;
    --ink:#F3F5F8; --muted:#9BA7BE; --violet:#A78BFA; --teal:#2DD4BF; --green:#4ADE80; --red:#F87171;
    --font-sans: 'Inter', 'Plus Jakarta Sans', ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
    --font-mono: 'IBM Plex Mono', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    --font-serif: 'Instrument Serif', Georgia, 'Times New Roman', serif;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:28px 22px 72px; background:var(--bg); color:var(--ink); font-family:var(--font-sans); }}
  .wrap {{ max-width:1100px; margin:0 auto; }}
  header {{ display:flex; justify-content:space-between; align-items:flex-end; gap:18px; flex-wrap:wrap; padding-bottom:22px; border-bottom:1px solid var(--border); }}
  .brand {{ font-family:var(--font-mono); font-size:12px; color:var(--teal); letter-spacing:0.12em; text-transform:uppercase; }}
  h1 {{ font-family:var(--font-serif); font-size:42px; font-weight:400; margin:6px 0 4px; }}
  .subtitle {{ color:var(--muted); font-size:14px; margin:0; }}
  .header-right {{ display:flex; gap:10px; flex-wrap:wrap; align-items:center; }}
  .badge {{ font-family:var(--font-mono); font-size:12px; padding:7px 12px; border-radius:999px; border:1px solid var(--border); background:var(--card); }}
  .badge.good {{ color:var(--green); border-color:#4ADE8055; background:#4ADE8015; }}
  .badge.bad {{ color:var(--red); border-color:#F8717155; background:#F8717115; }}
  .filters {{ display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; align-items:center; margin:20px 0; }}
  .chip {{ background:var(--card); color:var(--muted); border:1px solid var(--border); border-radius:999px; padding:7px 14px; font-size:13px; cursor:pointer; font-family:inherit; }}
  .chip.active {{ background:#2DD4BF22; color:var(--teal); border-color:var(--teal); }}
  .cards {{ display:flex; flex-direction:column; gap:16px; }}
  .cmt-card {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:20px; }}
  .cmt-card.hidden {{ display:none; }}
  .cmt-card.is-sent {{ opacity:0.65; border-color:#4ADE8044; }}
  .card-top {{ display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap; align-items:center; }}
  .meta-pills {{ display:flex; gap:8px; flex-wrap:wrap; }}
  .pill {{ font-family:var(--font-mono); font-size:11px; padding:4px 9px; border-radius:999px; border:1px solid var(--border); color:var(--muted); }}
  .pill.teal {{ color:var(--teal); border-color:#2DD4BF44; }}
  .score-badge {{ font-family:var(--font-mono); font-size:11px; padding:5px 10px; border-radius:999px; font-weight:600; }}
  .score-badge.good {{ color:var(--green); background:#4ADE801A; border:1px solid #4ADE8044; }}
  .score-badge.bad {{ color:var(--red); background:#F871711A; border:1px solid #F8717144; }}
  .target-row {{ display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; margin:14px 0 12px; }}
  .cmt-author {{ font-size:19px; margin:0 0 4px; }}
  .summary {{ margin:0 0 6px; font-size:13.5px; color:var(--muted); }}
  .reply-hint {{ font-family:var(--font-mono); font-size:11.5px; color:var(--violet); }}
  .btn-link {{ color:var(--teal); text-decoration:none; border:1px solid #2DD4BF55; border-radius:10px; padding:8px 12px; font-size:13px; white-space:nowrap; }}
  .field-label {{ display:block; font-size:12px; color:var(--muted); margin-bottom:8px; }}
  .cmt-input {{ width:100%; background:var(--surface); color:var(--ink); border:1px solid var(--border); border-radius:12px; padding:12px 14px; font-family:var(--font-sans); font-size:14px; line-height:1.5; resize:vertical; }}
  .cmt-input:focus {{ outline:none; border-color:var(--teal); }}
  .card-foot {{ display:flex; justify-content:space-between; align-items:center; margin-top:12px; gap:12px; flex-wrap:wrap; }}
  .sent-label {{ display:flex; align-items:center; gap:8px; font-size:13.5px; color:var(--green); cursor:pointer; }}
  .btn-teal {{ background:var(--teal); color:#0B0D11; border:none; border-radius:10px; padding:9px 15px; font-weight:700; font-size:13px; cursor:pointer; font-family:inherit; }}
  .empty-state {{ background:var(--surface); border:1px dashed var(--border); border-radius:14px; padding:22px; color:var(--muted); font-size:13.5px; text-align:center; }}
  .ombra-foot {{ margin-top:40px; padding-top:18px; border-top:1px solid var(--border); text-align:center; font-family:var(--font-mono); font-size:12px; color:var(--muted); }}
  .ombra-foot a {{ color:var(--teal); text-decoration:none; }}
  .ombra-foot a:hover {{ text-decoration:underline; }}
  .growth-strip {{ background:linear-gradient(135deg,#131926,#101B20); border:1px solid #2DD4BF44; border-radius:16px; padding:16px 20px; margin:0 0 20px; display:flex; justify-content:space-between; align-items:center; gap:18px; flex-wrap:wrap; }}
  .gstrip-eyebrow {{ font-family:var(--font-mono); font-size:11px; color:var(--teal); text-transform:uppercase; letter-spacing:0.08em; margin-bottom:8px; }}
  .gstrip-metrics {{ display:flex; gap:22px; flex-wrap:wrap; align-items:baseline; }}
  .gstrip-item {{ display:flex; flex-direction:column; gap:2px; }}
  .gstrip-k {{ font-size:11.5px; color:var(--muted); }}
  .gstrip-v {{ font-family:var(--font-mono); font-size:19px; font-weight:700; color:var(--ink); }}
  .gstrip-v small {{ font-size:11.5px; font-weight:500; color:var(--muted); margin-left:4px; }}
  .gstrip-v small.pos {{ color:var(--green); }}
  .dash-panel {{ background:var(--card); border:1px solid var(--border); border-radius:16px; padding:22px; }}
  .dash-title {{ font-family:var(--font-serif); font-size:30px; font-weight:400; margin:6px 0 16px; }}
  .dash-h {{ font-family:var(--font-serif); font-size:23px; font-weight:400; margin:4px 0 14px; color:var(--ink); }}
  .goals-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; }}
  @media (max-width:1050px) {{ .goals-grid {{ grid-template-columns:repeat(2,1fr); }} }}
  @media (max-width:600px) {{ .goals-grid {{ grid-template-columns:1fr; }} }}
  .ignitor-bar {{ display:flex; gap:14px; flex-wrap:wrap; align-items:center; margin-top:10px; padding-top:10px; border-top:1px solid #232A38; font-size:12.5px; }}
  .ignitor-lbl {{ font-family:var(--font-mono); font-size:11px; color:var(--amber); font-weight:700; }}
  .ign-chk {{ display:flex; align-items:center; gap:6px; color:var(--ink); cursor:pointer; }}
  .roadmap-details {{ margin-top:18px; background:var(--card); border:1px solid var(--border); border-radius:16px; padding:14px 18px; }}
  .roadmap-details summary {{ cursor:pointer; font-family:var(--font-mono); font-size:13px; color:var(--teal); font-weight:600; list-style:none; }}
  .roadmap-details[open] summary {{ margin-bottom:16px; }}
  .goal-card {{ background:var(--surface); border:1px solid var(--border); border-radius:13px; padding:16px; }}
  .goal-top {{ display:flex; justify-content:space-between; font-size:12px; color:var(--muted); margin-bottom:8px; }}
  .goal-pct {{ font-family:var(--font-mono); color:var(--teal); font-weight:600; }}
  .goal-nums {{ display:flex; align-items:baseline; gap:8px; font-family:var(--font-mono); margin-bottom:10px; }}
  .goal-cur {{ font-size:24px; font-weight:700; color:var(--ink); }}
  .goal-arrow {{ color:var(--muted); }}
  .goal-tgt {{ font-size:17px; font-weight:600; color:var(--violet); }}
  .goal-bar {{ height:7px; background:#1A202E; border-radius:999px; overflow:hidden; margin-bottom:8px; }}
  .goal-fill {{ height:100%; background:linear-gradient(90deg,var(--violet),var(--teal)); border-radius:999px; }}
  .goal-note {{ font-size:12px; color:var(--muted); }}
  .dash-two-col {{ display:grid; grid-template-columns:1.15fr 1fr; gap:18px; }}
  @media (max-width:920px) {{ .dash-two-col {{ grid-template-columns:1fr; }} }}
  .top-bars {{ display:flex; flex-direction:column; gap:12px; }}
  .top-row {{ display:flex; flex-direction:column; gap:5px; }}
  .top-meta {{ display:flex; justify-content:space-between; gap:8px; flex-wrap:wrap; font-size:13px; }}
  .top-meta span {{ font-family:var(--font-mono); font-size:11.5px; color:var(--muted); }}
  .top-bar-wrap {{ display:flex; align-items:center; gap:10px; }}
  .top-bar {{ height:10px; background:linear-gradient(90deg,#7C3AED,#2DD4BF); border-radius:999px; }}
  .top-val {{ font-family:var(--font-mono); font-size:12px; color:var(--teal); white-space:nowrap; }}
  .dash-list {{ margin:0; padding-left:18px; font-size:13.5px; line-height:1.6; color:var(--ink); }}
  .ops-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:12px; }}
  .op-card {{ background:var(--surface); border:1px solid var(--border); border-radius:12px; padding:14px; }}
  .op-day {{ font-family:var(--font-mono); font-size:12px; color:var(--teal); font-weight:700; margin-bottom:6px; }}
  .op-role {{ font-size:13.5px; font-weight:600; color:var(--ink); margin-bottom:6px; }}
  .op-fmt {{ font-family:var(--font-mono); font-size:11.5px; color:var(--violet); }}
  .weeks-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(270px,1fr)); gap:14px; }}
  .wk-col {{ background:var(--surface); border:1px solid var(--border); border-radius:13px; padding:15px; display:flex; flex-direction:column; gap:10px; }}
  .wk-head {{ display:flex; flex-direction:column; gap:2px; padding-bottom:10px; border-bottom:1px solid var(--border); }}
  .wk-head strong {{ font-size:14.5px; color:var(--ink); }}
  .wk-head span {{ font-size:12px; color:var(--teal); }}
  .wk-list {{ display:flex; flex-direction:column; gap:9px; }}
  .wk-item {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:10px 12px; }}
  .wk-top {{ display:flex; justify-content:space-between; align-items:center; gap:6px; margin-bottom:4px; }}
  .wk-when {{ font-family:var(--font-mono); font-size:11px; color:var(--muted); }}
  .wk-badge {{ font-family:var(--font-mono); font-size:10px; padding:2px 7px; border-radius:999px; font-weight:600; }}
  .wk-badge.good {{ background:#4ADE801F; color:var(--green); border:1px solid #4ADE8055; }}
  .wk-badge.warn {{ background:#FBBF241F; color:var(--amber); border:1px solid #FBBF2455; }}
  .wk-badge.plan {{ background:#A78BFA1A; color:var(--violet); border:1px solid #A78BFA44; }}
  .wk-topic {{ font-size:13px; color:var(--ink); line-height:1.4; }}
  {lightbox_css}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="brand">linkedin-ombra · Comment Cockpit</div>
      <h1>{safe_name}</h1>
      <p class="subtitle">Ronda diaria de comentarios de alto criterio sin interrogatorios.</p>
    </div>
    <div class="header-right">
      <span class="badge {sec['batch_badge_cls']}">{sec["batch_badge_text"]}</span>
      <span class="badge" id="sent-counter" aria-live="polite">0 / {total_comments}</span>
    </div>
  </header>

  <div class="filters">
    <div style="display:flex;gap:8px;flex-wrap:wrap;" id="voice-tabs">
      {sec["voice_tabs_html"]}
    </div>
  </div>

  <main class="cards">
    {sec["cards_html"]}
  </main>
  <footer class="ombra-foot">Generado con <strong>linkedin-ombra</strong> · Licencia MIT · <a href="https://soyandresvalero.com" target="_blank" rel="noopener">soyandresvalero.com</a></footer>
</div>
{lightbox_markup}
<script>
(function() {{
  const STORE_KEY = {safe_store_key};
  const total = {total_comments};
  const cards = Array.from(document.querySelectorAll('.cmt-card'));

  function loadSent() {{
    try {{
      const raw = localStorage.getItem(STORE_KEY);
      return raw ? JSON.parse(raw) : {{}};
    }} catch (_e) {{
      return {{}};
    }}
  }}
  function saveSent(data) {{
    try {{
      localStorage.setItem(STORE_KEY, JSON.stringify(data));
    }} catch (_e) {{}}
  }}

  const sentMap = loadSent();

  function updateSent() {{
    let done = 0;
    cards.forEach(card => {{
      const cb = card.querySelector('.sent-toggle');
      const isDone = cb && cb.checked;
      card.classList.toggle('is-sent', Boolean(isDone));
      if (isDone) done++;
    }});
    const el = document.getElementById('sent-counter');
    if (el) el.textContent = done + ' / ' + total;
  }}

  document.querySelectorAll('.sent-toggle').forEach(cb => {{
    const cid = cb.dataset.cmtId;
    if (cid && sentMap[cid]) cb.checked = true;
    cb.addEventListener('change', () => {{
      if (cid) {{
        sentMap[cid] = cb.checked;
        saveSent(sentMap);
      }}
      updateSent();
    }});
  }});
  updateSent();

  document.querySelectorAll('#voice-tabs .cmt-chip').forEach(btn => {{
    btn.addEventListener('click', () => {{
      document.querySelectorAll('#voice-tabs .cmt-chip').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const f = btn.dataset.cmtFilter;
      cards.forEach(card => {{
        card.classList.toggle('hidden', !(f === 'all' || card.dataset.voice === f));
      }});
    }});
  }});

  const liveStatus = document.getElementById('copy-live-status');
  document.querySelectorAll('.copy-btn').forEach(btn => {{
    btn.addEventListener('click', async () => {{
      const target = document.getElementById(btn.dataset.copyTarget);
      if (!target) return;
      try {{
        await navigator.clipboard.writeText(target.value);
        const orig = btn.textContent;
        btn.textContent = 'Copiado';
        if (liveStatus) liveStatus.textContent = 'Texto copiado al portapapeles';
        setTimeout(() => btn.textContent = orig, 1400);
      }} catch (_e) {{
        target.select();
        document.execCommand('copy');
        if (liveStatus) liveStatus.textContent = 'Texto copiado al portapapeles';
      }}
    }});
  }});
  {_lightbox_js()}
}})();
</script>
</body>
</html>
"""
