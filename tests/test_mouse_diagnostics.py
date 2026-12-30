# Documentación original de test_mouse_diagnostics.py.
"""Lateralidad real del detector, botones y aislamiento de la prueba visual."""
# Importa SimpleNamespace como Obj desde types.
from types import SimpleNamespace as Obj
# Importa TestCase desde unittest.
from unittest import TestCase
# Importa Mock, patch desde unittest.mock.
from unittest.mock import Mock,patch

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine desde application.controls.
from application.controls import Engine
# Importa frame_samples, hand_slots desde application.live_gestures.
from application.live_gestures import frame_samples, hand_slots
# Importa MouseFeedback desde application.mouse_diagnostics.
from application.mouse_diagnostics import MouseFeedback
# Importa landmarks desde tests.test_hand_controls.
from tests.test_hand_controls import landmarks
# Importa buscar_opcion desde testing_modules.
from testing_modules import buscar_opcion


# detection — Prepara el resultado de una detección controlada.
# Parámetro left → entrada simulada para la mano izquierda.
# Parámetro right → entrada simulada para la mano derecha.
# Parámetro swap por defecto False → indica si se intercambia la asignación izquierda/derecha.
# Llamadas directas según la ruta que se tome → hands.append, landmarks, labels.append, Obj, frame_samples.
# Retornos explícitos → frame_samples(Obj(hand_landmarks=hands, handedness=labels), 640, 480, swap).
def detection(left,right,swap=False):
    # Usa «[]». Asigna el resultado a «hands».
    hands=[]
    # Usa «[]». Asigna el resultado a «labels».
    labels=[]
    # Recorre «[(right, 'Left', 0.74), (left, 'Right', 0.33)]» y asigna cada elemento a «(name, side, x)».
    for name,side,x in [(right,'Left',.74),(left,'Right',.33)]:
        # Entra en esta rama si se cumple «name is None». Omite el resto de esta vuelta y pasa a la siguiente.
        if name is None:continue
        # Agrega a «hands» el valor «landmarks(x, name)». Llamadas de esta línea → hands.append(landmarks(x,
        # name)).
        hands.append(landmarks(x,name))
        # Agrega a «labels» el valor «[Obj(category_name=side, score=0.95)]». Llamadas de esta línea →
        # labels.append([Obj(category_name=side, score=0.95)]).
        labels.append([Obj(category_name=side,score=.95)])
    # Llama a «frame_samples» con «results ← Obj(hand_landmarks=hands, handedness=labels), width ← 640, height
    # ← 480, swap» y devuelve el resultado.
    return frame_samples(Obj(hand_landmarks=hands,handedness=labels),640,480,swap)


# MouseTests — Agrupa los casos que comprueban mouse diagnostics.
# Hereda de TestCase.
# Métodos definidos aquí → setUp, process, test_individual_hands_match_module_seven,
# test_invert_camera_is_independent_of_signing_hand, test_distinct_labels_and_real_buttons,
# test_test_mode_never_drives_windows, test_camera_preview_only_in_visible_test,
# test_launcher_keeps_original_numbers.
class MouseTests(TestCase):
    # MouseTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → Engine.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
        self.engine=Engine(None)

    # MouseTests.process — Ejecuta la ruta de diagnóstico con los eventos simulados.
    # Parámetro frame → imagen actual de la cámara.
    # Parámetro now por defecto 0 → instante actual en segundos para comparar duraciones.
    # Parámetro settings → ajustes de la aplicación.
    # Llamadas directas según la ruta que se tome → self.engine.step, dict.
    # Retornos explícitos → self.engine.step(frame, now, (1920, 1080), dict(DEFAULTS, **settings), 'mouse').
    def process(self,frame,now=0,**settings):
        # Llama a «self.engine.step» con «frame, now, (1920, 1080), dict(DEFAULTS, **settings), 'mouse'» y
        # devuelve el resultado.
        return self.engine.step(frame,now,(1920,1080),dict(DEFAULTS,**settings),'mouse')

    # MouseTests.test_individual_hands_match_module_seven — Comprueba el siguiente comportamiento. Lateralidad
    # respecto al módulo siete.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, hand_slots, self.process, detection,
    # self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_individual_hands_match_module_seven(self):
        # El módulo 7 convierte Right en Izq y Left en Der en la imagen espejo.
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «hand_slots(),
        # (1, 0)».
        self.assertEqual(hand_slots(),(1,0))
        # Llama a «self.process» con «frame ← detection('palm', None)». Asigna el resultado a «left».
        left=self.process(detection('palm',None))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «left[0]['control'], 'palm'».
        self.assertEqual(left[0]['control'],'palm')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «left[1][0][0], 'move'».
        self.assertEqual(left[1][0][0],'move')
        # Llama a «self.process» con «frame ← detection(None, 'palm')». Asigna el resultado a «right».
        right=self.process(detection(None,'palm'))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «right[0]['main_pose'], 'palm'».
        self.assertEqual(right[0]['main_pose'],'palm')
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «right[0]['point']».
        self.assertIsNone(right[0]['point'])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «right[1],
        # []».
        self.assertEqual(right[1],[])

    # MouseTests.test_invert_camera_is_independent_of_signing_hand — Comprueba el siguiente comportamiento.
    # Inversión independiente de la mano dominante.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.process, detection, self.assertIsNotNone,
    # self.assertEqual, self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_invert_camera_is_independent_of_signing_hand(self):
        # Recorre «('left', 'right')» y asigna cada elemento a «dominant».
        for dominant in ('left','right'):
            # Llama a «self.process» con «frame ← detection(None, 'palm'), swap_hands=True,
            # dominant=dominant». Asigna el resultado a «(state, out)».
            state,out=self.process(detection(None,'palm'),swap_hands=True,dominant=dominant)
            # Llama a «self.assertIsNotNone» con «state['point']».
            self.assertIsNotNone(state['point'])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «out[0][0], 'move'».
            self.assertEqual(out[0][0],'move')
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con
            # «self.process(detection('palm', None), swap_ha…».
            self.assertIsNone(self.process(detection('palm',None),swap_hands=True,dominant=dominant)[0]['point'])

    # MouseTests.test_distinct_labels_and_real_buttons — Comprueba el siguiente comportamiento. Etiquetas y
    # botones reales distintos.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → Engine, enumerate, self.process, detection, clicks.extend,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_distinct_labels_and_real_buttons(self):
        # Recorre «('right', 'left')» y asigna cada elemento a «dominant».
        for dominant in ('right','left'):
            # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
            self.engine=Engine(None)
            # Usa «[]». Asigna el resultado a «clicks».
            clicks=[]
            # Recorre «enumerate([('palm', 'palm'), ('fist', 'palm'), ('palm', 'palm'), ('palm', 'fist'),
            # ('pa…» y asigna cada elemento a «(i, pair)».
            for i,pair in enumerate([('palm','palm'),('fist','palm'),('palm','palm'),('palm','fist'),('palm','palm')]):
                # Recorre «(0, 0.1, 0.2)» y asigna cada elemento a «dt».
                for dt in (0,.1,.2):
                    # Llama a «self.process» con «frame ← detection(*pair), now ← i * 0.4 + dt,
                    # dominant=dominant». Asigna el resultado a «(_, events)».
                    _,events=self.process(detection(*pair),i*.4+dt,dominant=dominant)
                    # Agrega a «clicks» los elementos de «(ev for ev in events if ev[0] != 'move')». Llamadas
                    # de esta línea → clicks.extend((ev for ev in events if ev[0] != 'move')).
                    clicks.extend(ev for ev in events if ev[0]!='move')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «clicks,
            # [('down',), ('up',), ('down', 'right'), ('up'…».
            self.assertEqual(clicks,[('down',),('up',),('down','right'),('up','right')])

    # MouseTests.test_test_mode_never_drives_windows — Comprueba el siguiente comportamiento. Prueba simulada
    # sin entrada física.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → MouseFeedback, Mock, feedback.route, self.assertEqual,
    # dict, actions.execute.assert_not_called, emit.assert_not_called, emit.assert_called_once_with.
    # Al terminar normalmente devuelve None.
    def test_test_mode_never_drives_windows(self):
        # Llama a «MouseFeedback» sin pasar argumentos. Asigna el resultado a «feedback».
        feedback=MouseFeedback()
        # Usa «(Mock(), Mock())». Asigna el resultado a «(actions, emit)».
        actions,emit=Mock(),Mock()
        # Usa «[('move', 12, 23), ('click', 'left'), ('click', 'right'), ('down',), ('up',), ('scroll'…».
        # Asigna el resultado a «events».
        events=[('move',12,23),('click','left'),('click','right'),('down',),('up',),
                # Continúa la expresión de MouseTests.test_test_mode_never_drives_windows con
                # «('scroll',1),('command','toggle_window')]».
                ('scroll',1),('command','toggle_window')]
        # Llama a «feedback.route» con «events, actions, emit, True». Asigna el resultado a «counts».
        counts=feedback.route(events,actions,emit,True)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «counts,
        # dict(left=2, right=1, last='left')».
        self.assertEqual(counts,dict(left=2,right=1,last='left'))
        # Llama a «actions.execute.assert_not_called» sin pasar argumentos.
        actions.execute.assert_not_called()
        # Llama a «emit.assert_not_called» sin pasar argumentos.
        emit.assert_not_called()
        # Llama a «feedback.route» con «events, actions, emit, False».
        feedback.route(events,actions,emit,False)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «actions.execute.call_count, 6».
        self.assertEqual(actions.execute.call_count,6)
        # Llama a «emit.assert_called_once_with» con «events[-1]».
        emit.assert_called_once_with(events[-1])

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # MouseTests.test_camera_preview_only_in_visible_test — Comprueba el siguiente comportamiento. Vídeo solo
    # con prueba visible.
    # Parámetro _ → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, Session, self.addCleanup, patch.object, s.dispatch,
    # dict, start.assert_called_once, self.assertTrue, s.command, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_camera_preview_only_in_visible_test(self,_):
        # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «s».
        s=Session(lambda *_:None)
        # Llama a «self.addCleanup» con «s.voice.close».
        self.addCleanup(s.voice.close)
        # Asigna «'mouse'» a «s.mode».
        s.mode='mouse'
        # Usa «patch.object(s.engine, 'start')» durante el bloque y ejecuta su salida incluso si hay un error.
        with patch.object(s.engine,'start') as start:
            # Llama a «s.dispatch» con «dict(op='test_mouse', v=True)».
            s.dispatch(dict(op='test_mouse',v=True))
            # Llama a «start.assert_called_once» sin pasar argumentos.
            start.assert_called_once()
            # Exige que la condición sea verdadera mediante «self.assertTrue» con
            # «s.engine.settings['preview']».
            self.assertTrue(s.engine.settings['preview'])
            # Llama a «s.command» con «'toggle_window'».
            s.command('toggle_window')
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.engine.settings['preview']».
            self.assertFalse(s.engine.settings['preview'])
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.engine.settings['testing']».
            self.assertFalse(s.engine.settings['testing'])
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «s.click_panel».
            self.assertTrue(s.click_panel)
            # Llama a «s.command» con «'toggle_window'».
            s.command('toggle_window')
            # Llama a «s.dispatch» con «dict(op='test_mouse', v=False)».
            s.dispatch(dict(op='test_mouse',v=False))
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.engine.settings['testing']».
            self.assertFalse(s.engine.settings['testing'])
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.engine.settings['preview']».
            self.assertFalse(s.engine.settings['preview'])

    # MouseTests.test_launcher_keeps_original_numbers — Comprueba el siguiente comportamiento. Numeración
    # histórica del selector.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, buscar_opcion.
    # Al terminar normalmente devuelve None.
    def test_launcher_keeps_original_numbers(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «buscar_opcion('1').clave, 'mouse'».
        self.assertEqual(buscar_opcion('1').clave,'mouse')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «buscar_opcion('7').clave, 'dos-manos'».
        self.assertEqual(buscar_opcion('7').clave,'dos-manos')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «buscar_opcion('13').argumentos, ('-m', 'app', '--probar-clics')».
        self.assertEqual(buscar_opcion('13').argumentos,('-m','app','--probar-clics'))
