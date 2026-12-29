---
name: ombra-post
description: >
  ES: Propone 3 ganchos (<210 caracteres), redacta un borrador anclado en memoria/pruebas.md, valida con python run.py lint-post, mueve enlaces a first_comment_cta y reconstruye Studio-Ombra.html.
  EN: Proposes 3 distinct hooks (<210 chars mobile fold), writes a proof-anchored draft from memoria/pruebas.md, validates with python run.py lint-post, places links in first_comment_cta, and rebuilds Studio-Ombra.html.
---

# ombra-post

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Draft, verify, and lint a high-signal LinkedIn post anchored strictly in real evidence.

## Rules

1. **Mobile fold discipline**: Every proposed hook must stay under `210` characters so the full hook reads cleanly before the LinkedIn "See more" cutoff.
2. **La Sombra No Inventa**: Anchor every claim, number, or case study in `ombra-workspace/memoria/pruebas.md`. If a needed stat or detail is missing, insert `[FALTA_EVIDENCIA: exact data needed]` and ask the user.
3. **Zero AI slop**:
   - `0` em-dashes.
   - `0` clichés or generic engagement-bait openers.
   - `0` hashtags by default (add only if the user explicitly asks).
   - `0` external URLs inside the post body.
4. **Links in first comment**: Any website, repo, article, or booking link goes into `first_comment_cta`.
5. **Voice fidelity**: Respect `ombra-workspace/memoria/huella.json` (if present) and avoid all blocked/confidential topics.
6. **Regla Anti-Aburrimiento (Piel y Tensión)**:
   - **Prohibidos los arranques tibios de anuncio**: nunca abras con `"Hoy terminé..."`, `"Quiero compartir..."`, `"Me complace compartir..."`, `"En este post..."`, `"Hoy les quiero hablar..."` ni `"Over the past year..."`. Abre con un choque, una escena concreta o una confesión directa que frene el scroll.
   - **Prohibidos los ensayos de manual 1-2-3 sin escena real**: no redactes listas abstractas numeradas (`1. ... 2. ... 3. ...`) que suenen a clase corporativa. Cuenta primero el conflicto, el error o el momento real vivido antes de enumerar criterios.
   - **Cero Posts Quietos (Movimiento Medido en Cada Publicación)**: cada post creado con `ombra-post` u `ombra-semana` DEBE ir acompañado de una pieza animada de retención compilada con `python run.py build-visual` usando uno de los 4 arquetipos (`line_finding`, `bar_mass`, `ring_gauge` o `step_sequence`) con duración `4,2 s @ 30 fps`, un único movimiento `< 2,4 s`, `>= 1,5 s` de reposo y exportación `.webm`/`.mp4` en 1 clic (o de un video nativo corto vía `ombra-video`). Vincula `visual_html_path` (o `video_path`) en `colas/posts.json` para que `Studio-Ombra.html` muestre la insignia `Animación activa · Retención` y el botón de exportación directa.
7. **95% / 5% split**: Prepare the final draft and update `Studio-Ombra.html`; the user copies and publishes manually on LinkedIn.

## Step-by-Step Workflow

1. Read `ombra-workspace/memoria/pruebas.md`, `ombra-workspace/memoria/huella.json` (if present), and blocked topics config.
2. Propose **3 distinct hooks** (each <210 characters) using different angles (for example: concrete lesson, contrarian observation backed by data, or build-in-public breakdown).
3. Ask the user to pick a hook (or proceed with the strongest recommendation if they asked for a full draft in one shot).
4. Write the full post draft in `ombra-workspace/borradores/` using short, scannable paragraphs, concrete specifics, and `[FALTA_EVIDENCIA: ...]` for any unverified claim.
5. Place any external URL and soft CTA in the `first_comment_cta` field.
6. Run the post linter:
   ```bash
   python run.py lint-post ombra-workspace/borradores/<post-file>
   ```
7. Fix any lint errors or warnings (fold length, clichés, em-dashes, links in body, hashtags) and re-run `python run.py lint-post` until it passes cleanly.
8. Generate the companion measured-motion visual asset (`line_finding`, `bar_mass`, `ring_gauge`, or `step_sequence`) via `python run.py build-visual <cards.json>` (unless the post is paired with a native short video via `ombra-video`) and attach `visual_html_path` in `ombra-workspace/colas/posts.json`.
9. Rebuild the local Studio UI:
   ```bash
   python run.py build-ui
   ```
10. Deliver the final post, `first_comment_cta`, lint summary, companion animated asset path, and any `[FALTA_EVIDENCIA: ...]` items the user needs to fill before clicking Publish.

## Completion Checklist

- [ ] 3 distinct hooks proposed, each strictly under 210 characters.
- [ ] Every factual claim traced to `memoria/pruebas.md` or flagged with `[FALTA_EVIDENCIA: ...]`.
- [ ] Zero em-dashes, zero clichés, zero hashtags (unless requested), zero links in post body.
- [ ] External links placed in `first_comment_cta`.
- [ ] `python run.py lint-post` passed with zero errors (and no `piel_y_tension` warnings left unresolved).
- [ ] Cero Posts Quietos: companion animated piece generated via `python run.py build-visual` (`line_finding`, `bar_mass`, `ring_gauge`, or `step_sequence`) or native short video attached in `colas/posts.json`.
- [ ] `python run.py build-ui` executed to refresh `Studio-Ombra.html`.
