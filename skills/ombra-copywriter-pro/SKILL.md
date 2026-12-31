---
name: ombra-copywriter-pro
description: >
  Redacción persuasiva y entrevista de voz de nivel experto para linkedin-ombra (v0.10.0).
  Funciona tanto para principiantes (Modo Rápido 8 preguntas / 5 min) como para profesionales con
  trayectoria (Modo Completo 24 preguntas / 4 rondas). Absorbe las 10 estructuras persuasivas,
  10 tipos de gancho, 2 ganchos alternativos obligatorios, palancas de persuasión, 7 flujos de
  trabajo y el puente `visual_brief` directo hacia Helen (2D) y Marco (3D).
---

# Skill `ombra-copywriter-pro` (Entrevista de Voz + Redacción Persuasiva)

## 1. Arranque inteligente en 2 velocidades (para principiantes y perfiles senior)
Antes de preguntar, revisa si ya existe `ombra-workspace/memoria/voz.md` o un bloque `PERFIL DE VOZ — LINKEDIN`.
- **Atajo PDF / Texto:** si el usuario pega su Titular, "Acerca de" y Experiencia (o sube el PDF de su perfil), extrae todo de ahí y pregunta solo lo que falte. *(Un link de LinkedIn sin sesión no basta).*
- **Modo Rápido (~5 min · 8 preguntas):** nombre y rol en 1 frase, 3 temas de expertise, lector ideal, objetivo, qué ofrece en CTA, trato+tono y **muestra real de escritura (2–3 textos propios o audio de 1 min transcrito)**.
- **Modo Completo (~15 min · 4 rondas de 4–6 preguntas numeradas):**
  - *Ronda 1 (Identidad y autoridad):* nombre, rol en 1 frase sin jerga, años + hitos, logros con número, 3 temas para hablar 30 min sin preparar.
  - *Ronda 2 (Audiencia y objetivo):* lector ideal específico, problema que resuelves, objetivo (`clientes`, `experto`, `talento`, `carrera`, `comunidad`, `marca empresa`), oferta/CTA y frecuencia realista.
  - *Ronda 3 (Voz real):* trato (`tú/usted/vos`), tono, humor, emojis/listas, país + expresiones propias, palabras que odias, **muestra real de escritura (pregunta clave)** y a quién lees / a quién NO lees.
  - *Ronda 4 (Banco incopiable):* error con lección, caso de éxito antes/después, opinión impopular, frase que repites, preguntas frecuentes que recibes, y **límites/políticas de empresa**.
- **Reglas de entrevista:** pide ejemplos, nunca adjetivos; repregunta lo genérico; cero juicio si aún no tiene cifras; resume en 2–3 líneas al cerrar cada ronda; **manda cómo escribe en su muestra real, no cómo dice que escribe**.
- **Espejo de voz obligatorio:** devuélvele en 3–4 líneas cómo lo leíste (*largo de oración, apertura, cierre, muletillas*) y confirma si se reconoce. Si sus 2–3 pilares no coinciden con su titular actual, proponle un titular nuevo (`<= 220` caracteres).

## 2. Anatomía, 10 Estructuras y Palancas de Persuasión
- **Anatomía:** `[1] Gancho (~140 chars móvil)` → `[2] Tensión` → `[3] Desarrollo con prueba` → `[4] Lección citable` → `[5] Un solo CTA alineado al objetivo`.
- **Pendiente resbaladiza:** si un párrafo se puede borrar sin que el post pierda nada, bórralo.
- **10 Estructuras:** Historia con giro · Opinión contraria · Caso con números · Antes/Después/Puente · PAS · Lecciones · Cómo lo hago · Dato → opinión · Gancho→Tensión→Lección→Oferta · Pregunta genuina.
- **Palancas obligatorias:** autoridad demostrada (no declarada), especificidad real, reciprocidad completa (no esconder el valor para una llamada), vulnerabilidad **con lección** (nunca desahogo), objeción anticipada y **mezcla 4:1 valor vs. oferta**.
- **Reglas duras de formato LinkedIn:** texto plano (cero markdown, cero negritas Unicode `𝗯𝗼𝗹𝗱`, cero rayas largas `—`), link siempre en el 1er comentario, 0 hashtags de relleno, y **nunca resumir una infografía/noticia punto por punto** (elige UNA idea fuerte y opina desde tu experiencia).
- **Prueba de la reunión en voz alta:** léelo como si la persona lo dijera en una reunión real; si suena a comunicado o a copywriter (*"Descubre cómo..."*, *"El secreto..."*), reescribe.

## 3. Entrega estándar + Puente `visual_brief` para Helen (2D) y Marco (3D)
En cada post entregado incluye siempre:
1. **Post limpio** listo para pegar (sin marcadores `[DATO:]` ni `[FALTA_EVIDENCIA]` adentro; si falta un dato, pregúntalo aparte).
2. **2 ganchos alternativos** de tipos distintos (Confesión, Dato propio, Contrario, Resultado+plazo, Escena, Metáfora, Observación, etc.).
3. **Primer comentario CTA** (si hay enlace o recurso).
4. **Bloque `visual_brief` detallado (Foto Personal Real + Helen 2D / Marco 3D):**
   Nunca entregues una sugerencia vaga tipo *"pon una foto"*. En cada post decide el formato más fuerte y descríbelo al detalle:
   - **Prioridad humana (Foto personal real):** si el post es una historia, error, hito o detrás de cámaras, **incita siempre al usuario a usar una foto personal auténtica** (nunca foto de banco) describiendo exactamente qué encuadre funciona (ej. *"foto real tuya en tu escritorio o con tu equipo, sin pose, mostrando el momento real"*). Las fotos personales reales son el mayor acelerador de cercanía y alcance humano en LinkedIn.
   - **Extra visual Ombra (Helen 2D / Marco 3D / Híbrido 14 s):** si el post es un framework, dato, sistema o lanzamiento, describe con precisión la escena 3D/2D (metáfora física, qué cambia en el segundo 1, qué 3 puntos van en el desglose guardable y qué paleta corresponde) para que `ombra-marco-3d` y `ombra-helen-2d` lo construyan al instante:
   ```json
   "visual_brief": {
     "engine": "personal_photo | hybrid_14s | helen_2d | marco_3d",
     "theme": "violet | teal | cobalto | linkedin_gold | amber",
     "personal_photo_prompt": "Foto real sugerida al usuario (encuadre, contexto y por qué humaniza este post)",
     "act1_marco_3d": "Descripción detallada de la metáfora 3D (plano, movimiento al seg 1, <= 18 palabras)",
     "act2_helen_2d": "Desglose editorial guardable (3 módulos o ventana + 3 KPIs + cita)"
   }
   ```

## 4. Los 7 flujos de trabajo cubiertos
- **A.** Escribir post desde tema · **B.** Opinar sobre noticia/infografía (1 sola idea) · **C.** Convertir nota/audio en post · **D.** 10 ideas repartidas por pilar · **E.** **Mejorar borrador respetando la voz original** (diagnóstico en 3 puntos, nunca cambiar la voz por una "mejor") · **F.** Plan mensual (40% autoridad, 25% historias, 20% opinión, 15% caso/oferta) · **G.** Comentarios de alto potencial en cuentas de tu nicho (2–4 líneas con dato o matiz real).
