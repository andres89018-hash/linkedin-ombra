# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Unit tests for deterministic evidence gate (`ombra verify-evidence`)."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from ombra.cli import main
from ombra.evidence_gate import redact_unverified_claims, verify_draft_evidence


class TestEvidenceGate(unittest.TestCase):
    def test_verified_claims_pass_strict_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            canon = Path(tmp) / "canon.md"
            canon.write_text("SAGA mapea +900 espacios y Ombra pasa 67/67 tests con $40 pack.", encoding="utf-8")
            draft = "En SAGA ya mapeamos +900 espacios turisticos y validamos 67/67 tests por $40."
            res = verify_draft_evidence(draft, [canon])
            self.assertTrue(res["ready_to_publish"])
            self.assertEqual(res["verified_claims"], 3)
            self.assertEqual(res["unverified_claims"], 0)
            self.assertEqual(res["coverage_pct"], 100.0)

    def test_unverified_figure_and_em_dash_flagged_and_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            canon = Path(tmp) / "canon.md"
            canon.write_text("Comision oficial SAGA: 5%.", encoding="utf-8")
            draft = "La comision es 5% — pero crecimos 420% en ventas."
            res = verify_draft_evidence(draft, [canon])
            self.assertFalse(res["ready_to_publish"])
            self.assertEqual(res["verified_claims"], 1)
            self.assertEqual(res["unverified_claims"], 1)
            self.assertEqual(res["em_dashes_found"], 1)

            redacted = redact_unverified_claims(draft, [canon])
            self.assertIn("5%", redacted)
            self.assertIn("[FALTA_EVIDENCIA: 420%]", redacted)
            self.assertNotIn("—", redacted)

    def test_cli_verify_evidence_strict_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            canon = Path(tmp) / "canon.md"
            canon.write_text("Meta verificada: 94% cache hit.", encoding="utf-8")
            bad_draft = Path(tmp) / "bad.md"
            bad_draft.write_text("Logramos 94% cache hit y 88x velocidad.", encoding="utf-8")
            out_safe = Path(tmp) / "safe.md"

            code = main(
                [
                    "verify-evidence",
                    str(bad_draft),
                    "--canon",
                    str(canon),
                    "--redact-out",
                    str(out_safe),
                    "--strict",
                    "--json",
                ]
            )
            self.assertEqual(code, 2)
            self.assertTrue(out_safe.is_file())
            self.assertIn("[FALTA_EVIDENCIA: 88x]", out_safe.read_text(encoding="utf-8"))

            good_draft = Path(tmp) / "good.md"
            good_draft.write_text("Logramos 94% cache hit en produccion.", encoding="utf-8")
            code_ok = main(["verify-evidence", str(good_draft), "--canon", str(canon), "--strict"])
            self.assertEqual(code_ok, 0)


if __name__ == "__main__":
    unittest.main()
