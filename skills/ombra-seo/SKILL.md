---
name: ombra-seo
description: >
  ES: Ejecuta python run.py build-seo para espejar los mejores posts en páginas HTML con JSON-LD TechArticle y generar llms.txt para el sitio web personal del usuario.
  EN: Runs python run.py build-seo to mirror top posts into TechArticle JSON-LD HTML pages and generate llms.txt for the user's personal website.
---

# ombra-seo

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Turn the user's best LinkedIn posts into durable, owned web assets: clean HTML pages with `TechArticle` JSON-LD structured data and a machine-readable `llms.txt` index.

## Rules

1. **Own your distribution**: Mirror only verified, high-signal posts that represent the user's long-term expertise.
2. **La Sombra No Inventa**: Never publish posts that still contain unresolved `[FALTA_EVIDENCIA: ...]` placeholders. Resolve or remove them first.
3. **Structured data accuracy**: Ensure author name, canonical URL, publication date, and headline in `TechArticle` JSON-LD match the user's real website configuration.
4. **Zero AI slop**: Clean semantic HTML, zero em-dashes, zero keyword stuffing.
5. **Workspace isolation**: Generate SEO outputs into `ombra-workspace/seo/` so the user can review and deploy them to their own website repository.

## Step-by-Step Workflow

1. Identify the top posts in `ombra-workspace/borradores/` or `ombra-workspace/publicados/` to mirror.
2. Verify none of the selected posts contain unresolved `[FALTA_EVIDENCIA: ...]` markers or blocked/confidential details.
3. Run the SEO builder CLI:
   ```bash
   python run.py build-seo
   ```
4. Verify the generated artifacts inside `ombra-workspace/seo/`:
   - Individual HTML pages with valid `TechArticle` JSON-LD `<script type="application/ld+json">` blocks.
   - `llms.txt` summarizing the user's expertise, canonical URLs, and key articles for AI search engines.
5. Present the list of generated files and brief instructions for deploying them to the user's personal website.

## Completion Checklist

- [ ] Selected posts verified free of `[FALTA_EVIDENCIA: ...]` and confidential data.
- [ ] `python run.py build-seo` executed cleanly without errors.
- [ ] Generated HTML pages include valid `TechArticle` JSON-LD metadata.
- [ ] `llms.txt` generated and verified.
- [ ] Zero em-dashes and zero fabricated claims.
