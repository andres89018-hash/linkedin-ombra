# Cómo contribuir y proponer mejoras en `linkedin-ombra`

`linkedin-ombra` es código abierto bajo licencia MIT. Si lo probaste y ves algo que se puede hacer más claro, más útil o menos robótico, nos interesa escucharte.

## 3 formas rápidas de aportar (sin necesidad de saber programar)

1. **Deja una crítica o idea en GitHub Discussions:** abre un hilo en la pestaña **Discussions** del repositorio contando tu nicho, qué te frenó y qué te gustaría ver en Ombra.
2. **Abre un Issue guiado:** ve a la pestaña **Issues → New issue** y elige **Proponer mejora o crítica** o **Reportar error**.
3. **Envía un Pull Request (para desarrolladores):**
   - Mantén **0 dependencias externas** en `src/ombra/` (Python >= 3.10 estándar).
   - Agrega o actualiza pruebas en `tests/` y verifica que todo pase antes de abrir el PR:
     ```bash
     PYTHONPATH=src python -m unittest discover -s tests
     ```
   - Nunca incluyas credenciales, tokens ni tu carpeta privada `ombra-workspace/`.
