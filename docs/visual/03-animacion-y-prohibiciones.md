# 03 · Sistema de Movimiento Medido y 38 Prohibiciones (`V21..V58`)

## 1. Principios medidos de retención

1. **Ningún post sale quieto, pero cada tarjeta se mueve una sola vez:** un gesto limpio que asienta antes de `2.400 ms` seguido de **al menos `1.500 ms` de reposo total** (clips de `3,5` a `5,5 s`, por defecto `4,2 s` a `30 fps`).
2. **Cero rebote:** toda curva de entrada es `ease-out` con `y <= 1` (`expo-out: cubic-bezier(0.16, 1, 0.3, 1)` para texto; `quint-out: cubic-bezier(0.22, 1, 0.36, 1)` para datos; sobrepaso `0 px`).
3. **Un protagonista por tiempo:** primero aterriza el número (`260..1260 ms`, conteo monotónico sin blur), después se traza la serie, barras, anillo o secuencia (`1050..2200 ms`, solape `< 50%`).
4. **Marco inmóvil desde el fotograma 0:** campo, las 5 líneas punteadas, marca, eje X y fuente nacen en opacidad `1` y nunca se animan.
5. **Accesibilidad:** `prefers-reduced-motion: reduce` entrega el estado final asentado en pantalla, manteniendo intacta la exportación de video a `30 fps` para LinkedIn.

## 2. Tabla de las 38 Prohibiciones (`P01..P38` / `V21..V58`)

- **Color (`P01..P06` / `V21..V26`):** un solo acento (máx. 2 usos), cero `gradient`, cero `box-shadow`/`text-shadow`/`filter`, cero neón (`S > 85%` o `L < 20%`), mismo campo en series de `>= 3` tarjetas (salvo `category_change`), cero blanco puro `#FFFFFF` como campo.
- **Tipografía (`P07..P10` / `V27..V30`):** máximo 2 familias, número plano sin `text-stroke` ni 3D, suelo de `30 px` (`28 px` solo en fuente), cero mayúsculas o tracking `> 0.08em` en más de 3 palabras.
- **Mobiliario (`P11..P15` / `V31..V35`):** cero leyenda, cero ejes/marcos/verticales, exactamente `5` líneas horizontales punteadas en gráficos cartesianos, máximo 2 etiquetas numéricas en área de plot, una sola escala/eje.
- **Decoración (`P16..P20` / `V36..V40`):** cero badges/pills redondeados de color, cero `sparkle`/`confetti`/`shine`/`glow`/`scribble`, cero flechas fuera del gráfico o bordes dobles, cero patrones/texturas de fondo, numeración solo con `series_id` de `>= 3` tarjetas.
- **Densidad y Texto (`P21..P27` / `V41..V47`):** `>= 55%` de lienzo vacío, techo de `1` número + `1` serie + `3` líneas + `1` fuente, cero tablas multicolumna (`> 3` filas), titular con hallazgo (`<= 8` palabras con cifra/comparador/verbo), sin caja alta en frases, sin repetir el número escrito con letras y bloqueo de lista negra publicitaria (*"descubre"*, *"sumérgete"*, *"en un mundo donde"*, *"lleva al siguiente nivel"*, *"desbloquea"*, *"la magia de"*, *"esto lo cambia todo"*, *"cada vez más"*).
- **Imagen e Iconos (`P28..P30` / `V48..V50`):** cero fotos/emojis en tarjetas de datos, cero iconos stock `24x24` (`lucide`, `fa-`), cero mockups de teléfono o navegador.
- **Movimiento (`P31..P38` / `V51..V58`):** cero rebote (`y > 1`), cero `infinite` o duraciones individuales `> 2400 ms`, fin total `<= 2400 ms` con reposo `>= 1500 ms`, marco quieto, cero parallax/zoom `> 2%`, entrada por opacidad + `16 px` (sin `scale < 0.96` ni rotación), contador monotónico sin `blur`, y solape entre protagonistas `< 50%` con máximo `4` grupos escalonados (`<= 120 ms`).
