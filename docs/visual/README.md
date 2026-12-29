# Sistema Visual de Ombra: Retícula, Referencias, Movimiento y 58 Validaciones

Esta carpeta reúne la especificación visual y de movimiento completa de `linkedin-ombra` para que ningún post salga plano ni caiga en relleno visual ("AI slop"):

1. **Regla central de retención en LinkedIn:** ningún post sale quieto. Toda publicación va acompañada de una pieza con movimiento medido (`3,5` a `5,5 s` a `30 fps`, un solo gesto limpio de `1,6` a `2,4 s` y mínimo `1,5 s` de reposo final quieto) exportable en 1 clic a video nativo (`MP4`/`WebM` `1080x1350` o `1080x1080`) o documento PDF vectorial.
2. **Los 4 arquetipos animados de Ombra (`python run.py build-visual`):**
   - `line_finding` (estilo *The Economist* / *Datawrapper*): titular con hallazgo + conteo monotónico + línea única con etiqueta firmada al final (`+330%`) + pie de fuente.
   - `bar_mass` (estilo *GitHub Unwrapped* / *Chartr*): comparación de barras con escalonado de `50 ms` y asentamiento proporcional al peso, sin rebote (`damping >= 100`).
   - `ring_gauge` (estilo *Health Ring*): arco porcentual y contador sincronizados en un solo pulso limpio (`<= 1,5 s`) + reposo largo.
   - `step_sequence` (estilo *Apple Music* / *Linear*): secuencia de arquitectura o antes/después de hasta 3 filas entrando con paso constante (`80 ms`, `opacity + 16 px` en `expo-out`) para posts técnicos sin serie numérica.
3. **Las 58 validaciones automáticas (`V01..V58`):**
   - `V01..V12`: retícula `@1080` (`80 px` de margen), 2 familias tipográficas, 4 tamaños, cálculo matemático del delta, contraste WCAG `>= 4,5:1` y formato numérico local.
   - `V13..V20` (*The Economist*, *Our World in Data*, *Chartr*, *Datawrapper*): titular con hallazgo (`<= 8` palabras con verbo, cifra o comparador), fondo cálido `#F7F5F0` o tinta oscura `#000910`, máximo 1 anotación, etiqueta directa sin leyenda, fuente obligatoria en una línea, `>= 55%` de lienzo vacío e índice coherente en series.
   - `V21..V58` (*38 Prohibiciones P01..P38*): un solo acento usado máximo 2 veces, cero degradados, cero glow/sombras, cero neón (`S <= 85%`), cero blanco puro `#FFFFFF` como campo, suelo de `30 px` (`28 px` solo en fuente), exactamente 5 líneas horizontales punteadas, cero píldoras/badges decorativos, cero emojis/fotos/iconos/mockups dentro de la tarjeta, cero rebote (`y <= 1`), cero bucles infinitos, marco quieto desde `0 ms`, fin del movimiento `< 2.400 ms`, reposo `>= 1.500 ms` y un protagonista por tiempo.
