<p align="center">
  <img src="assets/hero-ombra.svg" alt="linkedin-ombra: Your professional shadow on LinkedIn" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Dependencies-0%20External-2DD4BF?style=flat-square" alt="0 External Dependencies" />
  <img src="https://img.shields.io/badge/License-MIT-A78BFA?style=flat-square" alt="MIT License" />
  <img src="https://img.shields.io/badge/AI%20Assistants-Claude%20Code%20%7C%20Antigravity%20%7C%20Codex%20%7C%20Cursor-1E293B?style=flat-square" alt="Compatible with Claude Code, Antigravity, Codex, Cursor" />
  <a href="README.md"><img src="https://img.shields.io/badge/Docs-README%20en%20Espa%C3%B1ol-0F172A?style=flat-square" alt="README en Español" /></a>
</p>

---

## Why Ombra (A Shadow Never Invents)

In Italian, ***ombra*** means **shadow**. A shadow does not fabricate anything fake: it projects the exact shape of who you already are.

If you have real professional substance, engineering craft, or operational experience, **`linkedin-ombra`** projects it onto LinkedIn with:

- **Goal-driven 30/60/90-day roadmap**: stop posting at random. Every week maps to a concrete objective (`clientes_b2b`, `autoridad_tecnica`, `empleo_remoto`, or `capital_y_alianzas`).
- **6 deterministic anti-slop signals**: a pure-Python guard flags AI cliches, filler phrasing, em-dashes, and weak hooks before a draft ever leaves your machine.
- **`[FALTA_EVIDENCIA]` on unsourced claims**: whenever a draft makes an unsupported numerical claim, it is flagged with `[FALTA_EVIDENCIA: ...]` instead of inventing numbers.
- **No scraping or session cookies: final click is yours**: **95% local deterministic prep + 5% human click**. No session cookies, no browser automation, no scraping.
- **Zero Static Posts (Measured Motion on Every Post) + HTML Studio**: every post created with `ombra-post` or `ombra-semana` pairs the copy with one of **4 measured-motion archetypes** (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`) at `4.2s @ 30fps` (single movement `< 2.4s`, `>= 1.5s` stillness, Economist warm ground `#F7F5F0` or night `#000910`, single accent `#0062FD` max 2 uses, zero bounce `y <= 1`, zero infinite loops, 1-click `.webm`/`.mp4` export, and **58 deterministic validations `V01..V58`**) or a native short video, integrated into `Studio-Ombra.html` and the Comment Cockpit.

---

## Public Repo vs. Private Local Workspace

`linkedin-ombra` strictly separates the **public engine** from **your private workspace** so you can clone, customize, or share this repository with any colleague or client without leaking personal notes or voice data:

```text
linkedin-ombra/                 <-- PUBLIC REPO (shareable, tracked in Git)
├── run.py                      <-- Zero-friction CLI launcher
├── src/ombra/                  <-- Deterministic pure-Python engine (0 deps)
├── skills/                     <-- 12 modular skills for AI coding assistants
├── presets/                    <-- Inspectable generic JSON presets
├── docs/                       <-- Operational guides (Formats, Scheduling, Composio OAuth)
├── assets/                     <-- SVG diagrams
└── ombra-workspace/            <-- YOUR PRIVATE WORKSPACE (ignored by .gitignore)
    ├── ombra.json              <-- Your profile, voiceprint, visual hue, and 30/60/90 goal
    ├── ROADMAP.md              <-- Your personalized 30/60/90 roadmap
    ├── memoria/                <-- Your voice, verifiable proofs, and huella.json
    ├── drafts/                 <-- Your audited post drafts
    ├── studio/                 <-- Local HTML Studio, visual cards, PDFs, and Cockpit
    └── seo/                    <-- Owned-media JSON-LD mirrors and llms.txt
```

Anyone who clones the repository builds their own private shadow inside `ombra-workspace/`.

---

## Quickstart

> **Non-technical? Start in 1 minute**
>
> 1. Download or clone this folder and open it in **Claude Code**, **Cursor**, **Codex**, or **Antigravity**.
> 2. Type: **`"Run my Ombra diagnostic"`**.
> 3. The assistant interviews you in 4 turns or fewer, audits your starting point, creates `ombra-workspace/`, and generates your 30/60/90 `ROADMAP.md` + your first demo post.

Requirements: **Python 3.10+**. Zero external dependencies.

```bash
git clone https://github.com/andres89018-hash/linkedin-ombra.git
cd linkedin-ombra
```

### Path A: Conversational AI Assistant (Claude Code, Antigravity, Cursor, Codex)

1. Open the `linkedin-ombra` folder in your preferred AI assistant.
2. Type: **`"Run my Ombra diagnostic"`** (loads `skills/ombra-iniciar/SKILL.md`).
3. On every new chat, the anti-amnesia boot rules (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules/ombra.mdc`) automatically load your `ombra-workspace/` so the assistant remembers your voice, proofs, and blocked topics.

### Path B: Direct Terminal CLI (no `PYTHONPATH` needed)

```bash
# Interactive setup wizard (creates ombra-workspace/ombra.json)
python run.py init --interactive

# Or start from an inspectable preset
python run.py init --preset presets/executive-founder-b2b.json
# Also available: presets/ai-tech-builder.json
```

---

## Official Audit with Composio OAuth (Optional)

If you want your AI assistant to audit your real LinkedIn profile with **no scraping or session cookies** (read-only `LINKEDIN_GET_MY_INFO`, final click is yours):

1. Follow the step-by-step guide in [docs/CONECTAR-COMPOSIO.md](docs/CONECTAR-COMPOSIO.md).
2. Run:

```bash
python run.py sync-composio
```

This pulls your live profile baseline, computes your 100-point SEO score, and injects concrete fixes into `ombra-workspace/ROADMAP.md`. Composio is 100% optional: without it, Ombra works fully offline by pasting your current headline/About (`python run.py score-profile`) or analyzing a LinkedIn CSV export (`python run.py analyze-export`).

---

## 5-Stage Deterministic Pipeline

<p align="center">
  <img src="assets/arquitectura-ombra.svg" alt="linkedin-ombra 5-stage deterministic pipeline" width="100%" />
</p>

---

## 4 LinkedIn Objectives

| Objective | Strategic Focus | 90-Day North Star Signal |
| :--- | :--- | :--- |
| `clientes_b2b` | Anonymized client cases, bottleneck diagnostics, and practical frameworks | Qualified DM conversations with B2B decision-makers |
| `autoridad_tecnica` | Architecture, benchmarks, postmortems, clean code, and real tradeoffs | Open-source adoption, technical talks, and architecture inquiries |
| `empleo_remoto` | Proof of work, solved problem breakdowns, and team judgment | Inbound interviews with hiring managers and remote engineering teams |
| `capital_y_alianzas` | Market thesis, verifiable traction, execution lessons, and distribution | Meetings with strategic partners, operators, and investors |

---

## 3 Anti-Burnout Speeds

| Speed | Weekly Cadence | Comments / Day | Best For |
| :--- | :--- | :--- | :--- |
| `minimo_viable` | 60 min / week | 3 comments | High-workload weeks without breaking consistency |
| `sostenible` | 2 h / week | 5 comments | Steady compounding growth over 90 days (recommended) |
| `empuje` | 3.5 h / week | 5+ comments | Launch windows, active job search, or focused campaigns |

---

## Ambient Self-Evolution (Your Shadow Evolves Automatically)

You never have to maintain prompt files by hand or remember special slash commands. As you talk naturally with your AI assistant, your private shadow (`ombra-workspace/`) evolves on its own:

1. **Live micro-corrections (`python run.py learn`)**: if you say *"stop using that phrase"*, *"my tone is drier"*, *"never mention X"*, or *"use `#0F766E` for my visual cards"*, the assistant updates immediately and stores the rule in your workspace (`ban_phrase`, `allow_jargon`, `block_topic`, `voice_rule`, `visual_hue`).
2. **Real-world outcomes (`python run.py learn --kind outcome`)**: when you casually mention *"that carousel brought 2 DMs"*, Ombra logs the signal so next week's format mix adapts automatically.
3. **End-of-session evolution (`python run.py evolve`)**: after a batch of posts or weekly planning, Ombra inspects repeated edit patterns and your updated `memoria/huella.json`, proposing at most 2 to 3 concrete micro-adjustments you can approve with a simple "yes" (`python run.py evolve --apply`).

See also the practical playbook on LinkedIn formats (text, `4:5` image, zero-slop visual data cards, PDF carousel, and short native video) plus native human-in-the-loop scheduling in [docs/FORMATOS-Y-PROGRAMACION.md](docs/FORMATOS-Y-PROGRAMACION.md).

---

## 12 Modular Skills

Located in `skills/`, designed to work alongside the deterministic CLI:

| # | Skill | Purpose |
| :---: | :--- | :--- |
| 01 | `ombra-iniciar` | Diagnostic onboarding (Composio or offline), goal, pace, and `ombra-workspace/` init |
| 02 | `ombra-post` | 3 hooks (<210 chars), proof-anchored draft + mandatory animated piece, `lint-post`, and `build-ui` |
| 03 | `ombra-comentar` | 3 to 5 daily comments (6 plays, Echo check, <=40% questions) and Comment Cockpit |
| 04 | `ombra-bandeja` | Post replies, DM triage (`triage-dms`), and ethical 1-to-1 follow-ups |
| 05 | `ombra-perfil` | 100-point rubric (`score-profile` / `sync-composio`) and ES/EN profile rewrite |
| 06 | `ombra-semana` | Weekly calendar by speed mode + "1 idea -> 3 formats" |
| 07 | `ombra-carrusel` | Visual scripts and zero-dependency `1080x1350` PDF carousels (`build-carousel`) |
| 08 | `ombra-video` | Short native video (`30-60 s`) or screen demo script + linted caption (`lint-post`) |
| 09 | `ombra-reciclar` | Extracts code-verified verbatim quotes from notes or `.srt`/`.vtt` (`chunk-transcript`) |
| 10 | `ombra-auditoria` | LinkedIn CSV/JSON export analysis (`analyze-export`) for Repeat / Drop / Test decisions |
| 11 | `ombra-seo` | Owned-media mirror with `TechArticle` JSON-LD and `llms.txt` (`build-seo`) |
| 12 | `ombra-visual` | Zero Static Posts: 4 measured-motion archetypes (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`), `4.2s @ 30fps`, 1-click `.webm`/`.mp4` export, and 58 validations `V01..V58` (`build-visual`) |

---

## Deterministic CLI Reference

All commands run locally using only the Python standard library (`python run.py <command>`).

> Note: if you install the package with `pip install -e .`, `ombra <command>` is equivalent to `python run.py <command>`.

| Command | Description |
| :--- | :--- |
| `--version` | Prints the installed `linkedin-ombra` version |
| `init --interactive` | Interactive wizard to create `ombra-workspace/ombra.json` |
| `init --preset <path.json>` | Initializes the workspace from an inspectable JSON preset |
| `sync-composio` | Audits your live profile via Composio OAuth (read-only) and injects fixes into `ROADMAP.md` |
| `roadmap` | Generates or updates your 30/60/90-day plan for your objective and speed |
| `lint-post <file.md>` | Audits a draft against 6 deterministic anti-slop signals, hook length, and `[FALTA_EVIDENCIA]` |
| `lint-comments --build-cockpit` | Validates your daily comment batch and rebuilds the HTML Comment Cockpit |
| `validate-outreach <file.json>` | Validates 1-to-1 outreach drafts against anti-spam and ethical tone checks |
| `score-profile` | Scores your LinkedIn profile against the 100-point SEO rubric |
| `build-visual <cards.json>` | Compiles the 4 measured-motion archetypes (`4.2s @ 30fps`, 1-click `.webm`/`.mp4` export, static SVG, and vector PDF 1.4 `1:1`/`4:5`/`9:16`) with **58 deterministic validations (`V01..V58`)** |
| `build-carousel <script.json>` | Compiles a native 4:5 PDF carousel with zero external dependencies |
| `build-ui` | Builds the single-file Visual HTML Studio + Comment Cockpit |
| `build-seo` | Exports owned-media HTML with `TechArticle` JSON-LD and updates `llms.txt` |
| `learn --kind <type> --value "..."` | Records live voice micro-corrections, visual hue (`visual_hue`), blocked topics, or real outcomes (`outcome`) |
| `evolve [--apply]` | Detects repeated edit patterns and proposes targeted micro-adjustments for your shadow |
| `guard-check` | Checks repository hygiene, privacy boundaries, and forbidden patterns |

---

## Zero-Slop Visual System, HTML Studio & Owned-Media SEO

- **Zero Static Posts & 3-Part Visual System (`build-visual` / `docs/visual/README.md`)**: every `ombra-post` or `ombra-semana` draft ships with measured motion using 1 of the 4 archetypes (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`) or a native short video (`ombra-video`). Fixed `4.2s @ 30fps` choreography, single movement `< 2.4s`, `>= 1.5s` stillness (`reposo`), Economist warm ground `#F7F5F0` or night `#000910`, single accent `#0062FD` (max 2 uses, customizable via `python run.py learn --kind visual_hue --value "#HEX"`), zero bounce (`y <= 1`), zero infinite loops, **1-click `.webm`/`.mp4` video export** from the HTML player, and **58 deterministic build validations (`V01..V58`)**.
- **Single-File Visual HTML Studio**: open `Studio-Ombra.html` in any local browser. Includes post previews, 4:5 slide previews, anti-slop audit badges, and the **Comment Cockpit** with one-click copy buttons.
- **Zero-Dependency 4:5 PDF Carousels**: generates clean vector PDF documents ready for LinkedIn upload using only the Python standard library (`zlib` + raw PDF primitives).
- **Owned-Media SEO Mirror**: LinkedIn is rented land. `build-seo` turns your best posts into indexable owned-media assets with `TechArticle` JSON-LD structured data and an `llms.txt` index ready for search engines and AI assistants.

---

## Account Safety

`linkedin-ombra` is built around **95% local prep + 5% human click** (no scraping or session cookies: final click is yours):

- No browser automation (Playwright, Selenium, Puppeteer) against LinkedIn.
- No storage of session cookies (`li_at`), private tokens, or credentials.
- No scraping or automated sending of posts, DMs, or comments.

See [SECURITY.md](SECURITY.md) for the full security policy and responsible disclosure guidelines.

---

## Running Tests

```bash
# macOS / Linux
PYTHONPATH=src python -m unittest discover -s tests -v

# Windows (PowerShell)
$env:PYTHONPATH="src"; python -m unittest discover -s tests -v

# Or with Make
make test
```

---

## License, Notice & Author

Released under the **MIT License** (see [LICENSE](LICENSE) and [NOTICE](NOTICE)).

Created by **Andrés Valero** ([soyandresvalero.com](https://soyandresvalero.com)).

If you want hands-on 1:1 help setting up `linkedin-ombra` for your workflow or designing deterministic AI systems for your team, you can book a session here: [cal.com/soyandresvalero/clase-1a1](https://cal.com/soyandresvalero/clase-1a1).
