---
name: ombra-visual
description: >
  ES: Genera tarjetas visuales de datos cero-slop (SVG estático, pieza animada de 6s a 30fps y PDF vectorial en 1:1, 4:5 o 9:16) con paleta monocromática adaptativa por usuario y 12 validaciones automáticas.
  EN: Generates zero-slop visual data cards (static SVG, 6s 30fps animated HTML5 card, and vector PDF in 1:1, 4:5, or 9:16) with per-user adaptive monochrome palette and 12 hard build checks.
---

# ombra-visual

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Diseña y compila piezas visuales de alto gusto editorial (cero relleno decorativo) con `python run.py build-visual`.

## Reglas Duras del Sistema Visual

1. **Un solo matiz + negro + blanco:** toma `visual.accent_hex` de `ombra-workspace/ombra.json` (por defecto `#0062FD`, adaptable a la preferencia de cada usuario con contraste WCAG `>= 4.5:1` verificado en código). Prohibido mezclar verde, rojo o naranja.
2. **Dos familias y cuatro tamaños (`>= 24 px`):** grotesca limpia (`Inter` / `Archivo`) para cifra y etiqueta; monoespaciada (`IBM Plex Mono`) para cabecera, unidad y eje X. Ratios `3,6 : 1` (número : etiqueta) y `1,9 : 1` (etiqueta : unidad).
3. **Una idea por tarjeta y aire `>= 30%`:** etiqueta de máximo 4 palabras (sentence case, sin punto final), unidad de máximo 3 palabras, cero iconos, cero emojis, cero sombras, cero bordes ni pie de firma.
4. **Honestidad matemática:** en tarjetas con serie temporal (`>= 2` puntos), el delta porcentual de la píldora se calcula automáticamente desde el primer y último valor (`series[0] -> series[-1]`). La píldora nunca lleva opiniones: solo delta calculado o duración (`"en 4 meses"`).
5. **Evidencia separada de los datos:** las capturas o fotos reales van en tarjetas `evidence_insert` (marco limpio de `1 px`), nunca mezcladas dentro de una tarjeta de gráfico.
6. **Coreografía fija de 6,0 s (cuando se exporta animada):** `0,0-0,5 s` retícula quieta; `0,5-4,5 s` conteo ease-out sincronizado con trazo de izquierda a derecha; `4,5-5,0 s` cierre y punto final; `5,0-5,3 s` entrada suave de píldora (`0,9 -> 1,0`); `5,3-6,0 s` silencio final quieto.

## Flujo Paso a Paso

1. Verifica los números reales en `ombra-workspace/memoria/pruebas.md`. Si falta algún valor de la serie, detente y pídelo antes de generar el gráfico.
2. Si el usuario pide cambiar su color personal (por ejemplo, *"prefiero mis tarjetas en verde petróleo `#0F766E`"*), regístralo con:
   ```bash
   python run.py learn --kind visual_hue --value "#0F766E"
   ```
3. Escribe la especificación JSON en `ombra-workspace/carruseles/<slug>-visual.json` eligiendo formato (`"1:1"`, `"4:5"` recomendado para documento LinkedIn, o `"9:16"`) y patrones (`metric_series`, `dual_metric`, `qualitative_pill`, `evidence_insert`), alternando `variant: "accent"` y `"dark"`.
4. Ejecuta el generador con las 12 compuertas anti-slop:
   ```bash
   python run.py build-visual ombra-workspace/carruseles/<slug>-visual.json
   ```
5. Si alguna de las 12 validaciones falla (contraste, exceso de palabras, delta incoherente, formato numérico), corrige el JSON y vuelve a compilar hasta obtener salida `0`.
6. Vincula el SVG, el HTML animado de 6 s (`visual_html_path`) o el PDF vectorial resultante en `ombra-workspace/colas/posts.json` y actualiza el Studio:
   ```bash
   python run.py build-ui
   ```

## Lista de Verificación

- [ ] Todos los números provienen de `memoria/pruebas.md` o fueron confirmados por el usuario.
- [ ] `python run.py build-visual` pasó las 12 validaciones con código `0`.
- [ ] Se generaron los SVG por lámina, el reproductor animado `{slug}-animado-6s.html` y el PDF vectorial `{slug}-visual.pdf`.
- [ ] `Studio-Ombra.html` actualizado con la pieza visual integrada.
