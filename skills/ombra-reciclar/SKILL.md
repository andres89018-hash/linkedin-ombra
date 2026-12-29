---
name: ombra-reciclar
description: >
  ES: Ejecuta python run.py chunk-transcript sobre notas de reuniones, transcripciones de voz o archivos .srt/.vtt para extraer citas textuales verificadas por código y convertirlas en borradores de posts.
  EN: Runs python run.py chunk-transcript on meeting notes, voice transcripts, or .srt/.vtt files to extract code-verified verbatim quotes into post drafts.
---

# ombra-reciclar

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Turn raw meeting notes, voice memos, or `.srt`/`.vtt` transcripts into high-signal LinkedIn post drafts anchored in code-verified verbatim quotes.

## Rules

1. **Code-verified quotes only**: Always run `python run.py chunk-transcript` first to segment the source and extract exact verbatim quotes. Never alter a quote and still present it as verbatim.
2. **Confidentiality filter**: Strip client names, private figures, or blocked topics defined in `ombra-workspace/` before drafting public posts.
3. **La Sombra No Inventa**: If a transcript mentions an unverified stat or rough estimate, mark `[FALTA_EVIDENCIA: ...]` so the user confirms before publishing.
4. **Zero AI slop**: Preserve the user's natural spoken cadence while removing verbal fillers ("um", "este", "o sea"), with zero em-dashes, zero clichés, zero hashtags by default, and zero links in post body.
5. **Validate every draft**: Run `python run.py lint-post` on any generated post draft.

## Step-by-Step Workflow

1. Place or locate the source file (`.txt`, `.md`, `.srt`, or `.vtt`) inside `ombra-workspace/fuentes/`.
2. Run the transcript chunker CLI:
   ```bash
   python run.py chunk-transcript ombra-workspace/fuentes/<source-file>
   ```
3. Review the extracted verbatim chunks and select the 1 to 3 strongest insights (concrete lessons, sharp opinions, or real problem-solving moments).
4. Draft LinkedIn post(s) in `ombra-workspace/borradores/` anchored in those verified quotes, with <210 char hooks and `first_comment_cta` for any links.
5. Validate each draft:
   ```bash
   python run.py lint-post ombra-workspace/borradores/<post-file>
   ```
6. Optionally rebuild `Studio-Ombra.html` with `python run.py build-ui`.
7. Present the extracted verbatim quotes alongside the linted draft(s) and any `[FALTA_EVIDENCIA: ...]` flags.

## Completion Checklist

- [ ] `python run.py chunk-transcript` executed on the source `.txt`, `.md`, `.srt`, or `.vtt` file.
- [ ] Confidential or blocked topics scrubbed cleanly.
- [ ] Post draft(s) anchored in code-verified verbatim quotes.
- [ ] `python run.py lint-post` passed with zero errors.
- [ ] Zero em-dashes and zero fabricated numbers.
