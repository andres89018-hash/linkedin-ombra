# Dirección 3D y Trailers de Producto (8 segundos · 1080×1350)

Guía sintetizada para piezas visuales de alto impacto en LinkedIn ("menos letras, mejores animaciones"). `linkedin-ombra` mantiene **0 dependencias externas** en su generador integrado (`python run.py build-editorial`), y este documento resume la dirección recomendada cuando quieras llevar una pieza insignia a video 3D/Motion.

## 1. Reglas duras de retención en LinkedIn

1. **Regla de 1 segundo sin sonido:** en celular la audiencia scrollea en silencio. El cambio visual o conflicto debe iniciar a más tardar en `1,0–1,1 s`, nunca dejar una apertura lenta.
2. **Menos letras en el lienzo:** máximo `12–22` palabras en el clímax. El texto largo vive en el copy del post, no apretado dentro del video.
3. **Legibilidad móvil (`1080×1350`):** cifras o titulares protagonistas en `64–160 px`; etiquetas clave de diagrama en `>= 24 px`.
4. **Coherencia cromática por tema:** usa la paleta del tema (marca personal, marca de producto o `linkedin_gold` en azul `#0A66C2` + dorado `#E7A33E` cuando hables de estrategia en LinkedIn).
5. **Cero textos de depuración:** nunca imprimir marcadores internos (`[FALTA_EVIDENCIA]`, `TODO`, `TBD`) en un visual o video.

## 2. Fórmula de Trailer de 8 s (`1080×1350 · 30–60 fps`)

Estructura de 4 beats para lanzar una herramienta, web o función real:
- **`0–2 s` (Choque / Titular):** entrada escalonada letra por letra (`40 ms` stagger) conservando fuentes y colores reales del producto.
- **`2–4 s` (Foco en UI):** expansión limpia de la tarjeta principal o diagrama desde su posición original.
- **`4–6 s` (Prueba numérica):** contador animado con física real hasta el dato verificado.
- **`6–8 s` (Reposo y loop):** pausa legible de `>= 2 s` para retención y retorno suave al cuadro inicial.

## 3. Stack recomendado (opcional, fuera del core 0-dependencias)

Para usuarios avanzados que rendericen trailers 3D/WebGL aparte con Claude Code / Cursor / Codex:
- **Video programático:** `motion-canvas/motion-canvas` (código + UI sincronizados a 60 fps).
- **3D y shaders:** `mrdoob/three.js` + `pmndrs/drei` + `pmndrs/postprocessing` (o `oframe/ogl` para shaders ligeros).
- **Tipografía, contadores y UI motion:** `shshaw/Splitting`, `barvian/number-flow`, `motiondivision/motion` y `juliangarnier/anime`.
