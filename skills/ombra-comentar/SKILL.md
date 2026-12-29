---
name: ombra-comentar
description: >
  ES: Prepara lotes diarios de 3 a 5 comentarios de alto valor usando las 6 jugadas, aplicando Echo check y máximo 40% preguntas vía python run.py lint-comments --build-cockpit.
  EN: Prepares daily batches of 3 to 5 high-value comments using the 6 plays, enforcing Echo check and max 40% questions via python run.py lint-comments --build-cockpit.
---

# ombra-comentar

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Prepare a daily batch of 3 to 5 high-value LinkedIn comments that build real relationships without sounding automated or sycophantic.

## Rules

1. **Batch size**: Prepare 3 to 5 comments per daily session (matched to the user's active speed mode).
2. **Use the 6 plays** (rotate across the batch so comments never feel repetitive):
   - `experiencia_directa`: Share a concise firsthand lesson related to the author's point.
   - `matiz_tecnico`: Add a practical technical or operational nuance the post did not cover.
   - `dato_o_caso`: Contribute a concrete, verifiable example or data point from `memoria/pruebas.md`.
   - `pregunta_especifica`: Ask one sharp, specific question that advances the conversation.
   - `traduccion_a_terreno`: Translate an abstract concept from the post into a concrete day-to-day scenario.
   - `reconocimiento_puntual`: Highlight one specific line or decision in the post and explain why it matters.
3. **Echo check**: Never parrot or summarize the author's post back to them. Add net-new signal.
4. **Max 40% questions**: Across the batch, at most 40% of comments may end with or hinge on a question (`?`). For example, in a 5-comment batch, maximum 2 comments may contain questions; in a 3-comment batch, maximum 1.
5. **Zero AI slop**: Zero em-dashes, zero generic praise ("Great post!", "Thanks for sharing!"), zero unsolicited links.
6. **95% / 5% split**: Build the HTML Comment Cockpit so the user can review, copy, and post manually inside LinkedIn.

## Step-by-Step Workflow

1. Collect the 3 to 5 target posts (text snippets, author names, and optional post URLs) provided by the user.
2. Assign a distinct play from the 6 plays to each comment, ensuring no more than 40% of the batch uses questions.
3. Draft each comment in the user's voice, passing the Echo check and anchoring any personal claim in `ombra-workspace/memoria/pruebas.md` (or flagging `[FALTA_EVIDENCIA: ...]`).
4. Save the batch JSON/Markdown file inside `ombra-workspace/comentarios/`.
5. Validate the batch and rebuild the Comment Cockpit:
   ```bash
   python run.py lint-comments --file ombra-workspace/comentarios/<batch-file> --build-cockpit
   ```
6. Fix any lint failures (Echo check violation, >40% question ratio, em-dashes, clichés) and re-run until clean.
7. Present the validated batch and the local path to the updated HTML Comment Cockpit.

## Completion Checklist

- [ ] 3 to 5 comments drafted with explicit play labels from the 6 plays.
- [ ] Every comment passes the Echo check (adds net-new value, does not paraphrase the post).
- [ ] Question ratio across the batch is <= 40%.
- [ ] Zero em-dashes, zero generic praise clichés, zero fabricated claims.
- [ ] `python run.py lint-comments --build-cockpit` passed and rebuilt the Comment Cockpit HTML.
