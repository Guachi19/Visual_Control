"""La vista de cámara comparte el motor real y no cambia sus controles."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from app.bridge import Session
from app.preferences import DEFAULTS
from tests.test_hand_controls import candidate, frame


# Agrupa los casos que comprueban live monitor.
class MonitorTests(unittest.TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        self.output=[]
        with patch('app.bridge.GlobalHotkeys'),patch('app.bridge.Announcer'),patch('app.bridge.load_settings',return_value=DEFAULTS.copy()):
            self.s=Session(lambda *args:self.output.append(args))
        self.addCleanup(self.s.voice.close)
        self.runtime=self.s.engine
        self.runtime.start=Mock()
        self.runtime.stop=Mock()

    # Solicita el cambio del estado que se está probando.
    def toggle(self,opened):
        self.s.dispatch(dict(op='monitor',v=opened))

    # Comprueba el siguiente comportamiento. Apertura y cierre sin reiniciar la cámara.
    def test_start_and_close_view_without_stopping_or_resetting(self):
        self.toggle(True)
        self.runtime.start.assert_called_once()
        self.assertFalse(self.runtime.settings['testing'])
        self.assertTrue(self.runtime.settings['preview'])
        self.runtime.status.update(camera='on',preview='example',letter='o')
        self.runtime.reset=False
        self.toggle(False)
        self.assertFalse(self.runtime.reset)
        self.assertNotIn('preview',self.runtime.snapshot())
        self.assertEqual(self.runtime.snapshot()['letter'],'o')
        self.runtime.stop.assert_not_called()
        self.toggle(True)
        self.runtime.start.assert_called_once()
        self.s.dispatch(dict(op='camera'))
        self.runtime.stop.assert_called_once()
        self.assertFalse(self.s.monitor)
        self.assertFalse(self.runtime.settings['preview'])

    # Comprueba el siguiente comportamiento. Cambio de modo sin interrumpir el vídeo.
    def test_actual_shortcut_updates_visible_mode_and_preserves_feed(self):
        with TemporaryDirectory() as tmp, patch('app.bridge.Levels'):
            candidate(Path(tmp),'static','d')
            self.runtime.engine.models=Path(tmp)
            self.toggle(True)
            for now in (0,.25,.51,.7):
                status,events=self.runtime.engine.step(frame('v','index'),now,(1280,720),
                                                        self.runtime.settings,self.s.mode)
                for event in events:self.s.dispatch(event)
                if now==.25:self.assertGreater(status['progress'],0)
            self.s.tick(1)
            view=dict(self.output)['main']
            self.assertEqual(view['mode'],'multimedia')
            self.assertEqual(view['last_shortcut']['key'],'d')
            self.assertTrue(view['monitor'])
            self.assertTrue(self.runtime.settings['preview'])
            self.assertFalse(self.runtime.settings['testing'])

    # Comprueba el siguiente comportamiento. Pausa, ocultación y reanudación.
    def test_switch_modes_pause_hide_and_resume(self):
        self.toggle(True)
        for mode in ('mouse','keyboard','lsc','home'):
            self.s.dispatch(dict(op='mode',v=mode))
            self.assertTrue(self.runtime.settings['preview'])
            self.assertEqual(self.runtime.mode,mode)
        self.s.dispatch(('command','pause'))
        self.assertTrue(self.s.paused)
        self.assertTrue(self.runtime.settings['preview'])
        self.s.dispatch(('command','pause'))
        self.runtime.status.update(camera='on',preview='image')
        self.s.dispatch(('command','toggle_window'))
        self.assertNotIn('preview',self.runtime.snapshot())
        self.assertFalse(self.runtime.settings['preview'])
        self.s.dispatch(('command','toggle_window'))
        self.assertTrue(self.runtime.settings['preview'])

    # Comprueba el siguiente comportamiento. Entrada real en monitor y panel de clics.
    def test_click_panel_and_live_view_both_send_input(self):
        self.s.select('mouse')
        self.s.dispatch(dict(op='test_mouse',v=True))
        self.toggle(True)
        self.assertFalse(self.s.monitor)
        self.assertFalse(self.runtime.settings['testing'])
        self.assertTrue(self.s.click_panel)
        self.s.dispatch(dict(op='test_mouse',v=False))
        self.toggle(True)
        self.s.dispatch(dict(op='test_mouse',v=True))
        self.assertFalse(self.runtime.settings['testing'])
        actions=Mock()
        self.runtime.feedback.route([('click','right')],actions,self.s.dispatch,
                                    self.runtime.settings['testing'])
        actions.execute.assert_called_once_with(('click','right'))

    # Comprueba el siguiente comportamiento. Continuidad de escritura de señas.
    def test_live_sign_writing_stays_enabled(self):
        self.s.select('lsc')
        self.s.dispatch(('command','mode:lsc'))
        self.runtime.status.update(camera='on')
        self.runtime.reset=False
        self.toggle(True)
        self.s.dispatch(('text','o'))
        self.assertIn(('main',{'insert':'o'}),self.output)
        self.toggle(False)
        self.assertTrue(self.runtime.settings['typing'])
        self.assertFalse(self.runtime.reset)
