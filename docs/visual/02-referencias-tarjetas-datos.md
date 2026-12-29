# 02 · Referencias Editoriales y Reglas `V13..V20`

Síntesis aplicable de las referencias auditadas para tarjetas de datos en LinkedIn:

## Qué adoptar

1. **The Economist:** campo cálido `#F7F5F0` en vez de `#FFFFFF` puro, un solo acento usado dos veces, etiquetas directas sobre la serie (cero caja de leyenda) y márgenes generosos.
2. **Our World in Data:** numeración de serie (`01/04` o `#4 de 4`) para convertir láminas en secuencia, máximo **una anotación** por tarjeta y fuente fija al pie en una sola línea.
3. **Chartr:** el titular nunca describe el tema; **afirma el hallazgo** en máximo 8 palabras y 2 líneas con verbo, cifra o comparador (*"Crece más del triple en 90 días"*, no *"Estadísticas del trimestre"*).
4. **Datawrapper:** etiqueta directa con valor firmado al final de la línea (`+330%`, `-38%`), eliminando leyenda, marco y eje vertical.
5. **Pew Research & The Pudding:** campo plano sin textura e índice discreto de serie.
6. **Nicholas Felton:** retícula estricta con posiciones fijas; a lo sumo un panel en toda la serie puede declarar `category_change: true` para marcar una ruptura deliberada.

## Qué evitar (trampas frecuentes)

- **Efecto Statista:** cintas de ranking, confeti de asteriscos, diez logotipos diminutos y decoración que sustituye a la tesis.
- **Efecto Visual Capitalist:** fondos desenfocados, tachones, píldoras llamativas de *"Swipe"* y tres capas de efectos compitiendo contra el dato.

## Validaciones `V13..V20`

- `V13`: Titular con verbo, cifra o comparador en `<= 2` líneas y `<= 8` palabras.
- `V14`: Máximo un color de acento por tarjeta (hasta 2 usos).
- `V15`: Máximo una anotación puntual por tarjeta.
- `V16`: Etiqueta directa en la serie; prohibida la caja de leyenda.
- `V17`: Fuente presente al pie en una sola línea (`28 px`).
- `V18`: Un único número protagonista a escala display (`180 px`).
- `V19`: Área vacía sin tinta `>= 55%` del lienzo.
- `V20`: Índice de serie coherente solo en secuencias reales (`>= 3` tarjetas con `series_id`).
