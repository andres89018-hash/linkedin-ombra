# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Command-line interface for linkedin-ombra."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .analyzers import (
    analyze_metrics_csv,
    chunk_and_verify_transcript,
    score_profile,
    triage_dms,
    validate_outreach,
)
from .benchmark import apply_niche_benchmark
from .carousel_pdf import build_carousel
from .comment_engine import lint_comment_batch
from .composio_adapter import fetch_linkedin_baseline
from .config import deep_merge, load_config, resolve_paths, save_config
from .editorial_motion import build_editorial_motion
from .evidence_gate import redact_unverified_claims, verify_draft_evidence
from .evolve import VALID_LEARNING_KINDS, analyze_evolution, record_learning
from .fingerprint import extract_fingerprint
from .humanizer import evaluate_post
from .onboarding import initialize_workspace
from .roadmap import generate_roadmap_md
from .security_guard import audit_action
from .seo_mirror import build_seo_mirrors
from .ui_builders import build_cockpit_html, build_studio_html
from .visual_cards import build_visual_deck


def _emit(payload: dict[str, Any], as_json: bool, summary: str = "") -> None:
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    elif summary:
        print(summary)
    else:
        print(json.dumps(payload, indent=2, ensure_ascii=False))


def _require_file(path_str: str | Path, hint: str = "") -> Path:
    p = Path(path_str).expanduser().resolve()
    if not p.is_file():
        extra = f" {hint}" if hint else ""
        raise FileNotFoundError(f"No se encontró el archivo: {p}.{extra}")
    return p


def _load_json_file(path_str: str | Path, hint: str = "") -> Any:
    p = _require_file(path_str, hint=hint)
    return json.loads(p.read_text(encoding="utf-8"))


def _read_optional_config(workspace: str | None) -> dict[str, Any] | None:
    paths = resolve_paths(workspace)
    if not paths.config_file.is_file():
        return None
    try:
        return load_config(workspace)
    except FileNotFoundError:
        return None


def _cmd_init(args: argparse.Namespace) -> int:
    answers: dict[str, Any] | None = None
    if args.answers:
        answers_path = Path(args.answers).expanduser()
        if answers_path.is_file():
            answers = json.loads(answers_path.read_text(encoding="utf-8"))
        else:
            answers = json.loads(args.answers)

    preset = args.preset
    preset_path = Path(args.preset).expanduser()
    if str(args.preset).lower().endswith(".json") and preset_path.is_file():
        file_overrides = json.loads(preset_path.read_text(encoding="utf-8"))
        if not isinstance(file_overrides, dict):
            print(
                f"Error: el archivo de preset '{preset_path}' debe contener un objeto JSON.",
                file=sys.stderr,
            )
            return 1
        answers = deep_merge(file_overrides, answers or {})
        preset = str(file_overrides.get("preset") or "executive-founder-b2b")

    res = initialize_workspace(
        workspace=args.workspace,
        preset=preset,
        answers=answers,
        interactive=args.interactive,
        force=args.force,
        regenerate_roadmap=bool(args.regenerate_roadmap),
    )
    summary = (
        f"Workspace listo en {res['workspace']} (preset: {res['preset']})\n"
        f"- Config: {res['config_file']}\n"
        f"- Roadmap: {res['roadmap_file']}\n"
        f"- Studio: {res['studio_html_file']}\n"
        f"- Cockpit: {res['cockpit_html_file']}"
    )
    _emit(res, args.json, summary)
    return 0


def _cmd_roadmap(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.workspace)
    _require_file(paths.config_file, hint="Ejecuta 'python run.py init' primero.")
    cfg = load_config(args.workspace)
    if args.regenerate or not paths.roadmap_file.exists():
        md = generate_roadmap_md(cfg)
        paths.roadmap_file.write_text(md, encoding="utf-8")
        print(f"ROADMAP actualizado en {paths.roadmap_file}")
    else:
        print(paths.roadmap_file.read_text(encoding="utf-8"))
    return 0


def _cmd_lint_post(args: argparse.Namespace) -> int:
    if args.target == "-":
        text = sys.stdin.read()
    else:
        target_path = _require_file(
            args.target,
            hint="Verifica la ruta del borrador o usa '-' para leer desde stdin.",
        )
        text = target_path.read_text(encoding="utf-8")

    cfg = _read_optional_config(args.workspace)
    proofs_text = ""
    fp = None
    if args.workspace:
        paths = resolve_paths(args.workspace)
        if paths.pruebas_file.exists():
            proofs_text = paths.pruebas_file.read_text(encoding="utf-8")
        if paths.huella_file.exists():
            try:
                fp_raw = json.loads(paths.huella_file.read_text(encoding="utf-8"))
                if isinstance(fp_raw, dict) and fp_raw.get("samples", 0):
                    fp = fp_raw
            except json.JSONDecodeError:
                fp = None

    res = evaluate_post(
        text,
        config=cfg,
        proofs_text=proofs_text,
        fingerprint=fp,
        strict=bool(args.strict),
    )
    summary = f"[{res.get('verdict', 'RESULT')}] score={res.get('score')}/100 chars={res.get('chars')} words={res.get('words')}"
    if res.get("errors"):
        summary += "\nErrores:\n- " + "\n- ".join(str(e) for e in res["errors"])
    if res.get("warnings"):
        summary += "\nAvisos:\n- " + "\n- ".join(str(w) for w in res["warnings"])
    _emit(res, args.json, summary)
    return 0 if res.get("ok") else 2


def _cmd_lint_comments(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.workspace)
    if args.file:
        source = _require_file(
            args.file,
            hint="Verifica la ruta del archivo JSON de comentarios.",
        )
    else:
        source = _require_file(
            paths.comments_queue_file,
            hint="Ejecuta 'python run.py init' primero.",
        )
    data = json.loads(source.read_text(encoding="utf-8"))
    comments = data.get("comments", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])

    cfg = _read_optional_config(args.workspace)
    policy = cfg.get("policy") if cfg else None
    voice_map = {
        str(v.get("id")): str(v.get("type") or "personal")
        for v in (cfg.get("voices", []) if cfg else [])
        if isinstance(v, dict)
    }

    batch_items = []
    for c in comments:
        if not isinstance(c, dict):
            continue
        if "comment" in c:
            batch_items.append(c)
        else:
            vid = str(c.get("voice") or "personal")
            batch_items.append(
                {
                    "comment": str(c.get("text") or ""),
                    "target_post": str(c.get("post_summary") or ""),
                    "voice_type": voice_map.get(vid, "personal"),
                    "play": c.get("play"),
                }
            )

    res = lint_comment_batch(batch_items, policy=policy)
    total_warnings = sum(len(r.get("warnings", [])) for r in res.get("results", []))
    res["warning_count"] = total_warnings
    passed_gate = bool(res.get("ok")) and (total_warnings == 0 if args.strict else True)
    if args.strict:
        res["strict"] = True
        res["ok"] = passed_gate

    cockpit_path = None
    if args.build_cockpit and cfg is not None:
        html_out = build_cockpit_html(cfg, data if isinstance(data, dict) else {"comments": comments})
        paths.salidas_dir.mkdir(parents=True, exist_ok=True)
        paths.cockpit_html_file.write_text(html_out, encoding="utf-8")
        cockpit_path = str(paths.cockpit_html_file)
        res["cockpit_html_file"] = cockpit_path

    summary = (
        f"[{'PASS' if passed_gate else 'BLOCK'}] "
        f"{res.get('passed')}/{res.get('total')} OK | "
        f"ratio '?'={round(float(res.get('question_ratio', 0.0)) * 100)}% | "
        f"avisos={total_warnings}"
    )
    if cockpit_path:
        summary += f"\nCockpit: {cockpit_path}"
    _emit(res, args.json, summary)
    return 0 if passed_gate else 2


def _cmd_fingerprint(args: argparse.Namespace) -> int:
    texts = [
        _require_file(f, hint="Verifica la ruta del archivo de texto.").read_text(encoding="utf-8")
        for f in args.files
    ]
    res = extract_fingerprint(texts)
    if args.save:
        paths = resolve_paths(args.workspace)
        paths.memoria_dir.mkdir(parents=True, exist_ok=True)
        paths.huella_file.write_text(
            json.dumps(res, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    summary = f"Huella calculada sobre {len(texts)} archivo(s)."
    if args.save:
        summary += f" Guardada en {resolve_paths(args.workspace).huella_file}"
    _emit(res, args.json, summary)
    return 0


def _cmd_score_profile(args: argparse.Namespace) -> int:
    profile = _load_json_file(
        args.profile,
        hint="Pasa un JSON válido con los datos del perfil de LinkedIn.",
    )
    res = score_profile(profile)
    _emit(res, args.json)
    return 0


def _cmd_triage_dms(args: argparse.Namespace) -> int:
    data = _load_json_file(
        args.dms,
        hint="Ejecuta 'python run.py init' primero o indica una ruta válida de colas/dms.json.",
    )
    msgs = data.get("messages", []) if isinstance(data, dict) else data
    res = triage_dms(msgs)
    _emit(res, args.json)
    return 0


def _cmd_analyze_export(args: argparse.Namespace) -> int:
    p = _require_file(
        args.metrics,
        hint="Indica la ruta del CSV o JSON exportado desde LinkedIn Analytics.",
    )
    raw = p.read_text(encoding="utf-8")
    res = analyze_metrics_csv(raw)
    _emit(res, args.json)
    return 0


def _cmd_chunk_transcript(args: argparse.Namespace) -> int:
    transcript_path = _require_file(
        args.transcript,
        hint="Indica la ruta de una transcripción .srt, .vtt o .txt.",
    )
    text = transcript_path.read_text(encoding="utf-8")
    quotes: list[str] | None = None
    if args.quotes_json:
        parsed_quotes = _load_json_file(
            args.quotes_json,
            hint="Verifica la ruta del archivo JSON de citas.",
        )
        if not isinstance(parsed_quotes, list) or not all(isinstance(q, str) for q in parsed_quotes):
            print(
                "Error: --quotes-json debe contener una lista JSON de cadenas [...].",
                file=sys.stderr,
            )
            return 1
        quotes = parsed_quotes
    res = chunk_and_verify_transcript(text, quotes=quotes)
    _emit(res, args.json)
    return 0 if res.get("ok", True) else 2


def _cmd_validate_outreach(args: argparse.Namespace) -> int:
    if args.target == "-":
        text = sys.stdin.read()
    else:
        target_path = _require_file(
            args.target,
            hint="Verifica la ruta del mensaje o usa '-' para leer desde stdin.",
        )
        text = target_path.read_text(encoding="utf-8")
    res = validate_outreach(text, kind=args.kind)
    summary = f"[{'PASS' if res.get('ok') else 'BLOCK'}] {res.get('kind')} ({res.get('chars')}/{res.get('max_chars')} chars)"
    if res.get("errors"):
        summary += "\nErrores:\n- " + "\n- ".join(str(e) for e in res["errors"])
    if res.get("warnings"):
        summary += "\nAvisos:\n- " + "\n- ".join(str(w) for w in res["warnings"])
    _emit(res, args.json, summary)
    return 0 if res.get("ok") else 2


def _cmd_build_carousel(args: argparse.Namespace) -> int:
    spec = _load_json_file(
        args.slides,
        hint="Indica la ruta del archivo JSON con las láminas del carrusel.",
    )
    paths = resolve_paths(args.workspace)
    res = build_carousel(spec, out_dir=paths.carousels_dir, allow_missing=args.allow_missing)
    summary = (
        f"Carrusel generado ({res.get('slide_count')} láminas): {res.get('pdf_path')}"
        if res.get("ok")
        else "Bloqueado:\n- " + "\n- ".join(res.get("errors", []))
    )
    _emit(res, args.json, summary)
    return 0 if res.get("ok") else 2


def _cmd_build_visual(args: argparse.Namespace) -> int:
    spec = _load_json_file(
        args.spec_json,
        hint="Indica la ruta del archivo JSON con la especificación de la pieza visual.",
    )
    paths = resolve_paths(args.workspace)
    cfg = _read_optional_config(args.workspace)
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else paths.carousels_dir
    res = build_visual_deck(spec, out_dir=out_dir, config=cfg)
    if res.get("ok"):
        summary = (
            f"Pieza visual generada ({res.get('card_count')} tarjeta(s), formato {res.get('format')}):\n"
            f"- SVG(s): {len(res.get('svg_paths', []))}\n"
            f"- HTML animado (6s): {res.get('html_path')}\n"
            f"- PDF vectorial: {res.get('pdf_path')}"
        )
    else:
        summary = "Bloqueado:\n- " + "\n- ".join(str(e) for e in res.get("errors", []))
    _emit(res, args.json, summary)
    return 0 if res.get("ok") else 2


def _cmd_build_editorial(args: argparse.Namespace) -> int:
    spec = _load_json_file(
        args.spec_json,
        hint="Indica la ruta del archivo JSON con la especificación del póster editorial animado.",
    )
    paths = resolve_paths(args.workspace)
    cfg = _read_optional_config(args.workspace)
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else paths.carousels_dir
    res = build_editorial_motion(spec, out_dir=out_dir, config=cfg)
    if res.get("ok"):
        summary = (
            f"Póster editorial animado generado ({res.get('layout')} · fx={res.get('fx')}):\n"
            f"- HTML 4:5 (30 fps · 7,0 s + ?embed=1): {res.get('html_path')}"
        )
    else:
        summary = "Bloqueado:\n- " + "\n- ".join(str(e) for e in res.get("errors", []))
    _emit(res, args.json, summary)
    return 0 if res.get("ok") else 2


def _cmd_benchmark_nicho(args: argparse.Namespace) -> int:
    spec = _load_json_file(
        args.spec_json,
        hint="Indica la ruta del JSON con nichos, blocker y referentes reales de LinkedIn.",
    )
    paths = resolve_paths(args.workspace)
    res = apply_niche_benchmark(spec, workspace_dir=paths.workspace)
    if res.get("ok"):
        summary = (
            f"Benchmark de nicho aplicado ({', '.join(res.get('niches', []))}):\n"
            f"- Referentes validados: {res.get('references_count')}\n"
            f"- Nuevos agregados a circulo.json: {res.get('added_to_circle')}\n"
            f"- Guía Semana 1: {res.get('benchmark_md_file')}"
        )
    else:
        summary = "Bloqueado:\n- " + "\n- ".join(str(e) for e in res.get("errors", []))
    _emit(res, args.json, summary)
    return 0 if res.get("ok") else 2


def _cmd_build_seo(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.workspace)
    _require_file(paths.config_file, hint="Ejecuta 'python run.py init' primero.")
    _require_file(paths.posts_queue_file, hint="Ejecuta 'python run.py init' primero.")
    cfg = load_config(args.workspace)
    posts_data = json.loads(paths.posts_queue_file.read_text(encoding="utf-8"))
    res = build_seo_mirrors(
        cfg,
        posts_data,
        out_dir=paths.seo_dir,
        llms_txt_path=paths.llms_txt_file,
    )
    if res.get("ok"):
        summary = f"SEO generado: {res['count']} nota(s) en {res['out_dir']} | llms.txt: {res['llms_txt_path']}"
    else:
        summary = f"Sin salidas SEO: {res.get('hint', 'Revisa la configuración y posts aprobados.')}"
    _emit(res, args.json, summary)
    return 0 if res.get("ok", True) else 2


def _cmd_build_ui(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.workspace)
    _require_file(paths.config_file, hint="Ejecuta 'python run.py init' primero.")
    _require_file(paths.posts_queue_file, hint="Ejecuta 'python run.py init' primero.")
    cfg = load_config(args.workspace)
    paths.salidas_dir.mkdir(parents=True, exist_ok=True)
    posts_data = json.loads(paths.posts_queue_file.read_text(encoding="utf-8"))
    comments_data = (
        json.loads(paths.comments_queue_file.read_text(encoding="utf-8"))
        if paths.comments_queue_file.exists()
        else {"comments": []}
    )
    proofs_text = paths.pruebas_file.read_text(encoding="utf-8") if paths.pruebas_file.exists() else ""
    roadmap_md = paths.roadmap_file.read_text(encoding="utf-8") if paths.roadmap_file.exists() else ""
    metrics_file = paths.posts_queue_file.parent / "metricas.json"
    metrics_data = (
        json.loads(metrics_file.read_text(encoding="utf-8"))
        if metrics_file.exists()
        else None
    )

    studio = build_studio_html(
        cfg,
        posts_data,
        proofs_text=proofs_text,
        comments_data=comments_data,
        roadmap_md=roadmap_md,
        metrics_data=metrics_data,
    )
    cockpit = build_cockpit_html(cfg, comments_data)
    paths.studio_html_file.write_text(studio, encoding="utf-8")
    paths.cockpit_html_file.write_text(cockpit, encoding="utf-8")

    res = {
        "ok": True,
        "studio_html_file": str(paths.studio_html_file),
        "cockpit_html_file": str(paths.cockpit_html_file),
    }
    summary = f"UI actualizada:\n- {res['studio_html_file']}\n- {res['cockpit_html_file']}"
    _emit(res, args.json, summary)
    return 0


def _cmd_guard_check(args: argparse.Namespace) -> int:
    if args.hook:
        raw_stdin = sys.stdin.read().strip()
        if not raw_stdin:
            return 0
        try:
            payload = json.loads(raw_stdin)
        except json.JSONDecodeError:
            return 0
        if not isinstance(payload, dict):
            return 0
        tool_input = payload.get("tool_input")
        if not isinstance(tool_input, dict):
            return 0
        candidates: list[str] = []
        if tool_input.get("command"):
            candidates.append(str(tool_input["command"]))
        if tool_input.get("file_path"):
            candidates.append(str(tool_input["file_path"]))
        if not candidates:
            return 0

        severity = {"allow": 0, "ask": 1, "deny": 2}
        worst_decision = "allow"
        reasons: list[str] = []
        for cand in candidates:
            check = audit_action(cand)
            dec = str(check.get("decision") or "allow")
            if severity.get(dec, 0) > severity.get(worst_decision, 0):
                worst_decision = dec
            if dec in ("deny", "ask"):
                reasons.extend(str(r) for r in check.get("reasons", []))

        if worst_decision in ("deny", "ask"):
            hook_out = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": worst_decision,
                    "permissionDecisionReason": "; ".join(dict.fromkeys(reasons)),
                }
            }
            print(json.dumps(hook_out, ensure_ascii=False))
        return 0

    if not args.command_string:
        print(
            "Error: debes indicar un comando a auditar o usar --hook para leer JSON desde stdin.",
            file=sys.stderr,
        )
        return 1

    res = audit_action(args.command_string)
    decision = str(res.get("decision") or "deny")
    summary = f"[{decision}] allowed={res.get('allowed')}"
    if res.get("reasons"):
        summary += "\nRazones:\n- " + "\n- ".join(str(r) for r in res["reasons"])
    _emit(res, args.json, summary)
    if decision == "allow":
        return 0
    if decision == "ask":
        return 1
    return 2


def _cmd_sync_composio(args: argparse.Namespace) -> int:
    res = fetch_linkedin_baseline(composio_bin=args.composio_bin)
    if not res.get("ok"):
        steps = res.get("next_steps") or []
        summary = f"[ERROR] {res.get('error', 'No se pudo consultar LinkedIn vía Composio.')}"
        if steps:
            summary += "\nSiguientes pasos:\n- " + "\n- ".join(str(s) for s in steps)
        _emit(res, args.json, summary)
        return 1

    audit = res.get("audit", {})
    snapshot = res.get("profile_snapshot", {})
    recommended_stage = str(res.get("recommended_stage") or "perfil_base")
    paths = resolve_paths(args.workspace)
    workspace_updated = False

    if paths.config_file.exists():
        cfg = load_config(args.workspace)
        cfg["diagnostic"] = {
            "baseline_profile_score": audit.get("score"),
            "max_evaluable": audit.get("max_evaluable", 100),
            "evaluable_pct": audit.get("evaluable_pct", audit.get("score")),
            "partial": bool(audit.get("partial", False)),
            "missing_fields": list(audit.get("missing_fields", [])),
            "top_fixes": list(audit.get("top_fixes", [])),
            "source": "composio_oauth",
        }
        identity = cfg.setdefault("identity", {})
        if not str(identity.get("full_name") or "").strip() and snapshot.get("full_name"):
            identity["full_name"] = str(snapshot["full_name"]).strip()
        if not str(identity.get("headline") or "").strip() and snapshot.get("headline"):
            identity["headline"] = str(snapshot["headline"]).strip()
        if not str(identity.get("linkedin_slug") or "").strip() and snapshot.get("vanity_slug"):
            identity["linkedin_slug"] = str(snapshot["vanity_slug"]).strip()

        save_config(cfg, paths.root)
        roadmap_md = generate_roadmap_md(cfg)
        paths.roadmap_file.write_text(roadmap_md, encoding="utf-8")
        workspace_updated = True

    res["workspace_updated"] = workspace_updated
    if workspace_updated:
        res["roadmap_file"] = str(paths.roadmap_file)

    fixes = audit.get("top_fixes") or []
    is_partial = bool(audit.get("partial", False))
    max_eval = int(audit.get("max_evaluable", 100) or 100)
    eval_pct = int(audit.get("evaluable_pct", audit.get("score", 0)) or 0)
    score_line = (
        f"{audit.get('score')}/{max_eval} (OAuth, {eval_pct}%, grado {audit.get('grade')})"
        if is_partial
        else f"{audit.get('score')}/100 (grado {audit.get('grade')})"
    )
    summary = (
        f"[OK] Diagnóstico LinkedIn OAuth (Composio)\n"
        f"- Puntaje base: {score_line}\n"
        f"- Etapa recomendada: {recommended_stage}\n"
        f"- Workspace actualizado: {'sí' if workspace_updated else 'no (no existe ombra.json)'}"
    )
    if res.get("note"):
        summary += f"\n- Nota: {res['note']}"
    if fixes:
        summary += "\nCorrecciones prioritarias:\n- " + "\n- ".join(str(f) for f in fixes)
    _emit(res, args.json, summary)
    return 0


def _cmd_learn(args: argparse.Namespace) -> int:
    res = record_learning(
        workspace=args.workspace,
        kind=args.kind,
        value=args.value,
        note=args.note,
    )
    updated = ", ".join(res.get("updated_files", []))
    summary = (
        f"[OK] Aprendizaje registrado ({res['kind']}): {res['value']}\n"
        f"- Archivos actualizados: {updated}"
    )
    _emit(res, args.json, summary)
    return 0


def _cmd_evolve(args: argparse.Namespace) -> int:
    paths = resolve_paths(args.workspace)
    _require_file(paths.config_file, hint="Ejecuta 'python run.py init' primero.")
    res = analyze_evolution(
        workspace=args.workspace,
        apply_safe=args.apply,
        include_unsafe=bool(args.include_unsafe),
    )
    proposals = res.get("proposals") or []
    applied = res.get("applied") or []
    insights = res.get("format_insights") or []
    lines = [
        f"[OK] Evolución analizada | ediciones={res.get('edits_analyzed', 0)} | "
        f"propuestas={len(proposals)} | aplicadas={len(applied)} | "
        f"huella_actualizada={'sí' if res.get('fingerprint_updated') else 'no'}"
    ]
    if proposals:
        lines.append("Propuestas:")
        for p in proposals:
            lines.append(f"- [{p['kind']}] {p['value']} ({p.get('reason', '')})")
    if insights:
        lines.append("Formatos:")
        for ins in insights:
            lines.append(f"- {ins}")
    _emit(res, args.json, "\n".join(lines))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ombra",
        description="linkedin-ombra: sistema editorial y operativo local-first para LinkedIn.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"linkedin-ombra {__version__}",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Inicializa un workspace aislado.")
    p_init.add_argument("--workspace", default=None)
    p_init.add_argument("--preset", default="executive-founder-b2b")
    p_init.add_argument("--answers", default=None)
    p_init.add_argument("--interactive", action="store_true")
    p_init.add_argument("--force", action="store_true")
    p_init.add_argument("--regenerate-roadmap", action="store_true")
    p_init.add_argument("--json", action="store_true")
    p_init.set_defaults(func=_cmd_init)

    p_road = sub.add_parser("roadmap", help="Muestra o regenera ROADMAP.md.")
    p_road.add_argument("--workspace", default=None)
    p_road.add_argument("--regenerate", action="store_true")
    p_road.set_defaults(func=_cmd_roadmap)

    p_lp = sub.add_parser("lint-post", help="Evalúa un post contra reglas anti-slop.")
    p_lp.add_argument("target", help="Ruta del archivo de post o '-' para stdin.")
    p_lp.add_argument("--workspace", default=None)
    p_lp.add_argument("--strict", action="store_true")
    p_lp.add_argument("--json", action="store_true")
    p_lp.set_defaults(func=_cmd_lint_post)

    p_lc = sub.add_parser("lint-comments", help="Evalúa un lote de comentarios.")
    p_lc.add_argument("--file", default=None)
    p_lc.add_argument("--workspace", default=None)
    p_lc.add_argument("--build-cockpit", action="store_true")
    p_lc.add_argument("--strict", action="store_true")
    p_lc.add_argument("--json", action="store_true")
    p_lc.set_defaults(func=_cmd_lint_comments)

    p_fp = sub.add_parser("fingerprint", help="Extrae huella estilométrica de tus textos.")
    p_fp.add_argument("files", nargs="+")
    p_fp.add_argument("--workspace", default=None)
    p_fp.add_argument("--save", action="store_true")
    p_fp.add_argument("--json", action="store_true")
    p_fp.set_defaults(func=_cmd_fingerprint)

    p_sp = sub.add_parser("score-profile", help="Puntúa un perfil de LinkedIn en JSON.")
    p_sp.add_argument("profile")
    p_sp.add_argument("--json", action="store_true")
    p_sp.set_defaults(func=_cmd_score_profile)

    p_dm = sub.add_parser("triage-dms", help="Clasifica mensajes entrantes de DM.")
    p_dm.add_argument("dms")
    p_dm.add_argument("--json", action="store_true")
    p_dm.set_defaults(func=_cmd_triage_dms)

    p_ae = sub.add_parser("analyze-export", help="Analiza export CSV o JSON de métricas.")
    p_ae.add_argument("metrics")
    p_ae.add_argument("--json", action="store_true")
    p_ae.set_defaults(func=_cmd_analyze_export)

    p_ct = sub.add_parser("chunk-transcript", help="Fragmenta y verifica citas en transcripciones.")
    p_ct.add_argument("transcript")
    p_ct.add_argument("--quotes-json", default=None)
    p_ct.add_argument("--json", action="store_true")
    p_ct.set_defaults(func=_cmd_chunk_transcript)

    p_vo = sub.add_parser("validate-outreach", help="Valida una invitación o DM antes de enviarlo manualmente.")
    p_vo.add_argument("target", help="Ruta del archivo de mensaje o '-' para stdin.")
    p_vo.add_argument("--kind", choices=["dm", "invite"], default="dm")
    p_vo.add_argument("--json", action="store_true")
    p_vo.set_defaults(func=_cmd_validate_outreach)

    p_bc = sub.add_parser("build-carousel", help="Genera carrusel PDF 4:5 sin dependencias.")
    p_bc.add_argument("slides")
    p_bc.add_argument("--workspace", default=None)
    p_bc.add_argument("--allow-missing", action="store_true")
    p_bc.add_argument("--json", action="store_true")
    p_bc.set_defaults(func=_cmd_build_carousel)

    p_bv = sub.add_parser("build-visual", help="Genera tarjetas SVG, HTML animado 6s y PDF vectorial.")
    p_bv.add_argument("spec_json")
    p_bv.add_argument("--workspace", default=None)
    p_bv.add_argument("--out-dir", default=None)
    p_bv.add_argument("--json", action="store_true")
    p_bv.set_defaults(func=_cmd_build_visual)

    p_be = sub.add_parser("build-editorial", help="Genera póster editorial animado 4:5 (aurora, cristal esmerilado, 30 fps y exportador .webm/PNG).")
    p_be.add_argument("spec_json")
    p_be.add_argument("--workspace", default=None)
    p_be.add_argument("--out-dir", default=None)
    p_be.add_argument("--json", action="store_true")
    p_be.set_defaults(func=_cmd_build_editorial)

    p_bn = sub.add_parser("benchmark-nicho", help="Valida referentes reales por nicho, puebla circulo.json y genera Semana 1 sin miedo.")
    p_bn.add_argument("spec_json")
    p_bn.add_argument("--workspace", default=None)
    p_bn.add_argument("--json", action="store_true")
    p_bn.set_defaults(func=_cmd_benchmark_nicho)

    p_seo = sub.add_parser("build-seo", help="Genera espejo SEO y llms.txt.")
    p_seo.add_argument("--workspace", default=None)
    p_seo.add_argument("--json", action="store_true")
    p_seo.set_defaults(func=_cmd_build_seo)

    p_ui = sub.add_parser("build-ui", help="Regenera Studio-Ombra.html y Comment-Cockpit-Ombra.html.")
    p_ui.add_argument("--workspace", default=None)
    p_ui.add_argument("--json", action="store_true")
    p_ui.set_defaults(func=_cmd_build_ui)

    p_gc = sub.add_parser("guard-check", help="Audita un comando o acción contra guardrails.")
    p_gc.add_argument("command_string", nargs="?")
    p_gc.add_argument("--hook", action="store_true")
    p_gc.add_argument("--json", action="store_true")
    p_gc.set_defaults(func=_cmd_guard_check)

    p_sc = sub.add_parser("sync-composio", help="Sincroniza diagnóstico de perfil vía Composio OAuth (solo lectura).")
    p_sc.add_argument("--workspace", default=None)
    p_sc.add_argument("--composio-bin", default=None)
    p_sc.add_argument("--json", action="store_true")
    p_sc.set_defaults(func=_cmd_sync_composio)

    p_lrn = sub.add_parser("learn", help="Registra un aprendizaje persistente en memoria y política editorial.")
    p_lrn.add_argument("--kind", required=True, choices=VALID_LEARNING_KINDS)
    p_lrn.add_argument("--value", required=True)
    p_lrn.add_argument("--note", default="")
    p_lrn.add_argument("--workspace", default=None)
    p_lrn.add_argument("--json", action="store_true")
    p_lrn.set_defaults(func=_cmd_learn)

    p_evo = sub.add_parser("evolve", help="Analiza ediciones, huella estilométrica y formatos para proponer mejoras.")
    p_evo.add_argument("--workspace", default=None)
    p_evo.add_argument("--apply", action="store_true")
    p_evo.add_argument("--include-unsafe", action="store_true")
    p_evo.add_argument("--json", action="store_true")
    p_evo.set_defaults(func=_cmd_evolve)

    p_ve = sub.add_parser(
        "verify-evidence",
        help="Contrasta cifras, porcentajes y promesas de un borrador LinkedIn contra notas canónicas locales.",
    )
    p_ve.add_argument("draft_file", help="Ruta al borrador .md o .txt a verificar.")
    p_ve.add_argument(
        "--canon",
        action="append",
        default=[],
        help="Archivo o carpeta canónica de evidencia (repetible).",
    )
    p_ve.add_argument(
        "--redact-out",
        default=None,
        help="Escribe una copia segura envolviendo cifras sin respaldo en [FALTA_EVIDENCIA: ...].",
    )
    p_ve.add_argument(
        "--strict",
        action="store_true",
        help="Devuelve código de salida 2 si existen cifras sin respaldo, placeholders o rayas largas.",
    )
    p_ve.add_argument("--json", action="store_true")
    p_ve.set_defaults(func=_cmd_verify_evidence)

    return parser


def _cmd_verify_evidence(args: argparse.Namespace) -> int:
    draft_path = _require_file(args.draft_file)
    draft_text = draft_path.read_text(encoding="utf-8")
    report = verify_draft_evidence(draft_text, canon_paths=args.canon or None)
    if args.redact_out and args.canon:
        out_p = Path(args.redact_out).expanduser().resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(redact_unverified_claims(draft_text, args.canon), encoding="utf-8")
        report["redacted_output"] = str(out_p)
    summary = (
        f"EVIDENCIA: coverage={report['coverage_pct']}% | verificadas={report['verified_claims']}/{report['total_claims']} "
        f"| sin_fuente={report['unverified_claims']} | placeholders={report['placeholders_pending']} "
        f"| rayas_largas={report['em_dashes_found']} | listo={report['ready_to_publish']}"
    )
    _emit(report, args.json, summary=summary)
    if args.strict and not report["ready_to_publish"]:
        return 2
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        return int(args.func(args))
    except SystemExit as exc:
        code = exc.code
        return int(code) if isinstance(code, int) else 1
    except FileNotFoundError as exc:
        msg = str(exc)
        if "Errno 2" in msg or "No such file or directory" in msg:
            target = exc.filename or msg
            msg = f"No se encontró el archivo o directorio: {target}. Verifica la ruta o ejecuta 'python run.py init' primero."
        print(f"Error: {msg}", file=sys.stderr)
        return 1
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
