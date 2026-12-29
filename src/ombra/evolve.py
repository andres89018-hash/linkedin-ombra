# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Ambient Self-Evolution engine: learn from user feedback, edit diffs, and metrics."""

from __future__ import annotations

import collections
import datetime
import json
import re
import shutil
from pathlib import Path
from typing import Any

from .config import OmbraPaths, load_config, resolve_paths, save_config
from .fingerprint import STOPWORDS, WORD_RE, extract_fingerprint

VALID_LEARNING_KINDS: tuple[str, ...] = (
    "ban_phrase",
    "allow_jargon",
    "block_topic",
    "voice_rule",
    "outcome",
    "visual_hue",
)

_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")

_VOICE_RULES_HEADING = "## Reglas Aprendidas por Uso"
_FORMAT_CANONICAL: dict[str, str] = {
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
    "visual": "visual_data",
    "grafico": "visual_data",
    "gráfico": "visual_data",
    "datos": "visual_data",
}


def _normalize_value(value: str) -> str:
    return " ".join(str(value or "").strip().split())


def _today_iso() -> str:
    return datetime.date.today().isoformat()


def _backup_file(paths: OmbraPaths, target: Path) -> Path | None:
    if not target.exists():
        return None
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_dir = paths.respaldo_dir / stamp
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / target.name
    shutil.copy2(target, backup_path)
    return backup_path


def _backup_config(paths: OmbraPaths) -> Path | None:
    return _backup_file(paths, paths.config_file)


def _append_learning_log(paths: OmbraPaths, kind: str, value: str, note: str = "") -> Path:
    paths.memoria_dir.mkdir(parents=True, exist_ok=True)
    if paths.aprendizajes_file.exists():
        _backup_file(paths, paths.aprendizajes_file)
    else:
        header = "# Aprendizajes y Evolución Editorial\n\n"
        paths.aprendizajes_file.write_text(header, encoding="utf-8")

    clean_note = _normalize_value(note)
    line = f"- [{_today_iso()}] [{kind}] {value}"
    if clean_note:
        line += f" (nota: {clean_note})"
    line += "\n"

    existing = paths.aprendizajes_file.read_text(encoding="utf-8")
    if existing and not existing.endswith("\n"):
        existing += "\n"
    paths.aprendizajes_file.write_text(existing + line, encoding="utf-8")
    return paths.aprendizajes_file


def _append_unique_policy(cfg: dict[str, Any], field: str, value: str) -> bool:
    policy = cfg.setdefault("policy", {})
    current = list(policy.get(field) or [])
    lowered = {str(item).strip().lower() for item in current}
    if value.lower() in lowered:
        return False
    current.append(value)
    policy[field] = current
    return True


def _append_voice_rule(paths: OmbraPaths, rule_text: str) -> bool:
    paths.memoria_dir.mkdir(parents=True, exist_ok=True)
    bullet = f"- {rule_text}"

    if not paths.voz_file.exists():
        content = f"# Voz Editorial\n\n{_VOICE_RULES_HEADING}\n\n{bullet}\n"
        paths.voz_file.write_text(content, encoding="utf-8")
        return True

    _backup_file(paths, paths.voz_file)
    raw = paths.voz_file.read_text(encoding="utf-8")
    heading_idx = raw.find(_VOICE_RULES_HEADING)
    if heading_idx == -1:
        sep = "\n\n" if raw and not raw.endswith("\n\n") else ""
        if raw.endswith("\n") and not raw.endswith("\n\n"):
            sep = "\n"
        paths.voz_file.write_text(
            f"{raw}{sep}{_VOICE_RULES_HEADING}\n\n{bullet}\n",
            encoding="utf-8",
        )
        return True

    after_heading_start = heading_idx + len(_VOICE_RULES_HEADING)
    next_heading_match = re.search(r"\n##\s+", raw[after_heading_start:])
    if next_heading_match:
        section_end = after_heading_start + next_heading_match.start()
        section_body = raw[after_heading_start:section_end]
        if rule_text.lower() in section_body.lower():
            return False
        trimmed_before = raw[:section_end].rstrip("\n")
        rest = raw[section_end:]
        updated = f"{trimmed_before}\n{bullet}\n{rest}"
    else:
        section_body = raw[after_heading_start:]
        if rule_text.lower() in section_body.lower():
            return False
        trimmed_before = raw.rstrip("\n")
        updated = f"{trimmed_before}\n{bullet}\n"

    paths.voz_file.write_text(updated, encoding="utf-8")
    return True


def _detect_outcome_format(value: str, note: str) -> str:
    combined = f"{value} {note}".lower()
    if any(k in combined for k in ("carrusel", "carousel")):
        return "carousel_pdf"
    if "video" in combined:
        return "video_short"
    if any(k in combined for k in ("visual", "grafico", "gráfico", "datos")):
        return "visual_data"
    if any(k in combined for k in ("imagen", "foto", "image")):
        return "image_4x5"
    return "text"


def _extract_outcome_counts(value: str, note: str) -> dict[str, int]:
    combined = f"{value} {note}".lower()
    counts = {"saves": 0, "comments": 0, "dms": 0}
    m_saves = re.search(r"(\d+)\s*(?:guardad|save)", combined)
    m_comments = re.search(r"(\d+)\s*(?:comentari|comment)", combined)
    m_dms = re.search(r"(\d+)\s*(?:dm|mensaje|lead)", combined)
    if m_saves:
        counts["saves"] = int(m_saves.group(1))
    if m_comments:
        counts["comments"] = int(m_comments.group(1))
    if m_dms:
        counts["dms"] = int(m_dms.group(1))
    return counts


def _append_outcome_metric(paths: OmbraPaths, value: str, note: str) -> Path:
    paths.colas_dir.mkdir(parents=True, exist_ok=True)
    existing: list[dict[str, Any]] = []
    if paths.metrics_file.exists():
        try:
            loaded = json.loads(paths.metrics_file.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                existing = [r for r in loaded if isinstance(r, dict)]
            elif isinstance(loaded, dict):
                for key in ("metrics", "posts", "rows", "items"):
                    if isinstance(loaded.get(key), list):
                        existing = [r for r in loaded[key] if isinstance(r, dict)]
                        break
        except (json.JSONDecodeError, OSError):
            existing = []

    counts = _extract_outcome_counts(value, note)
    fmt = _detect_outcome_format(value, note)
    entry: dict[str, Any] = {
        "date": _today_iso(),
        "source": "outcome_learning",
        "format": fmt,
        "summary": value,
        "note": _normalize_value(note),
        "saves": counts["saves"],
        "comments": counts["comments"],
        "dms": counts["dms"],
    }
    existing.append(entry)
    paths.metrics_file.write_text(
        json.dumps({"metrics": existing}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return paths.metrics_file


def record_learning(
    workspace: str | Path | None,
    kind: str,
    value: str,
    note: str = "",
) -> dict[str, Any]:
    """Persist a single editorial learning into the workspace memory and policy."""
    norm_kind = str(kind or "").strip().lower()
    if norm_kind not in VALID_LEARNING_KINDS:
        raise ValueError(
            f"Tipo de aprendizaje inválido: {kind!r}. Usa uno de {VALID_LEARNING_KINDS}."
        )
    norm_value = _normalize_value(value)
    if not norm_value:
        raise ValueError("El valor de aprendizaje no puede estar vacío.")

    paths = resolve_paths(workspace)
    updated_files: list[str] = []

    if norm_kind == "visual_hue":
        hue = norm_value.upper()
        if not _HEX_COLOR_RE.match(hue):
            raise ValueError(f"Color visual inválido: {norm_value!r}. Usa formato #RRGGBB.")
        cfg = load_config(workspace)
        _backup_config(paths)
        visual_cfg = cfg.setdefault("visual", {})
        visual_cfg["accent_hex"] = hue
        save_config(cfg, workspace)
        norm_value = hue
        updated_files.append(str(paths.config_file))
    elif norm_kind in ("ban_phrase", "allow_jargon", "block_topic"):
        field_map = {
            "ban_phrase": "custom_banned_phrases",
            "allow_jargon": "allowed_jargon",
            "block_topic": "blocked_topics",
        }
        cfg = load_config(workspace)
        changed = _append_unique_policy(cfg, field_map[norm_kind], norm_value)
        if changed:
            _backup_config(paths)
            save_config(cfg, workspace)
            updated_files.append(str(paths.config_file))
    elif norm_kind == "voice_rule":
        changed = _append_voice_rule(paths, norm_value)
        if changed:
            updated_files.append(str(paths.voz_file))
    elif norm_kind == "outcome":
        metric_path = _append_outcome_metric(paths, norm_value, note=note)
        updated_files.append(str(metric_path))

    log_path = _append_learning_log(paths, norm_kind, norm_value, note=note)
    updated_files.append(str(log_path))

    return {
        "ok": True,
        "kind": norm_kind,
        "value": norm_value,
        "updated_files": updated_files,
    }


def _tokenize_terms(text: str) -> tuple[collections.Counter[str], collections.Counter[str]]:
    raw_words = [w.lower() for w in WORD_RE.findall(text or "")]
    words = collections.Counter(
        w for w in raw_words if len(w) >= 3 and w not in STOPWORDS and not w.isdigit()
    )
    bigrams: collections.Counter[str] = collections.Counter()
    for a, b in zip(raw_words, raw_words[1:]):
        if (
            len(a) >= 2
            and len(b) >= 2
            and a not in STOPWORDS
            and b not in STOPWORDS
            and not a.isdigit()
            and not b.isdigit()
        ):
            bigrams[f"{a} {b}"] += 1
    return words, bigrams


def _canonical_format(raw_fmt: str) -> str:
    key = str(raw_fmt or "text").strip().lower()
    return _FORMAT_CANONICAL.get(key, key or "text")


def _load_metrics_rows(paths: OmbraPaths) -> list[dict[str, Any]]:
    if not paths.metrics_file.exists():
        return []
    try:
        raw = json.loads(paths.metrics_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []
    if isinstance(raw, list):
        return [r for r in raw if isinstance(r, dict)]
    if isinstance(raw, dict):
        for key in ("metrics", "posts", "rows", "items"):
            val = raw.get(key)
            if isinstance(val, list):
                return [r for r in val if isinstance(r, dict)]
    return []


def analyze_evolution(
    workspace: str | Path | None,
    apply_safe: bool = False,
    include_unsafe: bool = False,
) -> dict[str, Any]:
    """Analyze edit diffs, finalized post voice fingerprint, and format performance."""
    cfg = load_config(workspace)
    paths = resolve_paths(workspace)

    posts_data: dict[str, Any] = {"posts": []}
    if paths.posts_queue_file.exists():
        raw_posts = json.loads(paths.posts_queue_file.read_text(encoding="utf-8"))
        if isinstance(raw_posts, dict):
            posts_data = raw_posts
        elif isinstance(raw_posts, list):
            posts_data = {"posts": raw_posts}

    posts = [p for p in posts_data.get("posts", []) if isinstance(p, dict)]
    policy = cfg.get("policy", {})
    existing_banned = {str(x).strip().lower() for x in (policy.get("custom_banned_phrases") or [])}
    existing_jargon = {str(x).strip().lower() for x in (policy.get("allowed_jargon") or [])}

    edits_analyzed = 0
    trimmed_posts = 0
    removed_word_posts: collections.Counter[str] = collections.Counter()
    added_word_posts: collections.Counter[str] = collections.Counter()
    removed_bigram_posts: collections.Counter[str] = collections.Counter()

    fp_texts: list[str] = []
    seen_fp: set[str] = set()
    format_counts: collections.Counter[str] = collections.Counter()
    post_format_by_id: dict[str, str] = {}

    for post in posts:
        fmt = _canonical_format(str(post.get("format") or "text"))
        format_counts[fmt] += 1
        pid = str(post.get("id") or "").strip()
        if pid:
            post_format_by_id[pid] = fmt

        body = str(post.get("body") or "")
        orig_body = str(post.get("original_body") or "")
        status = str(post.get("status") or "").strip().lower()

        is_edited = bool(orig_body.strip()) and orig_body.strip() != body.strip()
        if is_edited:
            edits_analyzed += 1
            orig_words, orig_bigrams = _tokenize_terms(orig_body)
            new_words, new_bigrams = _tokenize_terms(body)

            for term in set(orig_words.keys()) | set(new_words.keys()):
                if orig_words[term] > new_words[term]:
                    removed_word_posts[term] += 1
                elif new_words[term] > orig_words[term]:
                    added_word_posts[term] += 1

            for bg in set(orig_bigrams.keys()):
                if orig_bigrams[bg] > new_bigrams[bg]:
                    removed_bigram_posts[bg] += 1

            orig_len = len(orig_body.strip())
            new_len = len(body.strip())
            if orig_len > 0 and (orig_len - new_len) / orig_len > 0.15:
                trimmed_posts += 1

        if body.strip() and (status in ("approved", "published", "final") or is_edited):
            key = body.strip()
            if key not in seen_fp:
                seen_fp.add(key)
                fp_texts.append(key)

    proposals: list[dict[str, Any]] = []
    banned_candidates = [
        (term, count)
        for term, count in removed_bigram_posts.items()
        if count >= 2 and term not in existing_banned
    ]
    covered_words = {w for bg, _ in banned_candidates for w in bg.split()}
    for term, count in removed_word_posts.items():
        if count >= 2 and term not in existing_banned and term not in covered_words:
            banned_candidates.append((term, count))
    banned_candidates.sort(key=lambda item: (-item[1], -len(item[0]), item[0]))

    for term, count in banned_candidates[:10]:
        proposals.append(
            {
                "kind": "ban_phrase",
                "value": term,
                "reason": f"Eliminada manualmente en {count} ediciones.",
                "safe": True,
            }
        )

    added_candidates = [
        (term, count)
        for term, count in added_word_posts.items()
        if count >= 2 and term not in existing_jargon
    ]
    added_candidates.sort(key=lambda item: (-item[1], item[0]))
    for term, count in added_candidates[:10]:
        proposals.append(
            {
                "kind": "allow_jargon",
                "value": term,
                "reason": f"Agregada manualmente en {count} ediciones.",
                "safe": True,
            }
        )

    if edits_analyzed >= 2 and trimmed_posts >= 2:
        proposals.append(
            {
                "kind": "voice_rule",
                "value": "Preferir borradores más cortos y directos.",
                "reason": f"Recortaste >15% del largo en {trimmed_posts} de {edits_analyzed} ediciones.",
                "safe": False,
            }
        )

    format_insights: list[str] = []
    if format_counts:
        summary_parts = [f"{fmt}: {cnt}" for fmt, cnt in format_counts.most_common()]
        format_insights.append("Formatos en cola: " + ", ".join(summary_parts) + ".")

    metrics_rows = _load_metrics_rows(paths)
    if metrics_rows:
        engagement_by_fmt: collections.Counter[str] = collections.Counter()
        count_by_fmt: collections.Counter[str] = collections.Counter()
        for row in metrics_rows:
            raw_fmt = str(row.get("format") or "").strip()
            if not raw_fmt:
                rid = str(row.get("post_id") or row.get("id") or "").strip()
                raw_fmt = post_format_by_id.get(rid, "text")
            fmt = _canonical_format(raw_fmt)
            saves = int(row.get("saves") or 0)
            comments = int(row.get("comments") or 0)
            engagement_by_fmt[fmt] += saves + comments
            count_by_fmt[fmt] += 1

        if engagement_by_fmt:
            ranked = sorted(
                engagement_by_fmt.items(),
                key=lambda item: (item[1] / max(count_by_fmt[item[0]], 1), item[1]),
                reverse=True,
            )
            lead_fmt, lead_total = ranked[0]
            lead_avg = round(lead_total / max(count_by_fmt[lead_fmt], 1), 1)
            format_insights.append(
                f"Formato líder en guardados y comentarios: {lead_fmt} (promedio {lead_avg} por post)."
            )

    applied: list[dict[str, Any]] = []
    fingerprint_updated = False
    if apply_safe:
        safe_proposals = [
            p
            for p in proposals
            if (p.get("safe") or include_unsafe)
            and p.get("kind") in ("voice_rule", "ban_phrase", "allow_jargon")
        ]
        if safe_proposals:
            _backup_config(paths)
            for prop in safe_proposals:
                applied.append(
                    record_learning(
                        workspace=workspace,
                        kind=str(prop["kind"]),
                        value=str(prop["value"]),
                        note=str(prop.get("reason") or ""),
                    )
                )

        total_fp_words = sum(len(WORD_RE.findall(t)) for t in fp_texts)
        if total_fp_words >= 80:
            fp = extract_fingerprint(fp_texts)
            paths.memoria_dir.mkdir(parents=True, exist_ok=True)
            paths.huella_file.write_text(
                json.dumps(fp, indent=2, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            fingerprint_updated = True

    return {
        "ok": True,
        "edits_analyzed": edits_analyzed,
        "proposals": proposals,
        "applied": applied,
        "fingerprint_updated": fingerprint_updated,
        "format_insights": format_insights,
    }
