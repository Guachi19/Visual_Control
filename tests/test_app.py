import base64
import json
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlparse

from app.state import Controller, Mode, GestureGate
from app.preferences import (DEFAULTS, build_report, issue_url, load_settings, normalize_settings,
                             save_report, save_settings)
from app.icons import ICONS
from app.platform_services import HOTKEYS


# Agrupa los casos que comprueban app.
class AppTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Modo inicial y exclusión mutua.
    def test_defaults_and_exclusive_fsm(self):
        state = Controller()
        self.assertEqual(state.mode, Mode.MOUSE)
        self.assertEqual(state.dispatch("mode:cad"), True)
        self.assertEqual(state.mode, Mode.CAD)
        self.assertFalse(state.dispatch("mode:cad"))
        self.assertTrue(state.dispatch("toggle_window"))
        self.assertTrue(state.hidden)
        self.assertEqual(state.mode, Mode.CAD)
        state.dispatch("pause")
        self.assertEqual(state.mode, Mode.PAUSED)
        state.dispatch("pause")
        self.assertEqual(state.mode, Mode.CAD)
        state.dispatch("cycle_next")
        self.assertEqual(state.mode, Mode.MULTIMEDIA)
        state.dispatch("cycle_next")
        self.assertEqual(state.mode, Mode.MOUSE)
        self.assertRaises(ValueError, state.dispatch, "bad-event")

    # Comprueba el siguiente comportamiento. Espera y liberación de gestos.
    def test_gesture_gate_hold_and_release(self):
        g = GestureGate(450)
        self.assertIsNone(g.observe("control_bimanual", 1.0))
        self.assertIsNone(g.observe("control_bimanual", 1.3))
        self.assertEqual(g.observe("control_bimanual", 1.5), "toggle_window")
        self.assertIsNone(g.observe("control_bimanual", 2.0))
        self.assertIsNone(g.observe("siguiente_modo", 2.1))
        self.assertIsNone(g.observe(None, 2.2))
        self.assertIsNone(g.observe(None, 2.4))
        self.assertIsNone(g.observe("siguiente_modo", 2.5))
        self.assertEqual(g.observe("siguiente_modo", 3.0), "cycle_next")

    # Comprueba el siguiente comportamiento. Validación de preferencias al guardar y recargar.
    def test_preferences_validation_and_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            self.assertEqual(load_settings(folder), DEFAULTS)
            cleaned = save_settings({"mouse_sensitivity": 99, "mouse_backend": "ink",
                                     "volume_step": -5, "lsc_confidence": "bad"}, folder)
            self.assertEqual(cleaned["mouse_sensitivity"], 2.5)
            self.assertEqual(cleaned["volume_step"], 1)
            self.assertEqual(cleaned["lsc_confidence"], DEFAULTS["lsc_confidence"])
            self.assertEqual(load_settings(folder), cleaned)
            (folder / "settings.json").write_text("invalid")
            self.assertEqual(load_settings(folder), DEFAULTS)
            self.assertEqual(normalize_settings({"hold_ms": float("nan")})["hold_ms"], DEFAULTS["hold_ms"])

    # Comprueba el siguiente comportamiento. Privacidad de las rutas adjuntas.
    def test_report_is_local_and_attachment_paths_are_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            source = folder / "hello.txt"
            source.write_text("sample")
            report = build_report("Corrección de reconocimiento", "Fallo LSC", "Confundió dos letras.", "lsc", 3)
            result = save_report(report, [source], folder)
            record = json.loads((result / "report.json").read_text())
            self.assertEqual(record["status"], "local_draft")
            self.assertEqual(record["attachments"], ["attachments/01_hello.txt"])
            self.assertEqual((result / record["attachments"][0]).read_text(), "sample")
            self.assertNotIn(str(source), json.dumps(record))
            url = issue_url(report)
            self.assertEqual(parse_qs(urlparse(url).query)["title"], ["Fallo LSC"])
            self.assertNotIn("hello.txt", url)
            self.assertRaises(ValueError, build_report, "Bug", "", "", "mouse")

    # Comprueba el siguiente comportamiento. Recursos y ausencia de teclas repetidas.
    def test_icon_assets_and_hotkey_uniqueness(self):
        for group in ICONS.values():
            self.assertTrue(all(base64.b64decode(icon).startswith(b"\x89PNG\r\n\x1a\n")
                                for icon in group.values()))
        self.assertEqual(len({key for key, _ in HOTKEYS.values()}), len(HOTKEYS))
        self.assertEqual(HOTKEYS[1], ("V", "toggle_window"))


if __name__ == "__main__":
    unittest.main()
