# Changelog

Todos los cambios relevantes de `linkedin-ombra` se documentan en este archivo siguiendo el formato [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y [Versionado Semántico](https://semver.org/lang/es/).

## [0.10.0] - 2026-12-31

### Añadido
- **Skill `ombra-copywriter-pro` (`skills/ombra-copywriter-pro/SKILL.md`):** entrevista de voz en 2 velocidades (Modo Rápido 8 preguntas / 5 min para principiantes y Modo Completo 24 preguntas / 4 rondas para perfiles senior), atajo por PDF/texto, espejo de voz en 3 líneas desde muestra real, 10 estructuras persuasivas, 2 ganchos alternativos obligatorios, palancas de persuasión (autoridad demostrada, reciprocidad, vulnerabilidad con lección, objeción anticipada, mezcla 4:1), 7 flujos de trabajo (incluyendo mejorar borrador sin cambiar la voz) y el contrato `visual_brief` para conectar directo con Helen (2D) y Marco (3D).
- **Comment Cockpit v2 en `Studio-Ombra.html` (`ui_builders.py`):** filtros operativos (`Todos`, `Solo pendientes`, `Urgentes: Mis posts / DMs`, `Crecimiento en tu nicho`), barra de progreso visual, botón en 1 clic **"Copiar y Abrir LinkedIn ↗"**, contador de caracteres en vivo e indicador de preguntas (`Con ?` / `Cierre seco`).
- **Tarjetas `visual_brief` en el Studio:** muestra el brief estructurado de Acto 1 (Marco 3D) y Acto 2 (Helen 2D) directamente en cada post.

## [0.9.1] - 2026-12-31

### Añadido
- **Agentes Visuales Oficiales Adaptables (`ombra-helen-2d` y `ombra-marco-3d`):** incluidos desde esta versión en `skills/ombra-helen-2d/SKILL.md`, `skills/ombra-marco-3d/SKILL.md` y `docs/AGENTES-VISUALES.md` como las versiones públicas y adaptables de los dos agentes de diseño visual (2D editorial y 3D cinético) que Andrés Valero utiliza en sus propios posts de LinkedIn.

## [0.9.0] - 2026-12-31

### Añadido
- **Benchmark de Referentes por Nicho y Desbloqueo Antikorporativo (`benchmark.py`, `python run.py benchmark-nicho`, skill `ombra-benchmark`):** pensado para quienes sienten que *"LinkedIn es muy profesional"* o no saben por dónde empezar. Toma 1 a 3 nichos y el freno principal del usuario (`muy_profesional`, `no_se_que_decir`, `miedo_vender`, `falta_tiempo`), valida URLs reales de LinkedIn (anti-alucinación), exige diferenciación (`what_works`, `what_not_to_copy`, `your_angle`), puebla automáticamente `memoria/circulo.json` para el Comment Cockpit y genera `memoria/benchmark-nicho.md` con la Semana 1 de baja fricción.
- **Canal abierto de mejoras y críticas de la comunidad:** plantillas de GitHub Issues (`.github/ISSUE_TEMPLATE/mejora-o-idea.yml` y `reportar-error.yml`), `CONTRIBUTING.md` y GitHub Discussions habilitado.

## [0.8.0] - 2026-12-30

### Añadido
- **Motor Living Editorial Motion (`editorial_motion.py` y `python run.py build-editorial`):** generador determinista 100% offline (Python puro, 0 dependencias) de pósters editoriales animados `1080x1350` (`4:5`, `30 fps`, loop continuo de `7,0 s`) con:
  - Cortinas de aurora volumétrica, retícula arquitectónica (`36 px`), viñeta oscura y partículas bokeh en profundidad.
  - Tarjetas de cristal esmerilado con borde especular de `1 px`, haz de luz diagonal periódico y foco de proximidad secuencial (`01 → 02 → 03`).
  - 5 efectos geométricos vivos seleccionables (`radar_mesh`, `orbital_arcs`, `concentric_waves`, `proximity_grid`, `chrono_ring`) y 2 layouts editoriales (`artifact_kpis` y `three_cards`).
  - Paletas predefinidas (`violet`, `teal`, `cobalt`, `amber`) + adaptación automática desde el color de marca (`accent_hex`) del usuario.
  - Compuerta dura que impide compilar placeholders o textos de depuración (`[FALTA_EVIDENCIA]`, `TODO`, `TBD`, `LOREM IPSUM`) dentro de visuales de producción.
  - Reproductor autónomo con `Replay`, `Loop ON/OFF`, exportador de video LinkedIn `.webm` a `30 fps` (`captureStream(30)` + `MediaRecorder`) y descarga directa en PNG `1080x1350`.

### Mejorado
- **Vista en movimiento en vivo dentro de `Studio-Ombra.html` (`ui_builders.py`):** las piezas animadas ahora cargan en modo `?embed=1` borde a borde dentro del marco `4:5` (sin scrollbars ni controles recortados), manteniendo el botón externo para abrir el reproductor y exportar video a 30 fps.

## [0.7.0] - 2026-12-29

### Añadido
- **Regla "Cero Posts Quietos" y 4 Arquetipos de Movimiento Medido (`visual_cards.py`):** soporte completo para `line_finding` (*The Economist* / *Datawrapper*), `bar_mass` (*GitHub Unwrapped*), `ring_gauge` (*Health Ring*) y `step_sequence` (*Apple Music* / *Linear*), con presupuesto de `4,2 s @ 30 fps`, asentamiento `< 2.400 ms`, reposo final `>= 1.500 ms`, curvas `expo-out` y `quint-out` sin rebote (`y <= 1`) y soporte de `prefers-reduced-motion: reduce`.
- **Exportador en 1 clic a video real para LinkedIn (`30 fps`):** grabación directa desde el reproductor Canvas HTML5 (`captureStream(30)` + `MediaRecorder` en `.mp4`/`.webm`) sin dependencias externas ni FFmpeg.
- **58 Validaciones Deterministas de Diseño y Movimiento (`V01..V58` / `P01..P38`):** auditoría automática (`audit_visual_output` y `validate_visual_spec`) que bloquea blanco puro `#FFFFFF` como campo, degradados, glow/sombras, píldoras decorativas, neón (`S > 85%`), leyendas, textos `< 30 px` (`28 px` solo en fuente), bucles infinitos, sobrepasos y falta de reposo.
- **Trilogía documental del sistema visual en `docs/visual/`** (`01-sistema-base.md`, `02-referencias-tarjetas-datos.md`, `03-animacion-y-prohibiciones.md`).

## [0.6.0] - 2026-12-29

### Añadido
- **Sistema Visual Cero-Slop (`visual_cards.py` y `python run.py build-visual`):** generador determinista sin dependencias de tarjetas de datos estáticas (SVG), piezas animadas de 6 segundos a 30 fps (HTML5/SVG) y carruseles vectoriales (PDF 1.4) en formatos `1:1` (`1080x1080`), `4:5` (`1080x1350`) y `9:16` (`1080x1920`), con paleta monocromática adaptativa por usuario validada por contraste WCAG >= 4.5:1 y 12 validaciones duras de compilación.
- **Hook automático `PreToolUse` (`scripts/guard_hook.py` y `guard-check --hook`):** intercepta automáticamente comandos de scraping, lectura de `.env` y escrituras no autorizadas cuando se instala como plugin en Claude Code.
- **Subcomando `validate-outreach`:** valida notas de invitación (<= 300 caracteres, sin enlaces en frío) y mensajes directos (<= 420 caracteres).
- **Bandera `--strict` en `lint-post` y `lint-comments`:** exige veredicto `pasa` para pipelines de CI.
- **Bandera `--version` y script `scripts/sync_version.py`:** fuente única de versión en paquete, CLI y manifiesto.
- **Fuente única de reglas para agentes (`docs/AGENT-RULES.md`)** referenciada desde `CLAUDE.md`, `AGENTS.md` y `.cursor/rules/ombra.mdc`.

### Cambiado
- **Motor Anti-Slop ponderado (`humanizer.py`):** score ponderado sobre las 6 señales canónicas con topes por señal roja, detección morfológica de flexiones (`sinergias`, `potenciando`), detección de los 4 tipos de raya (`U+2012..U+2015`), verificación normalizada de cifras con unidades de negocio/tiempo y separación limpia entre bloques y líneas cortas (`broetry`).
- **Studio 100% offline y accesible (`ui_builders.py`):** eliminadas peticiones externas a Google Fonts, añadido aviso dinámico de borrador editado (`data-original`), pestañas ARIA completas con navegación por flechas, zoom de imágenes accesible por teclado, etiquetas `<label>` en todos los `<textarea>`, regiones `aria-live="polite"`, trampa de foco en lightbox y saneamiento de esquemas URL.
- **Carrusel PDF y Espejo SEO (`carousel_pdf.py`, `seo_mirror.py`):** validación previa de líneas envueltas sin truncado silencioso, vistas previas por slug, metadatos `/Info` en PDF, desambiguación de colisiones de slug y validación de `website_url`.
- **Analítica e internacionalización (`analyzers.py`, `roadmap.py`):** soporte completo de coma decimal española en métricas CSV, preservación exacta de marcas de tiempo SRT/VTT, suma exacta del presupuesto semanal por velocidad y ortografía acentuada uniforme en español.

### Corregido
- URL de clonado en `README.md` y `README.en.md`, carga de archivos `.json` en `--preset`, protección de `ROADMAP.md` ante `init` sin `--force`, códigos de salida diferenciados (`0`/`1`/`2`) en `guard-check` y falsos bloqueos sobre `sync-composio`.

## [0.5.0] - 2026-12-29

### Añadido
- Puntuación parcial honesta para perfiles auditados vía OAuth de solo lectura (`LINKEDIN_GET_MY_INFO`), separando campos evaluados de campos no entregados por la API.

## [0.4.0] - 2026-12-29

### Añadido
- Studio HTML unificado de 3 pestañas (`Posts & Calendario`, `Comment Cockpit`, `Diagnóstico & Ruta 30/60/90`) con persistencia en `localStorage`, simulador de pliegue móvil de 210 caracteres y vista previa multimedia `4:5`.

## [0.3.0] - 2026-12-29

### Añadido
- Bucle de automejora continua (`evolve.py`, subcomandos `learn` y `evolve`), guía `docs/FORMATOS-Y-PROGRAMACION.md`, skill `ombra-video` y lanzador `run.py`.

## [0.2.0] - 2026-12-29

### Añadido
- Adaptador opcional de auditoría vía Composio OAuth (`composio_adapter.py`, `sync-composio`), inyección personalizada sin residuos de presets demo y guía `docs/CONECTAR-COMPOSIO.md`.

## [0.1.0] - 2026-12-29

### Añadido
- Versión inicial del motor determinista en Python estándar (`humanizer`, `fingerprint`, `comment_engine`, `analyzers`, `carousel_pdf`, `seo_mirror`, `security_guard`, `onboarding`, `roadmap`), presets y skills modulares.
