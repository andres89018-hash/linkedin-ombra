# Agentes Visuales Incluidos en `linkedin-ombra` (desde v0.9.1)

A partir de la versión **`v0.9.1`**, `linkedin-ombra` incluye las versiones públicas y adaptables de los **dos agentes de diseño visual** que Andrés Valero utiliza en la producción de sus propios posts de LinkedIn:

| Agente | Especialidad | Skill en el repo | Qué resuelve en tus posts |
|---|---|---|---|
| **Helen (2D)** | Dirección Editorial 2D y UX | `skills/ombra-helen-2d/SKILL.md` | Pósters editoriales limpios, desgloses guardables (Lámina 2), contraste >= 4,5:1 y cero ruido visual |
| **Marco (3D)** | Arte 3D y Movimiento Cinético | `skills/ombra-marco-3d/SKILL.md` | Ganchos 3D en 3 actos (`1080×1350 · 30 fps`), profundidad real con sombras/luz y exportación a video `.webm`/`.mp4` |

## Cómo trabajan juntos (Arquitectura Híbrida de 2 Actos / 2 Láminas)
1. **Marco (Acto 1 / Lámina 1):** crea el gancho visual 3D con menos de 22 palabras que frena el scroll en el primer segundo sin sonido.
2. **Helen (Acto 2 / Lámina 2):** entrega el desglose editorial completo (módulos `01/02/03`, KPIs y cita) que dispara los **guardados (saves)** y el tiempo de lectura.

## Cómo adaptarlos a tu propia marca
1. Configura tu color de marca en `ombra-workspace/ombra.json` (`visual.accent_hex`) o usa una paleta predefinida (`violet`, `teal`, `cobalt`, `amber`, `linkedin_gold`).
2. Pídele a tu agente (Claude Code, Cursor, Codex o Antigravity):
   - *"Usa `ombra-helen-2d` para diseñar la lámina editorial de este post con mi color de marca."*
   - *"Usa `ombra-marco-3d` para prototipar un gancho 3D de 7 segundos a 30 fps para este post."*
3. Si quieres proponer mejoras o nuevos estilos para Helen o Marco, abre un hilo en **GitHub Discussions** o un **Issue** en el repositorio.
