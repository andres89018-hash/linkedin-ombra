---
name: ombra-auditoria
description: >
  ES: Ejecuta python run.py analyze-export sobre exports CSV/JSON de LinkedIn para generar decisiones Repetir / Descartar / Probar y evolucionar memoria/aprendizajes.md y huella.json.
  EN: Runs python run.py analyze-export on LinkedIn CSV/JSON exports to output Repeat / Drop / Test decisions and evolve memoria/aprendizajes.md and huella.json.
---

# ombra-auditoria

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Analyze real LinkedIn export data (CSV or JSON) to make evidence-based Repeat / Drop / Test decisions and evolve the user's writing memory.

## Rules

1. **Data over guesswork**: Never invent performance benchmarks or extrapolate metrics that are not present in the export file.
2. **Actionable 3-bucket output**: Every audit must conclude with concrete **Repeat** (double down), **Drop** (stop doing), and **Test** (next controlled experiment) decisions.
3. **Evolve workspace memory**: Update `ombra-workspace/memoria/aprendizajes.md` with verified findings and refresh `ombra-workspace/memoria/huella.json` when top-performing posts reveal clear voice patterns.
4. **Workspace isolation**: Keep all raw LinkedIn exports and audit reports strictly inside `ombra-workspace/exports/` (gitignored).
5. **Zero AI slop**: Zero em-dashes, concise tables and bullet points.

## Step-by-Step Workflow

1. Locate the user's LinkedIn export file (`.csv` or `.json`) in `ombra-workspace/exports/`.
2. Run the export analyzer:
   ```bash
   python run.py analyze-export ombra-workspace/exports/<export-file>
   ```
3. Review the deterministic output: top/bottom posts, format performance, engagement patterns, and anomalies.
4. Synthesize the **Repeat / Drop / Test** decision table (maximum 3 items per bucket so it stays actionable).
5. Append dated learnings to `ombra-workspace/memoria/aprendizajes.md`.
6. If top-performing posts reflect an evolved voice, run `python run.py fingerprint` on the winning posts to update `ombra-workspace/memoria/huella.json`:
   ```bash
   python run.py fingerprint ombra-workspace/borradores/<post-1.md> ombra-workspace/borradores/<post-2.md> --save
   ```
7. Present the audit summary, the Repeat / Drop / Test table, and suggested adjustments for next week's `ombra-semana` plan.

## Completion Checklist

- [ ] `python run.py analyze-export` executed cleanly on the CSV/JSON export.
- [ ] Concrete **Repeat / Drop / Test** decisions delivered.
- [ ] `ombra-workspace/memoria/aprendizajes.md` updated with dated, verified insights.
- [ ] `python run.py fingerprint` run if voice patterns evolved (`huella.json`).
- [ ] Zero fabricated metrics and zero em-dashes.
