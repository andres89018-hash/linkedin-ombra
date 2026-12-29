# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Static SEO mirror generator and llms.txt entity updater."""

from __future__ import annotations

import datetime as dt
import html
import json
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


def _slugify(text: str) -> str:
    return slugify(text, fallback="nota")


def _meta_description(body: str, max_len: int = 158) -> str:
    flat = re.sub(r"\s+", " ", str(body or "")).strip()
    if len(flat) <= max_len:
        return flat
    cut = flat[: max_len - 3].rsplit(" ", 1)[0]
    return (cut or flat[: max_len - 3]) + "..."


def _render_article_html(
    post: dict[str, Any],
    identity: dict[str, Any],
    canonical_url: str,
    date_iso: str,
) -> str:
    title = str(post.get("title") or post.get("id") or "Nota").strip()
    body = str(post.get("body") or "").strip()
    description = _meta_description(body)
    author_name = str(identity.get("full_name") or "Autor").strip()
    author_url = str(identity.get("website_url") or canonical_url).strip()
    pillar = str(post.get("pillar") or "notas").strip()
    cta = str(post.get("first_comment_cta") or "").strip()

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    body_html = "\n".join(f"<p>{html.escape(p).replace(chr(10), '<br>')}</p>" for p in paragraphs)

    ld_json = {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": title,
        "description": description,
        "datePublished": date_iso,
        "dateModified": date_iso,
        "mainEntityOfPage": canonical_url,
        "articleSection": pillar,
        "author": {
            "@type": "Person",
            "name": author_name,
            "url": author_url,
        },
    }

    cta_block = (
        f'<aside class="cta"><strong>Siguiente paso</strong><p>{html.escape(cta)}</p></aside>'
        if cta
        else ""
    )

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | {html.escape(author_name)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{html.escape(canonical_url)}">
<script type="application/ld+json">{json.dumps(ld_json, ensure_ascii=False)}</script>
<style>
  :root {{ --bg:#0B0D11; --card:#131720; --ink:#F3F5F8; --muted:#A3B0C7; --accent:#A78BFA; --border:#232A38; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; padding:48px 20px 80px; background:var(--bg); color:var(--ink); font-family:'Plus Jakarta Sans',system-ui,sans-serif; line-height:1.7; }}
  article {{ max-width:720px; margin:0 auto; background:var(--card); border:1px solid var(--border); border-radius:16px; padding:40px 36px; }}
  .eyebrow {{ font-size:12px; letter-spacing:0.1em; text-transform:uppercase; color:var(--accent); font-weight:700; margin-bottom:12px; }}
  h1 {{ font-size:32px; line-height:1.2; margin:0 0 12px; }}
  .meta {{ font-size:14px; color:var(--muted); margin-bottom:28px; padding-bottom:18px; border-bottom:1px solid var(--border); }}
  p {{ margin:0 0 18px; font-size:17px; color:#E4E8F0; }}
  .cta {{ margin-top:28px; padding:18px 20px; border-radius:12px; background:#0F131B; border:1px solid var(--border); }}
  .cta strong {{ color:var(--accent); font-size:13px; text-transform:uppercase; letter-spacing:0.08em; }}
  .cta p {{ margin:8px 0 0; font-size:15px; color:var(--muted); }}
</style>
</head>
<body>
<article>
  <div class="eyebrow">{html.escape(pillar)}</div>
  <h1>{html.escape(title)}</h1>
  <div class="meta">Por {html.escape(author_name)} · Actualizado {html.escape(date_iso)}</div>
  {body_html}
  {cta_block}
</article>
</body>
</html>
"""


def _build_llms_txt(
    config: dict[str, Any],
    articles: list[dict[str, str]],
) -> str:
    identity = config.get("identity", {})
    objective = config.get("objective", {})
    name = str(identity.get("full_name") or "Autor").strip()
    headline = str(identity.get("headline") or "").strip()
    role = str(identity.get("role_or_business") or "").strip()
    website = str(identity.get("website_url") or "").strip()
    location = str(identity.get("location") or "").strip()
    audience = str(objective.get("audience") or "").strip()

    lines = [
        f"# {name}",
        "",
        f"> {headline or role}",
        "",
        "## Perfil",
        f"- Nombre: {name}",
    ]
    if role:
        lines.append(f"- Rol / Proyecto: {role}")
    if location:
        lines.append(f"- Ubicación: {location}")
    if website:
        lines.append(f"- Sitio oficial: {website}")
    if audience:
        lines.append(f"- Audiencia principal: {audience}")

    lines.extend(["", "## Notas y Artículos Canónicos"])
    if articles:
        for art in articles:
            lines.append(f"- [{art['title']}]({art['canonical_url']}): {art['description']}")
    else:
        lines.append("- Pendiente de publicar el primer lote de artículos aprobados.")

    lines.append("")
    return "\n".join(lines)


def build_seo_mirrors(
    config: dict[str, Any],
    posts_data: dict[str, Any],
    out_dir: str | Path,
    llms_txt_path: str | Path | None = None,
) -> dict[str, Any]:
    """Generate static SEO mirror HTML pages and an updated llms.txt entity file."""
    identity = config.get("identity", {})
    raw_web = str(identity.get("website_url") or "").strip().rstrip("/")
    if not raw_web or raw_web.lower() in ("https://example.com", "http://example.com"):
        return {
            "ok": False,
            "count": 0,
            "files": [],
            "articles": [],
            "error": "Falta identity.website_url en ombra.json para generar URLs canónicas.",
        }
    base_url = raw_web
    target_dir = Path(out_dir).expanduser().resolve()
    target_dir.mkdir(parents=True, exist_ok=True)

    posts = posts_data.get("posts", []) if isinstance(posts_data, dict) else []
    eligible = [
        p
        for p in posts
        if isinstance(p, dict)
        and str(p.get("status", "")).lower() in ("approved", "published", "aprobado", "publicado")
    ]

    date_iso = dt.date.today().isoformat()
    generated: list[dict[str, str]] = []
    used_slugs: set[str] = set()

    for idx, post in enumerate(eligible, start=1):
        title = str(post.get("title") or post.get("id") or f"nota-{idx}").strip()
        base_slug = _slugify(title)
        slug = base_slug
        suffix = 2
        while slug in used_slugs:
            slug = f"{base_slug}-{suffix}"
            suffix += 1
        used_slugs.add(slug)

        filename = f"{slug}.html"
        canonical_url = f"{base_url}/notas/{filename}"
        html_doc = _render_article_html(
            post=post,
            identity=identity,
            canonical_url=canonical_url,
            date_iso=str(post.get("published_date") or date_iso),
        )
        file_path = target_dir / filename
        file_path.write_text(html_doc, encoding="utf-8")
        generated.append(
            {
                "id": str(post.get("id") or f"POST-{idx:03d}"),
                "title": title,
                "slug": slug,
                "file": str(file_path),
                "canonical_url": canonical_url,
                "description": _meta_description(str(post.get("body") or "")),
            }
        )

    llms_target = (
        Path(llms_txt_path).expanduser().resolve()
        if llms_txt_path
        else target_dir.parent / "llms.txt"
    )
    llms_target.parent.mkdir(parents=True, exist_ok=True)
    llms_content = _build_llms_txt(config, generated)
    llms_target.write_text(llms_content, encoding="utf-8")

    result: dict[str, Any] = {
        "ok": len(generated) > 0,
        "count": len(generated),
        "out_dir": str(target_dir),
        "articles": generated,
        "files": [g["file"] for g in generated],
        "llms_txt_path": str(llms_target),
    }
    if not generated:
        result["hint"] = "Ningún post está en estado 'approved' o 'published' todavía."
    return result
