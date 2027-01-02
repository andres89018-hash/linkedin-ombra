---
name: linkedin-ombra
description: >
  ES: Sistema editorial y operativo determinista para LinkedIn (12 sub-skills): hoja de ruta 30/60/90, 6 guardias anti-slop, verificacion de cifras contra canon (verify-evidence), Studio HTML 30 fps y Comment Cockpit sin scraping ni cookies.
  EN: Deterministic LinkedIn personal-brand & content engineering skill pack (12 sub-skills): 30/60/90 roadmap, 6 anti-slop guards, canon claim verification (verify-evidence), 30 fps HTML Studio, and Comment Cockpit with zero external dependencies.
---

# linkedin-ombra (Router Principal de Skills)

Este repositorio contiene **12 skills modulares** en `skills/` respaldadas por el motor determinista local `python run.py` (`0` dependencias externas, `MIT`).

## Reglas Duras

1. **95% preparacion determinista local + 5% clic humano:** nunca pidas cookies, nunca hagas scraping ni automatices el navegador sobre LinkedIn.
2. **Cero cifras inventadas:** antes de aprobar cualquier borrador con porcentajes, montos o metricas, ejecuta `python run.py verify-evidence <borrador.md> --canon <carpeta_evidencia> --strict` (o marca `[FALTA_EVIDENCIA: ...]`).
3. **Cero rayas largas ni cliches de IA:** valida siempre los borradores con `python run.py lint-post <borrador.md>`.

## Sub-skills disponibles (`skills/`)

- `skills/ombra-iniciar/SKILL.md`: diagnostico inicial en <= 4 turnos, creacion de `ombra-workspace/` y `ROADMAP.md` 30/60/90.
- `skills/ombra-post/SKILL.md` y `skills/ombra-copywriter-pro/SKILL.md`: redaccion anclada en huella estilometrica + auditoria anti-slop + verificacion de evidencia.
- `skills/ombra-visual/SKILL.md`, `skills/ombra-carrusel/SKILL.md`, `skills/ombra-helen-2d/SKILL.md` y `skills/ombra-marco-3d/SKILL.md`: generacion de tarjetas animadas 30 fps, carruseles PDF 4:5 y Studio HTML.
- `skills/ombra-comentar/SKILL.md` y `skills/ombra-bandeja/SKILL.md`: Comment Cockpit v2 y triage de DMs sin automatizar la cuenta.
- `skills/ombra-auditoria/SKILL.md`, `skills/ombra-benchmark/SKILL.md`, `skills/ombra-perfil/SKILL.md`, `skills/ombra-semana/SKILL.md`, `skills/ombra-reciclar/SKILL.md` y `skills/ombra-seo/SKILL.md`.
