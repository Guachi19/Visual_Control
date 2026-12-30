# Carga base64 para usarlo en este ámbito.
import base64
# Carga json para usarlo en este ámbito.
import json
# Importa Path desde pathlib.
from pathlib import Path
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa parse_qs, urlparse desde urllib.parse.
from urllib.parse import parse_qs, urlparse

# Importa Controller, Mode, GestureGate desde app.state.
from app.state import Controller, Mode, GestureGate
# Importa DEFAULTS, build_report, issue_url, load_settings, normalize_settings, save_report, save_settings
# desde app.preferences.
from app.preferences import (DEFAULTS, build_report, issue_url, load_settings, normalize_settings,
                             # Continúa la expresión de test_app.py con «save_report, save_settings)».
                             save_report, save_settings)
# Importa ICONS desde app.icons.
from app.icons import ICONS
# Importa HOTKEYS desde app.platform_services.
from app.platform_services import HOTKEYS


# AppTests — Agrupa los casos que comprueban app.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_defaults_and_exclusive_fsm, test_gesture_gate_hold_and_release,
# test_preferences_validation_and_roundtrip, test_report_is_local_and_attachment_paths_are_private,
# test_icon_assets_and_hotkey_uniqueness.
class AppTests(unittest.TestCase):
    # AppTests.test_defaults_and_exclusive_fsm — Comprueba el siguiente comportamiento. Modo inicial y
    # exclusión mutua.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Controller, self.assertEqual, state.dispatch,
    # self.assertFalse, self.assertTrue, self.assertRaises.
    # Al terminar normalmente devuelve None.
    def test_defaults_and_exclusive_fsm(self):
        # Llama a «Controller» sin pasar argumentos. Asigna el resultado a «state».
        state = Controller()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «state.mode,
        # Mode.MOUSE».
        self.assertEqual(state.mode, Mode.MOUSE)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «state.dispatch('mode:cad'), True».
        self.assertEqual(state.dispatch("mode:cad"), True)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «state.mode,
        # Mode.CAD».
        self.assertEqual(state.mode, Mode.CAD)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «state.dispatch('mode:cad')».
        self.assertFalse(state.dispatch("mode:cad"))
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «state.dispatch('toggle_window')».
        self.assertTrue(state.dispatch("toggle_window"))
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «state.hidden».
        self.assertTrue(state.hidden)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «state.mode,
        # Mode.CAD».
        self.assertEqual(state.mode, Mode.CAD)
        # Llama a «state.dispatch» con «'pause'».
        state.dispatch("pause")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «state.mode,
        # Mode.PAUSED».
        self.assertEqual(state.mode, Mode.PAUSED)
        # Llama a «state.dispatch» con «'pause'».
        state.dispatch("pause")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «state.mode,
        # Mode.CAD».
        self.assertEqual(state.mode, Mode.CAD)
        # Llama a «state.dispatch» con «'cycle_next'».
        state.dispatch("cycle_next")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «state.mode,
        # Mode.MULTIMEDIA».
        self.assertEqual(state.mode, Mode.MULTIMEDIA)
        # Llama a «state.dispatch» con «'cycle_next'».
        state.dispatch("cycle_next")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «state.mode,
        # Mode.MOUSE».
        self.assertEqual(state.mode, Mode.MOUSE)
        # Espera la excepción indicada para validar un caso de error mediante «self.assertRaises» con
        # «ValueError, state.dispatch, 'bad-event'».
        self.assertRaises(ValueError, state.dispatch, "bad-event")

    # AppTests.test_gesture_gate_hold_and_release — Comprueba el siguiente comportamiento. Espera y liberación
    # de gestos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → GestureGate, self.assertIsNone, g.observe,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_gesture_gate_hold_and_release(self):
        # Llama a «GestureGate» con «hold_ms ← 450». Asigna el resultado a «g».
        g = GestureGate(450)
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «g.observe('control_bimanual',
        # 1.0)».
        self.assertIsNone(g.observe("control_bimanual", 1.0))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «g.observe('control_bimanual',
        # 1.3)».
        self.assertIsNone(g.observe("control_bimanual", 1.3))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «g.observe('control_bimanual', 1.5), 'toggle_window'».
        self.assertEqual(g.observe("control_bimanual", 1.5), "toggle_window")
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «g.observe('control_bimanual',
        # 2.0)».
        self.assertIsNone(g.observe("control_bimanual", 2.0))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «g.observe('siguiente_modo',
        # 2.1)».
        self.assertIsNone(g.observe("siguiente_modo", 2.1))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «g.observe(None, 2.2)».
        self.assertIsNone(g.observe(None, 2.2))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «g.observe(None, 2.4)».
        self.assertIsNone(g.observe(None, 2.4))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «g.observe('siguiente_modo',
        # 2.5)».
        self.assertIsNone(g.observe("siguiente_modo", 2.5))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «g.observe('siguiente_modo', 3.0), 'cycle_next'».
        self.assertEqual(g.observe("siguiente_modo", 3.0), "cycle_next")

    # AppTests.test_preferences_validation_and_roundtrip — Comprueba el siguiente comportamiento. Validación
    # de preferencias al guardar y recargar.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.assertEqual,
    # load_settings, save_settings, (folder / 'settings.json').write_text, normalize_settings, float.
    # Al terminar normalmente devuelve None.
    def test_preferences_validation_and_roundtrip(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as tmp:
            # Llama a «Path» con «tmp». Asigna el resultado a «folder».
            folder = Path(tmp)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «load_settings(folder), DEFAULTS».
            self.assertEqual(load_settings(folder), DEFAULTS)
            # Llama a «save_settings» con «settings ← {'mouse_sensitivity': 99, 'mouse_backend': 'i…, folder».
            # Asigna el resultado a «cleaned».
            cleaned = save_settings({"mouse_sensitivity": 99, "mouse_backend": "ink",
                                     # Guarda en la clave «'lsc_confidence'» el valor «'bad'».
                                     "volume_step": -5, "lsc_confidence": "bad"}, folder)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «cleaned['mouse_sensitivity'], 2.5».
            self.assertEqual(cleaned["mouse_sensitivity"], 2.5)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «cleaned['volume_step'], 1».
            self.assertEqual(cleaned["volume_step"], 1)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «cleaned['lsc_confidence'], DEFAULTS['lsc_confidence']».
            self.assertEqual(cleaned["lsc_confidence"], DEFAULTS["lsc_confidence"])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «load_settings(folder), cleaned».
            self.assertEqual(load_settings(folder), cleaned)
            # Guarda texto en disco mediante «(folder / 'settings.json').write_text» con «'invalid'».
            (folder / "settings.json").write_text("invalid")
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «load_settings(folder), DEFAULTS».
            self.assertEqual(load_settings(folder), DEFAULTS)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «normalize_settings({'hold_ms': float('nan')})…, DEFAULTS['hold_ms']».
            self.assertEqual(normalize_settings({"hold_ms": float("nan")})["hold_ms"], DEFAULTS["hold_ms"])

    # AppTests.test_report_is_local_and_attachment_paths_are_private — Comprueba el siguiente comportamiento.
    # Privacidad de las rutas adjuntas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, source.write_text,
    # build_report, save_report, json.loads, (result / 'report.json').read_text, self.assertEqual, (result /
    # record['attachments'][0]).read_text, self.assertNotIn, str, json.dumps, issue_url, parse_qs, urlparse,
    # self.assertRaises.
    # Al terminar normalmente devuelve None.
    def test_report_is_local_and_attachment_paths_are_private(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as tmp:
            # Llama a «Path» con «tmp». Asigna el resultado a «folder».
            folder = Path(tmp)
            # Forma la ruta «folder / 'hello.txt'». Asigna el resultado a «source».
            source = folder / "hello.txt"
            # Guarda texto en disco mediante «source.write_text» con «'sample'».
            source.write_text("sample")
            # Llama a «build_report» con «category ← 'Corrección de reconocimiento', title ← 'Fallo LSC',
            # details ← 'Confundió dos letras.', mode ← 'lsc', rating ← 3». Asigna el resultado a «report».
            report = build_report("Corrección de reconocimiento", "Fallo LSC", "Confundió dos letras.", "lsc", 3)
            # Llama a «save_report» con «report, files ← [source], folder». Asigna el resultado a «result».
            result = save_report(report, [source], folder)
            # Interpreta el texto JSON mediante «json.loads» con «(result / 'report.json').read_text()».
            # Asigna el resultado a «record».
            record = json.loads((result / "report.json").read_text())
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «record['status'], 'local_draft'».
            self.assertEqual(record["status"], "local_draft")
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «record['attachments'], ['attachments/01_hello.txt']».
            self.assertEqual(record["attachments"], ["attachments/01_hello.txt"])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «(result /
            # record['attachments'][0]).read_text…, 'sample'».
            self.assertEqual((result / record["attachments"][0]).read_text(), "sample")
            # Llama a «self.assertNotIn» con «str(source), json.dumps(record)».
            self.assertNotIn(str(source), json.dumps(record))
            # Llama a «issue_url» con «report». Asigna el resultado a «url».
            url = issue_url(report)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «parse_qs(urlparse(url).query)['title'], ['Fallo LSC']».
            self.assertEqual(parse_qs(urlparse(url).query)["title"], ["Fallo LSC"])
            # Llama a «self.assertNotIn» con «'hello.txt', url».
            self.assertNotIn("hello.txt", url)
            # Espera la excepción indicada para validar un caso de error mediante «self.assertRaises» con
            # «ValueError, build_report, 'Bug', '', '', 'mouse'».
            self.assertRaises(ValueError, build_report, "Bug", "", "", "mouse")

    # AppTests.test_icon_assets_and_hotkey_uniqueness — Comprueba el siguiente comportamiento. Recursos y
    # ausencia de teclas repetidas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → ICONS.values, self.assertTrue, all,
    # base64.b64decode(icon).startswith, base64.b64decode, group.values, self.assertEqual, len,
    # HOTKEYS.values.
    # Al terminar normalmente devuelve None.
    def test_icon_assets_and_hotkey_uniqueness(self):
        # Recorre «ICONS.values()» y asigna cada elemento a «group».
        for group in ICONS.values():
            # Exige que la condición sea verdadera mediante «self.assertTrue» con
            # «all((base64.b64decode(icon).startswith(b'\x89…».
            self.assertTrue(all(base64.b64decode(icon).startswith(b"\x89PNG\r\n\x1a\n")
                                # Continúa la expresión de AppTests.test_icon_assets_and_hotkey_uniqueness con
                                # «for icon in group.values()))».
                                for icon in group.values()))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «len({key for
        # key, _ in HOTKEYS.values()}), len(HOTKEYS)».
        self.assertEqual(len({key for key, _ in HOTKEYS.values()}), len(HOTKEYS))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «HOTKEYS[1],
        # ('V', 'toggle_window')».
        self.assertEqual(HOTKEYS[1], ("V", "toggle_window"))


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «unittest.main» sin pasar argumentos.
    unittest.main()
