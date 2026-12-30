"""Lateralidad real del detector, botones y aislamiento de la prueba visual."""
from types import SimpleNamespace as Obj
from unittest import TestCase
from unittest.mock import Mock,patch

from app.bridge import Session
from app.preferences import DEFAULTS
from application.controls import Engine
from application.live_gestures import frame_samples, hand_slots
from application.mouse_diagnostics import MouseFeedback
from tests.test_hand_controls import landmarks
from testing_modules import buscar_opcion


# Prepara el resultado de una detección controlada.
def detection(left,right,swap=False):
    hands=[]
    labels=[]
    for name,side,x in [(right,'Left',.74),(left,'Right',.33)]:
        if name is None:continue
        hands.append(landmarks(x,name))
        labels.append([Obj(category_name=side,score=.95)])
    return frame_samples(Obj(hand_landmarks=hands,handedness=labels),640,480,swap)


# Agrupa los casos que comprueban mouse diagnostics.
class MouseTests(TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        self.engine=Engine(None)

    # Ejecuta la ruta de diagnóstico con los eventos simulados.
    def process(self,frame,now=0,**settings):
        return self.engine.step(frame,now,(1920,1080),dict(DEFAULTS,**settings),'mouse')

    # Comprueba el siguiente comportamiento. Lateralidad respecto al módulo siete.
    def test_individual_hands_match_module_seven(self):
        # El módulo 7 convierte Right en Izq y Left en Der en la imagen espejo.
        self.assertEqual(hand_slots(),(1,0))
        left=self.process(detection('palm',None))
        self.assertEqual(left[0]['control'],'palm')
        self.assertEqual(left[1][0][0],'move')
        right=self.process(detection(None,'palm'))
        self.assertEqual(right[0]['main_pose'],'palm')
        self.assertIsNone(right[0]['point'])
        self.assertEqual(right[1],[])

    # Comprueba el siguiente comportamiento. Inversión independiente de la mano dominante.
    def test_invert_camera_is_independent_of_signing_hand(self):
        for dominant in ('left','right'):
            state,out=self.process(detection(None,'palm'),swap_hands=True,dominant=dominant)
            self.assertIsNotNone(state['point'])
            self.assertEqual(out[0][0],'move')
            self.assertIsNone(self.process(detection('palm',None),swap_hands=True,dominant=dominant)[0]['point'])

    # Comprueba el siguiente comportamiento. Etiquetas y botones reales distintos.
    def test_distinct_labels_and_real_buttons(self):
        for dominant in ('right','left'):
            self.engine=Engine(None)
            clicks=[]
            for i,pair in enumerate([('palm','palm'),('fist','palm'),('palm','palm'),('palm','fist'),('palm','palm')]):
                for dt in (0,.1,.2):
                    _,events=self.process(detection(*pair),i*.4+dt,dominant=dominant)
                    clicks.extend(ev for ev in events if ev[0]!='move')
            self.assertEqual(clicks,[('down',),('up',),('down','right'),('up','right')])

    # Comprueba el siguiente comportamiento. Prueba simulada sin entrada física.
    def test_test_mode_never_drives_windows(self):
        feedback=MouseFeedback()
        actions,emit=Mock(),Mock()
        events=[('move',12,23),('click','left'),('click','right'),('down',),('up',),
                ('scroll',1),('command','toggle_window')]
        counts=feedback.route(events,actions,emit,True)
        self.assertEqual(counts,dict(left=2,right=1,last='left'))
        actions.execute.assert_not_called()
        emit.assert_not_called()
        feedback.route(events,actions,emit,False)
        self.assertEqual(actions.execute.call_count,6)
        emit.assert_called_once_with(events[-1])

    @patch('app.bridge.GlobalHotkeys')
    # Comprueba el siguiente comportamiento. Vídeo solo con prueba visible.
    def test_camera_preview_only_in_visible_test(self,_):
        s=Session(lambda *_:None)
        self.addCleanup(s.voice.close)
        s.mode='mouse'
        with patch.object(s.engine,'start') as start:
            s.dispatch(dict(op='test_mouse',v=True))
            start.assert_called_once()
            self.assertTrue(s.engine.settings['preview'])
            s.command('toggle_window')
            self.assertFalse(s.engine.settings['preview'])
            self.assertFalse(s.engine.settings['testing'])
            self.assertTrue(s.click_panel)
            s.command('toggle_window')
            s.dispatch(dict(op='test_mouse',v=False))
            self.assertFalse(s.engine.settings['testing'])
            self.assertFalse(s.engine.settings['preview'])

    # Comprueba el siguiente comportamiento. Numeración histórica del selector.
    def test_launcher_keeps_original_numbers(self):
        self.assertEqual(buscar_opcion('1').clave,'mouse')
        self.assertEqual(buscar_opcion('7').clave,'dos-manos')
        self.assertEqual(buscar_opcion('13').argumentos,('-m','app','--probar-clics'))
