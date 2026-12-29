---
name: ombra-video
description: Estructura videos nativos cortos de LinkedIn (30 a 60 s) o demos de pantalla con guion por tramos, caption validado con lint-post y cola lista para Studio-Ombra.html.
---

# ombra-video

Si no existe `ombra-workspace/ombra.json`, ejecuta primero `python run.py init --interactive` y avisa al usuario.

## Cuándo usar este skill

Usa este skill cuando el usuario quiera grabar un video nativo corto para LinkedIn (`30` a `60` segundos) o una demo rápida de pantalla (producto, flujo técnico, auditoría en vivo o explicación directa a cámara).

## Entradas necesarias

1. Lee `ombra-workspace/ombra.json`, `ombra-workspace/memoria/voz.md` y `ombra-workspace/memoria/pruebas.md`.
2. Si existe `ombra-workspace/memoria/huella.json`, respeta el tono, longitud de frase y vocabulario real del usuario.
3. Confirma el objetivo del video: demo de producto/pantalla, explicación de 1 framework o historia breve con recibo real.

## Reglas editoriales (La Sombra No Inventa)

- Cero datos inventados: toda cifra, resultado o caso mencionado en el guion debe salir de `ombra-workspace/memoria/pruebas.md` o marcarse con `[FALTA_EVIDENCIA: ...]`.
- Cero intros genéricas: nunca abrir con *"Hola, soy..."*, *"Hoy quiero hablarte de..."* o *"En este video vamos a ver..."*.
- Cero em-dashes, cero clichés corporativos y cero atribución de Ombra dentro del guion o del copy del post.
- El texto que acompaña al video (caption) debe cumplir el pliegue móvil (`<=210` caracteres en el hook), `0` hashtags por defecto y `0` enlaces en el cuerpo (el enlace va en `first_comment_cta`).

## Flujo de trabajo

### Paso 1: Estructura del guion (30 a 60 segundos)

Entrega el guion dividido en 3 bloques claros con indicación visual y texto en pantalla:

1. **`0-3 s` (Gancho visual + verbal):**
   - Primera frase directa al grano (dolor concreto, resultado verificable o demostración inmediata en pantalla).
   - Incluye `Texto en pantalla (0-3 s)`: máximo 6 a 8 palabras para captar atención en silencio (autoplay sin audio).
   - Nunca comenzar con saludo ni autopresentación.
2. **`3-45 s` (Problema real, prueba o demo concreta):**
   - Desarrolla 1 sola idea, 1 flujo real en pantalla o 1 framework concreto respaldado por `ombra-workspace/memoria/pruebas.md`.
   - Señala qué debe verse en pantalla en cada paso (captura, terminal, interfaz, diagrama o cámara directa).
   - Ritmo hablado natural: frases cortas, sin jerga vacía.
3. **`45-60 s` (Conclusión clara + cierre natural):**
   - Resume el aprendizaje clave en 1 frase memorable.
   - Cierra de forma natural (sin mendigar likes ni repetir frases robóticas).

### Paso 2: Caption acompañante y primer comentario

Redacta:
- **Caption de LinkedIn:** hook inicial `<210` caracteres + contexto breve que complemente el video (sin repetir el guion palabra por palabra).
- **`first_comment_cta`:** enlace o recurso complementario si aplica, listo para pegar en el minuto 1 tras publicar.

### Paso 3: Validación obligatoria con CLI

1. Guarda el caption en un archivo temporal o pásalo por stdin al linter:
   ```bash
   python run.py lint-post <ruta-caption.txt> --workspace ombra-workspace
   ```
   Si reporta errores (pliegue `>210` caracteres, clichés, em-dashes, links en cuerpo), corrige el caption antes de continuar.

### Paso 4: Registro en cola y Studio HTML

1. Agrega la pieza en `ombra-workspace/colas/posts.json` con `"format": "video_short"`, el `body` (caption validado), `first_comment_cta` y el guion estructurado en las notas/metadatos del item.
2. Regenera la interfaz local:
   ```bash
   python run.py build-ui --workspace ombra-workspace
   ```
3. Recuerda al usuario que la publicación y programación del video nativo se hacen 100% desde LinkedIn (icono de reloj en el compositor nativo, mínimo `20h` entre posts).
