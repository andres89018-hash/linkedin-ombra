"""Living Editorial Motion Engine (1080x1350 4:5 · 30 fps · 7.0 s seamless loop).

Generates high-craft dark obsidian editorial LinkedIn posters with:
- Volumetric drifting aurora backdrop + 36px blueprint micro-grid + bokeh particle depth
- Bespoke ambient geometric motion per post (radar_mesh, orbital_arcs, concentric_waves,
  proximity_grid, chrono_ring)
- Frosted-glass cards with 1px specular rim highlights & traveling diagonal light sweeps
- Staggered editorial serif typography + animated pull-quote underline
- Native ?embed=1 live-loop mode for Studio-Ombra.html + standalone 30fps .webm video & PNG export
- Hard gate blocking internal placeholders ([FALTA_EVIDENCIA], TODO, TBD, LOREM IPSUM) from visuals
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .text_utils import slugify

FORBIDDEN_VISUAL_RE = re.compile(
    r"(\[\s*FALTA[_\s]EVIDENCIA\s*\]|\bLOREM\s+IPSUM\b|\bPOR\s+CONFIRMAR\b|\[\s*TODO\s*\]|\[\s*TBD\s*\])",
    re.IGNORECASE,
)

PRESET_THEMES: dict[str, dict[str, str]] = {
    "violet": {
        "bg": "#08090D",
        "auroraA": "rgba(124, 58, 237, 0.26)",
        "auroraB": "rgba(167, 139, 250, 0.14)",
        "auroraC": "rgba(56, 189, 248, 0.08)",
        "accent": "#A78BFA",
        "accentStrong": "#7C3AED",
        "accentMid": "#8B5CF6",
        "accentSoft": "#DDD6FE",
        "cardFill": "rgba(16, 18, 27, 0.78)",
        "cardActive": "rgba(26, 22, 46, 0.86)",
        "cardBorder": "rgba(167, 139, 250, 0.22)",
        "pillBg": "rgba(124, 58, 237, 0.16)",
        "quoteA": "#6D28D9",
        "quoteB": "#8B5CF6",
        "quoteTextAccent": "#F5F3FF",
        "artBg": "#0D1018",
        "artRowBg": "rgba(255,255,255,0.03)",
        "artRowActive": "rgba(124,58,237,0.16)",
    },
    "teal": {
        "bg": "#050F12",
        "auroraA": "rgba(13, 148, 136, 0.28)",
        "auroraB": "rgba(45, 212, 191, 0.16)",
        "auroraC": "rgba(56, 189, 248, 0.10)",
        "accent": "#2DD4BF",
        "accentStrong": "#0F766E",
        "accentMid": "#14B8A6",
        "accentSoft": "#CCFBF1",
        "cardFill": "rgba(8, 22, 26, 0.80)",
        "cardActive": "rgba(12, 36, 40, 0.88)",
        "cardBorder": "rgba(45, 212, 191, 0.24)",
        "pillBg": "rgba(20, 184, 166, 0.16)",
        "quoteA": "#0F766E",
        "quoteB": "#14B8A6",
        "quoteTextAccent": "#F0FDFA",
        "artBg": "#08171B",
        "artRowBg": "rgba(255,255,255,0.03)",
        "artRowActive": "rgba(20,184,166,0.16)",
    },
    "cobalt": {
        "bg": "#060912",
        "auroraA": "rgba(37, 99, 235, 0.28)",
        "auroraB": "rgba(96, 165, 250, 0.15)",
        "auroraC": "rgba(56, 189, 248, 0.09)",
        "accent": "#60A5FA",
        "accentStrong": "#2563EB",
        "accentMid": "#3B82F6",
        "accentSoft": "#DBEAFE",
        "cardFill": "rgba(12, 18, 32, 0.80)",
        "cardActive": "rgba(18, 28, 52, 0.88)",
        "cardBorder": "rgba(96, 165, 250, 0.24)",
        "pillBg": "rgba(37, 99, 235, 0.18)",
        "quoteA": "#1D4ED8",
        "quoteB": "#3B82F6",
        "quoteTextAccent": "#EFF6FF",
        "artBg": "#0B1120",
        "artRowBg": "rgba(255,255,255,0.03)",
        "artRowActive": "rgba(37,99,235,0.18)",
    },
    "amber": {
        "bg": "#0D0A06",
        "auroraA": "rgba(217, 119, 6, 0.26)",
        "auroraB": "rgba(251, 191, 36, 0.14)",
        "auroraC": "rgba(249, 115, 22, 0.08)",
        "accent": "#FBBF24",
        "accentStrong": "#B45309",
        "accentMid": "#D97706",
        "accentSoft": "#FEF3C7",
        "cardFill": "rgba(24, 18, 12, 0.80)",
        "cardActive": "rgba(38, 27, 14, 0.88)",
        "cardBorder": "rgba(251, 191, 36, 0.24)",
        "pillBg": "rgba(217, 119, 6, 0.18)",
        "quoteA": "#B45309",
        "quoteB": "#D97706",
        "quoteTextAccent": "#FFFBEB",
        "artBg": "#16110B",
        "artRowBg": "rgba(255,255,255,0.03)",
        "artRowActive": "rgba(217,119,6,0.18)",
    },
    "linkedin_gold": {
        "bg": "#050B14",
        "auroraA": "rgba(10, 102, 194, 0.34)",
        "auroraB": "rgba(231, 163, 62, 0.17)",
        "auroraC": "rgba(55, 143, 233, 0.14)",
        "accent": "#E7A33E",
        "accentStrong": "#0A66C2",
        "accentMid": "#378FE9",
        "accentSoft": "#F8C77E",
        "cardFill": "rgba(8, 18, 32, 0.82)",
        "cardActive": "rgba(12, 30, 54, 0.90)",
        "cardBorder": "rgba(55, 143, 233, 0.34)",
        "pillBg": "rgba(231, 163, 62, 0.16)",
        "quoteA": "#0A66C2",
        "quoteB": "#1B4F8A",
        "quoteTextAccent": "#F8C77E",
        "artBg": "#071324",
        "artRowBg": "rgba(255,255,255,0.03)",
        "artRowActive": "rgba(10,102,194,0.22)",
    },
}

VALID_LAYOUTS = {"artifact_kpis", "three_cards"}
VALID_FX = {"radar_mesh", "orbital_arcs", "concentric_waves", "proximity_grid", "chrono_ring"}


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int] | None:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) != 6:
        return None
    try:
        return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))
    except ValueError:
        return None


def resolve_editorial_theme(theme_name: str | None = None, accent_hex: str | None = None) -> dict[str, str]:
    """Return a theme token dictionary from a preset name or a custom user brand hex."""
    key = (theme_name or "").strip().lower()
    if key in PRESET_THEMES:
        return dict(PRESET_THEMES[key])
    if key == "saga":
        return dict(PRESET_THEMES["teal"])
    if accent_hex:
        rgb = _hex_to_rgb(accent_hex)
        if rgb:
            r, g, b = rgb
            dark_r, dark_g, dark_b = max(0, int(r * 0.65)), max(0, int(g * 0.65)), max(0, int(b * 0.65))
            soft_r, soft_g, soft_b = min(255, int(r + (255 - r) * 0.65)), min(255, int(g + (255 - g) * 0.65)), min(255, int(b + (255 - b) * 0.65))
            return {
                "bg": "#08090D",
                "auroraA": f"rgba({r}, {g}, {b}, 0.26)",
                "auroraB": f"rgba({soft_r}, {soft_g}, {soft_b}, 0.14)",
                "auroraC": "rgba(56, 189, 248, 0.08)",
                "accent": f"#{r:02X}{g:02X}{b:02X}",
                "accentStrong": f"#{dark_r:02X}{dark_g:02X}{dark_b:02X}",
                "accentMid": f"#{r:02X}{g:02X}{b:02X}",
                "accentSoft": f"#{soft_r:02X}{soft_g:02X}{soft_b:02X}",
                "cardFill": "rgba(15, 18, 26, 0.80)",
                "cardActive": f"rgba({dark_r // 3 + 12}, {dark_g // 3 + 14}, {dark_b // 3 + 20}, 0.88)",
                "cardBorder": f"rgba({r}, {g}, {b}, 0.26)",
                "pillBg": f"rgba({r}, {g}, {b}, 0.18)",
                "quoteA": f"#{dark_r:02X}{dark_g:02X}{dark_b:02X}",
                "quoteB": f"#{r:02X}{g:02X}{b:02X}",
                "quoteTextAccent": "#FFFFFF",
                "artBg": "#0D1018",
                "artRowBg": "rgba(255,255,255,0.03)",
                "artRowActive": f"rgba({r}, {g}, {b}, 0.16)",
            }
    return dict(PRESET_THEMES["violet"])


def _collect_strings(obj: Any) -> list[str]:
    found: list[str] = []
    if isinstance(obj, str):
        found.append(obj)
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_collect_strings(item))
    elif isinstance(obj, dict):
        for val in obj.values():
            found.extend(_collect_strings(val))
    return found


def validate_editorial_spec(spec: dict[str, Any]) -> list[str]:
    """Validate an editorial motion poster spec before rendering."""
    errors: list[str] = []
    layout = str(spec.get("layout") or "three_cards").strip()
    if layout not in VALID_LAYOUTS:
        errors.append(f"Layout inválido '{layout}'. Usa uno de: {sorted(VALID_LAYOUTS)}.")

    fx = str(spec.get("fx") or "proximity_grid").strip()
    if fx not in VALID_FX:
        errors.append(f"Efecto fx inválido '{fx}'. Usa uno de: {sorted(VALID_FX)}.")

    if not spec.get("headline_parts"):
        errors.append("Falta 'headline_parts' (lista de líneas estilizadas).")
    if not spec.get("quote_lines"):
        errors.append("Falta 'quote_lines' (bloque de cita editorial).")

    if layout == "three_cards":
        cards = spec.get("cards")
        if not isinstance(cards, list) or len(cards) != 3:
            errors.append("El layout 'three_cards' requiere exactamente 3 tarjetas en 'cards'.")
    elif layout == "artifact_kpis":
        art = spec.get("artifact")
        kpis = spec.get("kpis")
        if not isinstance(art, dict) or not isinstance(art.get("rows"), list) or len(art["rows"]) < 2:
            errors.append("El layout 'artifact_kpis' requiere 'artifact.rows' con al menos 2 filas.")
        if not isinstance(kpis, list) or len(kpis) != 3:
            errors.append("El layout 'artifact_kpis' requiere exactamente 3 KPIs en 'kpis'.")

    # Hard rule: never render internal debug placeholders into production visuals
    for text in _collect_strings(spec):
        m = FORBIDDEN_VISUAL_RE.search(text)
        if m:
            errors.append(
                f"Texto interno/placeholder prohibido en visual de producción: '{m.group(0)}'. "
                "Verifica el dato antes de compilar la pieza."
            )
    return errors


_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__ · Ombra Living Editorial Motion (1080x1350 · 30 fps)</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; background: #05070A; color: #F4F5F8; font-family: 'Inter', system-ui, -apple-system, sans-serif; }
  body { min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px; padding: 18px; }
  body.embed { min-height: 0; width: 100vw; height: 100vh; padding: 0; gap: 0; overflow: hidden; background: __BG__; }
  .controls { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; justify-content: center; font-family: ui-monospace, 'Cascadia Mono', Consolas, monospace; font-size: 12.5px; }
  body.embed .controls, body.embed .scrubber, body.embed .meta { display: none !important; }
  button { background: #141720; color: #F4F5F8; border: 1px solid #2A2F3D; border-radius: 8px; padding: 9px 14px; cursor: pointer; font-family: inherit; font-size: 12.5px; transition: border-color .15s, background .15s; }
  button:hover { border-color: __ACCENT__; }
  button.primary { background: __ACCENT_STRONG__; border-color: __ACCENT__; color: #FFFFFF; font-weight: 600; }
  button:disabled { opacity: 0.55; cursor: wait; }
  .stage-wrap { width: min(520px, 92vw); aspect-ratio: 4 / 5; border-radius: 10px; overflow: hidden; border: 1px solid #262A36; box-shadow: 0 24px 64px rgba(0,0,0,.62); background: __BG__; }
  body.embed .stage-wrap { width: 100vw; height: 100vh; max-width: none; border-radius: 0; border: 0; box-shadow: none; }
  canvas#stage { width: 100%; height: 100%; display: block; object-fit: contain; }
  .scrubber { width: min(520px, 92vw); accent-color: __ACCENT__; }
  .meta { font-family: ui-monospace, 'Cascadia Mono', Consolas, monospace; font-size: 12px; color: #9CA3AF; text-align: center; }
</style>
</head>
<body>
<div class="controls">
  <button id="replayBtn" type="button">↻ Replay (7,0 s)</button>
  <button id="loopBtn" type="button">∞ Loop: ON</button>
  <button id="exportVideoBtn" class="primary" type="button">⬇ Exportar Video LinkedIn (.webm · 30 fps)</button>
  <button id="exportPngBtn" type="button">⬇ Descargar PNG (1080×1350)</button>
  <span class="meta" id="phaseLabel">0,0 s / 7,0 s</span>
</div>
<input id="scrubber" class="scrubber" type="range" min="0" max="7000" value="0" aria-label="Línea de tiempo">
<div class="stage-wrap">
  <canvas id="stage" width="1080" height="1350"></canvas>
</div>
<div class="meta" id="statusEl">Listo · 1080×1350 px (4:5) · 30 fps · LinkedIn Ombra Living Editorial Motion</div>
<script>
const CFG = __CONFIG_JSON__;
const T = __THEME_JSON__;
const IS_EMBED = new URLSearchParams(window.location.search).get("embed") === "1";
if (IS_EMBED) document.body.classList.add("embed");

const W = 1080, H = 1350, DURATION = 7000, FPS = 30;
const SANS = "'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif";
const SERIF = "Georgia, 'Times New Roman', Cambria, serif";
const MONO = "ui-monospace, 'Cascadia Mono', 'SFMono-Regular', Consolas, monospace";

const canvas = document.getElementById("stage");
const ctx = canvas.getContext("2d");
const scrubber = document.getElementById("scrubber");
const phaseLabel = document.getElementById("phaseLabel");
const statusEl = document.getElementById("statusEl");
const loopBtn = document.getElementById("loopBtn");
const exportVideoBtn = document.getElementById("exportVideoBtn");

let loopEnabled = true;
let rafId = null;
let startTs = null;
let isExporting = false;

const PARTICLES = Array.from({ length: 34 }, (_, i) => {
  const s1 = Math.sin(i * 12.9898) * 43758.5453;
  const s2 = Math.sin(i * 78.233) * 43758.5453;
  const s3 = Math.sin(i * 45.164) * 43758.5453;
  const f = (v) => v - Math.floor(v);
  return {
    x: f(s1) * W,
    y: f(s2) * H,
    r: 1.4 + f(s3) * 3.4,
    speedY: 10 + f(s1 * 3.1) * 22,
    driftX: (f(s2 * 2.7) - 0.5) * 18,
    alpha: 0.08 + f(s3 * 1.9) * 0.24,
    phase: f(s1 * 5.3) * Math.PI * 2,
  };
});

function clamp01(v) { return Math.max(0, Math.min(1, v)); }
function easeOutExpo(t) { const x = clamp01(t); return x >= 1 ? 1 : 1 - Math.pow(2, -10 * x); }
function easeOutCubic(t) { const x = 1 - clamp01(t); return 1 - x * x * x; }
function prog(ms, t0, dur) { return easeOutExpo((ms - t0) / dur); }

function roundRect(c, x, y, w, h, r) {
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
}

function wrapLines(c, text, maxW, font) {
  c.font = font;
  const words = String(text || "").split(" ");
  const lines = [];
  let cur = "";
  for (const w of words) {
    const test = cur ? cur + " " + w : w;
    if (c.measureText(test).width > maxW && cur) {
      lines.push(cur);
      cur = w;
    } else {
      cur = test;
    }
  }
  if (cur) lines.push(cur);
  return lines;
}

function drawStyledLine(c, parts, x, y, size, baseColor, accentColor, underlineProg) {
  let curX = x;
  for (const [txt, isAccent] of parts) {
    c.font = isAccent ? `italic 400 ${size}px ${SERIF}` : `400 ${size}px ${SERIF}`;
    c.fillStyle = isAccent ? accentColor : baseColor;
    c.fillText(txt, curX, y);
    const w = c.measureText(txt).width;
    if (isAccent && underlineProg > 0) {
      c.save();
      c.strokeStyle = accentColor;
      c.lineWidth = 3;
      c.beginPath();
      c.moveTo(curX, y + 7);
      c.lineTo(curX + w * underlineProg, y + 7);
      c.stroke();
      c.restore();
    }
    curX += w;
  }
}

function drawSpecularSweep(c, x, y, w, h, r, phase01) {
  if (phase01 <= 0 || phase01 >= 1) return;
  c.save();
  roundRect(c, x, y, w, h, r);
  c.clip();
  const sweepX = x - w * 0.4 + phase01 * (w * 1.8);
  const grad = c.createLinearGradient(sweepX - 110, y, sweepX + 110, y + h);
  grad.addColorStop(0, "rgba(255,255,255,0)");
  grad.addColorStop(0.5, "rgba(255,255,255,0.11)");
  grad.addColorStop(1, "rgba(255,255,255,0)");
  c.fillStyle = grad;
  c.fillRect(x, y, w, h);
  c.restore();
}

function drawLivingBackdrop(c, t) {
  const sec = t / 1000;
  c.fillStyle = T.bg;
  c.fillRect(0, 0, W, H);

  const ax1 = W * (0.28 + 0.18 * Math.sin(sec * 0.65));
  const ay1 = 150 + 60 * Math.cos(sec * 0.45);
  const g1 = c.createRadialGradient(ax1, ay1, 30, ax1, ay1, 680);
  g1.addColorStop(0, T.auroraA);
  g1.addColorStop(0.55, T.auroraB);
  g1.addColorStop(1, "rgba(0,0,0,0)");
  c.fillStyle = g1;
  c.fillRect(0, 0, W, H);

  const ax2 = W * (0.78 + 0.14 * Math.cos(sec * 0.52));
  const ay2 = H * (0.68 + 0.08 * Math.sin(sec * 0.6));
  const g2 = c.createRadialGradient(ax2, ay2, 20, ax2, ay2, 560);
  g2.addColorStop(0, T.auroraB);
  g2.addColorStop(0.5, T.auroraC);
  g2.addColorStop(1, "rgba(0,0,0,0)");
  c.fillStyle = g2;
  c.fillRect(0, 0, W, H);

  c.save();
  c.strokeStyle = "rgba(255,255,255,0.032)";
  c.lineWidth = 1;
  c.beginPath();
  for (let gx = 0; gx <= W; gx += 36) { c.moveTo(gx + 0.5, 0); c.lineTo(gx + 0.5, H); }
  for (let gy = 0; gy <= H; gy += 36) { c.moveTo(0, gy + 0.5); c.lineTo(W, gy + 0.5); }
  c.stroke();
  c.restore();

  c.save();
  if (CFG.fx === "orbital_arcs") {
    const cx = W * 0.84, cy = 225, R = 170;
    c.strokeStyle = T.cardBorder;
    c.lineWidth = 1.4;
    for (let k = 0; k < 4; k++) {
      c.beginPath();
      c.ellipse(cx, cy, R - k * 24, (R - k * 24) * 0.42, -0.35 + k * 0.22 + sec * 0.08, 0, Math.PI * 2);
      c.stroke();
    }
    for (let n = 0; n < 5; n++) {
      const ang = sec * 0.75 + n * 1.25;
      const nx = cx + Math.cos(ang) * (R - 24);
      const ny = cy + Math.sin(ang) * (R - 24) * 0.42;
      c.fillStyle = T.accent;
      c.globalAlpha = 0.5 + 0.4 * Math.sin(sec * 2.5 + n);
      c.beginPath(); c.arc(nx, ny, 4.2, 0, Math.PI * 2); c.fill();
    }
  } else if (CFG.fx === "chrono_ring") {
    const cx = W - 130, cy = 190, R = 86;
    c.strokeStyle = T.cardBorder;
    c.lineWidth = 3;
    c.beginPath(); c.arc(cx, cy, R, 0, Math.PI * 2); c.stroke();
    const sweep = ((sec / 7.0) * Math.PI * 2) - Math.PI / 2;
    c.strokeStyle = T.accent;
    c.lineWidth = 3.5;
    c.beginPath(); c.arc(cx, cy, R, -Math.PI / 2, sweep); c.stroke();
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      c.strokeStyle = "rgba(255,255,255,0.22)";
      c.lineWidth = 1.5;
      c.beginPath();
      c.moveTo(cx + Math.cos(a) * (R - 11), cy + Math.sin(a) * (R - 11));
      c.lineTo(cx + Math.cos(a) * (R - 4), cy + Math.sin(a) * (R - 4));
      c.stroke();
    }
    c.font = `700 22px ${MONO}`;
    c.fillStyle = T.accentSoft;
    c.textAlign = "center";
    c.fillText(CFG.chrono_label || "30m", cx, cy + 8);
  } else if (CFG.fx === "concentric_waves") {
    const cx = W - 140, cy = 200;
    for (let k = 0; k < 4; k++) {
      const p = ((sec * 0.32 + k * 0.25) % 1);
      c.strokeStyle = T.accent;
      c.globalAlpha = (1 - p) * 0.22;
      c.lineWidth = 1.5;
      c.beginPath(); c.arc(cx, cy, 24 + p * 160, 0, Math.PI * 2); c.stroke();
    }
  } else if (CFG.fx === "radar_mesh") {
    const cx = W - 135, cy = 195, R = 95;
    for (let r = 30; r <= R; r += 30) {
      c.strokeStyle = T.cardBorder;
      c.lineWidth = 1.2;
      c.beginPath(); c.arc(cx, cy, r, 0, Math.PI * 2); c.stroke();
    }
    const a = sec * 1.1;
    c.strokeStyle = T.accent;
    c.globalAlpha = 0.45;
    c.lineWidth = 2;
    c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); c.stroke();
  }
  c.restore();

  c.save();
  for (const pt of PARTICLES) {
    const py = ((pt.y - sec * pt.speedY) % H + H) % H;
    const px = pt.x + Math.sin(sec * 0.9 + pt.phase) * pt.driftX;
    c.fillStyle = T.accentSoft;
    c.globalAlpha = pt.alpha * (0.65 + 0.35 * Math.sin(sec * 2 + pt.phase));
    c.beginPath(); c.arc(px, py, pt.r, 0, Math.PI * 2); c.fill();
  }
  c.restore();

  const vig = c.createRadialGradient(W / 2, H / 2, W * 0.25, W / 2, H / 2, H * 0.72);
  vig.addColorStop(0, "rgba(0,0,0,0)");
  vig.addColorStop(1, "rgba(2,4,8,0.52)");
  c.fillStyle = vig;
  c.fillRect(0, 0, W, H);
}

function renderFrame(c, t) {
  const M = 56, RW = W - M * 2, sec = t / 1000;
  drawLivingBackdrop(c, t);

  const pBar = prog(t, 0, 450);
  const topGrad = c.createLinearGradient(0, 0, W, 0);
  topGrad.addColorStop(0, T.accentStrong);
  topGrad.addColorStop(0.5, T.accent);
  topGrad.addColorStop(1, T.accentStrong);
  c.fillStyle = topGrad;
  c.fillRect(0, 0, W * pBar, 7);

  const pEye = prog(t, 90, 420);
  c.save();
  c.globalAlpha = pEye * (0.65 + 0.35 * Math.sin(sec * 3.5));
  c.fillStyle = T.accent;
  c.fillRect(M, 42, 13, 13);
  c.globalAlpha = pEye;
  c.font = `600 18px ${MONO}`;
  c.fillStyle = T.accent;
  c.textAlign = "left";
  c.fillText(CFG.eyebrow_left || "", M + 25, 55);
  c.textAlign = "right";
  c.fillStyle = "#9CA3AF";
  c.fillText(CFG.eyebrow_right || "", W - M, 55);
  c.restore();

  const pHead = prog(t, 160, 600);
  const headDy = (1 - pHead) * 20;
  c.save();
  c.globalAlpha = pHead;
  c.textAlign = "left";
  (CFG.headline_parts || []).forEach((parts, idx) => {
    drawStyledLine(c, parts, M, 140 + idx * 72 + headDy, 62, "#F8FAFC", T.accent, 0);
  });
  c.restore();

  const pSub = prog(t, 360, 480);
  c.save();
  c.globalAlpha = pSub;
  c.fillStyle = "#CBD5E1";
  c.textAlign = "left";
  const subLines = wrapLines(c, CFG.subtitle || "", RW - 110, `400 23px ${SANS}`);
  subLines.slice(0, 2).forEach((ln, i) => {
    c.fillText(ln, M, 264 + i * 32 + (1 - pSub) * 10);
  });
  c.restore();

  if (CFG.layout === "artifact_kpis") {
    const pArt = prog(t, 560, 680);
    const artY = 336 + (1 - pArt) * 18, artH = 450;
    c.save();
    c.globalAlpha = pArt;
    roundRect(c, M, artY, RW, artH, 12);
    c.fillStyle = T.artBg;
    c.fill();
    c.lineWidth = 1.6;
    c.strokeStyle = T.cardBorder;
    c.stroke();

    c.fillStyle = "rgba(255,255,255,0.16)";
    c.fillRect(M + 14, artY + 1, RW - 28, 1.5);

    c.fillStyle = "rgba(255,255,255,0.035)";
    roundRect(c, M + 2, artY + 2, RW - 4, 52, 10);
    c.fill();
    c.fillStyle = T.accent;
    c.beginPath(); c.arc(M + 26, artY + 28, 5.5, 0, Math.PI * 2); c.fill();
    c.fillStyle = "rgba(255,255,255,0.28)";
    c.beginPath(); c.arc(M + 46, artY + 28, 5.5, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.arc(M + 66, artY + 28, 5.5, 0, Math.PI * 2); c.fill();

    c.font = `600 16px ${MONO}`;
    c.fillStyle = T.accentSoft;
    c.textAlign = "left";
    c.fillText(CFG.artifact.badge || "", M + 88, artY + 34);
    c.textAlign = "right";
    c.fillStyle = "#94A3B8";
    c.fillText(CFG.artifact.right || "", W - M - 24, artY + 34);

    c.textAlign = "left";
    c.font = `700 29px ${SANS}`;
    c.fillStyle = "#F8FAFC";
    c.fillText(CFG.artifact.title || "", M + 32, artY + 104);

    const rows = CFG.artifact.rows || [];
    const activeRow = t > 1800 ? Math.floor(((t - 1800) / 1600) % Math.max(1, rows.length)) : 0;
    rows.slice(0, 3).forEach((row, idx) => {
      const pRow = prog(t, 820 + idx * 220, 480);
      const ry = artY + 132 + idx * 88 + (1 - pRow) * 14;
      const isActive = idx === activeRow;
      c.save();
      c.globalAlpha = pArt * pRow;
      roundRect(c, M + 28, ry, RW - 56, 74, 9);
      c.fillStyle = isActive ? T.artRowActive : T.artRowBg;
      c.fill();
      c.strokeStyle = isActive ? T.accent : "rgba(255,255,255,0.08)";
      c.lineWidth = isActive ? 1.8 : 1;
      c.stroke();

      c.font = `700 14.5px ${MONO}`;
      c.fillStyle = T.accent;
      c.textAlign = "left";
      c.fillText(row[0], M + 48, ry + 28);

      c.font = `500 20px ${SANS}`;
      c.fillStyle = isActive ? "#FFFFFF" : "#CBD5E1";
      c.fillText(row[1], M + 48, ry + 56);

      c.font = `700 13.5px ${MONO}`;
      const bw = c.measureText(row[2]).width + 26;
      roundRect(c, W - M - 46 - bw, ry + 21, bw, 32, 6);
      c.fillStyle = isActive ? T.accentStrong : "rgba(255,255,255,0.05)";
      c.fill();
      c.strokeStyle = T.accent;
      c.lineWidth = 1;
      c.stroke();
      c.fillStyle = isActive ? "#FFFFFF" : T.accentSoft;
      c.textAlign = "center";
      c.fillText(row[2], W - M - 46 - bw / 2, ry + 42);
      c.restore();
    });

    const artSweep = ((sec - 1.4) % 3.2) / 1.1;
    drawSpecularSweep(c, M, artY, RW, artH, 12, artSweep);

    c.font = `500 13.5px ${MONO}`;
    c.fillStyle = "#64748B";
    c.textAlign = "center";
    c.fillText(CFG.artifact.footer || "", W / 2, artY + artH - 18);
    c.restore();

    const kpiGap = 18, kpiW = (RW - kpiGap * 2) / 3, kpiY = 812, kpiH = 166;
    (CFG.kpis || []).slice(0, 3).forEach((k, idx) => {
      const pK = prog(t, 1450 + idx * 180, 500);
      const kx = M + idx * (kpiW + kpiGap);
      const ky = kpiY + (1 - pK) * 16;
      c.save();
      c.globalAlpha = pK;
      roundRect(c, kx, ky, kpiW, kpiH, 10);
      c.fillStyle = T.cardFill;
      c.fill();
      c.strokeStyle = T.cardBorder;
      c.lineWidth = 1.4;
      c.stroke();
      c.fillStyle = T.accent;
      c.fillRect(kx + 18, ky, kpiW - 36, 2.5);

      c.font = `400 52px ${SERIF}`;
      c.fillStyle = T.accent;
      c.textAlign = "left";
      c.fillText(k[0], kx + 22, ky + 66);

      c.fillStyle = "#CBD5E1";
      const kLines = wrapLines(c, k[1], kpiW - 44, `400 19px ${SANS}`);
      kLines.slice(0, 3).forEach((ln, li) => {
        c.fillText(ln, kx + 22, ky + 102 + li * 24);
      });
      c.restore();
    });
  } else {
    const cardH = 194, cardGap = 20, startY = 342;
    const cards = CFG.cards || [];
    const activeCard = t > 2000 ? Math.floor(((t - 2000) / 1650) % Math.max(1, cards.length)) : 0;
    cards.slice(0, 3).forEach((card, idx) => {
      const pC = prog(t, 580 + idx * 340, 580);
      const isFocused = idx === activeCard;
      const focusLift = isFocused && t > 1800 ? -3 : 0;
      const cy = startY + idx * (cardH + cardGap) + (1 - pC) * 20 + focusLift;
      c.save();
      c.globalAlpha = pC;
      roundRect(c, M, cy, RW, cardH, 10);
      c.fillStyle = isFocused ? T.cardActive : T.cardFill;
      c.fill();
      c.strokeStyle = isFocused ? T.accent : T.cardBorder;
      c.lineWidth = isFocused ? 2 : 1.2;
      c.stroke();

      c.fillStyle = isFocused ? T.accent : "rgba(255,255,255,0.14)";
      c.fillRect(M + 14, cy + 1, RW - 28, isFocused ? 2.5 : 1.2);

      c.font = `600 16px ${MONO}`;
      c.fillStyle = T.accent;
      c.textAlign = "left";
      c.fillText(card.kicker || "", M + 32, cy + 44);

      c.font = `700 29px ${SANS}`;
      c.fillStyle = "#F8FAFC";
      c.fillText(card.title || "", M + 32, cy + 86);

      const bodyW = RW - 264;
      c.fillStyle = isFocused ? "#E2E8F0" : "#CBD5E1";
      const bLines = wrapLines(c, card.body || "", bodyW, `400 21px ${SANS}`);
      bLines.slice(0, 3).forEach((ln, li) => {
        c.fillText(ln, M + 32, cy + 124 + li * 28);
      });

      c.font = `600 15px ${MONO}`;
      const pillW = Math.max(150, c.measureText(card.pill || "").width + 36);
      const pillX = W - M - 32 - pillW;
      const pillY = cy + 72;
      roundRect(c, pillX, pillY, pillW, 44, 7);
      c.fillStyle = isFocused ? T.accentStrong : T.pillBg;
      c.fill();
      c.strokeStyle = T.accent;
      c.lineWidth = 1.4;
      c.stroke();
      c.fillStyle = isFocused ? "#FFFFFF" : T.accentSoft;
      c.textAlign = "center";
      c.fillText(card.pill || "", pillX + pillW / 2, pillY + 28);

      if (isFocused) {
        const cardSweep = (((t - 2000) % 1650) / 1100);
        drawSpecularSweep(c, M, cy, RW, cardH, 10, cardSweep);
      }
      c.restore();
    });
  }

  const pQ = prog(t, 2000, 650);
  const pUnder = easeOutCubic((t - 2650) / 700);
  const qY = 1008 + (1 - pQ) * 18, qH = 236;
  c.save();
  c.globalAlpha = pQ;
  const qGrad = c.createLinearGradient(M, qY, W - M, qY + qH);
  qGrad.addColorStop(0, T.quoteA);
  qGrad.addColorStop(1, T.quoteB);
  roundRect(c, M, qY, RW, qH, 12);
  c.fillStyle = qGrad;
  c.fill();

  const qSweep = ((sec - 2.8) % 3.5) / 1.0;
  drawSpecularSweep(c, M, qY, RW, qH, 12, qSweep);

  c.textAlign = "left";
  (CFG.quote_lines || []).forEach((parts, idx) => {
    drawStyledLine(c, parts, M + 36, qY + 74 + idx * 54, 41, "#FFFFFF", T.quoteTextAccent, pUnder);
  });

  c.strokeStyle = "rgba(255,255,255,0.28)";
  c.lineWidth = 1.5;
  c.beginPath(); c.moveTo(M + 36, qY + 174); c.lineTo(W - M - 36, qY + 174); c.stroke();

  c.font = `600 20px ${SANS}`;
  c.fillStyle = "#FFFFFF";
  c.textAlign = "left";
  c.fillText(CFG.quote_author || "", M + 36, qY + 208);

  c.font = `600 17px ${MONO}`;
  c.fillStyle = T.accentSoft;
  c.textAlign = "right";
  c.fillText(CFG.quote_meta || "", W - M - 36, qY + 208);
  c.restore();

  const pFoot = prog(t, 320, 420);
  c.save();
  c.globalAlpha = pFoot;
  c.font = `600 20px ${SANS}`;
  c.fillStyle = "#E5E7EB";
  c.textAlign = "left";
  c.fillText(CFG.footer_left || "", M, 1306);

  c.font = `600 18px ${MONO}`;
  c.fillStyle = T.accent;
  c.textAlign = "right";
  c.fillText(CFG.footer_right || "", W - M, 1306);
  c.restore();
}

function updateUI(ms) {
  scrubber.value = Math.round(ms);
  phaseLabel.textContent = (ms / 1000).toFixed(1).replace(".", ",") + " s / 7,0 s";
}

function tick(now) {
  if (isExporting) return;
  if (startTs === null) startTs = now;
  const elapsed = now - startTs;
  const t = Math.min(DURATION, elapsed);
  renderFrame(ctx, t);
  updateUI(t);
  if (elapsed < DURATION) {
    rafId = requestAnimationFrame(tick);
  } else if (loopEnabled) {
    startTs = now;
    rafId = requestAnimationFrame(tick);
  } else {
    rafId = null;
  }
}

function playFromStart() {
  if (rafId) cancelAnimationFrame(rafId);
  startTs = null;
  rafId = requestAnimationFrame(tick);
}

document.getElementById("replayBtn").addEventListener("click", playFromStart);
loopBtn.addEventListener("click", () => {
  loopEnabled = !loopEnabled;
  loopBtn.textContent = loopEnabled ? "∞ Loop: ON" : "∞ Loop: OFF";
  if (loopEnabled && !rafId) playFromStart();
});

scrubber.addEventListener("input", () => {
  if (rafId) cancelAnimationFrame(rafId);
  rafId = null;
  const ms = Number(scrubber.value);
  renderFrame(ctx, ms);
  updateUI(ms);
});

document.getElementById("exportPngBtn").addEventListener("click", () => {
  renderFrame(ctx, 3600);
  const dl = document.createElement("a");
  dl.href = canvas.toDataURL("image/png");
  dl.download = (CFG.slug || "ombra-editorial") + "-1080x1350.png";
  dl.dispatchEvent(new MouseEvent("click"));
  statusEl.textContent = "PNG 1080×1350 descargado correctamente.";
});

exportVideoBtn.addEventListener("click", async () => {
  if (isExporting) return;
  if (typeof MediaRecorder === "undefined" || !canvas.captureStream) {
    statusEl.textContent = "Tu navegador no soporta MediaRecorder para exportar video.";
    return;
  }
  isExporting = true;
  if (rafId) cancelAnimationFrame(rafId);
  exportVideoBtn.disabled = true;
  statusEl.textContent = "Grabando video 1080×1350 a 30 fps (7,0 s)...";

  const mime = MediaRecorder.isTypeSupported("video/webm;codecs=vp9")
    ? "video/webm;codecs=vp9"
    : "video/webm";
  const stream = canvas.captureStream(FPS);
  const chunks = [];
  const rec = new MediaRecorder(stream, { mimeType: mime, videoBitsPerSecond: 7_000_000 });
  rec.ondataavailable = (e) => { if (e.data && e.data.size > 0) chunks.push(e.data); };
  rec.onstop = () => {
    const blob = new Blob(chunks, { type: mime });
    const url = URL.createObjectURL(blob);
    const dl = document.createElement("a");
    dl.href = url;
    dl.download = (CFG.slug || "ombra-editorial") + "-30fps.webm";
    dl.dispatchEvent(new MouseEvent("click"));
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    isExporting = false;
    exportVideoBtn.disabled = false;
    statusEl.textContent = "Video .webm (30 fps · 1080×1350) descargado y listo para LinkedIn.";
    playFromStart();
  };

  rec.start();
  const totalFrames = Math.round((DURATION / 1000) * FPS);
  for (let f = 0; f <= totalFrames; f++) {
    const t = (f / totalFrames) * DURATION;
    renderFrame(ctx, t);
    updateUI(t);
    await new Promise((r) => setTimeout(r, 1000 / FPS));
  }
  rec.stop();
});

playFromStart();
</script>
</body>
</html>
"""


def build_editorial_motion(
    spec: dict[str, Any],
    out_dir: str | Path,
    *,
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate and compile a Living Editorial Motion 4:5 HTML5 Canvas poster."""
    errors = validate_editorial_spec(spec)
    if errors:
        return {"ok": False, "errors": errors}

    accent_hex = spec.get("accent_hex")
    if not accent_hex and isinstance(config, dict):
        accent_hex = (config.get("brand") or {}).get("accent") or (config.get("profile") or {}).get("accent_color")

    theme_tokens = resolve_editorial_theme(spec.get("theme"), accent_hex=accent_hex)
    slug = slugify(str(spec.get("slug") or spec.get("title") or "editorial-motion"))
    normalized = dict(spec)
    normalized["slug"] = slug
    normalized["layout"] = str(spec.get("layout") or "three_cards").strip()
    normalized["fx"] = str(spec.get("fx") or "proximity_grid").strip()

    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    out_file = target_dir / f"{slug}.html"

    html_out = (
        _HTML_TEMPLATE
        .replace("__TITLE__", slug)
        .replace("__BG__", theme_tokens["bg"])
        .replace("__ACCENT__", theme_tokens["accent"])
        .replace("__ACCENT_STRONG__", theme_tokens["accentStrong"])
        .replace("__CONFIG_JSON__", json.dumps(normalized, ensure_ascii=False))
        .replace("__THEME_JSON__", json.dumps(theme_tokens, ensure_ascii=False))
    )
    out_file.write_text(html_out, encoding="utf-8")

    return {
        "ok": True,
        "slug": slug,
        "html_path": str(out_file),
        "layout": normalized["layout"],
        "fx": normalized["fx"],
        "theme": spec.get("theme") or "custom",
    }
