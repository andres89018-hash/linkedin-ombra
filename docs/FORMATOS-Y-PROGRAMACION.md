# Formatos en LinkedIn y Programación Segura

Guía práctica para elegir el formato correcto según el objetivo de cada publicación y programar tu semana **sin scraping ni cookies: el clic final es tuyo**.

---

## Matriz de los 5 Formatos en LinkedIn

No todos los formatos sirven para lo mismo. Elige el formato según el resultado que buscas en esa publicación:

| Formato | Objetivo principal | Especificación técnica | Cuándo usarlo | Herramienta en Ombra |
| --- | --- | --- | --- | --- |
| **1. Solo Texto** | Alcance, debate, historias en 1.ª persona y criterio contrarian | Fold móvil `<=210` caracteres, `0` hashtags por defecto, `0` enlaces en el cuerpo | Cuando quieres abrir conversación, contar una decisión difícil o fijar postura técnica/comercial | `skills/ombra-post/SKILL.md` + `python run.py lint-post` |
| **2. Imagen o Captura Real `4:5`** | Recibos visuales, credibilidad inmediata y prueba real | Vertical `1080x1350` (`4:5`), PNG/JPG limpio sin texto minúsculo | Fotos reales de trabajo, diagramas de arquitectura, capturas de métricas reales o comparativas antes/después | `image_path` en `colas/posts.json` + `python run.py build-ui` |
| **3. Tarjetas Visuales de Datos Cero-Slop** | Datos verificables con alto gusto editorial y retención visual | SVG estático, pieza animada de `6,0 s @ 30 fps` y PDF vectorial 1.4 (`1:1`, `4:5`, `9:16`) con 12 validaciones | Series temporales reales, métricas clave, comparativas limpias e insertos de evidencia | `skills/ombra-visual/SKILL.md` + `python run.py build-visual` |
| **4. Carrusel PDF `4:5`** | Máximo nivel de **guardados** y autoridad estructurada | PDF vertical `1080x1350` (`4:5`), de 4 a 10 láminas | Frameworks paso a paso, checklists accionables, auditorías visuales o desgloses técnicos | `skills/ombra-carrusel/SKILL.md` + `python run.py build-carousel` |
| **5. Video Nativo Corto (`30-60 s`)** | Confianza rápida y demostración real de producto o proceso | Vertical `9:16` o `4:5`, `30-60 s`, subtítulos quemados, estructura `0-3s / 3-45s / 45-60s` | Demos de pantalla, explicaciones directas a cámara o recorridos rápidos de un sistema real | `skills/ombra-video/SKILL.md` + `python run.py lint-post` |

### Detalle rápido por formato

#### 1. Solo Texto
- **Regla del pliegue móvil (`210` caracteres):** las primeras 2 o 3 líneas deben sostenerse solas antes del botón *"ver más"*.
- **Cero links en el cuerpo:** coloca cualquier URL (artículo, calendario, repo, recurso) en `first_comment_cta` y publícalo en el primer minuto.
- **Cero hashtags por defecto:** prioriza lenguaje natural y palabras clave reales dentro del texto.

#### 2. Imagen o Captura Real `4:5` (`1080x1350`)
- Usa recibos visuales reales: un diagrama propio, una captura de terminal/dashboard sin datos sensibles, una foto real de tu equipo o un antes/después verificable.
- **Previsualización en `Studio-Ombra.html`:** guarda tu imagen en `ombra-workspace/salidas/` (o una ruta local) y agrégala en la entrada del post dentro de `ombra-workspace/colas/posts.json` usando el campo `"image_path": "ruta/a/tu-imagen.png"`. Luego ejecuta `python run.py build-ui` para revisar cómo se ve el post completo junto con su imagen antes de publicarlo.

#### 3. Tarjetas Visuales de Datos Cero-Slop (`build-visual`)
- Ejecuta `python run.py build-visual <tarjetas.json>` (junto con `skills/ombra-visual/SKILL.md`) para compilar:
  - **SVG vectoriales estáticos** por lámina.
  - **Tarjetas de datos animadas de 6,0 s a 30 fps** (`{slug}-animado-6s.html`) con coreografía fija y conteo ease-out.
  - **Carruseles PDF 1.4 vectoriales** en `1:1`, `4:5` o `9:16`.
- **Paleta monocromática adaptativa por persona:** lee `visual.accent_hex` de `ombra-workspace/ombra.json` (personalizable con `python run.py learn --kind visual_hue --value "#HEX"`), verificando contraste WCAG `>= 4.5:1` y aplicando 12 compuertas duras anti-slop en tiempo de compilación.

#### 4. Carrusel PDF `4:5` (`1080x1350`)
- Es el formato más fuerte para generar **guardados** y posicionarte como referencia consultable.
- Diseña entre 4 y 10 láminas con una idea por lámina y tipografía legible en móvil.
- Genera el PDF localmente sin dependencias externas con `python run.py build-carousel <slides.json>`.

#### 5. Video Nativo Corto (`30-60 s`) o Demo de Pantalla
- Ideal para acelerar confianza: ver tu rostro, tu voz o tu producto funcionando en vivo vale más que diez adjetivos.
- Estructura base de `skills/ombra-video/SKILL.md`:
  - `0-3 s`: gancho visual + verbal con texto en pantalla (nunca *"Hola, soy..."*).
  - `3-45 s`: problema real, prueba concreta o demo paso a paso anclada en `ombra-workspace/memoria/pruebas.md`.
  - `45-60 s`: conclusión directa y cierre natural.

---

## Programación Segura de Publicaciones (Sin Scraping ni Cookies)

LinkedIn penaliza bots de navegador, scrapers y automatizaciones no oficiales. En `linkedin-ombra` trabajas con una separación estricta **95% preparación local / 5% ejecución humana**.

### Camino 1: Programador Nativo de LinkedIn (Recomendado por defecto)

Gratis, sin scraping ni cookies y compatible con todos los formatos (texto, imagen `4:5`, tarjetas visuales, carrusel PDF y video nativo):

1. Abre `ombra-workspace/salidas/Studio-Ombra.html` (regenerado con `python run.py build-ui`).
2. Revisa que el post esté en verde tras pasar por `python run.py lint-post`.
3. Copia el texto final desde Studio y pégalo en el compositor nativo de LinkedIn.
4. Adjunta tu imagen `4:5`, tu tarjeta visual o carrusel PDF generado, o tu video corto si corresponde.
5. Haz clic en el **icono de reloj (Programar)** de LinkedIn y elige fecha y hora respetando un mínimo de **20 horas entre publicaciones** para no canibalizar el alcance de tu post anterior.
6. Cuando el post salga publicado, pega `first_comment_cta` en el **minuto 1** si llevas enlace o recurso complementario.

### Camino 2: API Oficial vía Composio OAuth (Opcional)

Si prefieres conectar tu cuenta mediante OAuth oficial (sin contraseñas ni cookies):

- Consulta [docs/CONECTAR-COMPOSIO.md](CONECTAR-COMPOSIO.md) para configurar la conexión oficial.
- Usa `python run.py sync-composio` para auditar tu perfil en modo solo lectura e inyectar mejoras en `ROADMAP.md`.
- Si deseas publicar o programar posts de **solo texto** mediante API oficial, hazlo únicamente con confirmación explícita humana paso a paso.
- Mantén **comentarios, DMs, carruseles PDF y videos nativos 100% en modo humano** desde LinkedIn para preservar la naturalidad y proteger tu cuenta.

---

## Quick Reference (English)

- **5 LinkedIn Formats**:
  1. **Text-only**: reach, first-person stories, sharp POV (`<=210` char mobile fold, `0` hashtags by default, `0` links in body).
  2. **Real Image / Screenshot `4:5` (`1080x1350`)**: visual receipts, architecture diagrams, before/after proof; preview locally in `Studio-Ombra.html` via `image_path` in `colas/posts.json`.
  3. **Zero-Slop Visual Data Cards (`python run.py build-visual <cards.json>`)**: static vector SVGs, 6.0s @ 30fps animated data cards, and vector PDF 1.4 carousels (`1:1`, `4:5`, `9:16`) with an adaptive per-person monochrome palette (`visual.accent_hex`, customizable via `python run.py learn --kind visual_hue --value "#HEX"` with WCAG `>= 4.5:1` verification) and 12 hard anti-slop build checks (`skills/ombra-visual/SKILL.md`).
  4. **PDF Carousel `4:5` (`1080x1350`)**: highest save rate; step-by-step frameworks built via `python run.py build-carousel`.
  5. **Short Native Video (`30-60 s`) or Screen Demo**: fast trust and live proof; scripted via `skills/ombra-video/SKILL.md` (`0-3s / 3-45s / 45-60s`).
- **Safe Scheduling (No scraping or session cookies: final click is yours)**:
  - **Path 1 (Default, free, all formats)**: copy from `Studio-Ombra.html` into LinkedIn's native clock scheduler, keep at least **20 hours** between posts, and drop `first_comment_cta` in minute 1.
  - **Path 2 (Optional Official API)**: use Composio OAuth (`docs/CONECTAR-COMPOSIO.md`) for read-only profile audits (`python run.py sync-composio`) and explicit human-confirmed text publishing only; keep comments, DMs, PDFs, and videos 100% human.
