# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Clean starter presets for linkedin-ombra workspaces."""

from __future__ import annotations

import copy
import re
from typing import Any

from .config import (
    DEFAULT_CONFIG,
    SPEED_DEFAULTS,
    VALID_PRESETS,
    VALID_STAGES,
    deep_merge,
)

_DEMO_FULL_NAMES = {"Elena Paredes", "Mateo Navarro", "Mateo Silva"}


def _executive_founder_b2b_bundle() -> dict[str, Any]:
    config = deep_merge(
        DEFAULT_CONFIG,
        {
            "preset": "executive-founder-b2b",
            "identity": {
                "full_name": "Elena Paredes",
                "headline": "Operaciones B2B sin fricción | Reduzco horas manuales en equipos comerciales y de entrega",
                "role_or_business": "Fundadora de Taller Norte",
                "location": "Madrid / LatAm",
                "linkedin_slug": "elena-paredes-ejemplo",
                "website_url": "https://tallernorte.example",
                "booking_url": "https://tallernorte.example/diagnostico",
                "first_comment_cta": (
                    "Si diriges un equipo B2B y quieres revisar el checklist de cuello de botella, "
                    "lo dejé abierto aquí: https://tallernorte.example/diagnostico"
                ),
            },
            "objective": {
                "primary": "clientes_b2b",
                "audience": "Fundadores, COOs y directores comerciales de empresas B2B de 10 a 150 personas",
                "ninety_day_target": "Generar 12 conversaciones calificadas por DM y 3 diagnósticos operativos cerrados",
            },
            "cadence": {
                "speed": "sostenible",
                "posts_per_week": SPEED_DEFAULTS["sostenible"]["posts_per_week"],
                "comment_batch_size": SPEED_DEFAULTS["sostenible"]["comment_batch_size"],
                "cooldown_hours": 20,
                "preferred_window": "08:30",
            },
            "voices": [
                {
                    "id": "personal",
                    "label": "Elena Paredes (Personal)",
                    "type": "personal",
                    "accent_hex": "#A78BFA",
                },
                {
                    "id": "empresa",
                    "label": "Taller Norte (Página)",
                    "type": "company",
                    "accent_hex": "#2DD4BF",
                },
            ],
            "pillars": [
                {
                    "id": "cuellos-de-botella",
                    "name": "Diagnóstico operativo",
                    "share": 0.4,
                    "promise": "Casos reales de fricción oculta entre ventas, onboarding y soporte.",
                },
                {
                    "id": "sistemas-simples",
                    "name": "Sistemas simples que escalan",
                    "share": 0.35,
                    "promise": "Procesos, tableros y automatizaciones mínimas antes de contratar más.",
                },
                {
                    "id": "criterio-direccion",
                    "name": "Criterio de dirección",
                    "share": 0.25,
                    "promise": "Decisiones de margen, prioridades trimestrales y cultura de ejecución.",
                },
            ],
        },
    )

    voz_md = """# Voz de Elena Paredes (Founder B2B)

## Tono base
- Directo, cercano y con oficio operativo.
- Hablo desde casos vividos en terreno, no desde teoría de manual.
- Frases cortas, párrafos de máximo 3 líneas y espacio en blanco para lectura móvil.

## Reglas de estilo
- Usar "tú" para conversar con otros fundadores y líderes operativos.
- Abrir siempre con un hecho concreto en primera persona antes de los 210 caracteres.
- Evitar adjetivos inflados ("revolucionario", "disruptivo", "clave", "sin precedentes").
- Cero hashtags en el cuerpo. Cero enlaces en el cuerpo: cualquier enlace va al primer comentario.
- Cerrar con una pregunta específica que invite a compartir experiencia real.

## Frases prohibidas
- "En el dinámico mundo de..."
- "No es solo X, es Y."
- "Aquí van 5 claves que te cambiarán la vida."
"""

    pilares_md = """# Pilares Editoriales

1. **Diagnóstico operativo (40%)**
   - Errores caros en traspasos entre ventas y operaciones.
   - Señales de que un equipo está ocupando su semana en tareas repetibles.

2. **Sistemas simples que escalan (35%)**
   - Plantillas, checklists y reglas de priorización antes de comprar software complejo.
   - Cómo medir tiempos de ciclo sin convertir el trabajo en burocracia.

3. **Criterio de dirección (25%)**
   - Qué dejar de hacer cada trimestre para proteger el margen.
   - Lecciones reales al negociar alcance, precios y expectativas con clientes B2B.
"""

    pruebas_md = """# Banco de Pruebas Verificadas

Solo se publican cifras y resultados anotados en este archivo.

## Verificadas
- [EJEMPLO-01] Equipo comercial de 14 personas redujo su tiempo de entrega de propuestas de 48 horas a 6 horas tras estandarizar la plantilla de alcance.
- [EJEMPLO-02] Auditoría de seguimiento de leads en una empresa B2B de servicios detectó 31% de consultas sin segunda respuesta después de 7 días.
- [EJEMPLO-03] La mayoría de los cuellos de botella en onboarding aparecen en los primeros 3 días hábiles por falta de dueño único.

## Pendientes por verificar (no usar como dato cerrado)
- [FALTA_EVIDENCIA: monto exacto de facturación recuperada en el trimestre Q3]
- [FALTA_EVIDENCIA: porcentaje de retención anual tras cambiar el ritual de arranque con clientes]
"""

    circulo_json = {
        "schema_version": "1.0.0",
        "tiers": [
            {
                "tier": 1,
                "label": "Voces de alto alcance de la industria",
                "goal": "Aportar criterio temprano en hilos con gran distribución.",
                "accounts": [
                    {
                        "name": "Directora de Operaciones B2B (Referente)",
                        "handle": "https://www.linkedin.com/in/referente-operaciones-ejemplo",
                        "topic": "Escalamiento operativo y métricas de entrega",
                        "cadence": "2 veces por semana",
                    },
                    {
                        "name": "Partner SaaS B2B (Referente)",
                        "handle": "https://www.linkedin.com/in/partner-saas-ejemplo",
                        "topic": "Retención, pricing y procesos comerciales",
                        "cadence": "2 veces por semana",
                    },
                ],
            },
            {
                "tier": 2,
                "label": "Pares y decisores (clientes potenciales)",
                "goal": "Construir confianza orgánica antes de abrir un DM.",
                "accounts": [
                    {
                        "name": "CEO Empresa de Logística Regional",
                        "handle": "https://www.linkedin.com/in/ceo-logistica-ejemplo",
                        "topic": "Expansión regional y coordinación de equipos",
                        "cadence": "semanal",
                    },
                    {
                        "name": "VP de Ventas B2B Servicios",
                        "handle": "https://www.linkedin.com/in/vp-ventas-ejemplo",
                        "topic": "Pipeline, seguimiento y cierre",
                        "cadence": "semanal",
                    },
                ],
            },
            {
                "tier": 3,
                "label": "Ecosistema local y comunidades de nicho",
                "goal": "Consolidar cercanía y alianzas de referencia.",
                "accounts": [
                    {
                        "name": "Comunidad de Fundadores B2B Hispanoamérica",
                        "handle": "https://www.linkedin.com/company/comunidad-b2b-ejemplo",
                        "topic": "Encuentros, alianzas y casos locales",
                        "cadence": "semanal",
                    }
                ],
            },
        ],
    }

    starter_posts = {
        "schema_version": "1.0.0",
        "posts": [
            {
                "id": "POST-001",
                "title": "El traspaso entre ventas y operaciones cuesta más de lo que parece",
                "voice": "personal",
                "pillar": "cuellos-de-botella",
                "format": "texto",
                "status": "draft",
                "scheduled_window": "Lunes 08:30",
                "body": (
                    "La semana pasada revisé el arranque de tres proyectos B2B que venían atrasados y todos tenían el mismo fallo.\n\n"
                    "No faltaba talento ni software caro. Faltaba una sola página con el alcance cerrado antes de cobrar la primera factura.\n\n"
                    "Cuando ventas promete de memoria y operaciones ejecuta por interpretación, el cliente paga la confusión y el equipo pierde la semana en reuniones de rescate.\n\n"
                    "En Taller Norte resolvimos esto con una lista de cinco líneas que ambos lados firman en diez minutos: qué entra, qué queda fuera, fecha real, responsable único y primer entregable.\n\n"
                    "El resultado inmediato no fue ir más rápido. Fue dejar de repetir trabajo dos veces durante los primeros tres días.\n\n"
                    "¿En qué parte de tu proceso se pierde más información hoy: en la venta o en el arranque del cliente?"
                ),
                "first_comment_cta": (
                    "Dejé la plantilla de 5 líneas para el traspaso de ventas a operaciones aquí: "
                    "https://tallernorte.example/diagnostico"
                ),
                "visual_prompt": "Lámina editorial 4:5 minimalista con diagrama de traspaso Ventas -> Operaciones en 5 pasos.",
            },
            {
                "id": "POST-002",
                "title": "Por qué automatizar el caos solo acelera los errores",
                "voice": "personal",
                "pillar": "sistemas-simples",
                "format": "carrusel_4_5",
                "status": "draft",
                "scheduled_window": "Miércoles 08:30",
                "body": (
                    "Ayer me pidieron conectar cuatro herramientas para ahorrar tiempo en un equipo comercial de 14 personas.\n\n"
                    "Antes de tocar una sola integración, pedí ver el proceso actual en una hoja.\n\n"
                    "Tres de los seis pasos no tenían dueño claro y dos campos del CRM nunca se llenaban de la misma forma. Conectar eso habría multiplicado el ruido por cuatro.\n\n"
                    "Mi regla es simple: primero estandarizo a mano durante dos semanas, mido dónde se frena la gente y recién después automatizo lo que ya funciona.\n\n"
                    "Así bajamos la entrega de propuestas de 48 horas a 6 horas sin sumar licencias nuevas.\n\n"
                    "¿Qué tarea de tu equipo intentarías simplificar a mano antes de automatizarla?"
                ),
                "first_comment_cta": (
                    "Si quieres revisar qué procesos sí conviene automatizar este trimestre, "
                    "agenda un diagnóstico breve aquí: https://tallernorte.example/diagnostico"
                ),
                "visual_prompt": "Portada 4:5 oscura con contraste tipográfico: 'No automatices el caos'.",
            },
            {
                "id": "POST-003",
                "title": "Una métrica silenciosa que revisamos cada viernes",
                "voice": "empresa",
                "pillar": "criterio-direccion",
                "format": "texto",
                "status": "approved",
                "scheduled_window": "Viernes 09:00",
                "body": (
                    "En una auditoría comercial vimos que el 31% de las consultas entrantes nunca recibió una segunda respuesta después de 7 días.\n\n"
                    "El equipo creía que le faltaban más leads nuevos, cuando en realidad tenía una fuga en el seguimiento básico.\n\n"
                    "Desde entonces, cada viernes miramos una sola tabla de tres columnas: consultas sin respuesta mayor a 48 horas, propuestas abiertas sin fecha de decisión y proyectos sin próximo paso claro.\n\n"
                    "Toma quince minutos y ordena la semana siguiente mejor que cualquier tablero con veinte gráficos.\n\n"
                    "¿Qué número concreto miras cada viernes para saber si la semana va bien o mal?"
                ),
                "first_comment_cta": (
                    "Puedes descargar el formato semanal de tres columnas en: "
                    "https://tallernorte.example/diagnostico"
                ),
                "visual_prompt": "Tarjeta limpia 4:5 con tabla de 3 columnas: Consulta >48h, Propuesta abierta, Próximo paso.",
            },
        ],
    }

    starter_comments = {
        "schema_version": "1.0.0",
        "comments": [
            {
                "id": "CMT-001",
                "voice": "personal",
                "play": "matiz_practico",
                "target_author": "Lucía Méndez (COO)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Debate sobre cuántas reuniones semanales necesita un equipo de 25 personas.",
                "reply_to": "Hilo principal",
                "text": (
                    "Coincido con recortar reuniones recurrentes. Cuando probamos pasar el estatus a un resumen escrito "
                    "de 5 líneas los lunes, la reunión de coordinación bajó de 60 a 20 minutos porque solo discutíamos bloqueos."
                ),
                "sent": False,
            },
            {
                "id": "CMT-002",
                "voice": "personal",
                "play": "caso_corto",
                "target_author": "Carlos Ortega (Director Comercial)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Por qué las propuestas B2B largas pierden velocidad en el cierre.",
                "reply_to": "Hilo principal",
                "text": (
                    "Nos pasó algo parecido al reducir las propuestas a una sola página con precio, alcance y fecha de arranque. "
                    "Las objeciones reales aparecieron antes y dejamos de perder dos semanas esperando aprobaciones internas."
                ),
                "sent": False,
            },
            {
                "id": "CMT-003",
                "voice": "personal",
                "play": "pregunta_quirurgica",
                "target_author": "Sofía Herrera (Founder SaaS)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Cambios en el onboarding de clientes medianos para bajar el churn temprano.",
                "reply_to": "Hilo principal",
                "text": (
                    "Asignar un dueño único durante la primera semana cambia muchísimo la percepción de control del cliente. "
                    "¿Cuál fue el hito que definieron para dar por cerrado el arranque?"
                ),
                "sent": False,
            },
            {
                "id": "CMT-004",
                "voice": "empresa",
                "play": "regla_operativa",
                "target_author": "Martín Silva (Operaciones)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Cómo documentar procesos sin que nadie los ignore.",
                "reply_to": "Hilo principal",
                "text": (
                    "Lo que mejor nos funcionó fue grabar un video de 3 minutos junto a una lista de 5 pasos dentro de la "
                    "misma tarea. Si el documento vive en otra carpeta, nadie lo abre cuando hay urgencia."
                ),
                "sent": False,
            },
            {
                "id": "CMT-005",
                "voice": "personal",
                "play": "contraste_respetuoso",
                "target_author": "Andrea Campos (Partner Consultora)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Ventajas de comprar una herramienta todo en uno frente a integrar varias.",
                "reply_to": "Hilo principal",
                "text": (
                    "En equipos menores de 30 personas suele ganar la herramienta simple, aunque el punto crítico no es el "
                    "software sino la disciplina de registro. He visto CRM carísimos vacíos por falta de ritual semanal."
                ),
                "sent": False,
            },
        ],
    }

    return {
        "config": config,
        "voz_md": voz_md,
        "pilares_md": pilares_md,
        "pruebas_md": pruebas_md,
        "circulo_json": circulo_json,
        "starter_posts": starter_posts,
        "starter_comments": starter_comments,
    }


def _ai_tech_builder_bundle() -> dict[str, Any]:
    config = deep_merge(
        DEFAULT_CONFIG,
        {
            "preset": "ai-tech-builder",
            "identity": {
                "full_name": "Mateo Navarro",
                "headline": "Ingeniero de IA en producción | Evaluaciones, agentes fiables y sistemas de baja latencia",
                "role_or_business": "Staff AI Engineer & Builder",
                "location": "Bogotá / Remoto",
                "linkedin_slug": "mateo-navarro-ejemplo",
                "website_url": "https://mateonavarro.example",
                "booking_url": "https://mateonavarro.example/notas",
                "first_comment_cta": (
                    "Publiqué las notas técnicas y el esquema reproducible aquí: "
                    "https://mateonavarro.example/notas"
                ),
            },
            "objective": {
                "primary": "autoridad_tecnica",
                "audience": "Ingenieros senior, CTOs, fundadores técnicos y líderes de producto de IA",
                "ninety_day_target": "Publicar 12 notas técnicas reproducibles y consolidar 3 invitaciones a charlas o alianzas",
            },
            "cadence": {
                "speed": "sostenible",
                "posts_per_week": SPEED_DEFAULTS["sostenible"]["posts_per_week"],
                "comment_batch_size": SPEED_DEFAULTS["sostenible"]["comment_batch_size"],
                "cooldown_hours": 20,
                "preferred_window": "09:00",
            },
            "voices": [
                {
                    "id": "personal",
                    "label": "Mateo Navarro (Personal)",
                    "type": "personal",
                    "accent_hex": "#A78BFA",
                }
            ],
            "pillars": [
                {
                    "id": "evals-produccion",
                    "name": "Evaluaciones y fiabilidad",
                    "share": 0.4,
                    "promise": "Cómo medir si un cambio de prompt o modelo realmente mejora en producción.",
                },
                {
                    "id": "arquitectura-agentes",
                    "name": "Arquitectura de agentes",
                    "share": 0.35,
                    "promise": "Patrones de memoria, herramientas, latencia y control de costos.",
                },
                {
                    "id": "lecciones-codigo",
                    "name": "Bitácora de ingeniería",
                    "share": 0.25,
                    "promise": "Errores reales, depuración y simplificación de stacks de IA.",
                },
            ],
        },
    )

    voz_md = """# Voz de Mateo Navarro (AI & Tech Builder)

## Tono base
- Técnico, sobrio y transparente con las compensaciones de arquitectura.
- Prefiero mostrar un fallo real y cómo lo aislé antes que repetir noticias virales de lanzamientos.
- Explicaciones claras que un CTO pueda leer en 45 segundos sin perder rigor.

## Reglas de estilo
- Abrir con la observación técnica o experimento en primera persona (<210 caracteres).
- Mantener párrafos cortos y cero hashtags o enlaces dentro del cuerpo.
- Separar hechos medidos de hipótesis abiertas.
- Cerrar con una pregunta concreta sobre práctica real de ingeniería.
"""

    pilares_md = """# Pilares Editoriales

1. **Evaluaciones y fiabilidad (40%)**
   - Conjuntos de prueba pequeños pero representativos.
   - Detección de regresiones silenciosas antes de desplegar.

2. **Arquitectura de agentes (35%)**
   - Cuándo basta un flujo determinista frente a un agente autónomo.
   - Control de latencia, timeouts y costos por ejecución.

3. **Bitácora de ingeniería (25%)**
   - Decisiones donde quitar complejidad superó a agregar un framework nuevo.
"""

    pruebas_md = """# Banco de Pruebas Verificadas

## Verificadas
- [TECH-01] Reemplazar una cadena de tres agentes por una sola llamada estructurada con validación local bajó la latencia mediana de 6.4 s a 1.9 s en el entorno de pruebas.
- [TECH-02] Un set de 40 casos dorados detectó 4 regresiones de formato que una revisión manual rápida pasó por alto.

## Pendientes por verificar
- [FALTA_EVIDENCIA: ahorro mensual exacto de tokens en producción tras activar caché semántica]
"""

    circulo_json = {
        "schema_version": "1.0.0",
        "tiers": [
            {
                "tier": 1,
                "label": "Referentes globales de ingeniería de IA",
                "goal": "Participar con pruebas concretas en debates de arquitectura.",
                "accounts": [
                    {
                        "name": "Principal AI Engineer (Referente)",
                        "handle": "https://www.linkedin.com/in/principal-ai-ejemplo",
                        "topic": "Evaluaciones, RAG y observabilidad",
                        "cadence": "2 veces por semana",
                    }
                ],
            },
            {
                "tier": 2,
                "label": "CTOs y fundadores técnicos",
                "goal": "Construir credibilidad técnica entre pares.",
                "accounts": [
                    {
                        "name": "CTO Startup DevTools",
                        "handle": "https://www.linkedin.com/in/cto-devtools-ejemplo",
                        "topic": "Sistemas distribuidos y herramientas para desarrolladores",
                        "cadence": "semanal",
                    }
                ],
            },
            {
                "tier": 3,
                "label": "Comunidad local de ingeniería y código abierto",
                "goal": "Compartir aprendizajes y abrir colaboraciones.",
                "accounts": [
                    {
                        "name": "Meetup Ingeniería de Software e IA",
                        "handle": "https://www.linkedin.com/company/meetup-ia-ejemplo",
                        "topic": "Charlas, demos y proyectos abiertos",
                        "cadence": "semanal",
                    }
                ],
            },
        ],
    }

    starter_posts = {
        "schema_version": "1.0.0",
        "posts": [
            {
                "id": "TECH-POST-001",
                "title": "Cuando quitamos dos agentes y la latencia cayó tres veces",
                "voice": "personal",
                "pillar": "arquitectura-agentes",
                "format": "texto",
                "status": "draft",
                "scheduled_window": "Martes 09:00",
                "body": (
                    "La semana pasada eliminé dos agentes de un flujo en producción y todo empezó a funcionar mejor.\n\n"
                    "El diseño original tenía tres pasos que se llamaban entre sí para clasificar, extraer y validar datos. "
                    "Cada salto agregaba latencia y un nuevo modo de fallo silencioso.\n\n"
                    "Lo reemplazamos por una sola llamada con esquema estricto y un validador determinista en Python. "
                    "La latencia mediana bajó de 6.4 segundos a 1.9 segundos en nuestras pruebas.\n\n"
                    "Los agentes brillan cuando el camino no se conoce de antemano. Si el flujo ya es estable, el código normal gana en velocidad y depuración.\n\n"
                    "¿Qué parte de tu stack de IA volverías hoy a código determinista si pudieras empezar de cero?"
                ),
                "first_comment_cta": (
                    "Dejé el esquema comparativo y los criterios de decisión en mis notas: "
                    "https://mateonavarro.example/notas"
                ),
                "visual_prompt": "Diagrama 4:5 limpio comparando 3 agentes encadenados (6.4s) vs 1 llamada + validador (1.9s).",
            },
            {
                "id": "TECH-POST-002",
                "title": "40 casos dorados valen más que una demo bonita",
                "voice": "personal",
                "pillar": "evals-produccion",
                "format": "carrusel_4_5",
                "status": "draft",
                "scheduled_window": "Jueves 09:00",
                "body": (
                    "Antes de tocar un prompt en producción ahora corro un set de 40 casos dorados que armé con errores reales.\n\n"
                    "No necesité una plataforma compleja para empezar. Solo un archivo JSON con entradas difíciles, salida esperada y una regla de aprobación clara.\n\n"
                    "En el último ajuste, ese archivo atrapó 4 regresiones de formato que en una prueba manual rápida habían pasado desapercibidas.\n\n"
                    "La tranquilidad de desplegar cambios en IA no viene de confiar en el modelo, sino de ver qué se rompió antes de que lo note un usuario.\n\n"
                    "¿Cómo validas hoy un cambio de modelo o prompt antes de subirlo a producción?"
                ),
                "first_comment_cta": (
                    "Compartí la estructura mínima del archivo de evaluación en: "
                    "https://mateonavarro.example/notas"
                ),
                "visual_prompt": "Carrusel 4:5 oscuro con estructura JSON mínima de 40 casos dorados.",
            },
            {
                "id": "TECH-POST-003",
                "title": "Por qué prefiero dependencias cero en herramientas internas",
                "voice": "personal",
                "pillar": "lecciones-codigo",
                "format": "texto",
                "status": "approved",
                "scheduled_window": "Viernes 09:30",
                "body": (
                    "Hace meses decidí que toda herramienta interna de mi flujo debía correr solo con la biblioteca estándar de Python.\n\n"
                    "Al principio parece una restricción innecesaria. Luego llega el momento de mover el proyecto a otra máquina y entiendes el valor de no pelear con entornos rotos ni paquetes abandonados.\n\n"
                    "Menos superficie de ataque, instalación instantánea y código que sigue abriendo igual dentro de dos años.\n\n"
                    "¿Qué dependencia pesada lograste quitar este año sin perder funcionalidad?"
                ),
                "first_comment_cta": (
                    "Notas sobre diseño minimalista de CLIs en: https://mateonavarro.example/notas"
                ),
                "visual_prompt": "Gráfico 4:5 sobrio: librería estándar vs árbol de dependencias transitivas.",
            },
        ],
    }

    starter_comments = {
        "schema_version": "1.0.0",
        "comments": [
            {
                "id": "TECH-CMT-001",
                "voice": "personal",
                "play": "matiz_tecnico",
                "target_author": "Diego Rojas (Staff Engineer)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Comparación entre flujos deterministas y agentes con tool calling.",
                "reply_to": "Hilo principal",
                "text": (
                    "Totalmente de acuerdo. Cuando el grafo de estados ya está claro, un validador determinista "
                    "quita un montón de varianza en latencia y facilita reproducir bugs en local."
                ),
                "sent": False,
            },
            {
                "id": "TECH-CMT-002",
                "voice": "personal",
                "play": "experiencia_propia",
                "target_author": "Valeria Cruz (AI Product Lead)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Cómo empezar a medir calidad sin frenar entregas semanales.",
                "reply_to": "Hilo principal",
                "text": (
                    "Con un JSON pequeño de 40 casos sacados de soporte ya detectamos regresiones de formato antes "
                    "de cada release. No hace falta esperar a un framework gigante para empezar a evaluar."
                ),
                "sent": False,
            },
            {
                "id": "TECH-CMT-003",
                "voice": "personal",
                "play": "pregunta_quirurgica",
                "target_author": "Tomás León (MLOps Lead)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Estrategias de caché y control de presupuesto en APIs de LLM.",
                "reply_to": "Hilo principal",
                "text": (
                    "Muy útil separar los límites por ruta y no solo por cuenta global. "
                    "¿Qué umbral de similitud les funcionó mejor antes de ver falsos positivos en la caché?"
                ),
                "sent": False,
            },
            {
                "id": "TECH-CMT-004",
                "voice": "personal",
                "play": "regla_ingenieria",
                "target_author": "Camila Soto (Backend Architect)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Errores comunes al integrar salidas JSON de modelos.",
                "reply_to": "Hilo principal",
                "text": (
                    "Validar la estructura en el borde y fallar rápido con mensaje claro ahorra horas de depuración. "
                    "Cuando se mezclan reintentos ciegos con parsing laxo, el error termina escondido aguas abajo."
                ),
                "sent": False,
            },
            {
                "id": "TECH-CMT-005",
                "voice": "personal",
                "play": "contraste_sobrrio",
                "target_author": "Julián Vega (CTO)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Si vale la pena mantener microservicios desde el día uno en productos de IA.",
                "reply_to": "Hilo principal",
                "text": (
                    "Mientras el producto sigue descubriendo su flujo principal, un monolito modular permite iterar "
                    "evaluaciones mucho más rápido que repartir prompts en cinco repositorios."
                ),
                "sent": False,
            },
        ],
    }

    return {
        "config": config,
        "voz_md": voz_md,
        "pilares_md": pilares_md,
        "pruebas_md": pruebas_md,
        "circulo_json": circulo_json,
        "starter_posts": starter_posts,
        "starter_comments": starter_comments,
    }


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower().strip()).strip("-")
    return slug or "pilar"


def _normalize_pillars(raw_pillars: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_pillars, list) or not raw_pillars:
        return []
    count = len(raw_pillars)
    default_share = round(1.0 / count, 2)
    normalized: list[dict[str, Any]] = []
    for idx, item in enumerate(raw_pillars, start=1):
        if isinstance(item, str):
            name = item.strip()
            if not name:
                continue
            normalized.append(
                {
                    "id": _slugify(name),
                    "name": name,
                    "share": default_share,
                    "promise": f"Ideas y casos prácticos sobre {name.lower()}.",
                }
            )
        elif isinstance(item, dict):
            name = str(item.get("name") or item.get("id") or f"Pilar {idx}").strip()
            pid = str(item.get("id") or _slugify(name)).strip()
            share_val = item.get("share", default_share)
            try:
                share = float(share_val)
            except (TypeError, ValueError):
                share = default_share
            promise = str(
                item.get("promise") or f"Ideas y casos prácticos sobre {name.lower()}."
            ).strip()
            normalized.append(
                {
                    "id": pid,
                    "name": name,
                    "share": share,
                    "promise": promise,
                }
            )
    return normalized


def _normalize_languages(raw_languages: Any) -> dict[str, Any] | None:
    if isinstance(raw_languages, str):
        val = raw_languages.strip().lower()
        if val == "bilingual":
            return {"primary": "es", "secondary": "en", "primary_ratio": 0.8}
        if val in ("es", "en"):
            return {"primary": val, "secondary": ""}
        return None
    if isinstance(raw_languages, dict):
        return copy.deepcopy(raw_languages)
    return None


def _normalize_proofs(raw_proofs: Any) -> list[str]:
    if not isinstance(raw_proofs, list):
        return []
    out: list[str] = []
    for item in raw_proofs:
        if isinstance(item, str) and item.strip():
            out.append(item.strip())
        elif isinstance(item, dict):
            text = str(item.get("text") or item.get("proof") or item.get("summary") or "").strip()
            if text:
                out.append(text)
    return out


def _normalize_overrides(raw: dict[str, Any]) -> dict[str, Any]:
    """Accept both nested config dicts and flat interview answer keys."""
    out: dict[str, Any] = {}
    identity_keys = {
        "full_name",
        "headline",
        "role_or_business",
        "location",
        "linkedin_slug",
        "website_url",
        "booking_url",
        "first_comment_cta",
    }
    for k, v in raw.items():
        if k in ("proofs", "profile_snapshot"):
            # Handled separately in get_preset_bundle / onboarding without breaking config schema.
            continue
        if k in identity_keys:
            out.setdefault("identity", {})[k] = v
        elif k == "objective" and isinstance(v, str):
            out.setdefault("objective", {})["primary"] = v
        elif k == "starting_stage" and isinstance(v, str):
            stage = v.strip()
            if stage in VALID_STAGES:
                out.setdefault("objective", {})["starting_stage"] = stage
        elif k == "pain_point" and isinstance(v, str):
            out.setdefault("objective", {})["pain_point"] = v.strip()
        elif k in ("audience", "ninety_day_target"):
            out.setdefault("objective", {})[k] = v
        elif k == "speed" and isinstance(v, str):
            out.setdefault("cadence", {})["speed"] = v
        elif k == "languages":
            lang_norm = _normalize_languages(v)
            if lang_norm is not None:
                out["languages"] = deep_merge(out.get("languages", {}), lang_norm)
        elif k == "pillars":
            pillars_norm = _normalize_pillars(v)
            if pillars_norm:
                out["pillars"] = pillars_norm
        elif k == "blocked_topics" and isinstance(v, list):
            out.setdefault("policy", {})["blocked_topics"] = v
        else:
            if isinstance(v, dict) and isinstance(out.get(k), dict):
                out[k] = deep_merge(out[k], v)
            else:
                out[k] = copy.deepcopy(v)
    booking = out.get("identity", {}).get("booking_url")
    if booking and "first_comment_cta" not in out.get("identity", {}):
        out["identity"]["first_comment_cta"] = f"Más contexto y agenda directa aquí: {booking}"
    return out


def _build_custom_user_content(
    config: dict[str, Any],
    proofs: list[str],
    pain_point: str,
) -> dict[str, Any]:
    """Generate clean, leak-free starter markdown, posts, and comments from real user config."""
    identity = config.get("identity", {})
    objective = config.get("objective", {})
    pillars = config.get("pillars", [])
    languages = config.get("languages", {})
    cadence = config.get("cadence", {})

    full_name = str(identity.get("full_name") or "Tu Perfil").strip()
    role = str(identity.get("role_or_business") or "tu rol profesional").strip()
    audience = str(objective.get("audience") or "tu audiencia objetivo").strip()
    pronoun = str(languages.get("pronoun_style") or "tu").strip()
    booking_url = str(identity.get("booking_url") or "").strip()
    website_url = str(identity.get("website_url") or "").strip()
    cta_url = booking_url or website_url
    first_comment_cta = str(identity.get("first_comment_cta") or "").strip()
    if not first_comment_cta and cta_url:
        first_comment_cta = f"Más contexto y enlace directo aquí: {cta_url}"
    preferred_window = str(cadence.get("preferred_window") or "08:30").strip()

    pain_text = pain_point.strip() or str(objective.get("pain_point") or "").strip()
    if not pain_text:
        pain_text = "resolver cuellos de botella recurrentes sin perder foco ni calidad"

    first_pillar = pillars[0] if pillars else {"id": "experiencia-real", "name": "Experiencia real"}
    second_pillar = pillars[1] if len(pillars) > 1 else first_pillar
    first_pillar_id = str(first_pillar.get("id") or "experiencia-real")
    second_pillar_id = str(second_pillar.get("id") or first_pillar_id)

    voz_md = f"""# Voz de {full_name}

## Identidad y enfoque
- Rol o negocio: {role}.
- Audiencia principal: {audience}.
- Problema central que resuelvo: {pain_text}.

## Tono base
- Directo, cercano y respaldado en experiencia real de terreno.
- Frases cortas, párrafos de máximo 3 líneas y espacio en blanco para lectura móvil.
- Sin adjetivos inflados ni promesas vacías.

## Reglas de estilo
- Usar "{pronoun}" para conversar con {audience}.
- Abrir con un hecho concreto en primera persona antes de los 210 caracteres.
- Cero hashtags en el cuerpo. Cero enlaces en el cuerpo: cualquier enlace va al primer comentario.
- Cerrar con una pregunta específica que invite a compartir experiencia real.
"""

    pillar_lines: list[str] = []
    for idx, p in enumerate(pillars, start=1):
        pname = str(p.get("name") or f"Pilar {idx}").strip()
        try:
            pshare = round(float(p.get("share", 0.0)) * 100)
        except (TypeError, ValueError):
            pshare = 0
        ppromise = str(p.get("promise") or f"Casos y aprendizajes sobre {pname.lower()}.").strip()
        share_label = f" ({pshare}%)" if pshare else ""
        pillar_lines.append(f"{idx}. **{pname}{share_label}**\n   - {ppromise}")
    pilares_md = "# Pilares Editoriales\n\n" + ("\n\n".join(pillar_lines) if pillar_lines else "1. **Experiencia real (100%)**\n   - Casos vividos, decisiones y aprendizajes concretos.") + "\n"

    verified_lines = [
        f"- [PRUEBA-{idx:02d}] {entry}"
        for idx, entry in enumerate(proofs, start=1)
    ]
    pending_prompts = [
        "[FALTA_EVIDENCIA: resultado medible de un proyecto o cliente reciente]",
        "[FALTA_EVIDENCIA: tiempo, costo o error reducido con un cambio concreto]",
        "[FALTA_EVIDENCIA: caso de referencia público con fecha y contexto]",
    ]
    missing_count = max(0, 3 - len(proofs))
    pending_lines = [f"- {pending_prompts[i]}" for i in range(missing_count)]

    pruebas_sections = [
        "# Banco de Pruebas Verificadas",
        "",
        "Solo se publican cifras y resultados anotados en este archivo.",
        "",
        "## Verificadas",
    ]
    if verified_lines:
        pruebas_sections.extend(verified_lines)
    else:
        pruebas_sections.append("- Aún no has cargado pruebas verificadas. Añádelas aquí antes de publicar cifras.")
    if pending_lines:
        pruebas_sections.extend(["", "## Pendientes por verificar (no usar como dato cerrado)"])
        pruebas_sections.extend(pending_lines)
    pruebas_md = "\n".join(pruebas_sections) + "\n"

    first_proof_line = (
        f"Una referencia concreta de mi trabajo reciente: {proofs[0]}"
        if proofs
        else "Todavía estoy documentando el número exacto de este caso: [FALTA_EVIDENCIA: agrega una cifra o caso verificado aquí]."
    )

    post_1_body = (
        f"Esta semana conversando con {audience} volví a ver el mismo patrón repetirse.\n\n"
        f"El problema principal no suele ser falta de esfuerzo, sino {pain_text}.\n\n"
        f"Desde mi rol como {role}, aprendí que ordenar primero la causa raíz ahorra semanas de trabajo innecesario. "
        f"{first_proof_line}\n\n"
        "Antes de sumar más herramientas o reuniones, conviene dejar por escrito qué se repite cada semana, quién responde por cada paso y qué resultado concreto esperan ver.\n\n"
        f"Si trabajas con este tipo de retos hoy, ¿dónde se te va más tiempo cada semana?"
    )

    post_2_body = (
        f"Cuando alguien me pregunta cómo empezar a resolver {pain_text}, suelo recomendar un paso pequeño y verificable.\n\n"
        "En lugar de intentar cambiar todo en una semana, elijo un solo proceso crítico, lo documento en una página corta y mido cómo se comporta durante diez días.\n\n"
        f"Ese hábito le permite a {audience} detectar rápido qué funciona en la práctica y qué solo genera fricción.\n\n"
        "Al final, la constancia con criterio le gana a los planes perfectos que nadie ejecuta.\n\n"
        "¿Qué proceso pequeño mejorarías esta semana si tuvieras dos horas libres para ordenarlo?"
    )

    starter_posts = {
        "schema_version": "1.0.0",
        "posts": [
            {
                "id": "POST-001",
                "title": "El patrón que más frena resultados en mi sector",
                "voice": "personal",
                "pillar": first_pillar_id,
                "format": "texto",
                "status": "draft",
                "scheduled_window": f"Lunes {preferred_window}",
                "body": post_1_body,
                "first_comment_cta": first_comment_cta,
                "visual_prompt": f"Lámina editorial 4:5 minimalista sobre: {first_pillar.get('name', 'Experiencia real')}.",
            },
            {
                "id": "POST-002",
                "title": "Un paso pequeño antes de complicar el sistema",
                "voice": "personal",
                "pillar": second_pillar_id,
                "format": "carrusel_4_5",
                "status": "draft",
                "scheduled_window": f"Miércoles {preferred_window}",
                "body": post_2_body,
                "first_comment_cta": first_comment_cta,
                "visual_prompt": f"Portada 4:5 editorial sobre: {second_pillar.get('name', 'Criterio práctico')}.",
            },
        ],
    }

    starter_comments = {
        "schema_version": "1.0.0",
        "comments": [
            {
                "id": "CMT-001",
                "voice": "personal",
                "play": "matiz_tecnico",
                "target_author": "Referente del sector (Tier 1)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Publicación sobre prioridades prácticas y ejecución semanal.",
                "reply_to": "Hilo principal",
                "text": (
                    f"Coincido con simplificar antes de escalar. En mi experiencia como {role}, "
                    "ordenar un solo paso crítico en una página evita la mayoría de los retrabajos de la semana."
                ),
                "sent": False,
            },
            {
                "id": "CMT-002",
                "voice": "personal",
                "play": "experiencia_directa",
                "target_author": "Decisor o par (Tier 2)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Conversación sobre fricciones frecuentes en equipos en crecimiento.",
                "reply_to": "Hilo principal",
                "text": (
                    f"Me tocó ver algo muy parecido trabajando cerca de {audience}. "
                    "Cuando cada persona tiene un criterio escrito para el siguiente paso, la fricción baja de inmediato."
                ),
                "sent": False,
            },
            {
                "id": "CMT-003",
                "voice": "personal",
                "play": "pregunta_especifica",
                "target_author": "Contacto de comunidad (Tier 3)",
                "target_url": "https://www.linkedin.com/feed/",
                "post_summary": "Caso práctico sobre un cambio de proceso reciente.",
                "reply_to": "Hilo principal",
                "text": (
                    "Buen enfoque al probarlo primero en pequeño antes de extenderlo a todo el equipo. "
                    "¿Cuál fue la señal concreta que te confirmó que valía la pena mantener el cambio?"
                ),
                "sent": False,
            },
        ],
    }

    return {
        "voz_md": voz_md,
        "pilares_md": pilares_md,
        "pruebas_md": pruebas_md,
        "starter_posts": starter_posts,
        "starter_comments": starter_comments,
    }


def get_preset_bundle(
    preset_name: str,
    overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return a clean, customizable workspace starter bundle for the requested preset."""
    if preset_name not in VALID_PRESETS:
        raise ValueError(
            f"Preset desconocido: {preset_name!r}. Opciones válidas: {', '.join(VALID_PRESETS)}."
        )

    if preset_name == "executive-founder-b2b":
        bundle = _executive_founder_b2b_bundle()
    else:
        bundle = _ai_tech_builder_bundle()

    raw_overrides = overrides if isinstance(overrides, dict) else {}
    norm_overrides = _normalize_overrides(raw_overrides) if raw_overrides else {}
    proofs = _normalize_proofs(raw_overrides.get("proofs"))
    raw_pain_point = str(
        norm_overrides.get("objective", {}).get("pain_point")
        or raw_overrides.get("pain_point")
        or ""
    ).strip()

    supplied_name = str(norm_overrides.get("identity", {}).get("full_name") or "").strip()
    is_custom_identity = bool(supplied_name) and supplied_name not in _DEMO_FULL_NAMES

    if is_custom_identity:
        # Clear demo identity fields not explicitly provided by the real user.
        supplied_identity = norm_overrides.get("identity", {})
        clean_identity = copy.deepcopy(DEFAULT_CONFIG["identity"])
        clean_identity.update(supplied_identity)
        if not clean_identity.get("first_comment_cta"):
            cta_url = clean_identity.get("booking_url") or clean_identity.get("website_url")
            if cta_url:
                clean_identity["first_comment_cta"] = f"Más contexto y enlace directo aquí: {cta_url}"
        bundle["config"]["identity"] = clean_identity

        if "voices" not in norm_overrides:
            bundle["config"]["voices"] = [
                {
                    "id": "personal",
                    "label": f"{supplied_name} (Personal)",
                    "type": "personal",
                    "accent_hex": "#A78BFA",
                }
            ]

    if norm_overrides:
        merged_overrides = {k: v for k, v in norm_overrides.items() if k != "identity"} if is_custom_identity else norm_overrides
        bundle["config"] = deep_merge(bundle["config"], merged_overrides)

    # Keep cadence numeric defaults aligned with selected speed when not overridden
    speed = bundle["config"].get("cadence", {}).get("speed", "sostenible")
    if speed in SPEED_DEFAULTS:
        speed_info = SPEED_DEFAULTS[speed]
        if "cadence" not in norm_overrides or "posts_per_week" not in norm_overrides["cadence"]:
            bundle["config"]["cadence"]["posts_per_week"] = speed_info["posts_per_week"]
        if "cadence" not in norm_overrides or "comment_batch_size" not in norm_overrides["cadence"]:
            bundle["config"]["cadence"]["comment_batch_size"] = speed_info["comment_batch_size"]

    if is_custom_identity:
        custom_content = _build_custom_user_content(bundle["config"], proofs, raw_pain_point)
        bundle.update(custom_content)

    return copy.deepcopy(bundle)
