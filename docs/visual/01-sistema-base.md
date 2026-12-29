# 01 · Retícula Base y Proporciones (`@1080`)

## 1. Lienzos y márgenes

- **`1:1` (`1080 x 1080`):** margen de `80 px` en los cuatro lados (`920 x 920` de caja útil).
- **`4:5` (`1080 x 1350`, recomendado en LinkedIn):** margen de `80 px`; cabecera, titular y número mantienen su tamaño exacto y la altura adicional se entrega al área de gráfico y aire.
- **`9:16` (`1080 x 1920`):** margen de `80 px`; número base a `150 px` y área extendida de serie.
- Alineación izquierda para toda la jerarquía principal; índice de serie y periodo alineados al extremo derecho (`x = 1000`).

## 2. Tipografía (2 familias, 4 tamaños)

- **Grotesca (`Inter` / `Archivo`):** número principal (`180 px`, escalonado a `140` o `110` si supera 4 dígitos, tabular, peso `700`) y titular con hallazgo (`50 px`, peso `600`, sentence case).
- **Monoespaciada (`IBM Plex Mono` / `JetBrains Mono`):** cabecera/etiquetas/unidad/eje (`30 px`, peso `400-500`) y línea única de fuente al pie (`28 px` con alto contraste).
- Ratios fijos: número : titular = `3,6 : 1`; titular : etiqueta = `1,67 : 1`.

## 3. Paleta editorial sin blanco puro

- **Campo cálido (*The Economist*, por defecto):** fondo `#F7F5F0`, tinta `#111111`, escala de grises `#3A3A3A`, `#8A8A8A`, `#D8D8D8`.
- **Campo nocturno:** fondo `#000910`, tinta `#F7F5F0`, escala de grises `#C2C8D0`, `#8A94A0`, `#24303C`.
- **Acento único:** `#0062FD` por defecto (o el matiz personal del usuario en `visual.accent_hex`, ajustado a saturación `<= 82%` y contraste WCAG `>= 4,5:1`), usado como máximo **dos veces** por tarjeta.
