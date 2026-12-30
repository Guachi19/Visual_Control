# Documentación original de test_keyboard_dock.py.
"""Cambios de perfil y teclado sobre aplicaciones externas, sin tocar el escritorio."""
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa SimpleNamespace desde types.
from types import SimpleNamespace
# Importa Mock, patch desde unittest.mock.
from unittest.mock import Mock, patch

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine desde application.controls.
from application.controls import Engine
# Importa accessible_line, keyboard_bounds desde application.desktop.keyboard_dock.
from application.desktop.keyboard_dock import accessible_line, keyboard_bounds
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots
# Importa detection desde tests.test_mouse_diagnostics.
from tests.test_mouse_diagnostics import detection


# ProfileTests — Agrupa los casos que comprueban keyboard dock.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_tablet_and_linear_in_every_view,
# test_drawing_in_keyboard_and_release_on_mode_switch.
class ProfileTests(unittest.TestCase):
    # ProfileTests.test_tablet_and_linear_in_every_view — Comprueba el siguiente comportamiento. Persistencia
    # de tableta y lineal.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → dict, Engine, Mock, self.subTest, step, self.assertEqual,
    # len, self.assertGreater.
    # Al terminar normalmente devuelve None.
    def test_tablet_and_linear_in_every_view(self):
        # Recorre «('tablet', 'normal', 'ink')» y asigna cada elemento a «backend».
        for backend in ('tablet','normal','ink'):
            # Crea un diccionario con «DEFAULTS, mouse_backend=backend». Asigna el resultado a «cfg».
            cfg=dict(DEFAULTS, mouse_backend=backend)
            # Llama a «Engine» con «models ← None». Asigna el resultado a «engine».
            engine=Engine(None)
            # Llama a «Mock» con «samples=[]». Asigna el resultado a «engine.lsc».
            engine.lsc=Mock(samples=[])
            # Recorre «('mouse', 'home', 'multimedia', 'keyboard', 'lsc')» y asigna cada elemento a «mode».
            for mode in ('mouse','home','multimedia','keyboard','lsc'):
                # Usa «self.subTest(backend=backend, mode=mode)» durante el bloque y ejecuta su salida incluso
                # si hay un error.
                with self.subTest(backend=backend,mode=mode):
                    # ProfileTests.test_tablet_and_linear_in_every_view.step — Avanza la simulación con una
                    # entrada controlada y recoge su efecto.
                    # Parámetro at → interviene en «sample[1][hand_slots()[0],:,0]+=at-.33».
                    # Parámetro t → interviene en «return engine.step(sample,t,(1920,1080),cfg,mode)[1]».
                    # Llamadas directas según la ruta que se tome → detection, hand_slots, engine.step.
                    # Retornos explícitos → engine.step(sample, t, (1920, 1080), cfg, mode)[1].
                    def step(at,t):
                        # Llama a «detection» con «left ← 'palm', right ← None». Asigna el resultado a
                        # «sample».
                        sample=detection('palm',None)
                        # Suma o incorpora «at - 0.33» y actualiza «sample[1][hand_slots()[0], :, 0]».
                        sample[1][hand_slots()[0],:,0]+=at-.33
                        # Entrega «engine.step(sample, t, (1920, 1080), cfg, mode)[1]» al código que llamó a
                        # la función.
                        return engine.step(sample,t,(1920,1080),cfg,mode)[1]
                    # Llama a «step» con «0.33, 0». Asigna el resultado a «start».
                    start=step(.33,0)
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «step(0.99, 0.1), []».
                    self.assertEqual(step(.99,.1),[])
                    # Llama a «step» con «0.59, 0.2». Asigna el resultado a «returned».
                    returned=step(.59,.2)
                    # Entra en esta rama si se cumple «backend == 'normal'».
                    if backend=='normal':
                        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual»
                        # con «returned, start».
                        self.assertEqual(returned,start)
                    # Sigue esta alternativa si no se tomó la rama anterior.
                    else:
                        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual»
                        # con «len(returned), 1».
                        self.assertEqual(len(returned),1)
                        # Llama a «self.assertGreater» con «returned[0][1], start[0][1] + 500».
                        self.assertGreater(returned[0][1],start[0][1]+500)

    # ProfileTests.test_drawing_in_keyboard_and_release_on_mode_switch — Comprueba el siguiente
    # comportamiento. Fin de dibujo al cambiar de modo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → dict, Engine, enumerate, engine.step, detection,
    # self.assertIn, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_drawing_in_keyboard_and_release_on_mode_switch(self):
        # Crea un diccionario con «DEFAULTS, mouse_backend='ink'». Asigna el resultado a «cfg».
        cfg=dict(DEFAULTS,mouse_backend='ink')
        # Llama a «Engine» con «models ← None». Asigna el resultado a «engine».
        engine=Engine(None)
        # Recorre «enumerate(['palm', 'palm', 'fist', 'fist'])» y asigna cada elemento a «(t, pose)».
        for t,pose in enumerate(['palm','palm','fist','fist']):
            # Llama a «engine.step» con «detection(pose, None), t * 0.1, (1280, 720), cfg, 'keyboard'». Asigna
            # el resultado a «(_, events)».
            _,events=engine.step(detection(pose,None),t*.1,(1280,720),cfg,'keyboard')
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('down',), events».
        self.assertIn(('down',),events)
        # Llama a «engine.step» con «detection('palm', None), 0.5, (1280, 720), cfg, 'home'». Asigna el
        # resultado a «(_, events)».
        _,events=engine.step(detection('palm',None),.5,(1280,720),cfg,'home')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events[0],
        # ('up',)».
        self.assertEqual(events[0],('up',))


# KeyboardTests — Agrupa los casos que comprueban keyboard dock.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → setUp, test_uses_work_area_and_keeps_line_clear,
# test_fold_select_input_reopen_and_type, test_outside_click_returns_to_mouse_even_without_auto,
# test_physical_click_outside_top_and_drag, test_drag_across_text_is_not_a_request_to_open,
# test_manual_controls_and_pause, test_editable_web_field_and_non_text_controls.
class KeyboardTests(unittest.TestCase):
    # KeyboardTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.out, self.session, self.s, self.dock.
    # Llamadas directas según la ruta que se tome → patch, dict, Session, Mock, self.s.select, self.s.command,
    # self.s.tick.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Usa «[]». Asigna el resultado a «self.out».
        self.out=[]
        # Usa «patch('app.bridge.GlobalHotkeys')» durante el bloque y ejecuta su salida incluso si hay un
        # error.
        with patch('app.bridge.GlobalHotkeys'),patch('app.bridge.Announcer'),patch('app.bridge.load_settings',return_value=dict(DEFAULTS,mouse_backend='tablet')):
            # Llama a «Session» con «deliver ← lambda *args: self.out.append(args)». Asigna el resultado a
            # «self.session».
            self.session=Session(lambda *args:self.out.append(args))
        # Asigna a «self.s» la referencia actual de «self.session».
        self.s=self.session
        # Asigna «True» a «self.s.hotkeys.can_hide».
        self.s.hotkeys.can_hide=True
        # Asigna a «self.dock» la referencia actual de «self.s.keyboard».
        self.dock=self.s.keyboard
        # Usa «(0, 0, 1920, 1040)». Asigna el resultado a «self.dock.area».
        self.dock.area=(0,0,1920,1040)
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «self.dock.poll».
        self.dock.poll=Mock()
        # Llama a «self.s.select» con «'keyboard'».
        self.s.select('keyboard')
        # Llama a «self.s.command» con «'toggle_window'».
        self.s.command('toggle_window')
        # Llama a «self.s.tick» con «1».
        self.s.tick(1)

    # KeyboardTests.test_uses_work_area_and_keeps_line_clear — Comprueba el siguiente comportamiento. Área
    # útil y línea de texto visible.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.dock.apply, keyboard_bounds, self.assertEqual,
    # self.assertTrue.
    # Al terminar normalmente devuelve None.
    def test_uses_work_area_and_keeps_line_clear(self):
        # Recorre «[(0, 0, 1920, 1040), (48, 0, 1366, 768), (0, 50, 1200, 900)]» y asigna cada elemento a
        # «area».
        for area in [(0,0,1920,1040),(48,0,1366,768),(0,50,1200,900)]:
            # Asigna a «self.dock.area» la referencia actual de «area».
            self.dock.area=area
            # Recorre «(area[3] - 36, area[1] + 23, area[3] // 2)» y asigna cada elemento a «y».
            for y in (area[3]-36,area[1]+23,area[3]//2):
                # Llama a «self.dock.apply» con «self.dock.token, (y, y + 20)».
                self.dock.apply(self.dock.token,(y,y+20))
                # Llama a «keyboard_bounds» con «area, side ← self.dock.side». Asigna el resultado a «(x, top,
                # width, height)».
                x,top,width,height=keyboard_bounds(area,self.dock.side)
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «(x,
                # width), (area[0], area[2] - area[0])».
                self.assertEqual((x,width),(area[0],area[2]-area[0]))
                # Exige que la condición sea verdadera mediante «self.assertTrue» con «top >= y + 20 or top +
                # height <= y».
                self.assertTrue(top>=y+20 or top+height<=y)
                # Exige que la condición sea verdadera mediante «self.assertTrue» con «area[1] <= top < top +
                # height <= area[3]».
                self.assertTrue(area[1]<=top<top+height<=area[3])

    # Aplica «@patch('app.bridge.send_key')» a la declaración siguiente.
    @patch('app.bridge.send_key')
    # KeyboardTests.test_fold_select_input_reopen_and_type — Comprueba el siguiente comportamiento. Plegado y
    # reapertura al escribir.
    # Parámetro send → objeto de la prueba usado en send.assert_not_called().
    # Llamadas directas según la ruta que se tome → patch, self.s.dispatch, self.assertFalse, self.s.tick,
    # self.assertEqual, self.assertTrue, self.assertLess, dict, send.assert_not_called, self.dock.apply,
    # send.assert_called_once_with, self.assertGreater.
    # Al terminar normalmente devuelve None.
    def test_fold_select_input_reopen_and_type(self,send):
        # Asigna a «token» la referencia actual de «self.dock.token».
        token=self.dock.token
        # Llama a «self.s.dispatch» con «{'op': 'open_keyboard'}».
        self.s.dispatch({'op':'open_keyboard'})
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.dock.folded».
        self.assertFalse(self.dock.folded)
        # Llama a «self.s.dispatch» con «{'op': 'fold_keyboard'}».
        self.s.dispatch({'op':'fold_keyboard'})
        # Llama a «self.s.tick» con «2».
        self.s.tick(2)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.s.last_windows, {'keyboard'}».
        self.assertEqual(self.s.last_windows,{'keyboard'})
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.dock.folded».
        self.assertTrue(self.dock.folded)
        # Llama a «self.assertLess» con «self.s.keyboard_rect[2], 300».
        self.assertLess(self.s.keyboard_rect[2],300)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.s.engine.mode, 'mouse'».
        self.assertEqual(self.s.engine.mode,'mouse')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.s.engine.settings['mouse_backend'], 'tablet'».
        self.assertEqual(self.s.engine.settings['mouse_backend'],'tablet')
        # Llama a «self.s.dispatch» con «dict(op='key', v='x')».
        self.s.dispatch(dict(op='key',v='x'))
        # Llama a «send.assert_not_called» sin pasar argumentos.
        send.assert_not_called()
        # Llama a «self.dock.apply» con «token, (125, 140)».
        self.dock.apply(token,(125,140))
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.dock.folded».
        self.assertTrue(self.dock.folded)
        # Asigna «0» a «self.dock.ignore_until».
        self.dock.ignore_until=0
        # Llama a «self.s.dispatch» con «('keyboard_click', [0.5, 0.9], (1920, 1080))».
        self.s.dispatch(('keyboard_click',[.5,.9],(1920,1080)))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.dock.click, (960, 971)».
        self.assertEqual(self.dock.click,(960,971))
        # Llama a «self.dock.apply» con «self.dock.token, None».
        self.dock.apply(self.dock.token,None)
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.dock.folded».
        self.assertTrue(self.dock.folded)
        # Llama a «self.dock.apply» con «self.dock.token, (960, 982)».
        self.dock.apply(self.dock.token,(960,982))
        # Llama a «self.s.tick» con «3».
        self.s.tick(3)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.s.last_windows, {'keyboard'}».
        self.assertEqual(self.s.last_windows,{'keyboard'})
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «dict(self.out)['keyboard_bounds'][1], 0».
        self.assertEqual(dict(self.out)['keyboard_bounds'][1],0)
        # Llama a «self.s.dispatch» con «dict(op='key', v='ñ')».
        self.s.dispatch(dict(op='key',v='ñ'))
        # Llama a «send.assert_called_once_with» con «'ñ'».
        send.assert_called_once_with('ñ')
        # Llama a «self.dock.apply» con «self.dock.token, (12, 34)».
        self.dock.apply(self.dock.token,(12,34))
        # Llama a «self.s.tick» con «4».
        self.s.tick(4)
        # Llama a «self.assertGreater» con «dict(self.out)['keyboard_bounds'][1], 500».
        self.assertGreater(dict(self.out)['keyboard_bounds'][1],500)

    # KeyboardTests.test_outside_click_returns_to_mouse_even_without_auto — Comprueba el siguiente
    # comportamiento. Clic externo que vuelve al mouse.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.s.dispatch, self.assertFalse, self.assertTrue,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_outside_click_returns_to_mouse_even_without_auto(self):
        # Asigna «False» a «self.s.settings['keyboard_auto']».
        self.s.settings['keyboard_auto']=False
        # Llama a «self.s.dispatch» con «('keyboard_click', [0.5, 0.9], (1920, 1080))».
        self.s.dispatch(('keyboard_click',[.5,.9],(1920,1080)))
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.dock.folded».
        self.assertFalse(self.dock.folded)
        # Llama a «self.s.dispatch» con «('keyboard_click', [0.5, 0.1], (1920, 1080))».
        self.s.dispatch(('keyboard_click',[.5,.1],(1920,1080)))
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.dock.folded».
        self.assertTrue(self.dock.folded)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.s.engine.mode, 'mouse'».
        self.assertEqual(self.s.engine.mode,'mouse')

    # KeyboardTests.test_physical_click_outside_top_and_drag — Comprueba el siguiente comportamiento. Clic
    # físico fuera del panel y arrastre.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.dock.observe_button, self.assertFalse, self.s.tick,
    # self.assertTrue, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_physical_click_outside_top_and_drag(self):
        # Asigna «'top'» a «self.dock.side».
        self.dock.side='top'
        # Llama a «self.dock.observe_button» con «True, (200, 100), 1».
        self.dock.observe_button(True,(200,100),1)
        # Llama a «self.dock.observe_button» con «False, (200, 980), 1.2».
        self.dock.observe_button(False,(200,980),1.2)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.dock.folded».
        self.assertFalse(self.dock.folded)
        # Prepara una función que evaluará «self.dock.observe_button(False, (200, 980), now)» cuando se
        # invoque. Asigna el resultado a «self.dock.poll.side_effect».
        self.dock.poll.side_effect=lambda now:self.dock.observe_button(False,(200,980),now)
        # Llama a «self.s.tick» con «2».
        self.s.tick(2)
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.dock.folded».
        self.assertTrue(self.dock.folded)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.s.engine.mode, 'mouse'».
        self.assertEqual(self.s.engine.mode,'mouse')

    # KeyboardTests.test_drag_across_text_is_not_a_request_to_open — Comprueba el siguiente comportamiento.
    # Arrastre sobre texto sin reapertura.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.dock.fold, self.dock.observe_button,
    # self.assertIsNone, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_drag_across_text_is_not_a_request_to_open(self):
        # Llama a «self.dock.fold» con «0».
        self.dock.fold(0)
        # Asigna «0» a «self.dock.ignore_until».
        self.dock.ignore_until=0
        # Llama a «self.dock.observe_button» con «True, (100, 200), 1».
        self.dock.observe_button(True,(100,200),1)
        # Llama a «self.dock.observe_button» con «True, (150, 290), 1.2».
        self.dock.observe_button(True,(150,290),1.2)
        # Llama a «self.dock.observe_button» con «False, (100, 200), 1.3».
        self.dock.observe_button(False,(100,200),1.3)
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «self.dock.click».
        self.assertIsNone(self.dock.click)
        # Llama a «self.dock.observe_button» con «True, (100, 200), 2».
        self.dock.observe_button(True,(100,200),2)
        # Llama a «self.dock.observe_button» con «False, (102, 201), 2.3».
        self.dock.observe_button(False,(102,201),2.3)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.dock.click, (102, 201)».
        self.assertEqual(self.dock.click,(102,201))

    # KeyboardTests.test_manual_controls_and_pause — Comprueba el siguiente comportamiento. Controles manuales
    # y pausa.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.dock.apply, self.s.dispatch, dict, self.assertEqual,
    # self.s.tick, self.s.command, self.assertFalse, self.assertNotIn.
    # Al terminar normalmente devuelve None.
    def test_manual_controls_and_pause(self):
        # Llama a «self.dock.apply» con «self.dock.token, (900, 924)».
        self.dock.apply(self.dock.token,(900,924))
        # Llama a «self.s.dispatch» con «dict(op='move_keyboard')».
        self.s.dispatch(dict(op='move_keyboard'))
        # Llama a «self.dock.apply» con «self.dock.token, (900, 924)».
        self.dock.apply(self.dock.token,(900,924))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.dock.side, 'bottom'».
        self.assertEqual(self.dock.side,'bottom')
        # Llama a «self.s.dispatch» con «dict(op='fold_keyboard')».
        self.s.dispatch(dict(op='fold_keyboard'))
        # Llama a «self.s.tick» con «2».
        self.s.tick(2)
        # Llama a «self.s.dispatch» con «('command', 'mode:keyboard')».
        self.s.dispatch(('command','mode:keyboard'))
        # Llama a «self.s.tick» con «3».
        self.s.tick(3)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.s.last_windows, {'keyboard'}».
        self.assertEqual(self.s.last_windows,{'keyboard'})
        # Llama a «self.s.command» con «'pause'».
        self.s.command('pause')
        # Llama a «self.s.tick» con «4».
        self.s.tick(4)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.dock.active».
        self.assertFalse(self.dock.active)
        # Llama a «self.assertNotIn» con «'keyboard', self.s.last_windows».
        self.assertNotIn('keyboard',self.s.last_windows)

    # KeyboardTests.test_editable_web_field_and_non_text_controls — Comprueba el siguiente comportamiento.
    # Distinción entre editor web y otros controles.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Mock, SimpleNamespace, self.assertEqual, accessible_line,
    # self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_editable_web_field_and_non_text_controls(self):
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «api».
        api=Mock()
        # Asigna a «el» la referencia actual de «api.GetFocusedElement.return_value».
        el=api.GetFocusedElement.return_value
        # Asigna «True» a «el.CurrentIsEnabled».
        el.CurrentIsEnabled=True
        # Llama a «SimpleNamespace» con «left=100, right=500, top=500, bottom=540». Asigna el resultado a
        # «el.CurrentBoundingRectangle».
        el.CurrentBoundingRectangle=SimpleNamespace(left=100,right=500,top=500,bottom=540)
        # Asigna «50004» a «el.CurrentControlType».
        el.CurrentControlType=50004
        # Asigna «False» a «el.GetCurrentPropertyValue.return_value».
        el.GetCurrentPropertyValue.return_value=False
        # Deja «el.GetCurrentPattern.return_value» sin un valor activo (None).
        el.GetCurrentPattern.return_value=None
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «accessible_line(api, None, (120, 510)), (510, 511)».
        self.assertEqual(accessible_line(api,None,(120,510)),(510,511))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «accessible_line(api, None,
        # (90, 510))».
        self.assertIsNone(accessible_line(api,None,(90,510)))
        # Asigna «True» a «el.GetCurrentPropertyValue.return_value».
        el.GetCurrentPropertyValue.return_value=True
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «accessible_line(api, None,
        # (150, 524))».
        self.assertIsNone(accessible_line(api,None,(150,524)))
        # Asigna «False» a «el.GetCurrentPropertyValue.return_value».
        el.GetCurrentPropertyValue.return_value=False
        # Asigna «50000» a «el.CurrentControlType».
        el.CurrentControlType=50000
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «accessible_line(api, None,
        # (150, 524))».
        self.assertIsNone(accessible_line(api,None,(150,524)))
        # Asigna «50030» a «el.CurrentControlType».
        el.CurrentControlType=50030
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «el.GetCurrentPattern.return_value».
        el.GetCurrentPattern.return_value=Mock()
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «caret».
        caret=Mock()
        # Usa «(120, 515, 1, 16)». Asigna el resultado a «caret.GetBoundingRectangles.return_value».
        caret.GetBoundingRectangles.return_value=(120,515,1,16)
        # Usa «(True, caret)». Asigna el resultado a
        # «el.GetCurrentPattern.return_value.QueryInterface.return_value.GetCaretRange.return_value».
        el.GetCurrentPattern.return_value.QueryInterface.return_value.GetCaretRange.return_value=(True,caret)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «accessible_line(api, Mock(), (120, 520)), (515, 531)».
        self.assertEqual(accessible_line(api,Mock(),(120,520)),(515,531))
