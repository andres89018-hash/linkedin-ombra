---
name: ombra-visual
description: >
  ES: Genera piezas visuales de movimiento medido (4 arquetipos: line_finding, bar_mass, ring_gauge, step_sequence) de 4,2s @ 30fps con exportación .webm/.mp4 en 1 clic, SVG estático y PDF vectorial (1:1, 4:5, 9:16), fondo cálido Economist #F7F5F0 o noche #000910 y 58 validaciones deterministas (V01..V58).
  EN: Generates measured-motion visual cards (4 archetypes: line_finding, bar_mass, ring_gauge, step_sequence) at 4.2s @ 30fps with 1-click .webm/.mp4 export, static SVG, and vector PDF (1:1, 4:5, 9:16), Economist warm ground #F7F5F0 or night #000910, and 58 deterministic build validations (V01..V58).
---

# ombra-visual

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

Diseña y compila piezas visuales de alto gusto editorial (cero relleno decorativo) con `python run.py build-visual`.

## Reglas Duras del Sistema Visual (Cero Posts Quietos, ver `docs/visual/README.md`)

1. **Fondo editorial + un solo acento:** fondo cálido Economist `#F7F5F0` (`ground_mode: "warm"`, por defecto) o noche `#000910` (`ground_mode: "dark"`), y un único acento `#0062FD` (o `visual.accent_hex` de `ombra-workspace/ombra.json` con contraste WCAG `>= 4.5:1`) usado un máximo de **2 veces** por tarjeta. Prohibido mezclar verde, rojo o naranja.
2. **4 arquetipos de movimiento medido:** elige `line_finding`, `bar_mass`, `ring_gauge` o `step_sequence` según el hallazgo real del post (y `evidence_insert` aparte para capturas/fotos reales).
3. **Coreografía fija de `4,2 s` @ `30 fps`:** un único movimiento limpio de duración `< 2,4 s`, seguido de `>= 1,5 s` de reposo editorial absoluto (`reposo`). Cero rebote (`y <= 1`), cero bucles infinitos.
4. **Exportación directa en 1 clic:** el reproductor HTML generado incluye exportación `.webm`/`.mp4` a `30 fps` lista para subir a LinkedIn sin herramientas externas.
5. **Dos familias, una idea por tarjeta y honestidad matemática:** grotesca limpia (`Inter` / `Archivo`) + monoespaciada (`IBM Plex Mono`), aire `>= 30%`, cero iconos, cero sombras y delta calculado automáticamente desde los datos reales.
6. **58 validaciones deterministas (`V01..V58`):** el compilador bloquea cualquier violación de contraste, jerarquía, ritmo, reposo, rebote o densidad antes de emitir archivos.

## Flujo Paso a Paso

1. Verifica los números reales en `ombra-workspace/memoria/pruebas.md`. Si falta algún valor de la serie, detente y pídelo antes de generar el gráfico.
2. Si el usuario pide cambiar su color personal (por ejemplo, *"prefiero mis tarjetas en verde petróleo `#0F766E`"*), regístralo con:
   ```bash
   python run.py learn --kind visual_hue --value "#0F766E"
   ```
3. Escribe la especificación JSON en `ombra-workspace/carruseles/<slug>-visual.json` eligiendo formato (`"1:1"`, `"4:5"` recomendado para LinkedIn, o `"9:16"`), `ground_mode` (`"warm"` `#F7F5F0` o `"dark"` `#000910`) y uno de los 4 arquetipos (`line_finding`, `bar_mass`, `ring_gauge`, `step_sequence`).
4. Ejecuta el generador con las **58 validaciones deterministas (`V01..V58`)**:
   ```bash
   python run.py build-visual ombra-workspace/carruseles/<slug>-visual.json
   ```
5. Si alguna de las 58 validaciones falla, corrige el JSON y vuelve a compilar hasta obtener salida `0`.
6. Vincula el HTML animado (`visual_html_path`) en `ombra-workspace/colas/posts.json` y actualiza el Studio:
   ```bash
   python run.py build-ui
   ```

## Lista de Verificación

- [ ] Todos los números provienen de `memoria/pruebas.md` o fueron confirmados por el usuario.
- [ ] `python run.py build-visual` pasó las 58 validaciones (`V01..V58`) con código `0`.
- [ ] Se generaron los SVG por lámina, el reproductor animado de `4,2 s @ 30 fps` con exportación `.webm`/`.mp4` en 1 clic y el PDF vectorial `{slug}-visual.pdf`.
- [ ] `Studio-Ombra.html` actualizado con la insignia `Animación activa · Retención` y el enlace al reproductor.
