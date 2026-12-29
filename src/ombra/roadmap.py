# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""30/60/90 day execution roadmap generator tailored by objective and speed mode."""

from __future__ import annotations

from typing import Any

from .config import SPEED_DEFAULTS

_STAGE_GUIDANCE: dict[str, str] = {
    "perfil_base": "Prioridad arreglar perfil y pruebas antes de escalar volumen.",
    "traccion_contenido": "Perfil sólido, foco en ritmo, guardados y comentarios estratégicos.",
    "conversion_dm": "Ya tienes audiencia, foco en activos guardables, DMs contextuales y espejo SEO.",
}

_OBJECTIVE_PLANS: dict[str, dict[str, Any]] = {
    "clientes_b2b": {
        "label": "Adquisición de clientes B2B",
        "north_star": "Conversaciones calificadas en DM y diagnósticos agendados",
        "phase0_focus": (
            "Reescribe el titular como propuesta de resultado + público objetivo. "
            "Configura el enlace principal del perfil hacia tu página de diagnóstico o reserva "
            "y documenta al menos 3 casos con cifras verificadas en `memoria/pruebas.md`."
        ),
        "days_1_30": (
            "Publica casos cortos de diagnóstico operativo y fricciones reales que tu cliente ideal "
            "reconoce en 3 segundos. Ejecuta la ronda diaria de comentarios sobre cuentas Tier 2 "
            "(decisores y potenciales clientes) para aparecer con criterio antes de escribir en privado."
        ),
        "days_31_60": (
            "Publica activos guardables en formato carrusel 4:5 (checklists, matrices de decisión, "
            "auditorías de 5 puntos). Cuando alguien guarde, comente con dolor real o visite tu perfil, "
            "abre un DM contextual de máximo 3 líneas ofreciendo un recurso útil sin empujar venta fría."
        ),
        "days_61_90": (
            "Convierte los posts con más preguntas calificadas en artículos SEO dentro de `salidas/seo-notas/` "
            "para que prospectos y buscadores de IA encuentren tus casos fuera de LinkedIn. "
            "Establece un ritual semanal de triaje de DMs para mover leads calientes a llamada."
        ),
        "real_metrics": [
            "Conversaciones calificadas iniciadas en DM por mes",
            "Clics en el enlace del primer comentario o página de reserva",
            "Diagnósticos / llamadas agendadas con perfil ideal",
            "Comentarios de decisores Tier 2 en tus publicaciones",
        ],
    },
    "autoridad_tecnica": {
        "label": "Autoridad técnica y reputación de nicho",
        "north_star": "Guardados, citas técnicas, invitaciones a charlas y alianzas",
        "phase0_focus": (
            "Alinea tu titular con los sistemas concretos que construyes o evalúas. "
            "Sube tus pruebas reproducibles (benchmarks, repositorios o notas de arquitectura) "
            "a `memoria/pruebas.md` y deja enlaces claros a tus notas públicas."
        ),
        "days_1_30": (
            "Documenta experimentos reales, errores de depuración y decisiones de arquitectura con "
            "compensaciones honestas. Comenta en hilos de referentes Tier 1 aportando datos propios "
            "o una observación técnica breve que otros ingenieros quieran guardar."
        ),
        "days_31_60": (
            "Crea carruseles 4:5 de referencia (diagramas comparativos, estructuras de evaluación, "
            "checklists de despliegue). Responde comentarios técnicos con ejemplos concretos y "
            "alimenta `memoria/aprendizajes.md` con las dudas recurrentes de la audiencia."
        ),
        "days_61_90": (
            "Activa el Espejo SEO (`ombra build-seo`) para publicar tus mejores posts como notas "
            "técnicas canónicas con JSON-LD y `llms.txt` actualizado. Así tu nombre queda indexado "
            "como fuente primaria en buscadores y asistentes de IA."
        ),
        "real_metrics": [
            "Tasa de guardados y compartidos por publicación",
            "Comentarios profundos de pares técnicos o CTOs",
            "Visitas orgánicas a tus notas técnicas / repositorio",
            "Invitaciones a charlas, podcasts o colaboraciones",
        ],
    },
    "empleo_remoto": {
        "label": "Empleo remoto y oportunidades senior",
        "north_star": "Entrevistas calificadas con hiring managers y referidos directos",
        "phase0_focus": (
            "Transforma tu titular y extracto en evidencia de impacto medible (no lista de tareas). "
            "Fija en la sección Destacados tu mejor proyecto, portafolio o caso de estudio y "
            "anota logros verificados con fechas y alcance en `memoria/pruebas.md`."
        ),
        "days_1_30": (
            "Publica aprendizajes de proyectos reales: qué problema había, qué decisión tomaste y "
            "qué cambió después. Comenta con sustancia en publicaciones de engineering managers, "
            "líderes de producto y reclutadores especializados de tus empresas objetivo."
        ),
        "days_31_60": (
            "Sube carruseles 4:5 mostrando procesos de trabajo (cómo priorizas, depuras, revisas o "
            "lideras entregas). Inicia conversaciones breves por DM agradeciendo intercambios "
            "reales y pidiendo contexto sobre sus equipos antes de enviar cualquier CV."
        ),
        "days_61_90": (
            "Consolida un índice público de tus mejores casos usando `ombra build-seo` y `llms.txt`. "
            "Envía ese enlace canónico junto a tus postulaciones para destacar frente a perfiles genéricos."
        ),
        "real_metrics": [
            "Respuestas de hiring managers o pares internos",
            "Entrevistas iniciales obtenidas vía contenido o comentarios",
            "Referidos activos en empresas objetivo",
            "Visitas de perfil desde empresas del sector deseado",
        ],
    },
    "capital_y_alianzas": {
        "label": "Capital, alianzas y ecosistema",
        "north_star": "Reuniones con inversores, partners estratégicos y líderes de distribución",
        "phase0_focus": (
            "Clarifica en tu titular qué tesis ejecutas, qué mercado atiendes y qué señal de "
            "tracción puedes probar públicamente. Registra hitos verificados en `memoria/pruebas.md` "
            "y marca con `[FALTA_EVIDENCIA: ...]` cualquier métrica confidencial o pendiente."
        ),
        "days_1_30": (
            "Comparte decisiones de ejecución, lecciones de mercado y avances visibles de producto "
            "sin lenguaje de pitch exagerado. Participa en el radar diario de comentarios de "
            "inversores, operadores de ecosistema y potenciales aliados Tier 1 y Tier 2."
        ),
        "days_31_60": (
            "Publica tesis visuales 4:5 sobre el problema de fondo, economía del sector y aprendizajes "
            "de campo. Usa el DM solo para continuidad natural después de dos interacciones públicas "
            "o cuando exista un punto claro de colaboración."
        ),
        "days_61_90": (
            "Publica tus hitos consolidados y aprendizajes trimestrales en tu dominio propio con "
            "`ombra build-seo` y `llms.txt`. Mantén un archivo de seguimiento con aliados clave y "
            "actualizaciones concisas de progreso."
        ),
        "real_metrics": [
            "Conversaciones relevantes con aliados estratégicos o inversores",
            "Introducciones cálidas nacidas de posts o comentarios",
            "Tasa de respuesta en DMs contextuales",
            "Cobertura o invitaciones a paneles y comunidades",
        ],
    },
}


def generate_roadmap_md(config: dict[str, Any]) -> str:
    """Generate a tailored 30/60/90 day LinkedIn action plan in Markdown."""
    identity = config.get("identity", {})
    objective = config.get("objective", {})
    cadence = config.get("cadence", {})

    full_name = str(identity.get("full_name") or "Tu Perfil").strip()
    role = str(identity.get("role_or_business") or "Tu proyecto o rol").strip()
    obj_key = str(objective.get("primary") or "clientes_b2b")
    obj_plan = _OBJECTIVE_PLANS.get(obj_key, _OBJECTIVE_PLANS["clientes_b2b"])

    speed_key = str(cadence.get("speed") or "sostenible")
    speed = SPEED_DEFAULTS.get(speed_key, SPEED_DEFAULTS["sostenible"])
    posts_per_week = int(cadence.get("posts_per_week") or speed["posts_per_week"])
    batch_size = int(cadence.get("comment_batch_size") or speed["comment_batch_size"])
    rounds_per_week = int(speed["comment_rounds_per_week"])
    weekly_minutes = int(speed["weekly_minutes"])
    preferred_window = str(cadence.get("preferred_window") or "08:30")

    audience = str(objective.get("audience") or "Tu audiencia objetivo").strip()
    pain_point = str(objective.get("pain_point") or "").strip()
    starting_stage = str(objective.get("starting_stage") or "perfil_base").strip()
    stage_desc = _STAGE_GUIDANCE.get(starting_stage, _STAGE_GUIDANCE["perfil_base"])

    diagnostic = config.get("diagnostic", {}) if isinstance(config.get("diagnostic"), dict) else {}
    baseline_score = diagnostic.get("baseline_profile_score")
    top_fixes = [str(f).strip() for f in (diagnostic.get("top_fixes") or []) if str(f).strip()]
    diag_source = str(diagnostic.get("source") or "manual").strip()

    diagnostic_lines = [
        "## Diagnóstico de Punto de Partida",
        "",
        f"- **Etapa actual:** `{starting_stage}` ({stage_desc})",
    ]
    if pain_point:
        diagnostic_lines.append(f"- **Dolor principal de tu audiencia:** {pain_point}")
    if baseline_score is not None:
        diagnostic_lines.append(
            f"- **Puntaje base del perfil:** **{baseline_score} / 100** (fuente: `{diag_source}`)"
        )
        if top_fixes:
            diagnostic_lines.append("- **Correcciones prioritarias detectadas:**")
            for fix in top_fixes:
                diagnostic_lines.append(f"  - {fix}")
    diagnostic_block = "\n".join(diagnostic_lines)

    ninety_day_target = str(
        objective.get("ninety_day_target") or obj_plan["north_star"]
    ).strip()

    # Budget breakdown in minutes summing exactly to weekly_minutes
    write_min = int(round(weekly_minutes * 0.40))
    comment_min = int(round(weekly_minutes * 0.35))
    dm_min = int(round(weekly_minutes * 0.15))
    review_min = weekly_minutes - write_min - comment_min - dm_min

    real_metrics_lines = "\n".join(f"- {m}" for m in obj_plan["real_metrics"])

    md = f"""# Plan de Acción 30 / 60 / 90 Días

**Perfil:** {full_name} ({role})  
**Objetivo principal:** {obj_plan["label"]} (`{obj_key}`)  
**Audiencia clave:** {audience}  
**Meta a 90 días:** {ninety_day_target}  
**Velocidad activa:** {speed["label"]} (`{speed_key}`)  
**Cadencia base:** {posts_per_week} posts/semana | {rounds_per_week} rondas de {batch_size} comentarios/semana | ventana sugerida `{preferred_window}`

---

{diagnostic_block}

---

## Fase 0: Cirugía de Perfil y Banco de Pruebas Verificadas (Días 1-3)

Antes de publicar en volumen, cierra los cimientos para que cada visita al perfil entienda tu propuesta en menos de 5 segundos.

- **Enfoque según tu objetivo:** {obj_plan["phase0_focus"]}
- **Checklist rápido:**
  - Titular claro con resultado concreto, audiencia y sin relleno genérico.
  - Extracto ("Acerca de") en primera persona, con 3 pruebas reales y llamada a la acción simple.
  - Sección Destacados limpia con 1 a 3 activos que refuercen tu objetivo.
  - Archivo `memoria/pruebas.md` cargado con hechos verificados y pendientes marcados como `[FALTA_EVIDENCIA: ...]`.
  - Archivo `memoria/circulo.json` con cuentas reales en Tier 1, Tier 2 y Tier 3.
  - Auditoría local inicial: ejecuta `ombra score-profile perfil.json` y corrige lo que esté por debajo de 80/100.

---

## Días 1-30: Tracción y Ronda Diaria de Comentarios

Objetivo del mes: validar ganchos en los primeros 210 caracteres, calibrar tu huella de voz y construir hábito sostenible sin burnout.

- **Estrategia:** {obj_plan["days_1_30"]}
- **Ejecución semanal:**
  - Publica **{posts_per_week} pieza(s)** por semana pasando `ombra lint-post` antes de subir.
  - Mantén **0 hashtags** y **0 enlaces** dentro del cuerpo; cualquier CTA con URL va en el primer comentario.
  - Completa **{rounds_per_week} rondas** de **{batch_size} comentarios** usando `salidas/Comment-Cockpit-Ombra.html`.
  - Respeta el tope anti-interrogatorio: máximo 40% de tus comentarios en un lote pueden terminar en pregunta (`?`).
- **Criterio de cierre del día 30:** al menos 80% de tus borradores aprobados con puntaje >= 80 y una lista real de 15 a 30 cuentas activas en tu círculo.

---

## Días 31-60: Activos Guardables 4:5 y Conversaciones en DM

Objetivo del mes: pasar de alcance pasajero a piezas de referencia que la gente guarda y conversaciones reales en privado.

- **Estrategia:** {obj_plan["days_31_60"]}
- **Ejecución semanal:**
  - Convierte tu mejor post de la quincena en un **carrusel PDF vertical 4:5** con `ombra build-carousel`.
  - Revisa cada semana tus mensajes entrantes con `ombra triage-dms` para priorizar conversaciones reales y descartar spam.
  - Actualiza `memoria/aprendizajes.md` con qué formato, apertura y tema generó más guardados y comentarios cualificados.
- **Criterio de cierre del día 60:** al menos 2 carruseles publicados y un flujo constante de conversaciones con contexto (sin mensajes masivos en frío).

---

## Días 61-90: Sistema de Conversión y Espejo SEO

Objetivo del mes: transformar tu trabajo en activos propios fuera de la plataforma para no depender únicamente del algoritmo.

- **Estrategia:** {obj_plan["days_61_90"]}
- **Ejecución semanal:**
  - Exporta tus métricas de LinkedIn (CSV) y analízalas con `ombra analyze-export`.
  - Ejecuta `ombra build-seo` para generar páginas estáticas canónicas con JSON-LD y actualizar `salidas/llms.txt`.
  - Regenera tus tableros HTML con `ombra build-ui` antes de planificar el siguiente trimestre.
- **Criterio de cierre del día 90:** sistema repetible de contenido + comentarios + DMs + SEO operando dentro de tu presupuesto semanal de **{weekly_minutes} minutos**.

---

## Rutina Semanal Exacta ({weekly_minutes} minutos/semana)

| Bloque | Tiempo | Acción concreta |
| --- | ---: | --- |
| Redacción y lint de posts | {write_min} min | Seleccionar evidencia de `memoria/pruebas.md`, redactar y validar en `Studio-Ombra.html` |
| Ronda diaria de comentarios | {comment_min} min | Ejecutar {rounds_per_week} rondas rápidas ({batch_size} comentarios c/u) en `Comment-Cockpit-Ombra.html` |
| Triaje y seguimiento en DM | {dm_min} min | Responder comentarios de valor y mover conversaciones con contexto real |
| Revisión y aprendizajes | {review_min} min | Anotar 1 ganador, 1 ajuste y 1 prueba nueva en `memoria/aprendizajes.md` |
| **Total semanal** | **{weekly_minutes} min** | **{speed["label"]}** (`{speed_key}`) |

> Regla de cuidado: si usas el modo `empuje` (210 min/sem), limítalo a un máximo de 2 semanas seguidas por lanzamiento o hito y regresa después a `sostenible` o `minimo_viable`.

---

## Métricas Reales vs Métricas de Vanidad

### Sí importan (norte del trimestre)
{real_metrics_lines}

### No optimices a ciegas (vanidad)
- Impresiones totales sin comentarios relevantes ni visitas al perfil.
- Número bruto de likes de cuentas fuera de tu audiencia objetivo.
- Seguidores comprados o dinámicas de apoyo artificial (pods).
- Cantidad de posts publicados si bajan el criterio o repiten lugares comunes.
"""
    return md
