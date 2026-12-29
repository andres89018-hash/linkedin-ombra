---
name: ombra-carrusel
description: >
  ES: Estructura de 4 a 10 láminas verticales 1080x1350 y genera el PDF y vista previa HTML con python run.py build-carousel.
  EN: Structures 4 to 10 vertical 1080x1350 slides and builds the PDF plus HTML preview via python run.py build-carousel.
---

# ombra-carrusel

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Design and generate a clean, vertical `1080x1350` LinkedIn PDF carousel with an HTML preview using pure Python (`python run.py build-carousel`).

## Rules

1. **Slide count**: Structure strictly between `4` and `10` slides (sweet spot: 6 to 8 slides).
2. **Vertical format**: Target `1080x1350` (4:5 portrait) so each slide fills the LinkedIn mobile feed cleanly.
3. **One idea per slide**: Keep each slide scannable with a crisp headline and short body (max 25 to 40 words per slide). Never cram walls of text.
4. **Clear narrative arc**:
   - Slide 1: High-contrast cover hook (promise + concrete context).
   - Slides 2 to N-1: Step-by-step breakdown, architecture, framework, or real case study.
   - Final slide: Concise takeaway + soft CTA (no spam).
5. **La Sombra No Inventa**: Anchor every metric or example in `ombra-workspace/memoria/pruebas.md` or mark `[FALTA_EVIDENCIA: ...]`.
6. **Zero AI slop**: Zero em-dashes, zero clichés, zero external URLs stuffed into dense copy.

## Step-by-Step Workflow

1. Confirm the topic, target audience, and proof points from `ombra-workspace/memoria/pruebas.md`.
2. Draft the slide deck structure (4 to 10 slides) as JSON/Markdown inside `ombra-workspace/carruseles/<slug>.json`.
3. Build the vertical `1080x1350` PDF and HTML preview:
   ```bash
   python run.py build-carousel ombra-workspace/carruseles/<slug>.json
   ```
4. Inspect the generated output paths (PDF + HTML preview) and verify slide count, text density, and clean formatting.
5. Also draft a short companion LinkedIn post caption (<210 char hook, linted with `python run.py lint-post`) and `first_comment_cta` if the user wants to publish immediately.

## Completion Checklist

- [ ] Slide deck contains 4 to 10 vertical `1080x1350` slides.
- [ ] Every slide has one clear idea and scannable word count.
- [ ] All claims verified against `memoria/pruebas.md` or flagged with `[FALTA_EVIDENCIA: ...]`.
- [ ] `python run.py build-carousel` executed cleanly, generating both PDF and HTML preview.
- [ ] Zero em-dashes and zero clichés.
