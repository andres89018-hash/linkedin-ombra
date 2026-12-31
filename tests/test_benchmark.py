"""Tests for v0.9.0 Niche Benchmark & Anti-Corporate Unlock Engine."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ombra.benchmark import apply_niche_benchmark, validate_benchmark_spec


def _valid_spec() -> dict:
    return {
        "niches": ["educación", "innovación", "tecnología"],
        "blocker": "muy_profesional",
        "references": [
            {
                "name": "Referente Global",
                "url": "https://www.linkedin.com/in/referente-global/",
                "tier": "tier_1",
                "niche": "tecnología",
                "what_works": "Abre con un error concreto en primera persona.",
                "what_not_to_copy": "No copiar su jerga en inglés puro.",
                "your_angle": "Traducirlo a casos reales de LatAm.",
            },
            {
                "name": "Referente LatAm",
                "url": "https://www.linkedin.com/in/referente-latam/",
                "tier": "tier_2",
                "niche": "innovación",
                "what_works": "Diagramas cortos y preguntas humanas.",
                "what_not_to_copy": "No publicar 2 veces al día.",
                "your_angle": "Enfoque práctico paso a paso.",
            },
            {
                "name": "Referente Local",
                "url": "https://www.linkedin.com/in/referente-local/",
                "tier": "tier_3",
                "niche": "educación",
                "what_works": "Historias reales con estudiantes.",
                "what_not_to_copy": "No usar párrafos de 10 líneas.",
                "your_angle": "Unir educación con herramientas de IA reales.",
            },
        ],
    }


class TestNicheBenchmark(unittest.TestCase):
    def test_rejects_invented_or_invalid_linkedin_urls(self) -> None:
        spec = _valid_spec()
        spec["references"][0]["url"] = "https://example.com/fake-profile"
        errors = validate_benchmark_spec(spec)
        self.assertTrue(any("URL real de LinkedIn" in e for e in errors))

    def test_requires_minimum_three_references(self) -> None:
        spec = _valid_spec()
        spec["references"] = spec["references"][:2]
        errors = validate_benchmark_spec(spec)
        self.assertTrue(any("al menos 3 referentes" in e for e in errors))

    def test_applies_benchmark_and_seeds_circle_without_duplicates(self) -> None:
        spec = _valid_spec()
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            res1 = apply_niche_benchmark(spec, ws)
            self.assertTrue(res1["ok"], res1)
            self.assertEqual(res1["added_to_circle"], 3)
            self.assertTrue((ws / "memoria" / "referentes.json").exists())
            self.assertTrue((ws / "memoria" / "benchmark-nicho.md").exists())
            circle = json.loads((ws / "memoria" / "circulo.json").read_text(encoding="utf-8"))
            self.assertEqual(len(circle["accounts"]), 3)

            # Re-running does not duplicate circle entries
            res2 = apply_niche_benchmark(spec, ws)
            self.assertEqual(res2["added_to_circle"], 0)


if __name__ == "__main__":
    unittest.main()
