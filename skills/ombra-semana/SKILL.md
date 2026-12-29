---
name: ombra-semana
description: >
  ES: Planifica el calendario semanal según la velocidad anti-burnout activa (minimo_viable, sostenible, empuje), rota pilares, aplica "1 idea -> 3 formatos" y actualiza Studio-Ombra.html.
  EN: Plans the weekly calendar according to the active anti-burnout speed (minimo_viable, sostenible, empuje), rotates pillars, applies "1 idea -> 3 formatos", and updates Studio-Ombra.html.
---

# ombra-semana

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Plan a sustainable weekly LinkedIn calendar aligned with the user's anti-burnout speed mode, pillar rotation, and `"1 idea -> 3 formatos"` repurposing.

## Rules

1. **Respect active anti-burnout speed**:
   - `minimo_viable` (60 min/week): 1 high-signal post + 2 light commenting sessions.
   - `sostenible` (2 h/week): 2 to 3 posts (or 2 posts + 1 carousel) + 3 commenting sessions.
   - `empuje` (3.5 h/week): 3 to 4 posts/carousels + 5 commenting sessions + 1 inbox/DM block.
2. **Rotate content pillars**: Never schedule consecutive posts on the exact same angle. Balance across the user's defined pillars (for example: technical breakdown, real proof/case study, contrarian lesson, build-in-public).
3. **Apply `"1 idea -> 3 formatos"`**: Take 1 core verified insight from the user's week and map it into 3 complementary formats (for example: a short text post, a vertical carousel, and a deep-dive comment or SEO article).
4. **La Sombra No Inventa**: Anchor every planned slot in real projects, proofs from `ombra-workspace/memoria/pruebas.md`, or real events from the user's week. Flag missing proof with `[FALTA_EVIDENCIA: ...]`.
5. **Zero AI slop**: Zero em-dashes, zero filler topics.

## Step-by-Step Workflow

1. Read `ombra-workspace/ROADMAP.md`, active speed configuration, `ombra-workspace/memoria/pruebas.md`, and `ombra-workspace/memoria/aprendizajes.md` (if present).
2. Ask the user for 1 to 2 real things that happened this week (a technical decision, a client lesson, a shipped feature, or a question they answered).
3. Map the weekly schedule according to the active speed (`minimo_viable`, `sostenible`, or `empuje`), rotating pillars and applying `"1 idea -> 3 formatos"`.
4. Save the weekly plan in `ombra-workspace/calendario/` (UTF-8) and optionally refresh `ROADMAP.md` if the user changed speed or objective:
   ```bash
   python run.py roadmap
   ```
5. Rebuild `Studio-Ombra.html` so the weekly calendar is visible in the local browser studio:
   ```bash
   python run.py build-ui
   ```
6. Present the week's schedule with exact time blocks, pillar labels, and next skill to run (`ombra-post`, `ombra-carrusel`, or `ombra-comentar`).

## Completion Checklist

- [ ] Weekly volume strictly matches active speed (`minimo_viable`, `sostenible`, or `empuje`).
- [ ] Pillars rotated cleanly with no repetitive back-to-back topics.
- [ ] `"1 idea -> 3 formatos"` applied to at least one real weekly insight.
- [ ] `python run.py build-ui` executed to update `Studio-Ombra.html`.
- [ ] Zero em-dashes and zero fabricated stories.
