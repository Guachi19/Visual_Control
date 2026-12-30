# Documentación original de test_live_monitor.py.
"""La vista de cámara comparte el motor real y no cambia sus controles."""
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa Path desde pathlib.
from pathlib import Path
# Importa TemporaryDirectory desde tempfile.
from tempfile import TemporaryDirectory
# Importa Mock, patch desde unittest.mock.
from unittest.mock import Mock, patch

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa candidate, frame desde tests.test_hand_controls.
from tests.test_hand_controls import candidate, frame


# MonitorTests — Agrupa los casos que comprueban live monitor.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → setUp, toggle, test_start_and_close_view_without_stopping_or_resetting,
# test_actual_shortcut_updates_visible_mode_and_preserves_feed, test_switch_modes_pause_hide_and_resume,
# test_click_panel_and_live_view_both_send_input, test_live_sign_writing_stays_enabled.
class MonitorTests(unittest.TestCase):
    # MonitorTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.output, self.s, self.runtime.
    # Llamadas directas según la ruta que se tome → patch, DEFAULTS.copy, Session, self.addCleanup, Mock.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Usa «[]». Asigna el resultado a «self.output».
        self.output=[]
        # Usa «patch('app.bridge.GlobalHotkeys')» durante el bloque y ejecuta su salida incluso si hay un
        # error. Llamadas de esta línea → DEFAULTS.copy().
        with patch('app.bridge.GlobalHotkeys'),patch('app.bridge.Announcer'),patch('app.bridge.load_settings',return_value=DEFAULTS.copy()):
            # Llama a «Session» con «deliver ← lambda *args: self.output.append(args)». Asigna el resultado a
            # «self.s».
            self.s=Session(lambda *args:self.output.append(args))
        # Llama a «self.addCleanup» con «self.s.voice.close».
        self.addCleanup(self.s.voice.close)
        # Asigna a «self.runtime» la referencia actual de «self.s.engine».
        self.runtime=self.s.engine
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «self.runtime.start».
        self.runtime.start=Mock()
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «self.runtime.stop».
        self.runtime.stop=Mock()

    # MonitorTests.toggle — Solicita el cambio del estado que se está probando.
    # Parámetro opened → indica si la ventana está abierta.
    # Llamadas directas según la ruta que se tome → self.s.dispatch, dict.
    # Al terminar normalmente devuelve None.
    def toggle(self,opened):
        # Llama a «self.s.dispatch» con «dict(op='monitor', v=opened)».
        self.s.dispatch(dict(op='monitor',v=opened))

    # MonitorTests.test_start_and_close_view_without_stopping_or_resetting — Comprueba el siguiente
    # comportamiento. Apertura y cierre sin reiniciar la cámara.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.toggle, self.runtime.start.assert_called_once,
    # self.assertFalse, self.assertTrue, self.runtime.status.update, self.assertNotIn, self.runtime.snapshot,
    # self.assertEqual, self.runtime.stop.assert_not_called, self.s.dispatch, dict,
    # self.runtime.stop.assert_called_once.
    # Al terminar normalmente devuelve None.
    def test_start_and_close_view_without_stopping_or_resetting(self):
        # Llama a «self.toggle» con «opened ← True».
        self.toggle(True)
        # Llama a «self.runtime.start.assert_called_once» sin pasar argumentos.
        self.runtime.start.assert_called_once()
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.settings['testing']».
        self.assertFalse(self.runtime.settings['testing'])
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «self.runtime.settings['preview']».
        self.assertTrue(self.runtime.settings['preview'])
        # Actualiza los campos de «self.runtime.status» con «camera='on', preview='example', letter='o'».
        # Llamadas de esta línea → self.runtime.status.update(camera='on', preview='example', letter='o').
        self.runtime.status.update(camera='on',preview='example',letter='o')
        # Asigna «False» a «self.runtime.reset».
        self.runtime.reset=False
        # Llama a «self.toggle» con «opened ← False».
        self.toggle(False)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.reset».
        self.assertFalse(self.runtime.reset)
        # Llama a «self.assertNotIn» con «'preview', self.runtime.snapshot()».
        self.assertNotIn('preview',self.runtime.snapshot())
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.runtime.snapshot()['letter'], 'o'».
        self.assertEqual(self.runtime.snapshot()['letter'],'o')
        # Llama a «self.runtime.stop.assert_not_called» sin pasar argumentos.
        self.runtime.stop.assert_not_called()
        # Llama a «self.toggle» con «opened ← True».
        self.toggle(True)
        # Llama a «self.runtime.start.assert_called_once» sin pasar argumentos.
        self.runtime.start.assert_called_once()
        # Llama a «self.s.dispatch» con «dict(op='camera')».
        self.s.dispatch(dict(op='camera'))
        # Llama a «self.runtime.stop.assert_called_once» sin pasar argumentos.
        self.runtime.stop.assert_called_once()
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.s.monitor».
        self.assertFalse(self.s.monitor)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.settings['preview']».
        self.assertFalse(self.runtime.settings['preview'])

    # MonitorTests.test_actual_shortcut_updates_visible_mode_and_preserves_feed — Comprueba el siguiente
    # comportamiento. Cambio de modo sin interrumpir el vídeo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → TemporaryDirectory, patch, candidate, Path, self.toggle,
    # self.runtime.engine.step, frame, self.s.dispatch, self.assertGreater, self.s.tick, dict,
    # self.assertEqual, self.assertTrue, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_actual_shortcut_updates_visible_mode_and_preserves_feed(self):
        # Usa «TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error. Llamadas
        # de esta línea → patch('app.bridge.Levels').
        with TemporaryDirectory() as tmp, patch('app.bridge.Levels'):
            # Llama a «candidate» con «folder ← Path(tmp), route ← 'static', label ← 'd'».
            candidate(Path(tmp),'static','d')
            # Llama a «Path» con «tmp». Asigna el resultado a «self.runtime.engine.models».
            self.runtime.engine.models=Path(tmp)
            # Llama a «self.toggle» con «opened ← True».
            self.toggle(True)
            # Recorre «(0, 0.25, 0.51, 0.7)» y asigna cada elemento a «now».
            for now in (0,.25,.51,.7):
                # Llama a «self.runtime.engine.step» con «frame('v', 'index'), now, (1280, 720),
                # self.runtime.settings, self.s.mode». Asigna el resultado a «(status, events)».
                status,events=self.runtime.engine.step(frame('v','index'),now,(1280,720),
                                                        # Pasa «self.s.mode» a «self.runtime.engine.step».
                                                        self.runtime.settings,self.s.mode)
                # Recorre «events» y asigna cada elemento a «event». Llama a «self.s.dispatch» con «event».
                for event in events:self.s.dispatch(event)
                # Entra en esta rama si se cumple «now == 0.25». Llama a «self.assertGreater» con
                # «status['progress'], 0».
                if now==.25:self.assertGreater(status['progress'],0)
            # Llama a «self.s.tick» con «1».
            self.s.tick(1)
            # Lee de «dict(self.output)» la selección «'main'». Asigna el resultado a «view».
            view=dict(self.output)['main']
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «view['mode'], 'multimedia'».
            self.assertEqual(view['mode'],'multimedia')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «view['last_shortcut']['key'], 'd'».
            self.assertEqual(view['last_shortcut']['key'],'d')
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «view['monitor']».
            self.assertTrue(view['monitor'])
            # Exige que la condición sea verdadera mediante «self.assertTrue» con
            # «self.runtime.settings['preview']».
            self.assertTrue(self.runtime.settings['preview'])
            # Exige que la condición sea falsa mediante «self.assertFalse» con
            # «self.runtime.settings['testing']».
            self.assertFalse(self.runtime.settings['testing'])

    # MonitorTests.test_switch_modes_pause_hide_and_resume — Comprueba el siguiente comportamiento. Pausa,
    # ocultación y reanudación.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.toggle, self.s.dispatch, dict, self.assertTrue,
    # self.assertEqual, self.runtime.status.update, self.assertNotIn, self.runtime.snapshot, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_switch_modes_pause_hide_and_resume(self):
        # Llama a «self.toggle» con «opened ← True».
        self.toggle(True)
        # Recorre «('mouse', 'keyboard', 'lsc', 'home')» y asigna cada elemento a «mode».
        for mode in ('mouse','keyboard','lsc','home'):
            # Llama a «self.s.dispatch» con «dict(op='mode', v=mode)».
            self.s.dispatch(dict(op='mode',v=mode))
            # Exige que la condición sea verdadera mediante «self.assertTrue» con
            # «self.runtime.settings['preview']».
            self.assertTrue(self.runtime.settings['preview'])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.runtime.mode, mode».
            self.assertEqual(self.runtime.mode,mode)
        # Llama a «self.s.dispatch» con «('command', 'pause')».
        self.s.dispatch(('command','pause'))
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.s.paused».
        self.assertTrue(self.s.paused)
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «self.runtime.settings['preview']».
        self.assertTrue(self.runtime.settings['preview'])
        # Llama a «self.s.dispatch» con «('command', 'pause')».
        self.s.dispatch(('command','pause'))
        # Actualiza los campos de «self.runtime.status» con «camera='on', preview='image'». Llamadas de esta
        # línea → self.runtime.status.update(camera='on', preview='image').
        self.runtime.status.update(camera='on',preview='image')
        # Llama a «self.s.dispatch» con «('command', 'toggle_window')».
        self.s.dispatch(('command','toggle_window'))
        # Llama a «self.assertNotIn» con «'preview', self.runtime.snapshot()».
        self.assertNotIn('preview',self.runtime.snapshot())
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.settings['preview']».
        self.assertFalse(self.runtime.settings['preview'])
        # Llama a «self.s.dispatch» con «('command', 'toggle_window')».
        self.s.dispatch(('command','toggle_window'))
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «self.runtime.settings['preview']».
        self.assertTrue(self.runtime.settings['preview'])

    # MonitorTests.test_click_panel_and_live_view_both_send_input — Comprueba el siguiente comportamiento.
    # Entrada real en monitor y panel de clics.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.s.select, self.s.dispatch, dict, self.toggle,
    # self.assertFalse, self.assertTrue, Mock, self.runtime.feedback.route,
    # actions.execute.assert_called_once_with.
    # Al terminar normalmente devuelve None.
    def test_click_panel_and_live_view_both_send_input(self):
        # Llama a «self.s.select» con «'mouse'».
        self.s.select('mouse')
        # Llama a «self.s.dispatch» con «dict(op='test_mouse', v=True)».
        self.s.dispatch(dict(op='test_mouse',v=True))
        # Llama a «self.toggle» con «opened ← True».
        self.toggle(True)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.s.monitor».
        self.assertFalse(self.s.monitor)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.settings['testing']».
        self.assertFalse(self.runtime.settings['testing'])
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.s.click_panel».
        self.assertTrue(self.s.click_panel)
        # Llama a «self.s.dispatch» con «dict(op='test_mouse', v=False)».
        self.s.dispatch(dict(op='test_mouse',v=False))
        # Llama a «self.toggle» con «opened ← True».
        self.toggle(True)
        # Llama a «self.s.dispatch» con «dict(op='test_mouse', v=True)».
        self.s.dispatch(dict(op='test_mouse',v=True))
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.settings['testing']».
        self.assertFalse(self.runtime.settings['testing'])
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «actions».
        actions=Mock()
        # Llama a «self.runtime.feedback.route» con «[('click', 'right')], actions, self.s.dispatch,
        # self.runtime.settings['testing']».
        self.runtime.feedback.route([('click','right')],actions,self.s.dispatch,
                                    # Pasa «self.runtime.settings['testing']» a «self.runtime.feedback.route».
                                    self.runtime.settings['testing'])
        # Llama a «actions.execute.assert_called_once_with» con «('click', 'right')».
        actions.execute.assert_called_once_with(('click','right'))

    # MonitorTests.test_live_sign_writing_stays_enabled — Comprueba el siguiente comportamiento. Continuidad
    # de escritura de señas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.s.select, self.s.dispatch,
    # self.runtime.status.update, self.toggle, self.assertIn, self.assertTrue, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_live_sign_writing_stays_enabled(self):
        # Llama a «self.s.select» con «'lsc'».
        self.s.select('lsc')
        # Llama a «self.s.dispatch» con «('command', 'mode:lsc')».
        self.s.dispatch(('command','mode:lsc'))
        # Actualiza los campos de «self.runtime.status» con «camera='on'». Llamadas de esta línea →
        # self.runtime.status.update(camera='on').
        self.runtime.status.update(camera='on')
        # Asigna «False» a «self.runtime.reset».
        self.runtime.reset=False
        # Llama a «self.toggle» con «opened ← True».
        self.toggle(True)
        # Llama a «self.s.dispatch» con «('text', 'o')».
        self.s.dispatch(('text','o'))
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('main', {'insert': 'o'}),
        # self.output».
        self.assertIn(('main',{'insert':'o'}),self.output)
        # Llama a «self.toggle» con «opened ← False».
        self.toggle(False)
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «self.runtime.settings['typing']».
        self.assertTrue(self.runtime.settings['typing'])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.reset».
        self.assertFalse(self.runtime.reset)
