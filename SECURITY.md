# Política de Seguridad y Protección de Cuenta (`linkedin-ombra`)

## Principio Operativo: Preparación Local + Confirmación Humana

`linkedin-ombra` está diseñado para cuidar la integridad de tu cuenta de LinkedIn y tus datos privados:

1. **Sin scraping ni cookies de sesión:** Ombra nunca pide ni almacena la cookie `li_at`, no llama a endpoints internos no documentados (`voyager`) y no automatiza clics ni navegadores sobre `linkedin.com`.
2. **Guardia en dos niveles (`PreToolUse` + CLI):**
   - Cuando se instala como plugin de Claude Code (`.claude-plugin/plugin.json`), el hook `PreToolUse` ejecuta `scripts/guard_hook.py` automáticamente antes de comandos `Bash`, lecturas o escrituras para negar scraping de LinkedIn y lecturas directas de `.env` o llaves privadas, y pedir confirmación explícita ante acciones externas de escritura.
   - En otros entornos o desde terminal, puedes auditar cualquier comando manualmente con `python run.py guard-check "<comando>"` (códigos de salida: `0` permitido, `1` requiere confirmación, `2` bloqueado).
3. **Aislamiento Público vs. Privado (`ombra-workspace/`):** Toda tu voz, pruebas verificadas, borradores, métricas exportadas y tableros HTML viven en `ombra-workspace/` (ignorado en `.gitignore`), evitando subir material privado por accidente.
4. **Bloqueo de temas confidenciales (`policy.blocked_topics`):** Cualquier término confidencial declarado en tu configuración marca la señal de evidencia en rojo y bloquea la validación (`exit 2`).

## Límites conocidos

- La guardia evalúa patrones sobre comandos y rutas de archivo; no sustituye revisar lo que apruebas ejecutar en tu terminal ni controla extensiones instaladas en tu navegador.
- Nunca pegues tokens ni claves API en el chat ni dentro de `ombra.json`. Si utilizas un adaptador OAuth externo como Composio, gestiona la sesión fuera del repositorio.

## Reporte de Vulnerabilidades

Si encuentras una vulnerabilidad en el motor o en la guardia, repórtala de forma privada mediante **GitHub Security Advisories** en `https://github.com/andres89018-hash/linkedin-ombra/security/advisories/new` o escribe a `hola@soyandresvalero.com` sin adjuntar credenciales reales.
