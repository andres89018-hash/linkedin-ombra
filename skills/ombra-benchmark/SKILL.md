---
name: ombra-benchmark
description: >
  Benchmark personalizado de referentes por nicho (educación, innovación, tecnología u otros)
  y desbloqueo antikorporativo para usuarios que sienten que LinkedIn es "muy profesional" o no
  saben por dónde empezar. Valida perfiles reales, evita clonar estilos, puebla `memoria/circulo.json`
  y genera la Semana 1 de baja fricción.
---

# Skill `ombra-benchmark`

## Cuándo usarla
- Durante el onboarding de un usuario nuevo que elige 1 a 3 nichos y dice *"no sé por dónde empezar"* o *"LinkedIn se siente demasiado formal"*.
- Cuando un usuario existente quiere renovar su círculo de referentes o abrir un nuevo pilar editorial.

## Reglas duras (anti-alucinación y anti-clonación)
1. **NUNCA inventes perfiles ni URLs de LinkedIn.** Cada referente debe tener una URL verificada (`https://www.linkedin.com/in/...` o `/company/...`). Si no tienes acceso web para comprobar perfiles, pídele al usuario 3 nombres que ya siga o admire.
2. **Mínimo 3 referentes reales** (ideal: 1 global, 1 regional/LatAm y 1 local/cercano) para no abrumar.
3. **Diferenciación obligatoria:** por cada referente debes registrar `what_works` (qué gancho o formato funciona), `what_not_to_copy` (qué límite de tono no imitar) y `your_angle` (cómo aporta valor distinto el usuario).

## Flujo en 3 pasos
1. Pregunta al usuario sus **1 a 3 nichos** y cuál es su **freno principal** (`muy_profesional`, `no_se_que_decir`, `miedo_vender`, `falta_tiempo`).
2. Investiga (o confirma con el usuario) 3 a 6 referentes reales y arma un JSON temporal con `niches`, `blocker` y `references`.
3. Ejecuta:
   ```bash
   python run.py benchmark-nicho benchmark.json --workspace ombra-workspace
   ```
   Esto valida las URLs, guarda `memoria/referentes.json`, puebla automáticamente `memoria/circulo.json` para el Comment Cockpit y genera `memoria/benchmark-nicho.md` con la Semana 1 sin miedo.
