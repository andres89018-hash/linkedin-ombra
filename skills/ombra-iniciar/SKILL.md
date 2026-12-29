---
name: ombra-iniciar
description: >
  ES: Entrevista diagnóstica conversacional en máximo 4 turnos para auditar línea base (Composio OAuth u offline), inicializar ombra-workspace/, generar ROADMAP.md 30/60/90, primer post demo y Studio/Cockpit HTML.
  EN: 4-turn max diagnostic onboarding interview to audit baseline (Composio OAuth or offline), initialize ombra-workspace/, generate the 30/60/90 ROADMAP.md, first demo post, and HTML Studio/Cockpit.
---

# ombra-iniciar

Initialize a user's private `ombra-workspace/` through a crisp, low-friction diagnostic interview (maximum 4 conversational turns) and run `python run.py init`.

## Rules

1. **Maximum 4 turns**: Complete the interview in 4 user-facing messages or fewer.
2. **Maximum 3 questions per turn**: Never overwhelm the user with a long questionnaire. Include a smart default recommendation on every question so the user can reply with "ok" or adjust quickly.
3. **Checkpoint after every turn**: After each turn, save or update `ombra-workspace/brief.md` with the answers collected so far so progress survives if the chat closes.
4. **La Sombra No Inventa**: Capture real, verifiable proofs and stories. If the user does not have a number on hand, record `[FALTA_EVIDENCIA: ...]` instead of guessing.
5. **Zero AI slop**: Do not use em-dashes or corporate filler in interview summaries, generated answers, or the demo post. Never insert Ombra attribution into a user's LinkedIn posts.
6. **Workspace isolation**: Save `brief.md`, `answers.json`, and all generated outputs inside `ombra-workspace/` only.

## 4-Turn Diagnostic Interview Structure

### Turn 1: Baseline Diagnostic and Identity
Start with a real **Baseline Diagnostic** so the roadmap reflects the user's actual starting point. Ask up to 3 questions:
1. How do you want to run your baseline profile audit?
   - **Path A (Recommended with Claude Code / CLI)**: Connect LinkedIn via official Composio OAuth (see `docs/CONECTAR-COMPOSIO.md`) and run `python run.py sync-composio` for an automatic read-only real-profile audit (no scraping or session cookies).
   - **Path B (Zero setup / offline)**: Paste your current LinkedIn headline, About section, and rough follower/posting state so we can run `python run.py score-profile`.
2. Who are you (`full_name`, `role_or_business`, location/market) and what concrete problem do you solve?
3. What language(s) do you publish in? (Recommendation: `es`, `en`, or `bilingual`).

After Turn 1:
- Classify `starting_stage` based on their actual starting point:
  - `perfil_base`: profile incomplete, low clarity, or rarely posting.
  - `traccion_contenido`: clear profile and occasional posting, needs consistent reach and authority.
  - `conversion_dm`: active audience and engagement, needs structured pipeline and DM conversion.
- Save checkpoint to `ombra-workspace/brief.md`.

### Turn 2: Objective, Audience, and Pain Point
Ask up to 3 questions:
1. What is your #1 LinkedIn objective right now? Choose one:
   - `clientes_b2b` (B2B pipeline and qualified meetings)
   - `autoridad_tecnica` (technical credibility and engineering/product leadership)
   - `empleo_remoto` (international or remote roles)
   - `capital_y_alianzas` (investors, partners, strategic distribution)
2. Who is your primary target audience (`audience`: roles, industries, company stage)?
3. What is the main misconception or pain point (`pain_point`) your audience faces today?

After Turn 2: update `ombra-workspace/brief.md`.

### Turn 3: Preset, Weekly Speed, and 3 Verifiable Proofs
Ask up to 3 questions:
1. Which preset fits your voice best? Recommend one based on Turns 1-2:
   - `executive-founder-b2b`
   - `ai-tech-builder`
2. What weekly anti-burnout speed (`speed`) can you sustain consistently?
   - `minimo_viable` (60 min/week)
   - `sostenible` (2 h/week, recommended default)
   - `empuje` (3.5 h/week)
3. Share 3 verifiable proofs or real stories (`proofs`: projects shipped, metrics achieved, lessons from failures, or client outcomes).

After Turn 3: update `ombra-workspace/brief.md`.

### Turn 4: Voices, Blocked Topics, and Links
Ask up to 3 questions:
1. Which voice(s) (`voices`) will you operate? (Recommendation: personal profile only, or personal + company page).
2. Are there confidential, NDA, or blocked topics (`blocked_topics`) that must never appear in drafts?
3. What are your `website_url` and `booking_url` (or portfolio link) for `first_comment_cta`? (Never placed in the post body).

After Turn 4: update `ombra-workspace/brief.md`.

## Step-by-Step Workflow

1. Conduct Turns 1 to 4 conversationally (combining or skipping turns if the user already provided the answers upfront), updating `ombra-workspace/brief.md` after every turn.
2. If the user chose Path A, run `python run.py sync-composio` and capture the resulting `profile_snapshot`. If Path B, run `python run.py score-profile` on their pasted headline/About and capture `profile_snapshot`.
3. Write the structured onboarding payload to `ombra-workspace/answers.json` (UTF-8) including:
   - `full_name`
   - `role_or_business`
   - `objective`
   - `starting_stage` (`perfil_base` | `traccion_contenido` | `conversion_dm`)
   - `audience`
   - `pain_point`
   - `speed`
   - `proofs` (list of 3 real stories/metrics)
   - `voices`
   - `blocked_topics`
   - `website_url`
   - `booking_url`
   - `profile_snapshot` (when available from Path A or Path B)
4. Run the initializer CLI:
   ```bash
   python run.py init --answers ombra-workspace/answers.json
   ```
5. If the user shared past writing samples, optionally run `python run.py fingerprint` to initialize `ombra-workspace/memoria/huella.json`.
6. Present the user with:
   - Their baseline diagnostic score and `starting_stage`.
   - Summary of their personalized 30/60/90-day `ombra-workspace/ROADMAP.md`.
   - Their first proof-anchored demo post (linted and ready for review).
   - Local paths to open `Studio-Ombra.html` and the Comment Cockpit in their browser.
   - Next recommended skill (`ombra-perfil` or `ombra-semana`).

## Completion Checklist

- [ ] Interview completed in <= 4 turns with <= 3 questions per turn.
- [ ] `ombra-workspace/brief.md` updated after every turn.
- [ ] Baseline diagnostic executed (Path A `sync-composio` or Path B `score-profile`) and `starting_stage` classified.
- [ ] `ombra-workspace/answers.json` written with all required fields and `profile_snapshot` when available.
- [ ] `python run.py init --answers ombra-workspace/answers.json` executed cleanly without errors.
- [ ] Optional fingerprint saved to `ombra-workspace/memoria/huella.json`.
- [ ] `ROADMAP.md`, demo post, and `Studio-Ombra.html` presented clearly to the user.
- [ ] Zero fabricated metrics and zero em-dashes in generated copy.
