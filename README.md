<p align="center">
  <img src="assets/hero-ombra.svg" alt="linkedin-ombra: Tu sombra profesional en LinkedIn" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+" />
  <img src="https://img.shields.io/badge/Dependencies-0%20External-2DD4BF?style=flat-square&logo=python&logoColor=white" alt="0 External Dependencies" />
  <img src="https://img.shields.io/badge/License-MIT-A78BFA?style=flat-square" alt="MIT License" />
  <img src="https://img.shields.io/badge/AI%20Assistants-Claude%20Code%20%7C%20Antigravity%20%7C%20Codex%20%7C%20Cursor-1E293B?style=flat-square" alt="Compatible with Claude Code, Antigravity, Codex, Cursor" />
  <a href="README.en.md"><img src="https://img.shields.io/badge/Docs-English%20README-0F172A?style=flat-square" alt="English README" /></a>
</p>

---

## Por qué Ombra (La sombra no inventa)

En italiano, ***ombra*** significa **sombra**. Una sombra no fabrica nada falso: proyecta la forma exacta de quien ya eres.

Si tienes trabajo real, criterio técnico o experiencia operativa, **`linkedin-ombra`** convierte esa sustancia en presencia constante en LinkedIn con:

- **Ruta 30/60/90 orientada a objetivos**: nada de publicar "por publicar". Cada semana responde a una meta concreta (`clientes_b2b`, `autoridad_tecnica`, `empleo_remoto` o `capital_y_alianzas`).
- **6 señales deterministas anti-slop**: guardia en Python puro que detecta clichés de IA, frases vacías, exceso de adornos y ganchos débiles antes de que salgan de tu computadora.
- **`[FALTA_EVIDENCIA]` ante cifras sin respaldo**: si un borrador afirma un dato sin respaldo en tu memoria de pruebas, el sistema lo marca como `[FALTA_EVIDENCIA: ...]` en lugar de inventar porcentajes.
- **Sin scraping ni cookies: el clic final es tuyo**: **95% preparación determinista local + 5% clic humano**. Nunca pide cookies, nunca automatiza el navegador, nunca toca tu sesión de LinkedIn.
- **Cero Posts Quietos (Movimiento Medido en Cada Publicación) + Studio HTML**: cada post creado con `ombra-post` u `ombra-semana` se acompaña con uno de los **4 arquetipos animados** (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`) de `4,2 s @ 30 fps` (un único movimiento `< 2,4 s`, `>= 1,5 s` de reposo, fondo Economist `#F7F5F0` o noche `#000910`, acento `#0062FD` máx. 2 usos, cero rebote `y <= 1`, cero bucles infinitos, exportación `.webm`/`.mp4` en 1 clic y **58 validaciones `V01..V58`**) o un video nativo corto, integrado en `Studio-Ombra.html` y el Comment Cockpit.

---

## Arquitectura Pública vs. Workspace Privado

`linkedin-ombra` separa estrictamente el **motor público** de **tu información privada** para que puedas clonar, mejorar o compartir este repositorio con cualquier colega o cliente sin exponer tus notas ni tu voz:

```text
linkedin-ombra/                 <-- REPO PÚBLICO (compartible, versionado en Git)
├── run.py                      <-- Lanzador directo sin fricción
├── src/ombra/                  <-- Motor determinista en Python puro (0 deps)
├── skills/                     <-- 12 skills modulares para asistentes de IA
├── presets/                    <-- Ejemplos genéricos inspeccionables (.json)
├── docs/                       <-- Guías operativas (Formatos, Programación, Composio OAuth)
├── assets/                     <-- Diagramas SVG
└── ombra-workspace/            <-- TU ESPACIO PRIVADO (ignorado en .gitignore)
    ├── ombra.json              <-- Tu perfil, huella de voz, matiz visual y meta 30/60/90
    ├── ROADMAP.md              <-- Tu ruta personalizada 30/60/90
    ├── memoria/                <-- Tu voz, pruebas verificables y huella.json
    ├── drafts/                 <-- Tus borradores auditados
    ├── studio/                 <-- Tu Studio HTML, tarjetas visuales, PDFs y Cockpit
    └── seo/                    <-- Tus espejos JSON-LD y llms.txt
```

Cada persona que clona el repositorio construye su propia sombra dentro de `ombra-workspace/`.

---

## Inicio Rápido

> **¿No eres técnico? Empieza en 1 minuto**
>
> 1. Descarga o clona esta carpeta y ábrela en **Claude Code**, **Cursor**, **Codex** o **Antigravity**.
> 2. Escribe exactamente: **`"Hazme el diagnóstico Ombra"`**.
> 3. El asistente te guía en máximo 4 turnos, audita tu punto de partida, crea tu `ombra-workspace/` y genera tu `ROADMAP.md` 30/60/90 + tu primer post demo.

Requisitos: **Python 3.10 o superior**. Cero paquetes externos.

```bash
git clone https://github.com/andres89018-hash/linkedin-ombra.git
cd linkedin-ombra
```

### Camino A: Asistente de IA Conversacional (Claude Code, Antigravity, Cursor, Codex)

1. Abre la carpeta `linkedin-ombra` en tu asistente favorito.
2. Escribe: **`"Hazme el diagnóstico Ombra"`** (activa `skills/ombra-iniciar/SKILL.md`).
3. En cada nueva conversación, las reglas anti-amnesia (`CLAUDE.md`, `AGENTS.md`, `.cursor/rules/ombra.mdc`) cargan automáticamente tu `ombra-workspace/` para recordar tu voz, pruebas y temas bloqueados.

### Camino B: Terminal CLI Directa (sin configurar `PYTHONPATH`)

```bash
# Modo interactivo paso a paso (crea ombra-workspace/ombra.json)
python run.py init --interactive

# O arranca desde un preset inspeccionable
python run.py init --preset presets/executive-founder-b2b.json
# También disponible: presets/ai-tech-builder.json
```

---

## Auditoría oficial con Composio OAuth (opcional)

Si quieres que tu agente audite tu perfil real de LinkedIn **sin scraping ni cookies** (solo lectura vía `LINKEDIN_GET_MY_INFO`, el clic final es tuyo):

1. Sigue la guía paso a paso en [docs/CONECTAR-COMPOSIO.md](docs/CONECTAR-COMPOSIO.md).
2. Ejecuta:

```bash
python run.py sync-composio
```

El comando descarga tu línea base real, calcula tu puntaje SEO sobre 100 puntos e inyecta correcciones concretas en `ombra-workspace/ROADMAP.md`. Si prefieres trabajar 100% offline, Ombra funciona igual pegando tu titular/Acerca de (`python run.py score-profile`) o importando tu CSV de LinkedIn (`python run.py analyze-export`).

---

## Flujo de 5 Etapas

<p align="center">
  <img src="assets/arquitectura-ombra.svg" alt="Pipeline determinista de 5 etapas de linkedin-ombra" width="100%" />
</p>

---

## 4 Objetivos de LinkedIn

| Objetivo | Enfoque Estratégico | Señal Norte (90 días) |
| :--- | :--- | :--- |
| `clientes_b2b` | Casos reales anonimizados, diagnóstico de cuellos de botella y frameworks accionables | Conversaciones calificadas por DM con decisores B2B |
| `autoridad_tecnica` | Arquitectura, benchmarks, postmortems, código limpio y decisiones con tradeoffs | Descargas open-source, invitaciones técnicas y consultas de alto nivel |
| `empleo_remoto` | Prueba pública de trabajo, desgloses de problemas resueltos y criterio de equipo | Entrevistas entrantes con hiring managers y equipos remotos |
| `capital_y_alianzas` | Tesis de mercado, tracción verificable, aprendizaje de ejecución y distribución | Reuniones con aliados estratégicos, operadores e inversionistas |

---

## 3 Velocidades Anti-Burnout

| Velocidad | Ritmo Semanal | Comentarios / Día | Ideal Para |
| :--- | :--- | :--- | :--- |
| `minimo_viable` | 60 min / semana | 3 comentarios | Semanas de alta carga operativa sin perder continuidad |
| `sostenible` | 2 h / semana | 5 comentarios | Crecimiento compuesto constante durante 90 días (recomendado) |
| `empuje` | 3.5 h / semana | 5+ comentarios | Ventanas de lanzamiento, búsqueda activa o campaña puntual |

---

## Automejora Continua Automática (Tu sombra evoluciona sola)

No necesitas mantener prompts a mano ni recordar comandos especiales. Mientras conversas en lenguaje natural con tu asistente, tu sombra privada (`ombra-workspace/`) se refina sola:

1. **Micro-correcciones en vivo (`python run.py learn`)**: si dices *"no uses esa palabra"*, *"yo hablo más seco"*, *"nunca menciones X"* o *"prefiero mis tarjetas en `#0F766E`"*, el asistente corrige al instante y guarda la regla en tu workspace (`ban_phrase`, `allow_jargon`, `block_topic`, `voice_rule`, `visual_hue`).
2. **Resultados reales (`python run.py learn --kind outcome`)**: cuando comentas al pasar *"ese carrusel trajo 2 DMs"*, Ombra registra la señal para adaptar el mix de formatos de la semana siguiente.
3. **Cierre de jornada automático (`python run.py evolve`)**: al terminar un lote de posts o una planificación semanal, analiza tus ediciones repetidas y tu `memoria/huella.json` para proponerte máximo 2 o 3 micro-ajustes concretos que aplicas con un simple "sí" (`python run.py evolve --apply`).

Consulta también la guía práctica de formatos (texto, imagen `4:5`, tarjetas visuales cero-slop, carrusel PDF y video corto) y programación segura en [docs/FORMATOS-Y-PROGRAMACION.md](docs/FORMATOS-Y-PROGRAMACION.md).

---

## 12 Skills Modulares

Ubicados en `skills/`, pensados para trabajar junto al CLI determinista:

| # | Skill | Propósito |
| :---: | :--- | :--- |
| 01 | `ombra-iniciar` | Entrevista diagnóstica (Composio u offline), meta, ritmo e inicialización de `ombra-workspace/` |
| 02 | `ombra-post` | 3 ganchos (<210 chars), borrador anclado a pruebas + pieza animada obligatoria, `lint-post` y `build-ui` |
| 03 | `ombra-comentar` | 3 a 5 comentarios diarios (6 jugadas, chequeo Echo, <=40% preguntas) y Comment Cockpit |
| 04 | `ombra-bandeja` | Respuestas a comentarios, triaje de DMs (`triage-dms`) y seguimientos 1 a 1 |
| 05 | `ombra-perfil` | Rúbrica de 100 puntos (`score-profile` / `sync-composio`) y reescritura ES/EN |
| 06 | `ombra-semana` | Calendario semanal por velocidad + "1 idea -> 3 formatos" |
| 07 | `ombra-carrusel` | Guiones visuales y PDF vertical `1080x1350` sin dependencias (`build-carousel`) |
| 08 | `ombra-video` | Guion de video nativo corto (`30-60 s`) o demo de pantalla + caption validado (`lint-post`) |
| 09 | `ombra-reciclar` | Extrae citas literales verificadas desde notas o `.srt`/`.vtt` (`chunk-transcript`) |
| 10 | `ombra-auditoria` | Análisis de exports CSV/JSON de LinkedIn (`analyze-export`) para Repetir / Cortar / Probar |
| 11 | `ombra-seo` | Espejo en medios propios con `TechArticle` JSON-LD y `llms.txt` (`build-seo`) |
| 12 | `ombra-visual` | Cero Posts Quietos: 4 arquetipos animados (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`), `4,2 s @ 30 fps`, exportación `.webm`/`.mp4` en 1 clic y 58 validaciones `V01..V58` (`build-visual`) |

---

## Referencia Rápida de CLI Determinista

Todos los comandos corren en local con Python estándar (`python run.py <comando>`).

> Nota: si instalas el paquete con `pip install -e .`, `ombra <comando>` es equivalente a `python run.py <comando>`.

| Comando | Descripción |
| :--- | :--- |
| `--version` | Muestra la versión instalada de `linkedin-ombra` |
| `init --interactive` | Asistente interactivo para crear `ombra-workspace/ombra.json` |
| `init --preset <ruta.json>` | Inicializa el workspace a partir de un preset inspeccionable |
| `sync-composio` | Audita tu perfil real vía Composio OAuth (solo lectura) e inyecta mejoras en `ROADMAP.md` |
| `roadmap` | Genera o actualiza tu plan 30/60/90 según objetivo y velocidad |
| `lint-post <archivo.md>` | Audita un borrador contra 6 señales anti-slop, ganchos y `[FALTA_EVIDENCIA]` |
| `lint-comments --build-cockpit` | Valida tu lote diario de comentarios y reconstruye el Comment Cockpit HTML |
| `validate-outreach <archivo.json>` | Valida borradores de mensajes 1 a 1 contra reglas anti-spam y tono ético |
| `score-profile` | Evalúa tu perfil de LinkedIn sobre la rúbrica SEO de 100 puntos |
| `build-visual <tarjetas.json>` | Compila los 4 arquetipos de movimiento medido (`4,2 s @ 30 fps`, exportación `.webm`/`.mp4` en 1 clic, SVG y PDF 1.4 `1:1`/`4:5`/`9:16`) con **58 validaciones deterministas (`V01..V58`)** |
| `build-carousel <guion.json>` | Compila un carrusel PDF 4:5 nativo sin dependencias externas |
| `build-ui` | Genera el Studio Visual HTML autónomo + Comment Cockpit |
| `build-seo` | Genera HTML con `TechArticle` JSON-LD y actualiza `llms.txt` |
| `learn --kind <tipo> --value "..."` | Registra micro-correcciones de voz, color visual (`visual_hue`), temas bloqueados o resultados (`outcome`) |
| `evolve [--apply]` | Detecta patrones repetidos de edición y propone micro-ajustes para tu sombra |
| `guard-check` | Verifica higiene del repositorio, privacidad y patrones prohibidos |

---

## Sistema Visual Cero-Slop, Studio HTML y Espejo SEO

- **Cero Posts Quietos y Sistema Visual de 3 Partes (`build-visual` / `docs/visual/README.md`)**: todo post de `ombra-post` u `ombra-semana` se publica con movimiento medido usando 1 de los 4 arquetipos (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`) o un video nativo corto (`ombra-video`). Duración fija `4,2 s @ 30 fps`, un único movimiento `< 2,4 s`, `>= 1,5 s` de reposo editorial, fondo cálido Economist `#F7F5F0` o noche `#000910`, acento único `#0062FD` (máx. 2 usos, personalizable con `python run.py learn --kind visual_hue --value "#HEX"`), cero rebote (`y <= 1`), cero bucles infinitos, **exportación `.webm`/`.mp4` en 1 clic** desde el reproductor HTML y **58 validaciones deterministas (`V01..V58`)**.
- **Studio Visual HTML (un solo archivo)**: abre `Studio-Ombra.html` en cualquier navegador local. Incluye previsualización de posts, vista previa de láminas `4:5`, semáforo de auditoría anti-slop y **Comment Cockpit** con botones de copiado en 1 clic.
- **Carruseles PDF 4:5 sin dependencias**: genera documentos PDF vectoriales listos para subir a LinkedIn usando únicamente la librería estándar de Python (`zlib` + primitivas PDF).
- **Espejo SEO de Medios Propios**: LinkedIn es tierra alquilada. `build-seo` convierte tus piezas clave en activos indexables para tu sitio web con esquema `TechArticle` JSON-LD y un índice `llms.txt` listo para motores de búsqueda y asistentes de IA.

---

## Seguridad de Cuenta

`linkedin-ombra` está diseñado bajo el principio **95% preparación local + 5% clic humano** (sin scraping ni cookies: el clic final es tuyo):

- No utiliza automatización de navegador (Playwright, Selenium, Puppeteer) contra LinkedIn.
- No almacena cookies de sesión (`li_at`), tokens privados ni credenciales.
- No realiza scraping ni envíos automáticos de mensajes o comentarios.

Consulta [SECURITY.md](SECURITY.md) para la política completa de seguridad y reporte responsable.

---

## Ejecutar Pruebas

```bash
# macOS / Linux
PYTHONPATH=src python -m unittest discover -s tests -v

# Windows (PowerShell)
$env:PYTHONPATH="src"; python -m unittest discover -s tests -v

# O con Make
make test
```

---

## Licencia, Aviso y Autor

Distribuido bajo licencia **MIT** (ver [LICENSE](LICENSE) y [NOTICE](NOTICE)).

Creado por **Andrés Valero** ([soyandresvalero.com](https://soyandresvalero.com)).

Si quieres ayuda práctica 1:1 para configurar `linkedin-ombra` sobre tu operación o diseñar sistemas de IA deterministas para tu equipo, puedes agendar una sesión aquí: [cal.com/soyandresvalero/clase-1a1](https://cal.com/soyandresvalero/clase-1a1).
