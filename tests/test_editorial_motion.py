"""Tests for the Living Editorial Motion Engine (v0.8.0)."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from ombra.editorial_motion import (
    build_editorial_motion,
    resolve_editorial_theme,
    validate_editorial_spec,
)


def _sample_three_cards_spec() -> dict:
    return {
        "slug": "test-editorial-poster",
        "theme": "violet",
        "layout": "three_cards",
        "fx": "proximity_grid",
        "eyebrow_left": "PRODUCTO CON IA",
        "eyebrow_right": "6 HERRAMIENTAS GRATIS",
        "headline_parts": [
            [["Menos demos para aplaudir.", False]],
            [["Más sistemas que ", False], ["aguanten personas.", True]],
        ],
        "subtitle": "Sistemas pensados para uso real en producción.",
        "cards": [
            {"kicker": "01 · UNO", "title": "Primera tarjeta", "body": "Detalle claro.", "pill": "UNO"},
            {"kicker": "02 · DOS", "title": "Segunda tarjeta", "body": "Detalle claro.", "pill": "DOS"},
            {"kicker": "03 · TRES", "title": "Tercera tarjeta", "body": "Detalle claro.", "pill": "TRES"},
        ],
        "quote_lines": [
            [["“Menos ruido y más ", False], ["sistemas reales.”", True]],
        ],
        "quote_author": "Autor de prueba",
        "quote_meta": "2027",
        "footer_left": "Criterio primero.",
        "footer_right": "AUTOR",
    }


class TestEditorialMotion(unittest.TestCase):
    def test_blocks_debug_placeholders_in_visuals(self) -> None:
        spec = _sample_three_cards_spec()
        spec["cards"][0]["body"] = "Dato pendiente [FALTA_EVIDENCIA] en producción."
        errors = validate_editorial_spec(spec)
        self.assertTrue(any("FALTA_EVIDENCIA" in e for e in errors))

    def test_custom_hex_theme_resolution(self) -> None:
        theme = resolve_editorial_theme(None, accent_hex="#25D7C4")
        self.assertEqual(theme["accent"], "#25D7C4")
        self.assertIn("rgba(37, 215, 196", theme["auroraA"])

    def test_builds_living_editorial_html_with_embed_and_exporter(self) -> None:
        spec = _sample_three_cards_spec()
        with tempfile.TemporaryDirectory() as tmp:
            res = build_editorial_motion(spec, Path(tmp))
            self.assertTrue(res["ok"], res)
            out_path = Path(res["html_path"])
            self.assertTrue(out_path.exists())
            content = out_path.read_text(encoding="utf-8")
            self.assertIn("drawLivingBackdrop", content)
            self.assertIn("drawSpecularSweep", content)
            self.assertIn("captureStream", content)
            self.assertIn('get("embed") === "1"', content)


if __name__ == "__main__":
    unittest.main()
