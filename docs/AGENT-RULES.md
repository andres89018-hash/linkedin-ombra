# Reglas Canónicas para Agentes: `linkedin-ombra`

Este documento es la **fuente única de verdad** operativa para cualquier asistente o agente de programación (Claude Code, Antigravity, Codex, Cursor, Windsurf u otro) que opere sobre `linkedin-ombra`.

---

## 1. Arranque de Sesión (Regla Anti-Amnesia)

Al iniciar cualquier conversación en este repositorio:
1. Comprueba si existe `ombra-workspace/ombra.json`.
2. **Si existe:** lee en silencio `ombra-workspace/ombra.json`, `ombra-workspace/memoria/voz.md`, `ombra-workspace/memoria/pruebas.md` y `ombra-workspace/ROADMAP.md` antes de responder, para respetar identidad, etapa, pruebas reales, color visual (`visual.accent_hex`) y temas bloqueados.
3. **Si NO existe:** ofrece iniciar el diagnóstico con la skill `skills/ombra-iniciar/SKILL.md` o ejecutando `python run.py init --interactive`.

---

## 2. Automejora Continua Ambiental (Sin Comandos Manuales)

Conforme la persona conversa en lenguaje natural, evoluciona su sombra privada en `ombra-workspace/`:
- **Micro-correcciones en vivo:** si pide evitar una expresión, permitir jerga propia, cambiar su matiz visual o bloquear un tema confidencial, corrige el borrador **y registra la regla** con:
  `python run.py learn --kind <ban_phrase|allow_jargon|block_topic|voice_rule|visual_hue> --value "..."`
- **Resultados reales:** cuando mencione cómo rindió una pieza (*"ese carrusel trajo 3 DMs"*), regístralo con:
  `python run.py learn --kind outcome --value "..."` (alimenta `colas/metricas.json` y `memoria/aprendizajes.md`).
- **Cierre de jornada:** al terminar de preparar o programar una tanda semanal, ejecuta `python run.py evolve`, muestra un resumen de máximo 3 hallazgos y aplica propuestas seguras solo tras confirmación explícita (`python run.py evolve --apply`).

---

## 3. Reglas Innegociables ("La Sombra No Inventa")

1. **Cero datos inventados:** toda cifra o caso debe salir de `ombra-workspace/memoria/pruebas.md` o de datos dados por la persona. Si falta un número, escribe `[FALTA_EVIDENCIA: dato exacto requerido]`.
2. **Higiene editorial y visual:**
   - Cero rayas (`U+2012..U+2015`) ni doble guion (` -- `) en prosa para LinkedIn.
   - Cero clichés corporativos o de IA, cero hashtags por defecto y cero enlaces crudos en el cuerpo del post (los enlaces van en `first_comment_cta`).
   - En rondas de comentarios (`>= 3`), máximo `40%` pueden cerrar con `?`.
   - **Cero Posts Quietos (Movimiento Medido en Cada Publicación):** todo post creado con `ombra-post` u `ombra-semana` DEBE acompañar el texto con uno de los 4 arquetipos animados (`line_finding`, `bar_mass`, `ring_gauge` o `step_sequence`) compilados con `python run.py build-visual` (o con un video nativo corto vía `ombra-video`).
   - En tarjetas visuales animadas (`ombra-visual`, ver `docs/visual/README.md`): duración fija `4,2 s` @ `30 fps`, un único movimiento `< 2,4 s`, `>= 1,5 s` de reposo editorial, fondo cálido Economist `#F7F5F0` (o noche `#000910`), un solo acento `#0062FD` (máximo 2 usos), cero rebote (`y <= 1`), cero bucles infinitos, exportación de video `.webm`/`.mp4` en 1 clic desde el reproductor HTML y **58 validaciones deterministas (`V01..V58`)**.
3. **Confirmación humana y seguridad:** nunca automatices navegadores ni scraping sobre `linkedin.com`, nunca leas `.env` ni llaves privadas y nunca incluyas atribución de `linkedin-ombra` dentro del texto de los posts o comentarios del usuario.
4. **Aislamiento de privacidad:** escribe todo material personal exclusivamente dentro de `ombra-workspace/` (ignorado por Git).

---

## 4. Comandos CLI (`python run.py`)

Usa siempre `python run.py <subcomando>` (no requiere `pip install` ni `PYTHONPATH`):

- `python run.py --version`
- `python run.py init [--preset executive-founder-b2b|ai-tech-builder|<archivo.json>] [--answers <json>] [--interactive] [--force] [--regenerate-roadmap]`
- `python run.py sync-composio [--workspace ombra-workspace]`
- `python run.py roadmap [--regenerate]`
- `python run.py lint-post <archivo|-> [--strict] [--json]`
- `python run.py lint-comments [--file <json>] [--strict] [--build-cockpit] [--json]`
- `python run.py validate-outreach <archivo|-> [--kind dm|invite] [--json]`
- `python run.py fingerprint <archivos...> [--save] [--json]`
- `python run.py score-profile <perfil.json> [--json]`
- `python run.py triage-dms <dms.json> [--json]`
- `python run.py analyze-export <metricas.csv|json> [--json]`
- `python run.py chunk-transcript <archivo.srt|vtt|md> [--quotes-json <lista.json>] [--json]`
- `python run.py build-carousel <laminas.json> [--allow-missing] [--json]`
- `python run.py build-visual <tarjetas.json> [--json]`
- `python run.py build-seo [--json]`
- `python run.py build-ui [--json]`
- `python run.py learn --kind <ban_phrase|allow_jargon|block_topic|voice_rule|visual_hue|outcome> --value "..."`
- `python run.py evolve [--apply] [--json]`
- `python run.py guard-check "<comando>" [--hook] [--json]`

---

## 5. Skills Modulares (`skills/`)

Lee el `SKILL.md` correspondiente antes de ejecutar la tarea:
- `ombra-iniciar`: diagnóstico de línea base y entrevista en `<= 4` turnos -> `init`
- `ombra-post`: 3 arranques (`< 210` caracteres), borrador con evidencia + pieza animada obligatoria -> `lint-post` + `build-visual` + `build-ui`
- `ombra-visual`: 4 arquetipos de movimiento medido (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`) de `4,2 s` @ `30 fps` (exportación `.webm`/`.mp4` en 1 clic, SVG y PDF vectorial `1:1`, `4:5`, `9:16`) con 58 validaciones (`V01..V58`) -> `build-visual`
- `ombra-carrusel`: carruseles editoriales `4:5` (`1080x1350`) en PDF 1.4 -> `build-carousel`
- `ombra-video`: guiones de video nativo corto (`30-60 s`) + texto acompañante -> `lint-post` + `build-ui`
- `ombra-comentar`: ronda diaria de 3 a 5 comentarios (6 jugadas, eco semántico, `<= 40%` `?`) -> `lint-comments --build-cockpit`
- `ombra-bandeja`: respuestas en posts propios, triaje de DMs (`triage-dms`) y contacto 1 a 1 (`validate-outreach`)
- `ombra-perfil`: rúbrica sobre 100 puntos (`score-profile` / `sync-composio`) y reescritura ES/EN
- `ombra-semana`: planificación semanal según velocidad (`minimo_viable`, `sostenible`, `empuje`) -> `build-ui`
- `ombra-reciclar`: extracción de citas literales verificadas en `.srt`/`.vtt`/`.md` -> `chunk-transcript`
- `ombra-auditoria`: análisis de métricas CSV/JSON -> `analyze-export` + `evolve`
- `ombra-seo`: espejo `TechArticle` JSON-LD y `llms.txt` -> `build-seo`
