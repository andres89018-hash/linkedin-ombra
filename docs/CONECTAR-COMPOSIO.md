# Conectar LinkedIn con Composio OAuth (Auditoría Oficial)

`linkedin-ombra` puede leer tu perfil real de LinkedIn mediante **Composio OAuth oficial** para ejecutar una auditoría de 100 puntos **sin scraping ni cookies: el clic final es tuyo**.

- **Solo lectura**: usa `LINKEDIN_GET_MY_INFO` para obtener tu línea base real.
- **Cero cookies ni automatización**: nunca toca `li_at`, nunca abre un navegador automatizado ni publica por ti.
- **100% opcional**: si prefieres trabajar offline, puedes pegar tu titular y sección Acerca de manualmente o importar un CSV de LinkedIn.

---

## Paso 1: Instalar Composio CLI e iniciar sesión

Instala la CLI oficial de Composio y autentica tu cuenta:

```bash
pip install composio-core
composio login
```

También puedes usar `npx composio-core@latest login` si prefieres Node.js.

## Paso 2: Conectar LinkedIn vía OAuth oficial

Autoriza tu cuenta de LinkedIn desde el flujo OAuth oficial y verifica que la conexión quede activa:

```bash
composio link linkedin
composio connections list
```

Cuando `composio connections list` muestre `linkedin` con estado activo, tu agente (Claude Code, Antigravity, Cursor o Codex) podrá consultar tu perfil en modo solo lectura.

## Paso 3: Ejecutar `sync-composio` en `linkedin-ombra`

Desde la raíz del repositorio `linkedin-ombra`, ejecuta:

```bash
python run.py sync-composio
```

(Si instalaste el paquete con `pip install -e .`, `ombra sync-composio` es equivalente.)

Este comando:
1. Descarga tu perfil actual de LinkedIn en modo solo lectura (`LINKEDIN_GET_MY_INFO`).
2. Calcula tu puntuación SEO de perfil sobre 100 puntos.
3. Guarda la instantánea en `ombra-workspace/` e inyecta correcciones concretas en `ombra-workspace/ROADMAP.md`.

## Paso 4: Aislamiento multi-usuario y por cliente en Claude Code

Si eres consultor, fundador o manejas más de una cuenta de LinkedIn, mantén cada perfil aislado en su propia carpeta y sesión de Claude Code usando `--workspace`:

```bash
# Cliente A (en su propia carpeta o sesión dedicada)
python run.py sync-composio --workspace ./clientes/cliente-a/ombra-workspace

# Cliente B (carpeta y sesión separadas)
python run.py sync-composio --workspace ./clientes/cliente-b/ombra-workspace
```

Recomendación operativa:
- Abre una sesión dedicada de Claude Code por cada carpeta de cliente.
- Verifica con `composio connections list` que la cuenta OAuth activa corresponde al cliente antes de correr `sync-composio`.
- Así garantizas que las pruebas, voz, borradores y perfiles nunca se mezclen entre cuentas.

## Paso 5: Alternativa 100% offline (sin Composio)

Composio es completamente opcional. Si no deseas conectar OAuth:
- Pega tu titular actual, sección Acerca de y contexto básico durante `ombra-iniciar` y ejecuta `python run.py score-profile`.
- O exporta tus métricas en CSV/JSON desde LinkedIn y ejecuta `python run.py analyze-export`.

---

## English Quick Reference

Connect LinkedIn safely via official **Composio OAuth** (read-only `LINKEDIN_GET_MY_INFO`, no scraping or session cookies: final click is yours):

1. **Install and sign in**: `pip install composio-core && composio login`
2. **Link LinkedIn via OAuth**: `composio link linkedin` and verify with `composio connections list`
3. **Sync and audit baseline**: `python run.py sync-composio` (or `ombra sync-composio` if installed via `pip install -e .`) to pull your live profile, compute the 100-point SEO score, and inject real fixes into `ombra-workspace/ROADMAP.md`.
4. **Multi-client isolation in Claude Code**: run a dedicated Claude Code session/folder per client with `--workspace ./path/to/ombra-workspace` so accounts and proofs never mix.
5. **100% optional**: without Composio, Ombra works fully offline by pasting your current headline/About (`python run.py score-profile`) or analyzing a LinkedIn CSV export (`python run.py analyze-export`).

---

*linkedin-ombra · MIT License · Andrés Valero · soyandresvalero.com*
