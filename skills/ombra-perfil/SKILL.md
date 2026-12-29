---
name: ombra-perfil
description: >
  ES: Ejecuta python run.py score-profile (rúbrica de 100 puntos) y reescribe Headline, URL personalizada, About, Featured y secciones bilingües ES/EN con comparativa antes/después.
  EN: Runs python run.py score-profile (100-point rubric) and rewrites Headline, vanity URL, About, Featured, and bilingual ES/EN profile sections with before/after score comparison.
---

# ombra-perfil

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Audit a LinkedIn profile against the 100-point rubric and rewrite key sections to convert profile visits into the user's primary objective.

## Rules

1. **Score before rewriting**: Always run `python run.py score-profile` on the current profile snapshot first to establish a baseline score.
2. **Objective alignment**: Tailor the Headline, About, and Featured sections to the user's active objective (`clientes_b2b`, `autoridad_tecnica`, `empleo_remoto`, or `capital_y_alianzas`).
3. **La Sombra No Inventa**: Every credential, metric, and achievement in the rewrite must come from the user's real background or `ombra-workspace/memoria/pruebas.md`. Mark missing numbers with `[FALTA_EVIDENCIA: ...]`.
4. **Zero AI slop**: Zero em-dashes, zero buzzword soup ("passionate visionary", "results-driven guru"), clear plain language.
5. **Bilingual support**: Provide clean ES and EN versions when the user operates across Spanish and English markets.

## Step-by-Step Workflow

1. Save the user's current profile data (Headline, vanity URL, About, Featured items, Experience highlights) into `ombra-workspace/perfil/current_profile.json`.
2. Run the baseline audit:
   ```bash
   python run.py score-profile ombra-workspace/perfil/current_profile.json
   ```
3. Analyze the lowest-scoring criteria from the 100-point rubric.
4. Rewrite the core sections:
   - **Headline**: Clear positioning (who you help or what you build + concrete proof or specialty), readable on mobile.
   - **Vanity URL**: Clean `linkedin.com/in/firstname-lastname` recommendation.
   - **About**: Structured in 3 to 4 crisp blocks (problem/focus, verifiable proofs, how you work, clear CTA).
   - **Featured**: 2 to 3 high-signal assets (case study, flagship repo/demo, booking or website link).
   - **Bilingual ES/EN**: Mirror Headline and About cleanly in both languages if requested.
5. Save the rewritten profile to `ombra-workspace/perfil/proposed_profile.json` and re-run `python run.py score-profile`:
   ```bash
   python run.py score-profile ombra-workspace/perfil/proposed_profile.json
   ```
6. Present a concise **Before vs. After** score table and copy-paste blocks for the user to update LinkedIn manually.

## Completion Checklist

- [ ] Baseline `python run.py score-profile` executed on current profile.
- [ ] Headline, vanity URL, About, and Featured rewritten cleanly.
- [ ] Bilingual ES/EN sections provided when applicable.
- [ ] Re-scored proposed profile with `python run.py score-profile` and shown Before vs. After delta.
- [ ] Zero em-dashes, zero buzzwords, and zero invented metrics.
