"""Comprehensive deterministic test suite for linkedin-ombra (0 network, 0 external deps)."""

from __future__ import annotations

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

from ombra.config import DEFAULT_CONFIG, load_config, resolve_paths, save_config, validate_config


def _run_cli(argv: list[str], stdin_text: str | None = None) -> tuple[int, str, str]:
    from ombra.cli import main as cli_main

    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    old_stdin = None
    try:
        if stdin_text is not None:
            import sys

            old_stdin = sys.stdin
            sys.stdin = io.StringIO(stdin_text)
        with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
            rc = cli_main(argv)
    finally:
        if old_stdin is not None:
            import sys

            sys.stdin = old_stdin
    return rc, stdout_buf.getvalue(), stderr_buf.getvalue()


class TestConfigContract(unittest.TestCase):
    def test_default_config_requires_full_name(self) -> None:
        errs = validate_config(DEFAULT_CONFIG)
        self.assertTrue(any("full_name" in e for e in errs))

    def test_save_and_load_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = json.loads(json.dumps(DEFAULT_CONFIG))
            cfg["identity"]["full_name"] = "César Ejemplo"
            save_config(cfg, workspace=tmp)
            loaded = load_config(workspace=tmp)
            self.assertEqual(loaded["identity"]["full_name"], "César Ejemplo")
            self.assertEqual(loaded["policy"]["max_hashtags"], 0)
            paths = resolve_paths(tmp)
            self.assertTrue(paths.config_file.exists())

    def test_invalid_objective_and_speed_rejected(self) -> None:
        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["identity"]["full_name"] = "Persona Demo"
        cfg["objective"]["primary"] = "hacerse_viral"
        cfg["cadence"]["speed"] = "24x7"
        errs = validate_config(cfg)
        self.assertGreaterEqual(len(errs), 2)

    def test_k05_incompatible_schema_version_raises_value_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "ombra.json"
            cfg = json.loads(json.dumps(DEFAULT_CONFIG))
            cfg["schema_version"] = "2.0.0"
            cfg["identity"]["full_name"] = "Persona Demo"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_config(workspace=tmp)


class TestHumanizerAndFingerprint(unittest.TestCase):
    def test_clean_text_strips_zero_width_and_counts_em_dash(self) -> None:
        from ombra.humanizer import clean_text

        dirty = "Texto\u200b limpio\ufeff con raya \u2014 larga\r\nsegunda línea."
        res = clean_text(dirty)
        self.assertNotIn("\u200b", res["cleaned"])
        self.assertNotIn("\ufeff", res["cleaned"])
        self.assertGreaterEqual(res["removed_zero_width"], 2)
        self.assertGreaterEqual(res["em_dashes_found"], 1)

    def test_evaluate_post_blocks_slop_links_hashtags_and_blocked_topics(self) -> None:
        from ombra.humanizer import evaluate_post

        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["identity"]["full_name"] = "Elena Morales"
        cfg["policy"]["blocked_topics"] = ["ProyectoSecretoX"]

        bad_post = (
            "En el mundo actual, la inteligencia artificial está transformando la sinergia corporativa \u2014 "
            "sin lugar a dudas un cambio disruptivo para ProyectoSecretoX.\n\n"
            'Mira nuestro sitio en https://ejemplo.com y comenta "QUIERO" abajo.\n\n'
            "#IA #Disruptivo #Futuro"
        )
        res = evaluate_post(bad_post, config=cfg)
        self.assertFalse(res["ok"])
        self.assertEqual(res["verdict"], "rehacer")
        joined_errors = " ".join(res["errors"]).lower()
        self.assertTrue("raya" in joined_errors or "huella" in joined_errors)
        self.assertTrue("proyectosecretox" in joined_errors or "bloqueado" in joined_errors)

    def test_evaluate_post_accepts_clean_first_person_post_and_detects_missing_evidence_tag(self) -> None:
        from ombra.humanizer import evaluate_post

        clean_post = (
            "La semana pasada revisé con un cliente industrial por qué su equipo comercial tardaba cuatro días "
            "en enviar una cotización estándar.\n\n"
            "El problema no era falta de CRM ni falta de personal. Tenían las reglas de descuento repartidas "
            "en tres hojas de cálculo distintas y nadie confiaba en el margen final.\n\n"
            "Cuando unificamos la tabla de precios con validación automática antes de generar el documento, "
            "el tiempo de respuesta bajó a [FALTA_EVIDENCIA: minutos exactos medidos en piloto].\n\n"
            "En tu operación comercial, ¿dónde se sigue escapando más tiempo entre la consulta y la propuesta?"
        )
        res_publish = evaluate_post(clean_post, config=DEFAULT_CONFIG)
        self.assertFalse(res_publish["ok"])
        self.assertEqual(len(res_publish["missing_markers"]), 1)

        res_draft = evaluate_post(clean_post, config=DEFAULT_CONFIG, allow_missing_evidence=True)
        self.assertTrue(res_draft["ok"], msg=f"Unexpected errors: {res_draft['errors']}")
        self.assertGreaterEqual(res_draft["score"], 75)

    def test_c01_relleno_vs_bueno_corto_weighted_scoring(self) -> None:
        from ombra.humanizer import evaluate_post

        relleno = (
            "Ayer me reuní con el equipo de producto y hablamos sobre prioridades del trimestre.\n\n"
            "Estuvimos viendo varios temas importantes para seguir avanzando en los próximos meses "
            "y mejorar la comunicación entre áreas internas.\n\n"
            "Creo que es muy valioso alinear objetivos y seguir aprendiendo todos juntos."
        )
        bueno_corto = (
            "Ayer rompimos el despliegue de pagos por confiar en un campo opcional.\n\n"
            "Cuando puse una validación estricta antes del merge, el problema desapareció.\n\n"
            "¿Qué validación dura te salvó la semana?"
        )
        r_bad = evaluate_post(relleno, config=DEFAULT_CONFIG)
        r_good = evaluate_post(bueno_corto, config=DEFAULT_CONFIG)
        self.assertIn(r_bad["verdict"], ("revisar", "rehacer"))
        self.assertEqual(r_good["verdict"], "pasa")
        self.assertGreater(r_good["score"], r_bad["score"])
        self.assertEqual(r_good["red_signals"], 0)

    def test_c02_lint_post_strict_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            revisar_path = Path(tmp) / "revisar.txt"
            revisar_path.write_text(
                "Ayer revisamos el flujo interno con mi equipo y encontramos varios ajustes pendientes "
                "para ordenar las entregas del trimestre sin depender de recordatorios manuales.",
                encoding="utf-8",
            )
            pasa_path = Path(tmp) / "pasa.txt"
            pasa_path.write_text(
                "Ayer rompimos el despliegue de pagos por confiar en un campo opcional.\n\n"
                "Cuando puse una validación estricta antes del merge, el problema desapareció.\n\n"
                "¿Qué validación dura te salvó la semana?",
                encoding="utf-8",
            )
            rc_rev, _, _ = _run_cli(["lint-post", str(revisar_path), "--strict"])
            rc_ok, _, _ = _run_cli(["lint-post", str(pasa_path), "--strict"])
            self.assertEqual(rc_rev, 2)
            self.assertEqual(rc_ok, 0)

    def test_c03_short_post_passes_with_notes_and_overlong_fails(self) -> None:
        from ombra.humanizer import evaluate_post

        short_post = (
            "Ayer quitamos una reunión diaria que no resolvía ningún bloqueo.\n\n"
            "Ahora publicamos el estado escrito a las nueve.\n\n"
            "¿Qué reunión quitarías hoy?"
        )
        res_short = evaluate_post(short_post, config=DEFAULT_CONFIG)
        self.assertTrue(res_short["ok"])
        self.assertTrue(res_short["notes"])

        long_post = "Ayer revisé un sistema real. " * 120 + "\n\n¿Cómo lo resuelven?"
        res_long = evaluate_post(long_post, config=DEFAULT_CONFIG)
        self.assertFalse(res_long["ok"])
        self.assertEqual(res_long["signals"]["higiene_alcance"]["status"], "rojo")

    def test_c04_inflected_slop_caught(self) -> None:
        from ombra.humanizer import evaluate_post

        post = (
            "Ayer estuvimos creando sinergias entre áreas mientras seguíamos potenciando el resultado.\n\n"
            "¿Cómo organizan las prioridades en tu equipo?"
        )
        res = evaluate_post(post, config=DEFAULT_CONFIG)
        self.assertNotEqual(res["verdict"], "pasa")
        self.assertEqual(res["signals"]["lexico_slop"]["status"], "rojo")

    def test_c05_all_four_unicode_dashes_flagged(self) -> None:
        from ombra.humanizer import evaluate_post

        for dash in ("\u2012", "\u2013", "\u2014", "\u2015"):
            post = f"Ayer revisé un caso {dash} y lo arreglamos rápido.\n\n¿Te ha pasado?"
            res = evaluate_post(post, config=DEFAULT_CONFIG)
            self.assertEqual(res["signals"]["huellas_ia"]["status"], "rojo", msg=f"Dash U+{ord(dash):04X} missed")

    def test_c06_evidence_warning_with_and_without_proofs(self) -> None:
        from ombra.humanizer import evaluate_post

        post = (
            "Ayer cerramos un reporte clave: 12 clientes en 3 meses.\n\n"
            "El equipo ordenó el proceso antes de escalar.\n\n"
            "¿Qué métrica sigues cada viernes?"
        )
        r_missing = evaluate_post(post, config=DEFAULT_CONFIG, proofs_text="")
        r_matched = evaluate_post(
            post,
            config=DEFAULT_CONFIG,
            proofs_text="Cerramos 12 Clientes nuevos en 3 meses.",
        )
        self.assertEqual(r_missing["signals"]["evidencia"]["status"], "amarillo")
        self.assertEqual(r_matched["signals"]["evidencia"]["status"], "verde")

    def test_c07_trailing_emoji_after_question_passes_closing_trigger(self) -> None:
        from ombra.humanizer import evaluate_post

        post = (
            "Ayer reduje dos pasos manuales en nuestro tablero de entregas.\n\n"
            "La claridad ahorró discusiones largas el resto de la semana.\n\n"
            "¿Qué cambiarías hoy? 😀"
        )
        res = evaluate_post(post, config=DEFAULT_CONFIG)
        self.assertEqual(res["signals"]["higiene_alcance"]["status"], "verde")

    def test_c08_broetry_error_vs_normal_double_newline_blocks(self) -> None:
        from ombra.humanizer import evaluate_post

        broetry = (
            "Ayer aprendí algo duro.\n"
            "No fue el código.\n"
            "No fue el presupuesto.\n"
            "Fue el proceso interno.\n"
            "Lo simplifiqué en minutos.\n"
            "Todo volvió a fluir.\n"
            "¿Te pasó igual?"
        )
        normal = (
            "Ayer aprendí algo duro sobre nuestros despliegues semanales en producción.\n\n"
            "Cuando quitamos dos aprobaciones redundantes y dejamos una validación automática, el equipo ganó foco.\n\n"
            "¿Qué freno quitaste este mes?"
        )
        r_b = evaluate_post(broetry, config=DEFAULT_CONFIG)
        r_n = evaluate_post(normal, config=DEFAULT_CONFIG)
        self.assertEqual(r_b["signals"]["ritmo"]["status"], "rojo")
        self.assertEqual(r_n["signals"]["ritmo"]["status"], "verde")

    def test_c09_allow_markdown_permits_bold(self) -> None:
        from ombra.humanizer import evaluate_post

        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["policy"]["allow_markdown"] = True
        post = (
            "Ayer medí **dos fallos reales** antes del lanzamiento.\n\n"
            "La revisión previa evitó un bloqueo de fin de semana.\n\n"
            "¿Qué revisas primero antes de publicar?"
        )
        res = evaluate_post(post, config=cfg)
        self.assertEqual(res["signals"]["huellas_ia"]["status"], "verde")

    def test_c10_compare_to_fingerprint_handles_none_values(self) -> None:
        from ombra.fingerprint import compare_to_fingerprint

        out = compare_to_fingerprint(
            "texto de prueba",
            {"emojis_per_100w": None, "median_sentence_words": None},
        )
        self.assertIsInstance(out, list)

    def test_fingerprint_extraction_and_comparison(self) -> None:
        from ombra.fingerprint import compare_to_fingerprint, extract_fingerprint

        sample_a = (
            "Cuando audito un flujo operativo, primero miro dónde la gente copia datos a mano entre dos pantallas. "
            "Casi siempre encuentro ahí el cuello de botella real. No hace falta comprar cinco herramientas nuevas "
            "si todavía tienes tres criterios distintos para aprobar un pedido. Prefiero medir una semana completa "
            "con el equipo en vivo antes de escribir una sola línea de automatización."
        )
        sample_b = (
            "Ayer cerramos la revisión trimestral con un equipo de doce personas. Descubrimos que la mitad de las "
            "reuniones internas existían solo para confirmar estados que deberían verse en un tablero limpio. "
            "Quitamos dos reportes manuales, dejamos una regla clara de escalamiento y recuperamos cuatro horas "
            "por semana para hablar con clientes reales. ¿Qué reunión de tu semana existe solo por falta de visibilidad?"
        )
        fp = extract_fingerprint([sample_a, sample_b])
        self.assertGreaterEqual(fp["word_count"], 120)
        self.assertIn(fp["pronoun_style"], ("tu", "usted", "vos", "en"))
        warnings = compare_to_fingerprint("Texto con exceso de emojis 🚀🔥💡🎉✨🌟 para probar deriva.", fp)
        self.assertIsInstance(warnings, list)

    def test_piel_y_tension_warns_on_flat_opening_and_textbook_list(self) -> None:
        from ombra.humanizer import evaluate_post

        textbook_post = (
            "Hoy terminé de documentar mi marco de trabajo para equipos de datos y operaciones modernas.\n\n"
            "1. Filtrado inicial: clasificar la información de entrada según su origen y calidad general.\n\n"
            "2. Interpretación de señales: traducir los reportes en decisiones ejecutivas para cada área.\n\n"
            "3. Guardia operativa: mantener reglas de seguimiento constantes durante toda la semana.\n\n"
            "¿Qué parte de este proceso aplican hoy en tu organización?"
        )
        res = evaluate_post(textbook_post, config=DEFAULT_CONFIG)
        self.assertTrue(res["ok"], msg=f"Expected ok=True with warnings, got errors: {res['errors']}")
        self.assertEqual(res["signals"]["pliegue_movil"]["status"], "amarillo")
        self.assertEqual(res["signals"]["ritmo"]["status"], "amarillo")
        joined = " ".join(res["warnings"]).lower()
        self.assertIn("arranque tibio", joined)
        self.assertIn("manual 1-2-3", joined)


class TestCommentEngine(unittest.TestCase):
    def test_rejects_empty_openers_links_and_generic_questions(self) -> None:
        from ombra.comment_engine import lint_comment

        bad = "¡Excelente post! Totalmente de acuerdo contigo \u2014 míralo en https://miweb.com ¿Qué opinas?"
        res = lint_comment(bad)
        self.assertFalse(res["ok"])
        self.assertLess(res["score"], 60)

    def test_echo_detector_flags_parroting_and_passes_substantive_comment(self) -> None:
        from ombra.comment_engine import lint_comment

        target = (
            "Migramos cuatro servicios críticos de facturación a contenedores ligeros con pruebas deterministas "
            "antes de cada despliegue y redujimos los incidentes nocturnos de guardia."
        )
        parrot = (
            "Migramos cuatro servicios críticos de facturación a contenedores ligeros con pruebas deterministas "
            "antes de cada despliegue para reducir incidentes nocturnos."
        )
        res_parrot = lint_comment(parrot, target_post=target)
        self.assertFalse(res_parrot["ok"])

        good = (
            "Cuando hicimos un cambio parecido en pagos, el mayor alivio en las guardias no vino del contenedor "
            "sino de bloquear despliegues sin contrato de datos validado antes de tocar producción."
        )
        res_good = lint_comment(good, target_post=target, play="experiencia_directa")
        self.assertTrue(res_good["ok"], msg=f"Unexpected comment errors: {res_good['errors']}")
        self.assertEqual(res_good["score"], 100)

    def test_batch_rhythm_enforces_max_40_percent_questions(self) -> None:
        from ombra.comment_engine import lint_comment_batch

        q_items = [
            {"comment": "Cuando operas con equipos pequeños, automatizar la conciliación ahorra horas reales. ¿Cómo manejan los cierres hoy?"},
            {"comment": "En proyectos B2B esa fricción suele aparecer justo al pasar de demo a compras. ¿Cuánto tarda su ciclo promedio?"},
            {"comment": "Separar las reglas de negocio del modelo evita casi todos los errores costosos. ¿Qué validador usan en producción?"},
        ]
        res_fail = lint_comment_batch(q_items)
        self.assertFalse(res_fail["ok"])
        self.assertGreater(res_fail["question_ratio"], 0.4)

        balanced_items = [
            {"comment": "Cuando operas con equipos pequeños, automatizar la conciliación ahorra horas reales desde la primera semana de cierre."},
            {"comment": "En proyectos B2B esa fricción suele aparecer justo al pasar de la demo técnica a validación de compras y seguridad."},
            {"comment": "Separar las reglas de negocio del modelo evita los errores más caros. ¿Qué validación dura dejan siempre fuera del LLM?"},
        ]
        res_ok = lint_comment_batch(balanced_items)
        self.assertTrue(res_ok["ok"], msg=f"Batch errors: {res_ok['batch_errors']} / {res_ok['results']}")

    def test_c02_lint_comments_strict_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ok_file = Path(tmp) / "comments_ok.json"
            ok_file.write_text(
                json.dumps(
                    {
                        "comments": [
                            {"text": "Cuando operas con equipos pequeños, automatizar la conciliación ahorra horas reales desde la primera semana."},
                            {"text": "En proyectos B2B esa fricción suele aparecer justo al pasar de la demo técnica a validación de compras."},
                        ]
                    }
                ),
                encoding="utf-8",
            )
            rc, _, _ = _run_cli(["lint-comments", "--file", str(ok_file), "--strict"])
            self.assertEqual(rc, 0)


class TestAnalyzersAndGuard(unittest.TestCase):
    def test_profile_scorer_penalizes_dirty_slug_and_rewards_clean_profile(self) -> None:
        from ombra.analyzers import score_profile

        dirty = {
            "first_name": "Carlos Pérez MBA",
            "last_name": "CPX",
            "vanity_slug": "carlos-pérez-99887766",
            "headline": "Ayudo a empresas disruptivas con sinergia",
            "about": "Profesional apasionado.",
            "featured_count": 0,
            "experiences": ["Responsable de ventas."],
            "has_secondary_language": False,
            "has_custom_banner": False,
            "posts_last_30d": 0,
        }
        clean = {
            "first_name": "Carlos",
            "last_name": "Pérez",
            "vanity_slug": "carlosperez",
            "headline": "Director de Operaciones B2B | Reduzco tiempos de cotización y merma industrial",
            "about": (
                "En los últimos 8 años he liderado operaciones en 14 plantas manufactureras, reduciendo tiempos "
                "de despacho en 32% con tableros claros. Si buscas ordenar tu flujo operativo, agenda un diagnóstico."
            ),
            "featured_count": 2,
            "experiences": ["Reduje el ciclo de facturación de 9 a 2 días en 3 unidades regionales."],
            "has_secondary_language": True,
            "has_custom_banner": True,
            "posts_last_30d": 8,
        }
        s_dirty = score_profile(dirty)
        s_clean = score_profile(clean)
        self.assertGreater(s_clean["score"], s_dirty["score"] + 25)
        self.assertTrue(len(s_dirty["top_fixes"]) >= 1)

    def test_h04_profile_years_alone_fail_pruebas_verificables(self) -> None:
        from ombra.analyzers import score_profile

        prof = {
            "full_name": "Ana López",
            "vanity_slug": "analopez",
            "headline": "Líder de Operaciones B2B ayudando a equipos técnicos a entregar a tiempo",
            "about": "Yo trabajé en logística durante 2024 y también coordiné proyectos internos en 2025 para varias áreas.",
            "experiences": ["Gestión de proveedores en 2024 y 2025."],
            "featured_count": 1,
            "languages": ["es", "en"],
        }
        res = score_profile(prof)
        crit = {c["id"]: c for c in res["criteria"]}
        self.assertFalse(crit["pruebas_verificables"]["passed"])

    def test_h01_to_float_locale_parsing(self) -> None:
        from ombra.analyzers import _to_float

        self.assertEqual(_to_float("1,5"), 1.5)
        self.assertEqual(_to_float("1.234,56"), 1234.56)
        self.assertEqual(_to_float("1,234.56"), 1234.56)
        self.assertEqual(_to_float("1.234"), 1234.0)

    def test_h02_unquoted_decimal_comma_csv_emits_warning(self) -> None:
        from ombra.analyzers import analyze_metrics_csv

        csv_bad = (
            "title,pillar,impressions,reactions,comments,reposts,engagement_rate\n"
            "Post Uno,terreno,1000,20,5,1,2,6%\n"
        )
        res = analyze_metrics_csv(csv_bad)
        self.assertTrue(res.get("warnings"))

    def test_dm_triage_and_transcript_verifier_and_metrics_csv(self) -> None:
        from ombra.analyzers import analyze_metrics_csv, chunk_and_verify_transcript, triage_dms

        dms = triage_dms(
            [
                {"sender": "Ana Directora", "text": "Hola, vimos tu caso sobre tiempos de cotización y queremos cotizar un diagnóstico para nuestro equipo comercial este mes."},
                {"sender": "Crypto Bot", "text": "Guaranteed 500% ROI passive income crypto USDT airdrop click http://scam.xyz now!"},
            ]
        )
        self.assertEqual(dms["total"], 2)

        srt = (
            "1\n00:00:01,000 --> 00:00:06,000\n"
            "El software bueno absorbe el desorden del operador y lo ordena por detrás.\n\n"
            "2\n00:00:07,000 --> 00:00:12,000\n"
            "Nunca delegues una regla contable crítica a una respuesta probabilística.\n"
        )
        rec = chunk_and_verify_transcript(
            srt,
            quotes=[
                "absorbe el desorden del operador",
                "frase inventada que no existe en el audio",
            ],
        )
        self.assertGreaterEqual(len(rec["chunks"]), 1)
        verified_map = {q["quote"]: q["verified"] for q in rec["verified_quotes"]}
        self.assertTrue(verified_map["absorbe el desorden del operador"])
        self.assertFalse(verified_map["frase inventada que no existe en el audio"])

        csv_data = (
            "date,pillar,impressions,reactions,comments,saves\n"
            "2026-12-01,terreno,1850,42,9,11\n"
            "2026-12-04,arquitectura,2400,55,12,24\n"
            "2026-12-08,opinion_generica,410,6,0,0\n"
        )
        metrics = analyze_metrics_csv(csv_data)
        self.assertEqual(metrics["total_posts"], 3)
        self.assertGreater(metrics["median_impressions"], 1000)

    def test_i01_srt_preserves_00_05_00_marker(self) -> None:
        from ombra.analyzers import chunk_and_verify_transcript

        srt = (
            "1\n00:00:01,000 --> 00:00:05,000\nInicio del episodio.\n\n"
            "2\n00:05:00,000 --> 00:05:08,000\nPunto clave de arquitectura.\n\n"
            "3\n00:12:30,000 --> 00:12:40,000\nCierre con aprendizaje.\n"
        )
        res = chunk_and_verify_transcript(srt)
        markers = [c["marker"] for c in res["chunks"]]
        self.assertIn("[00:05:00]", markers)

    def test_i02_empty_transcript_returns_ok_true(self) -> None:
        from ombra.analyzers import chunk_and_verify_transcript

        res = chunk_and_verify_transcript("   \n  ")
        self.assertTrue(res.get("ok"))

    def test_i03_chunk_transcript_dict_quotes_json_exits_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tr = Path(tmp) / "t.txt"
            tr.write_text("Hola mundo desde un transcript real.", encoding="utf-8")
            qfile = Path(tmp) / "quotes.json"
            qfile.write_text(json.dumps({"not": "a list"}), encoding="utf-8")
            rc, _, err = _run_cli(["chunk-transcript", str(tr), "--quotes-json", str(qfile)])
            self.assertEqual(rc, 1)
            self.assertIn("lista", err.lower())

    def test_d01_to_d04_security_guard_cli_and_hook(self) -> None:
        rc_allow, _, _ = _run_cli(["guard-check", "python run.py sync-composio"])
        self.assertEqual(rc_allow, 0)

        rc_ask, _, _ = _run_cli(["guard-check", "composio execute LINKEDIN_CREATE_POST"])
        self.assertEqual(rc_ask, 1)

        rc_deny, _, _ = _run_cli(["guard-check", 'python -c "open(\'.env\').read()"'])
        self.assertEqual(rc_deny, 2)

        hook_payload = json.dumps({"tool_input": {"command": "echo $li_at"}})
        rc_hook, out_hook, _ = _run_cli(["guard-check", "--hook"], stdin_text=hook_payload)
        self.assertEqual(rc_hook, 0)
        parsed = json.loads(out_hook)
        self.assertEqual(parsed["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_k02_validate_outreach_cli_invite_and_dm(self) -> None:
        rc_inv_ok, _, _ = _run_cli(
            ["validate-outreach", "-", "--kind", "invite"],
            stdin_text="Hola Sofía, vi tu nota sobre pruebas en producción y coincido en validar datos antes.",
        )
        self.assertEqual(rc_inv_ok, 0)

        rc_inv_bad, _, _ = _run_cli(
            ["validate-outreach", "-", "--kind", "invite"],
            stdin_text="Hola Sofía, mira mi web https://ejemplo.com",
        )
        self.assertEqual(rc_inv_bad, 2)

        rc_dm_ok, _, _ = _run_cli(
            ["validate-outreach", "-", "--kind", "dm"],
            stdin_text="Gracias por conectar. Me gustó tu enfoque para bajar tiempos de cierre sin sumar herramientas.",
        )
        self.assertEqual(rc_dm_ok, 0)


class TestCliOnboardingRoadmapAndErrors(unittest.TestCase):
    def test_b02_init_from_preset_json_file(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        preset_file = repo_root / "presets" / "executive-founder-b2b.json"
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "preset-ws"
            rc, _, _ = _run_cli(["init", "--workspace", str(ws), "--preset", str(preset_file), "--json"])
            self.assertEqual(rc, 0)
            cfg = load_config(ws)
            self.assertEqual(cfg["identity"]["full_name"], "Elena Paredes")

    def test_b06_version_flag(self) -> None:
        from ombra import __version__

        rc, out, _ = _run_cli(["--version"])
        self.assertEqual(rc, 0)
        self.assertIn(f"linkedin-ombra {__version__}", out)

    def test_b07_missing_file_friendly_spanish_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "no-existe.json"
            rc, _, err = _run_cli(["lint-comments", "--file", str(missing)])
            self.assertEqual(rc, 1)
            self.assertNotIn("Errno 2", err)
            self.assertIn("no-existe.json", err)

    def test_k06_second_init_preserves_roadmap_unless_regenerate(self) -> None:
        from ombra.onboarding import initialize_workspace

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "rm-ws"
            initialize_workspace(workspace=ws, preset="executive-founder-b2b", answers={"full_name": "Ana Demo"})
            paths = resolve_paths(ws)
            original = paths.roadmap_file.read_text(encoding="utf-8")
            marker = "\n<!-- MARCA_USUARIO_UNICA -->\n"
            paths.roadmap_file.write_text(original + marker, encoding="utf-8")

            initialize_workspace(workspace=ws, preset="executive-founder-b2b", force=False)
            self.assertIn("MARCA_USUARIO_UNICA", paths.roadmap_file.read_text(encoding="utf-8"))

            initialize_workspace(
                workspace=ws,
                preset="executive-founder-b2b",
                force=False,
                regenerate_roadmap=True,
            )
            self.assertNotIn("MARCA_USUARIO_UNICA", paths.roadmap_file.read_text(encoding="utf-8"))

    def test_l05_roadmap_weekly_minutes_exact_totals(self) -> None:
        from ombra.roadmap import generate_roadmap_md

        expected = {"minimo_viable": 60, "sostenible": 120, "empuje": 210}
        for speed, total in expected.items():
            cfg = json.loads(json.dumps(DEFAULT_CONFIG))
            cfg["identity"]["full_name"] = "Persona Demo"
            cfg["cadence"]["speed"] = speed
            md = generate_roadmap_md(cfg)
            nums = [int(m) for m in re.findall(r"\*\*(\d+)\s*min\*\*", md)]
            if nums:
                self.assertIn(total, nums + [sum(nums)])
            else:
                self.assertIn(f"{total}", md)


class TestEndToEndWorkspaceAndGenerators(unittest.TestCase):
    def test_init_presets_roadmap_ui_carousel_seo_and_cli(self) -> None:
        from ombra.carousel_pdf import build_carousel
        from ombra.onboarding import initialize_workspace
        from ombra.seo_mirror import build_seo_mirrors

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "cesar-workspace"
            res = initialize_workspace(
                workspace=ws,
                preset="executive-founder-b2b",
                answers={
                    "full_name": "César Ejemplo",
                    "role_or_business": "Consultoría de Operaciones y Estrategia B2B",
                    "objective": "clientes_b2b",
                    "audience": "Directores y dueños de empresas medianas en Latinoamérica",
                    "speed": "sostenible",
                    "website_url": "https://ejemplo-consultoria.com",
                    "booking_url": "https://cal.com/ejemplo/diagnostico",
                },
            )
            paths = resolve_paths(ws)
            self.assertTrue(paths.config_file.exists())
            self.assertTrue(paths.roadmap_file.exists())
            self.assertTrue(paths.studio_html_file.exists())
            self.assertTrue(paths.cockpit_html_file.exists())
            self.assertIn("30", paths.roadmap_file.read_text(encoding="utf-8"))
            self.assertIn("César Ejemplo", paths.studio_html_file.read_text(encoding="utf-8"))
            self.assertIsInstance(res, dict)

            # Re-initializing without force preserves memoria/ and creates .respaldo/
            custom_note = "HISTORIA VERIFICADA UNICA 12345"
            paths.pruebas_file.write_text(custom_note, encoding="utf-8")
            initialize_workspace(workspace=ws, preset="ai-tech-builder", force=False)
            self.assertEqual(paths.pruebas_file.read_text(encoding="utf-8"), custom_note)
            self.assertTrue(paths.respaldo_dir.exists())

            # Build zero-dependency PDF carousel
            slides_spec = {
                "title": "Cómo reducir fricción operativa en 4 pasos",
                "author": "César Ejemplo",
                "footer": "linkedin.com/in/cesar-ejemplo",
                "format": "vertical",
                "slides": [
                    {"type": "cover", "title": "4 frenos ocultos en tu operación comercial", "subtitle": "Guía práctica para equipos B2B"},
                    {"type": "problem", "title": "1. Reglas dispersas en hojas sueltas", "body": "Cuando precios y descuentos viven en tres archivos distintos, cada cotización requiere aprobación manual."},
                    {"type": "step", "title": "2. Valida datos antes de automatizar", "body": "Un flujo claro con límites definidos reduce retrabajo desde la primera semana de operación."},
                    {"type": "proof", "title": "3. Mide tiempo hasta propuesta enviada", "body": "Bajar de 4 días a menos de 2 horas cambia la tasa de cierre sin aumentar gasto comercial."},
                    {"type": "cta", "title": "Empieza por un solo proceso crítico", "body": "Elige el cuello de botella semanal más repetido y documenta sus tres reglas base hoy."},
                ],
            }
            c_res = build_carousel(slides_spec, out_dir=paths.carousels_dir)
            pdf_path = Path(c_res["pdf_path"])
            html_path = Path(c_res["html_path"])
            self.assertTrue(pdf_path.exists())
            self.assertTrue(html_path.exists())
            self.assertTrue(pdf_path.read_bytes().startswith(b"%PDF-1.4"))

            # Build SEO mirrors + llms.txt (approve starter draft first)
            cfg = load_config(ws)
            posts_data = json.loads(paths.posts_queue_file.read_text(encoding="utf-8"))
            posts_data["posts"][0]["status"] = "approved"
            seo_res = build_seo_mirrors(cfg, posts_data, out_dir=paths.seo_dir, llms_txt_path=paths.llms_txt_file)
            self.assertGreaterEqual(len(seo_res["files"]), 1)
            self.assertTrue(paths.llms_txt_file.exists())
            first_html = Path(seo_res["files"][0]).read_text(encoding="utf-8")
            self.assertIn("TechArticle", first_html)

            # CLI exit code check
            rc_ui, _, _ = _run_cli(["build-ui", "--workspace", str(ws)])
            self.assertEqual(rc_ui, 0)
            rc_guard, _, _ = _run_cli(["guard-check", "playwright open https://www.linkedin.com/feed/"])
            self.assertEqual(rc_guard, 2)

    def test_f01_to_f05_carousel_validation_info_dict_and_unique_previews(self) -> None:
        from ombra.carousel_pdf import build_carousel

        with tempfile.TemporaryDirectory() as tmp:
            long_title_spec = {
                "title": "Demo largo",
                "slides": [
                    {
                        "type": "cover",
                        "title": "uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce",
                        "subtitle": "sub",
                    },
                    {"type": "cta", "title": "Cierra hoy", "body": "Prueba este paso."},
                ],
            }
            r_fail = build_carousel(long_title_spec, out_dir=tmp)
            self.assertFalse(r_fail["ok"])

            title_8 = "Como ordenar tu flujo de ventas hoy mismo"
            spec_a = {
                "title": "Carrusel Alfa",
                "slides": [
                    {"type": "cover", "title": title_8, "subtitle": "Guia"},
                    {"type": "problem", "title": "Problema real", "body": "Datos dispersos en hojas."},
                    {"type": "step", "title": "1. Paso simple", "body": "Unifica tus reglas hoy."},
                    {"type": "cta", "title": "Siguiente paso", "body": "Aplica hoy."},
                ],
            }
            spec_b = {
                "title": "Carrusel Beta",
                "slides": [
                    {"type": "cover", "title": "Otro titulo corto util", "subtitle": "Guia"},
                    {"type": "problem", "title": "Problema real", "body": "Seguimiento manual lento."},
                    {"type": "step", "title": "1. Paso simple", "body": "Automatiza la validacion."},
                    {"type": "cta", "title": "Siguiente paso", "body": "Aplica hoy."},
                ],
            }
            r_a = build_carousel(spec_a, out_dir=tmp)
            r_b = build_carousel(spec_b, out_dir=tmp)
            self.assertTrue(r_a["ok"], msg=str(r_a.get("errors")))
            self.assertTrue(r_b["ok"], msg=str(r_b.get("errors")))
            pdf_bytes = Path(r_a["pdf_path"]).read_bytes()
            for word in title_8.split():
                self.assertIn(word.encode("latin-1"), pdf_bytes)
            self.assertIn(b"/Info", pdf_bytes)
            self.assertNotEqual(r_a["html_path"], r_b["html_path"])
            self.assertTrue(Path(r_a["html_path"]).name.endswith("-preview.html"))
            self.assertTrue(Path(r_b["html_path"]).name.endswith("-preview.html"))

    def test_g01_to_g03_seo_duplicate_titles_empty_url_and_zero_approved(self) -> None:
        from ombra.seo_mirror import build_seo_mirrors

        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "seo"
            llms_path = Path(tmp) / "llms.txt"
            cfg = json.loads(json.dumps(DEFAULT_CONFIG))
            cfg["identity"]["full_name"] = "Elena Demo"
            cfg["identity"]["website_url"] = "https://elena.example"

            dup_posts = {
                "posts": [
                    {"id": "P1", "title": "Mismo Titulo", "status": "approved", "body": "Cuerpo uno."},
                    {"id": "P2", "title": "Mismo Titulo", "status": "approved", "body": "Cuerpo dos."},
                ]
            }
            r_dup = build_seo_mirrors(cfg, dup_posts, out_dir=out_dir, llms_txt_path=llms_path)
            names = sorted(Path(p).name for p in r_dup["files"])
            self.assertEqual(names, ["mismo-titulo-2.html", "mismo-titulo.html"])

            empty_dir = Path(tmp) / "seo-empty"
            empty_llms = Path(tmp) / "llms-empty.txt"
            cfg_no_url = json.loads(json.dumps(cfg))
            cfg_no_url["identity"]["website_url"] = ""
            r_no_url = build_seo_mirrors(cfg_no_url, dup_posts, out_dir=empty_dir, llms_txt_path=empty_llms)
            self.assertFalse(r_no_url["ok"])
            self.assertFalse(empty_llms.exists())

            r_zero = build_seo_mirrors(
                cfg,
                {"posts": [{"id": "P3", "title": "Borrador", "status": "draft", "body": "Texto"}]},
                out_dir=Path(tmp) / "seo-zero",
                llms_txt_path=Path(tmp) / "llms-zero.txt",
            )
            self.assertFalse(r_zero["ok"])
            self.assertTrue(r_zero.get("hint"))

    def test_v020_real_user_injection_diagnostic_and_clean_attribution(self) -> None:
        from ombra.composio_adapter import normalize_composio_profile_to_scorer
        from ombra.onboarding import initialize_workspace

        sample_composio = {
            "successful": True,
            "data": {
                "id": "demo1",
                "localizedFirstName": "César",
                "localizedLastName": "Ejemplo",
                "vanityName": "cesar-ejemplo",
                "localizedHeadline": "Director de Estrategia B2B | Operaciones y Crecimiento",
            },
        }
        snap = normalize_composio_profile_to_scorer(sample_composio)
        self.assertEqual(snap["full_name"], "César Ejemplo")
        self.assertEqual(snap["vanity_slug"], "cesar-ejemplo")
        self.assertEqual(snap["author_urn"], "urn:li:person:demo1")

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "real-client-ws"
            initialize_workspace(
                workspace=ws,
                preset="executive-founder-b2b",
                answers={
                    "full_name": "César Ejemplo",
                    "role_or_business": "Consultoría de Estrategia Comercial B2B",
                    "objective": "clientes_b2b",
                    "audience": "Directores comerciales y gerentes generales en LatAm",
                    "pain_point": "Equipos comerciales que pierden cierres por procesos manuales de seguimiento",
                    "speed": "sostenible",
                    "proofs": [
                        "Redujimos el ciclo de cierre B2B de 45 a 22 días en 6 equipos regionales.",
                        "Acompañamos a 14 empresas de servicios a estructurar su pipeline sin ampliar nómina.",
                    ],
                    "website_url": "https://cesarejemplo.example",
                    "booking_url": "https://cal.com/cesarejemplo/diagnostico",
                    "profile_snapshot": snap,
                },
            )
            paths = resolve_paths(ws)
            fictional_names = ("Elena Paredes", "Taller Norte", "Mateo Navarro", "tallernorte.example")
            for fpath in (
                paths.voz_file,
                paths.pilares_file,
                paths.pruebas_file,
                paths.posts_queue_file,
                paths.studio_html_file,
                paths.roadmap_file,
            ):
                txt = fpath.read_text(encoding="utf-8")
                for bad_name in fictional_names:
                    self.assertNotIn(bad_name, txt, msg=f"Leaked fictional preset '{bad_name}' in {fpath.name}")

            roadmap_txt = paths.roadmap_file.read_text(encoding="utf-8")
            self.assertIn("Diagnóstico de Punto de Partida", roadmap_txt)
            self.assertIn("Equipos comerciales que pierden cierres", roadmap_txt)

            pruebas_txt = paths.pruebas_file.read_text(encoding="utf-8")
            self.assertIn("45 a 22 días", pruebas_txt)

            studio_html = paths.studio_html_file.read_text(encoding="utf-8")
            self.assertIn("soyandresvalero.com", studio_html)
            posts_payload = json.loads(paths.posts_queue_file.read_text(encoding="utf-8"))
            for p in posts_payload.get("posts", []):
                self.assertNotIn("soyandresvalero", str(p.get("body", "")).lower())
                self.assertNotIn("linkedin-ombra", str(p.get("body", "")).lower())


class TestAmbientSelfEvolutionAndFormats(unittest.TestCase):
    def test_record_learning_all_kinds_and_preserve_voice_file(self) -> None:
        from ombra.evolve import record_learning
        from ombra.onboarding import initialize_workspace

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "evolve-ws"
            initialize_workspace(
                workspace=ws,
                preset="executive-founder-b2b",
                answers={
                    "full_name": "Lucía Méndez",
                    "role_or_business": "Consultoría de Operaciones B2B",
                    "objective": "clientes_b2b",
                    "audience": "Directores de operaciones",
                    "speed": "sostenible",
                },
            )
            paths = resolve_paths(ws)
            custom_header = "Tono base escrito a mano por Lucía: directo y con datos de planta.\n"
            paths.voz_file.write_text(f"# Voz Editorial\n\n{custom_header}", encoding="utf-8")

            r1 = record_learning(ws, "ban_phrase", "en este mundo tan cambiante", note="Suena artificial")
            r2 = record_learning(ws, "allow_jargon", "OTIF", note="Métrica real del sector")
            r3 = record_learning(ws, "block_topic", "ClienteConfidencialZ", note="NDA vigente")
            r4 = record_learning(ws, "voice_rule", "Abrir siempre con un hecho concreto de campo.")
            r5 = record_learning(ws, "outcome", "Carrusel 4:5 sobre diagnóstico generó 3 DMs")

            for res in (r1, r2, r3, r4, r5):
                self.assertTrue(res["ok"])

            # J-03: voice_rule backs up voz.md in .respaldo/
            respaldo_files = list(paths.respaldo_dir.rglob("voz.md"))
            self.assertTrue(respaldo_files)

            # J-01: outcome updates colas/metricas.json
            metrics_txt = paths.metrics_file.read_text(encoding="utf-8")
            self.assertIn("generó 3 DMs", metrics_txt)

            # visual_hue updates config visual.accent_hex
            rc_hue, _, _ = _run_cli(
                ["learn", "--workspace", str(ws), "--kind", "visual_hue", "--value", "#0F766E"]
            )
            self.assertEqual(rc_hue, 0)
            cfg_hue = load_config(ws)
            self.assertEqual(cfg_hue["visual"]["accent_hex"], "#0F766E")

            # Dedup check
            record_learning(ws, "ban_phrase", "En Este Mundo Tan Cambiante")
            cfg = load_config(ws)
            banned = cfg["policy"]["custom_banned_phrases"]
            self.assertEqual(len([b for b in banned if b.lower() == "en este mundo tan cambiante"]), 1)
            self.assertIn("OTIF", cfg["policy"]["allowed_jargon"])
            self.assertIn("ClienteConfidencialZ", cfg["policy"]["blocked_topics"])

            voz_txt = paths.voz_file.read_text(encoding="utf-8")
            self.assertIn(custom_header.strip(), voz_txt)
            self.assertIn("## Reglas Aprendidas por Uso", voz_txt)
            self.assertIn("Abrir siempre con un hecho concreto de campo.", voz_txt)

            log_txt = paths.aprendizajes_file.read_text(encoding="utf-8")
            self.assertIn("[ban_phrase]", log_txt)
            self.assertIn("[allow_jargon]", log_txt)
            self.assertIn("[block_topic]", log_txt)
            self.assertIn("[voice_rule]", log_txt)
            self.assertIn("[outcome]", log_txt)
            self.assertIn("[visual_hue]", log_txt)

    def test_analyze_evolution_edits_fingerprint_and_cli(self) -> None:
        from ombra.evolve import analyze_evolution
        from ombra.onboarding import initialize_workspace

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "evo-diff-ws"
            initialize_workspace(
                workspace=ws,
                preset="ai-tech-builder",
                answers={
                    "full_name": "Diego Ríos",
                    "role_or_business": "Arquitectura de Datos e IA Aplicada",
                    "objective": "autoridad_tecnica",
                    "audience": "Líderes técnicos y CTOs",
                    "speed": "sostenible",
                },
            )
            paths = resolve_paths(ws)
            posts_payload = {
                "posts": [
                    {
                        "id": "POST-101",
                        "title": "Validar datos antes del modelo",
                        "format": "text",
                        "status": "approved",
                        "original_body": (
                            "Esta semana revisamos una arquitectura con sinergia excesiva en el equipo de datos "
                            "donde agregaban capas innecesarias para disfrazar reglas de negocio incompletas y "
                            "retrabajos largos en cada despliegue semanal de producción."
                        ),
                        "body": (
                            "Esta semana revisamos un flujo de datos donde faltaban reglas de negocio claras. "
                            "Cuando separamos la validación determinista antes de invocar el modelo, "
                            "bajaron los incidentes en producción y el equipo recuperó horas cada viernes. "
                            "En tu stack actual, ¿qué validación dura vive todavía dentro de un prompt?"
                        ),
                    },
                    {
                        "id": "POST-102",
                        "title": "Pruebas reales en despliegue",
                        "format": "carousel_pdf",
                        "status": "published",
                        "original_body": (
                            "Muchos equipos hablan de sinergia técnica cuando en realidad solo están añadiendo "
                            "reuniones y documentos largos que nadie consulta antes de aprobar un cambio crítico "
                            "en el entorno productivo de sus clientes principales."
                        ),
                        "body": (
                            "Antes de sumar otra herramienta, mira qué validación manual se repite cada semana. "
                            "En nuestro último despliegue quitamos dos aprobaciones humanas redundantes "
                            "porque un contrato automático de esquema ya detectaba el error antes de publicar. "
                            "Menos ruido operativo, más claridad para todo el equipo de ingeniería."
                        ),
                    },
                ]
            }
            paths.posts_queue_file.write_text(
                json.dumps(posts_payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            paths.metrics_file.write_text(
                json.dumps(
                    [
                        {"post_id": "POST-101", "format": "text", "saves": 5, "comments": 4},
                        {"post_id": "POST-102", "format": "carousel_pdf", "saves": 18, "comments": 9},
                    ],
                    indent=2,
                ),
                encoding="utf-8",
            )

            dry = analyze_evolution(ws, apply_safe=False)
            self.assertTrue(dry["ok"])
            self.assertEqual(dry["edits_analyzed"], 2)
            self.assertFalse(dry["fingerprint_updated"])
            self.assertTrue(
                any(p["kind"] == "ban_phrase" and p["value"] == "sinergia" for p in dry["proposals"]),
                msg=f"Expected 'sinergia' proposal in {dry['proposals']}",
            )
            self.assertTrue(
                any("carousel_pdf" in ins for ins in dry["format_insights"]),
                msg=f"Expected carousel_pdf insight in {dry['format_insights']}",
            )

            applied = analyze_evolution(ws, apply_safe=True)
            self.assertTrue(applied["fingerprint_updated"])
            self.assertTrue(paths.huella_file.exists())
            self.assertTrue(paths.respaldo_dir.exists())
            cfg = load_config(ws)
            self.assertIn("sinergia", [x.lower() for x in cfg["policy"]["custom_banned_phrases"]])

            rc_learn, _, _ = _run_cli(
                [
                    "learn",
                    "--workspace",
                    str(ws),
                    "--kind",
                    "outcome",
                    "--value",
                    "Post de validación trajo 2 leads",
                    "--json",
                ]
            )
            self.assertEqual(rc_learn, 0)
            rc_evolve, _, _ = _run_cli(["evolve", "--workspace", str(ws), "--include-unsafe", "--json"])
            self.assertEqual(rc_evolve, 0)

    def test_studio_html_real_image_and_video_format_badge(self) -> None:
        from ombra.ui_builders import build_studio_html

        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["identity"]["full_name"] = "Sofía Herrera"
        posts_data = {
            "posts": [
                {
                    "id": "POST-201",
                    "title": "Demo corta de arquitectura",
                    "voice": "personal",
                    "format": "video_short",
                    "scheduled_for": "Mar 08:30",
                    "image_path": 'assets/cover.png?v=1&a=2"bad',
                    "body": (
                        "Hoy probamos una mejora sencilla en el flujo de revisión antes de publicar. "
                        "Reducir la fricción de entrada permite que el equipo se enfoque en el criterio real "
                        "en lugar de revisar formatos repetitivos."
                    ),
                }
            ]
        }
        html_out = build_studio_html(cfg, posts_data)
        self.assertIn("Video 30-60s", html_out)
        self.assertIn("Mar 08:30", html_out)
        self.assertIn('<img class="frame-img" src="assets/cover.png?v=1&amp;a=2&quot;bad"', html_out)

    def test_unified_studio_v040_tabs_video_pair_and_lightbox(self) -> None:
        from ombra.ui_builders import build_studio_html

        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["identity"]["full_name"] = "Elena Navarro"
        cfg["diagnostic"] = {
            "baseline_profile_score": 74,
            "top_fixes": ["Mejorar titular con propuesta de valor"],
            "source": "profile_snapshot",
        }
        posts_data = {
            "posts": [
                {
                    "id": "POST-301",
                    "title": "Video breve de producto",
                    "voice": "personal",
                    "format": "video_short",
                    "status": "approved",
                    "video_path": "media/demo.mp4",
                    "body": "Prueba directa en campo con datos reales y sin adornos innecesarios. " * 6,
                },
                {
                    "id": "POST-302",
                    "title": "Comparativa visual 4:5",
                    "voice": "personal",
                    "format": "image_4x5",
                    "status": "draft",
                    "media_items": ["media/a.png", "media/b.png"],
                    "body": "Dos enfoques frente a frente para decidir con criterio operativo.",
                },
            ]
        }
        comments_data = {
            "comments": [
                {
                    "id": "CMT-301",
                    "voice": "personal",
                    "target_author": "Marcos Vega",
                    "post_summary": "Notas sobre despliegue determinista.",
                    "text": "Cuando quitamos pasos manuales en QA, el tiempo de entrega bajó desde la primera semana.",
                }
            ]
        }
        html_out = build_studio_html(
            cfg,
            posts_data,
            comments_data=comments_data,
            roadmap_md="# Ruta 30/60/90\n\n## Mes 1\n- Ordenar perfil base.",
        )
        self.assertIn("Posts &amp; Calendario", html_out)
        self.assertIn("Comment Cockpit", html_out)
        self.assertIn("Diagnóstico &amp; Ruta 30/60/90", html_out)
        self.assertIn("localStorage", html_out)
        self.assertIn('<video class="frame-video"', html_out)
        self.assertIn("frame-pair", html_out)
        self.assertIn("zoomImg", html_out)
        self.assertIn("74/100", html_out)
        self.assertIn("Mejorar titular con propuesta de valor", html_out)

    def test_e01_to_e09_studio_accessibility_offline_and_url_sanitization(self) -> None:
        from ombra.ui_builders import build_studio_html

        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["identity"]["full_name"] = "Elena Navarro"
        posts_data = {
            "posts": [
                {
                    "id": "POST-E1",
                    "title": "Post con foto",
                    "voice": "personal",
                    "format": "image_4x5",
                    "image_path": "media/foto.png",
                    "body": "Texto real de prueba para validar atributos de accesibilidad.",
                }
            ]
        }
        comments_data = {
            "comments": [
                {
                    "id": "CMT-E1",
                    "target_author": "Test",
                    "target_url": "javascript:alert(1)",
                    "text": "Comentario sustantivo de prueba sin enlaces ni clichés vacíos para validar el cockpit.",
                }
            ]
        }
        html_out = build_studio_html(cfg, posts_data, comments_data=comments_data)
        self.assertNotIn("fonts.googleapis", html_out)
        self.assertNotIn("fonts.gstatic", html_out)
        self.assertIn("data-original", html_out)
        self.assertIn("dirty-pill", html_out)
        self.assertIn("aria-selected", html_out)
        self.assertIn('role="tabpanel"', html_out)
        self.assertIn('<button type="button" class="zoom-btn"', html_out)
        self.assertNotIn("javascript:alert(1)", html_out)
        self.assertIn("https://www.linkedin.com/feed/", html_out)

        textareas = re.findall(r'<textarea[^>]*id="([^"]+)"', html_out)
        self.assertTrue(textareas)
        for tid in textareas:
            self.assertRegex(html_out, rf'<label[^>]*\bfor="{re.escape(tid)}"')

        empty_html = build_studio_html(cfg, posts_data, comments_data={"comments": []})
        self.assertIn("colas/comentarios.json", empty_html)


class TestV050DogfoodingFixes(unittest.TestCase):
    def test_oauth_partial_profile_scoring_excludes_missing_fields(self) -> None:
        from ombra.analyzers import score_profile
        from ombra.composio_adapter import normalize_composio_profile_to_scorer
        from ombra.ui_builders import build_studio_html

        raw_oauth = {
            "successful": True,
            "data": {
                "id": "demo-oauth-01",
                "localizedFirstName": "Laura",
                "localizedLastName": "Gómez",
                "vanityName": "laura-gomez-ops",
                "localizedHeadline": "Directora de Operaciones B2B | Ordeno procesos para 12 equipos en LatAm",
            },
        }
        snapshot = normalize_composio_profile_to_scorer(raw_oauth)
        self.assertTrue(snapshot.get("_partial_oauth"))

        audit = score_profile(snapshot)
        self.assertTrue(audit["partial"])
        self.assertLess(audit["max_evaluable"], 100)
        self.assertGreaterEqual(audit["max_evaluable"], 40)
        self.assertEqual(audit["score"], audit["max_evaluable"])
        self.assertEqual(audit["evaluable_pct"], 100)
        self.assertEqual(audit["grade"], "A")
        self.assertIn("about", audit["missing_fields"])
        self.assertIn("experience", audit["missing_fields"])
        self.assertIn("featured", audit["missing_fields"])
        self.assertIn("languages", audit["missing_fields"])

        missing_items = [c for c in audit["criteria"] if c["status"] == "missing_data"]
        self.assertGreaterEqual(len(missing_items), 4)
        for item in missing_items:
            self.assertIsNone(item["points"])
            self.assertIsNone(item["passed"])

        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["identity"]["full_name"] = "Laura Gómez"
        cfg["diagnostic"] = {
            "baseline_profile_score": audit["score"],
            "max_evaluable": audit["max_evaluable"],
            "evaluable_pct": audit["evaluable_pct"],
            "partial": True,
            "source": "composio_oauth",
        }
        studio_html = build_studio_html(cfg, {"posts": []})
        self.assertIn(f"{audit['score']}/{audit['max_evaluable']} (OAuth)", studio_html)


class TestVisualCardsSystem(unittest.TestCase):
    def test_visual_deck_73_to_790_all_formats_svg_html_pdf(self) -> None:
        from ombra.visual_cards import build_visual_deck

        for fmt in ("1:1", "4:5", "9:16"):
            with tempfile.TemporaryDirectory() as tmp:
                spec = {
                    "title": "Crecimiento trimestral",
                    "format": fmt,
                    "locale": "es",
                    "wordmark": "estudio-demo",
                    "period": "Q1 2026",
                    "label": "Clientes activos",
                    "unit": "cuentas B2B",
                    "series": [73, 190, 420, 790],
                    "dates": ["13 ene", "13 feb", "13 mar", "13 abr"],
                }
                res = build_visual_deck(spec, out_dir=tmp)
                self.assertTrue(res["ok"], msg=f"Format {fmt} failed: {res.get('errors')}")
                self.assertEqual(len(res["svg_paths"]), 1)
                svg_text = Path(res["svg_paths"][0]).read_text(encoding="utf-8")
                self.assertIn("<svg", svg_text)
                self.assertIn("982%", svg_text)
                html_text = Path(res["html_path"]).read_text(encoding="utf-8")
                self.assertIn("<!DOCTYPE html>", html_text)
                pdf_bytes = Path(res["pdf_path"]).read_bytes()
                self.assertTrue(pdf_bytes.startswith(b"%PDF-1.4"))

    def test_visual_spec_rejects_bad_pill_emoji_long_label_and_us_number(self) -> None:
        from ombra.visual_cards import validate_visual_spec

        base = {
            "format": "4:5",
            "locale": "es",
            "label": "Clientes activos",
            "series": [100, 200],
            "dates": ["ene", "feb"],
        }

        bad_pill = dict(base, pill_text="+50%")
        self.assertTrue(validate_visual_spec(bad_pill))

        bad_emoji = dict(base, label="Clientes 🚀")
        self.assertTrue(validate_visual_spec(bad_emoji))

        bad_label = dict(base, label="Esta etiqueta tiene demasiadas palabras aqui")
        self.assertTrue(validate_visual_spec(bad_label))

        bad_locale = dict(base, unit="1,000.00 USD")
        self.assertTrue(validate_visual_spec(bad_locale))

    def test_custom_personal_hues_auto_darken_for_wcag_contrast(self) -> None:
        from ombra.visual_cards import contrast_ratio, derive_monochrome_palette

        for hue in ("#0F766E", "#7C3AED", "#FACC15"):
            pal = derive_monochrome_palette(hue)
            self.assertGreaterEqual(contrast_ratio(pal["bg_accent"], "#FFFFFF"), 4.5, msg=hue)
            self.assertGreaterEqual(contrast_ratio(pal["tint"], pal["bg_dark"]), 4.5, msg=hue)

    def test_build_visual_cli_valid_and_invalid_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            good_spec = Path(tmp) / "good.json"
            good_spec.write_text(
                json.dumps(
                    {
                        "title": "Demo CLI visual",
                        "format": "4:5",
                        "locale": "es",
                        "label": "Usuarios activos",
                        "series": [73, 790],
                        "dates": ["ene", "feb"],
                    }
                ),
                encoding="utf-8",
            )
            bad_spec = Path(tmp) / "bad.json"
            bad_spec.write_text(
                json.dumps(
                    {
                        "format": "4:5",
                        "locale": "es",
                        "label": "Usuarios 🚀",
                        "series": [73, 790],
                    }
                ),
                encoding="utf-8",
            )
            out_dir = Path(tmp) / "out"
            rc_ok, out_ok, _ = _run_cli(["build-visual", str(good_spec), "--out-dir", str(out_dir), "--json"])
            self.assertEqual(rc_ok, 0)
            self.assertTrue(json.loads(out_ok)["ok"])

            rc_bad, _, _ = _run_cli(["build-visual", str(bad_spec), "--out-dir", str(out_dir)])
            self.assertEqual(rc_bad, 2)

    def test_build_visual_inherits_config_accent_hex(self) -> None:
        from ombra.onboarding import initialize_workspace

        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "vis-cfg-ws"
            initialize_workspace(
                workspace=ws,
                preset="executive-founder-b2b",
                answers={"full_name": "Elena Navarro"},
            )
            rc_hue, _, _ = _run_cli(
                ["learn", "--workspace", str(ws), "--kind", "visual_hue", "--value", "#0F766E"]
            )
            self.assertEqual(rc_hue, 0)
            spec = Path(tmp) / "spec.json"
            spec.write_text(
                json.dumps(
                    {
                        "title": "Hereda acento",
                        "format": "1:1",
                        "locale": "es",
                        "label": "Leads reales",
                        "series": [20, 40, 80],
                        "dates": ["ene", "feb", "mar"],
                    }
                ),
                encoding="utf-8",
            )
            rc, out, _ = _run_cli(["build-visual", str(spec), "--workspace", str(ws), "--json"])
            self.assertEqual(rc, 0)
            payload = json.loads(out)
            self.assertEqual(payload["palette"]["bg_accent"], "#0F766E")

    def test_b07_missing_workspace_queues_friendly_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty_ws = Path(tmp) / "empty-ws"
            empty_ws.mkdir()
            for cmd in ("build-ui", "build-seo", "evolve"):
                rc, _, err = _run_cli([cmd, "--workspace", str(empty_ws)])
                self.assertEqual(rc, 1)
                self.assertNotIn("Errno 2", err)
                self.assertIn("init", err.lower())

    def test_c02_lint_post_stdin_default_vs_strict(self) -> None:
        revisar_post = (
            "Ayer revisamos el flujo interno con mi equipo y encontramos varios ajustes pendientes "
            "para ordenar las entregas del trimestre sin depender de recordatorios manuales."
        )
        rc_default, _, _ = _run_cli(["lint-post", "-"], stdin_text=revisar_post)
        rc_strict, _, _ = _run_cli(["lint-post", "-", "--strict"], stdin_text=revisar_post)
        self.assertEqual(rc_default, 0)
        self.assertEqual(rc_strict, 2)


class TestMotionAnd58Prohibitions(unittest.TestCase):
    def test_four_animated_archetypes_pass_all_58_checks_and_motion_budget(self) -> None:
        from ombra.visual_cards import build_visual_deck

        archetype_specs = [
            {
                "title": "Arquetipo línea",
                "format": "4:5",
                "ground_mode": "warm",
                "finding": "La audiencia crece más del triple",
                "value": 529,
                "unit": "seguidores",
                "series": [123, 255, 351, 502, 529],
                "dates": ["29 sep", "28 oct", "15 nov", "15 dic", "29 dic"],
                "annotation": {"index": 3, "text": "pico"},
                "source": "Fuente: LinkedIn Analytics, 2026",
                "pattern": "line_finding",
            },
            {
                "title": "Arquetipo barras",
                "format": "1:1",
                "ground_mode": "warm",
                "finding": "El ciclo cae a menos de la mitad",
                "value": 22,
                "unit": "días de cierre",
                "series": [48, 39, 31, 22],
                "dates": ["15 sep", "15 oct", "15 nov", "15 dic"],
                "source": "Fuente: Pipeline B2B interno, 2026",
                "pattern": "bar_mass",
            },
            {
                "title": "Arquetipo anillo",
                "format": "1:1",
                "ground_mode": "dark",
                "finding": "Supera el 94% de precisión en pruebas",
                "value": 94,
                "unit": "por ciento validado",
                "source": "Fuente: Suite determinista CI, 2026",
                "pattern": "ring_gauge",
            },
            {
                "title": "Arquetipo secuencia",
                "format": "4:5",
                "ground_mode": "dark",
                "finding": "Frenos que separan una demo de producción",
                "value": 3,
                "unit": "capas de control",
                "steps": [
                    "01 · Filtro previo descarta entradas rotas sin gastar tokens",
                    "02 · El modelo propone JSON sin permisos de escritura",
                    "03 · Guardia en código valida identidad y límites reales",
                ],
                "source": "Fuente: Arquitectura de agentes en producción, 2026",
                "pattern": "step_sequence",
            },
        ]

        for spec in archetype_specs:
            with tempfile.TemporaryDirectory() as tmp:
                res = build_visual_deck(spec, out_dir=tmp)
                self.assertTrue(res["ok"], msg=f"{spec['pattern']} failed: {res.get('errors')}")
                report = res["validation_report"]
                self.assertTrue(report["ok"], msg=f"{spec['pattern']} violations: {report['violations']}")
                self.assertEqual(report["total_checks"], 58)
                self.assertEqual(report["passed_checks"], 58)
                self.assertLessEqual(report["last_anim_end_ms"], 2400)
                self.assertGreaterEqual(report["stillness_ms"], 1500)

                svg_txt = Path(res["svg_paths"][0]).read_text(encoding="utf-8")
                html_txt = Path(res["html_path"]).read_text(encoding="utf-8")
                self.assertNotIn("linearGradient", svg_txt)
                self.assertNotIn("feGaussianBlur", svg_txt)
                self.assertIn("prefers-reduced-motion: reduce", html_txt)
                self.assertIn("captureStream", html_txt)
                self.assertIn("MediaRecorder", html_txt)

    def test_prohibitions_v25_series_ground_and_felton_breakout(self) -> None:
        from ombra.visual_cards import validate_visual_spec

        inconsistent_series = {
            "series_id": "serie-trimestral",
            "format": "4:5",
            "cards": [
                {"pattern": "line_finding", "ground_mode": "warm", "label": "Leads nuevos", "series": [10, 25], "dates": ["ene", "feb"]},
                {"pattern": "line_finding", "ground_mode": "dark", "label": "Cierres B2B", "series": [4, 9], "dates": ["ene", "feb"]},
                {"pattern": "line_finding", "ground_mode": "warm", "label": "Retención anual", "series": [80, 92], "dates": ["ene", "feb"]},
            ],
        }
        self.assertTrue(validate_visual_spec(inconsistent_series))

        felton_valid = json.loads(json.dumps(inconsistent_series))
        felton_valid["cards"][1]["category_change"] = True
        self.assertEqual(validate_visual_spec(felton_valid), [])

    def test_prohibitions_v26_pure_white_v46_number_in_words_v47_copy_blacklist(self) -> None:
        from ombra.visual_cards import validate_visual_spec

        pure_white = {
            "format": "1:1",
            "ground": "#FFFFFF",
            "label": "Clientes activos",
            "series": [10, 20],
            "dates": ["ene", "feb"],
        }
        self.assertTrue(validate_visual_spec(pure_white))

        marketing_slop = {
            "format": "1:1",
            "finding": "Descubre la magia de crecer hoy",
            "series": [10, 20],
            "dates": ["ene", "feb"],
        }
        self.assertTrue(validate_visual_spec(marketing_slop))

        repeated_number = {
            "format": "1:1",
            "value": 10,
            "finding": "Sube a diez acuerdos nuevos",
            "series": [5, 10],
            "dates": ["ene", "feb"],
        }
        self.assertTrue(validate_visual_spec(repeated_number))

    def test_prohibitions_v51_v52_v53_audit_detects_bounce_infinite_and_short_stillness(self) -> None:
        from ombra.visual_cards import audit_visual_output

        bad_svg = '<svg viewBox="0 0 1080 1080"><rect fill="#FFFFFF"/><linearGradient id="g"/></svg>'
        bad_html = (
            "<style>.x { animation: spin 3000ms cubic-bezier(0.34, 1.56, 0.64, 1) infinite; "
            "box-shadow: 0 4px 20px red; }</style>"
        )
        rep = audit_visual_output(bad_svg, bad_html, {"duration_ms": 3000})
        self.assertFalse(rep["ok"])
        self.assertGreaterEqual(len(rep["violations"]), 4)

    def test_zero_static_posts_studio_badges_and_linter_note(self) -> None:
        from ombra.humanizer import evaluate_post
        from ombra.ui_builders import build_studio_html

        post_text = (
            "Ayer revisé tres pilotos B2B que se frenaron en la segunda semana.\n\n"
            "El fallo no era el modelo: nadie había separado interpretación de permisos reales.\n\n"
            "¿Qué validación dura mantiene tu equipo siempre fuera del LLM?"
        )
        res_static = evaluate_post(post_text, has_motion_asset=False)
        self.assertTrue(any("pieza animada" in n for n in res_static["notes"]))

        cfg = json.loads(json.dumps(DEFAULT_CONFIG))
        cfg["identity"]["full_name"] = "Elena Navarro"
        studio = build_studio_html(
            cfg,
            {
                "posts": [
                    {
                        "id": "P-ANIM",
                        "title": "Con animación",
                        "format": "visual_anim",
                        "visual_html_path": "carruseles/demo-animado.html",
                        "body": post_text,
                    },
                    {
                        "id": "P-STATIC",
                        "title": "Quieto",
                        "format": "text",
                        "body": post_text,
                    },
                ]
            },
        )
        self.assertIn("Animación activa · Retención", studio)
        self.assertIn("Exportar video 30fps", studio)
        self.assertIn("Falta animación (post quieto)", studio)


class TestRepoCleanRoomHygiene(unittest.TestCase):
    def test_zero_steganography_and_zero_private_vault_leaks(self) -> None:
        repo_root = Path(__file__).resolve().parents[1]
        zero_width_chars = {"\u200b", "\u200c", "\u200d", "\u2060", "\ufeff"}
        forbidden_patterns = (
            re.compile(r"urn:li:(?:person|organization):[A-Za-z0-9]{6,}"),
            re.compile(r"\bca_[A-Za-z0-9]{8,}\b"),
            re.compile(r"\ber-[a-z0-9]{8}\b"),
            re.compile(r"\b[a-z0-9-]+\.(?:link|click|site)\b"),
        )
        for path in repo_root.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(repo_root).as_posix()
            if (
                rel.startswith(".git/")
                or rel.startswith("ombra-workspace/")
                or "__pycache__" in rel
            ):
                continue
            if path.suffix.lower() in {".py", ".md", ".json", ".svg", ".yml", ".yaml", ".toml", ".mdc"}:
                content = path.read_text(encoding="utf-8")
                for zw in zero_width_chars:
                    self.assertNotIn(zw, content, msg=f"Zero-width char {zw!r} found in {rel}")
                for pat in forbidden_patterns:
                    match = pat.search(content)
                    self.assertIsNone(
                        match,
                        msg=f"Forbidden pattern {pat.pattern!r} matched {match.group(0)!r} in {rel}" if match else "",
                    )


if __name__ == "__main__":
    unittest.main()
