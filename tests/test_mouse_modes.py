# Documentación original de test_mouse_modes.py.
"""Recorrido de cada gesto hasta los eventos que se entregan a SendInput."""
# Carga ctypes para usarlo en este ámbito.
import ctypes
# Importa Path desde pathlib.
from pathlib import Path
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa Mock, patch desde unittest.mock.
from unittest.mock import Mock, patch

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS, save_settings, load_settings desde app.preferences.
from app.preferences import DEFAULTS, save_settings, load_settings
# Importa PalmPointer desde application.controls.
from application.controls import PalmPointer
# Importa Input, WindowsActions desde application.desktop.windows_actions.
from application.desktop.windows_actions import Input, WindowsActions
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots
# Importa detection desde tests.test_mouse_diagnostics.
from tests.test_mouse_diagnostics import detection


# MouseModeTests — Agrupa los casos que comprueban mouse modes.
# Hereda de unittest.TestCase.
class MouseModeTests(unittest.TestCase):
    # MouseModeTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a
    # este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.session, self.runtime, self.actions, self.sent.
    # Llamadas directas según la ruta que se tome → patch, DEFAULTS.copy, Session, Mock, self.session.select,
    # WindowsActions.__new__.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Usa «patch('app.bridge.GlobalHotkeys')» durante el bloque y ejecuta su salida incluso si hay un
        # error. Llamadas de esta línea → DEFAULTS.copy().
        with patch('app.bridge.GlobalHotkeys'),patch('app.bridge.Announcer'),patch('app.bridge.load_settings',return_value=DEFAULTS.copy()):
            # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «self.session».
            self.session=Session(lambda *_:None)
        # Asigna a «self.runtime» la referencia actual de «self.session.engine».
        self.runtime=self.session.engine
        # Llama a «Mock» con «return_value=True». Asigna el resultado a «self.runtime.start».
        self.runtime.start=Mock(return_value=True)
        # Llama a «self.session.select» con «'mouse'».
        self.session.select('mouse')
        # Llama a «WindowsActions.__new__» con «WindowsActions». Asigna el resultado a «self.actions».
        self.actions=WindowsActions.__new__(WindowsActions)
        # Asigna «False» a «self.actions.drag».
        self.actions.drag=False
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «self.actions.user32».
        self.actions.user32=Mock()
        # Usa «[]». Asigna el resultado a «self.sent».
        self.sent=[]
        # MouseModeTests.setUp.send — Registra las órdenes en la prueba sin usar el dispositivo real.
        # Parámetro count → interviene en «return count».
        # Parámetro events → eventos que se deben distribuir.
        # Parámetro sz → interviene en «self.assertEqual(sz,40 if ctypes.sizeof(ctypes.c_void_p)==8 else 28)».
        # Llamadas directas según la ruta que se tome → self.assertEqual, ctypes.sizeof, self.assertTrue, all,
        # self.sent.append.
        # Retornos explícitos → count.
        def send(count,events,sz):
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «sz, 40 if
            # ctypes.sizeof(ctypes.c_void_p) == 8 els…».
            self.assertEqual(sz,40 if ctypes.sizeof(ctypes.c_void_p)==8 else 28)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «all((e.kind == 0 for e in
            # events))».
            self.assertTrue(all(e.kind==0 for e in events))
            # Agrega a «self.sent» el valor «[e.mouse.flags for e in events]». Llamadas de esta línea →
            # self.sent.append([e.mouse.flags for e in events]).
            self.sent.append([e.mouse.flags for e in events])
            # Entrega «count» al código que llamó a la función.
            return count
        # Asigna a «self.actions.user32.SendInput.side_effect» la referencia actual de «send».
        self.actions.user32.SendInput.side_effect=send

    # MouseModeTests.step — Avanza la simulación con una entrada controlada y recoge su efecto.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro t → interviene en
    # «_,events=self.runtime.engine.step(sample,t,(1920,1080),cfg,self.runtime.mode)».
    # Llamadas directas según la ruta que se tome → self.runtime.engine.step, self.runtime.feedback.route,
    # Mock.
    # Retornos explícitos → self.runtime.feedback.route(events, self.actions, Mock(), cfg['testing']).
    def step(self,sample,t):
        # Asigna a «cfg» la referencia actual de «self.runtime.settings».
        cfg=self.runtime.settings
        # Llama a «self.runtime.engine.step» con «sample, t, (1920, 1080), cfg, self.runtime.mode». Asigna el
        # resultado a «(_, events)».
        _,events=self.runtime.engine.step(sample,t,(1920,1080),cfg,self.runtime.mode)
        # Llama a «self.runtime.feedback.route» con «events, self.actions, Mock(), cfg['testing']» y devuelve
        # el resultado.
        return self.runtime.feedback.route(events,self.actions,Mock(),cfg['testing'])

    # MouseModeTests.click_pair — Genera los estados de mano necesarios para probar un clic completo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → enumerate, self.step, detection, self.assertEqual, dict.
    # Al terminar normalmente devuelve None.
    def click_pair(self):
        # Recorre «enumerate([('palm', 'palm'), ('fist', 'palm'), ('palm', 'palm'), ('palm', 'fist'), ('pa…» y
        # asigna cada elemento a «(i, sides)».
        for i,sides in enumerate([('palm','palm'),('fist','palm'),('palm','palm'),('palm','fist'),('palm','palm')]):
            # Recorre «[0, 0.1, 0.2, 0.3]» y asigna cada elemento a «dt».
            for dt in [0,.1,.2,.3]:
                # Llama a «self.step» con «sample ← detection(*sides), t ← i * 0.5 + dt». Asigna el resultado
                # a «totals».
                totals=self.step(detection(*sides),i*.5+dt)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «totals,
        # dict(left=1, right=1, last='right')».
        self.assertEqual(totals,dict(left=1,right=1,last='right'))

    # MouseModeTests.test_panel_sends_both_buttons_once_and_keeps_counts — Comprueba el siguiente
    # comportamiento. Contador y pulsación única por botón.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.session.dispatch, dict, self.click_pair,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_panel_sends_both_buttons_once_and_keeps_counts(self):
        # Llama a «self.session.dispatch» con «dict(op='test_mouse', v=True)».
        self.session.dispatch(dict(op='test_mouse',v=True))
        # Llama a «self.click_pair» sin pasar argumentos.
        self.click_pair()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[2], [4], [8], [16]]».
        self.assertEqual(self.sent,[[2],[4],[8],[16]])
        # Llama a «self.session.dispatch» con «dict(op='test_mouse', v=False)».
        self.session.dispatch(dict(op='test_mouse',v=False))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.runtime.feedback.counts, dict(left=1, right=1)».
        self.assertEqual(self.runtime.feedback.counts,dict(left=1,right=1))

    # MouseModeTests.test_mobile_default_sends_and_simulation_is_explicit — Comprueba el siguiente
    # comportamiento. Envío real y simulación explícita.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.session.dispatch, dict, self.click_pair,
    # self.assertEqual, self.sent.clear, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_mobile_default_sends_and_simulation_is_explicit(self):
        # Llama a «self.session.dispatch» con «dict(op='phone', v={'source': 'wifi'})».
        self.session.dispatch(dict(op='phone',v={'source':'wifi'}))
        # Llama a «self.click_pair» sin pasar argumentos.
        self.click_pair()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[2], [4], [8], [16]]».
        self.assertEqual(self.sent,[[2],[4],[8],[16]])
        # Llama a «self.session.dispatch» con «dict(op='phone', v={'source': 'COM4', 'test':…».
        self.session.dispatch(dict(op='phone',v={'source':'COM4','test':True}))
        # Llama a «self.sent.clear» sin pasar argumentos.
        self.sent.clear()
        # Llama a «self.click_pair» sin pasar argumentos.
        self.click_pair()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # []».
        self.assertEqual(self.sent,[])
        # Llama a «self.session.dispatch» con «dict(op='test_mouse', v=False)».
        self.session.dispatch(dict(op='test_mouse',v=False))
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.runtime.settings['testing']».
        self.assertFalse(self.runtime.settings['testing'])

    # MouseModeTests.test_rejected_click_is_not_counted — Comprueba el siguiente comportamiento. Clic
    # rechazado sin incremento.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertRaises, self.runtime.feedback.route, Mock,
    # self.assertEqual, dict.
    # Al terminar normalmente devuelve None.
    def test_rejected_click_is_not_counted(self):
        # Deja «self.actions.user32.SendInput.side_effect» sin un valor activo (None).
        self.actions.user32.SendInput.side_effect=None
        # Asigna «0» a «self.actions.user32.SendInput.return_value».
        self.actions.user32.SendInput.return_value=0
        # Usa «self.assertRaises(OSError)» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.assertRaises(OSError):
            # Llama a «self.runtime.feedback.route» con «[('down',)], self.actions, Mock(), False».
            self.runtime.feedback.route([('down',)],self.actions,Mock(),False)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.runtime.feedback.counts, dict(left=0, right=0)».
        self.assertEqual(self.runtime.feedback.counts,dict(left=0,right=0))

    # MouseModeTests.test_tablet_lifts_each_button_once — Comprueba el siguiente comportamiento. Liberación
    # única en tableta.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.runtime.configure, dict, self.click_pair,
    # self.assertEqual, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_tablet_lifts_each_button_once(self):
        # Llama a «self.runtime.configure» con «'mouse', dict(mouse_backend='tablet')».
        self.runtime.configure('mouse',dict(mouse_backend='tablet'))
        # Llama a «self.click_pair» sin pasar argumentos.
        self.click_pair()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[2], [4], [8], [16]]».
        self.assertEqual(self.sent,[[2],[4],[8],[16]])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.actions.drag».
        self.assertFalse(self.actions.drag)

    # MouseModeTests.test_tablet_reentry_moves_immediately_without_clicking — Comprueba el siguiente
    # comportamiento. Reentrada absoluta sin pulsar.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → dict, Pointer, bounds, self.assertEqual, pointer.update,
    # hand, round.
    # Al terminar normalmente devuelve None.
    def test_tablet_reentry_moves_immediately_without_clicking(self):
        # Importa hand, screen, size desde tests.test_controls.
        from tests.test_controls import hand,screen,size
        # Importa Pointer, bounds desde application.controls.
        from application.controls import Pointer,bounds
        # Crea un diccionario con «DEFAULTS, mouse_backend='tablet', mouse_sensitivity=2.5». Asigna el
        # resultado a «cfg».
        cfg=dict(DEFAULTS,mouse_backend='tablet',mouse_sensitivity=2.5)
        # Llama a «Pointer» sin pasar argumentos. Asigna el resultado a «pointer».
        pointer=Pointer()
        # Llama a «bounds» con «size, screen, cfg». Asigna el resultado a «(x, _, w, _)».
        x,_,w,_=bounds(size,screen,cfg)
        # Recorre «(0.25, 0.75)» y asigna cada elemento a «x_fraction».
        for x_fraction in (.25,.75):
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «pointer.update(None, size, screen, cfg), []».
            self.assertEqual(pointer.update(None,size,screen,cfg),[])
            # Llama a «pointer.update» con «hand((x + x_fraction * w) / size[0]), size, screen, cfg». Asigna
            # el resultado a «events».
            events=pointer.update(hand((x+x_fraction*w)/size[0]),size,screen,cfg)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
            # [('move', round(x_fraction * 1919), 540)]».
            self.assertEqual(events,[('move',round(x_fraction*1919),540)])

    # MouseModeTests.test_ink_drag_and_release_on_loss — Comprueba el siguiente comportamiento. Soltar al
    # perder la mano en dibujo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.runtime.configure, dict, enumerate, self.step,
    # detection, self.assertEqual, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_ink_drag_and_release_on_loss(self):
        # Llama a «self.runtime.configure» con «'mouse', dict(mouse_backend='ink')».
        self.runtime.configure('mouse',dict(mouse_backend='ink'))
        # Recorre «enumerate(['palm', 'palm', 'fist', 'fist', 'fist', None, None])» y asigna cada elemento a
        # «(i, left)».
        for i,left in enumerate(['palm','palm','fist','fist','fist',None,None]):
            # Llama a «self.step» con «sample ← detection(left, 'palm'), t ← 0.11 * i».
            self.step(detection(left,'palm'),.11*i)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[2], [4]]».
        self.assertEqual(self.sent,[[2],[4]])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.actions.drag».
        self.assertFalse(self.actions.drag)

    # MouseModeTests.test_hold_to_drag_then_continue_without_recentering — Comprueba el siguiente
    # comportamiento. Arrastre sin recentrar.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.subTest, self.runtime.configure, dict,
    # self.runtime.engine.reset, self.sent.clear, move, self.assertEqual, self.assertGreater,
    # self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_hold_to_drag_then_continue_without_recentering(self):
        # Recorre «('normal', 'tablet', 'ink')» y asigna cada elemento a «backend».
        for backend in ('normal','tablet','ink'):
            # Recorre «[('left', [2, 4]), ('right', [8, 16])]» y asigna cada elemento a «(side, flags)».
            for side,flags in [('left',[2,4]),('right',[8,16])]:
                # Usa «self.subTest(backend=backend, side=side)» durante el bloque y ejecuta su salida incluso
                # si hay un error.
                with self.subTest(backend=backend,side=side):
                    # Llama a «self.runtime.configure» con «'mouse', dict(mouse_backend=backend)».
                    self.runtime.configure('mouse',dict(mouse_backend=backend))
                    # Llama a «self.runtime.engine.reset» con «'mouse'».
                    self.runtime.engine.reset('mouse')
                    # Llama a «self.sent.clear» sin pasar argumentos.
                    self.sent.clear()
                    # MouseModeTests.test_hold_to_drag_then_continue_without_recentering.move — Simula un
                    # desplazamiento medible para comprobar el puntero.
                    # Parámetro t → interviene en «self.step(sample,t)».
                    # Parámetro x → coordenada horizontal.
                    # Parámetro closed → interviene en «sample=detection('fist' if closed and side=='left'
                    # else 'palm',».
                    # Llamadas directas según la ruta que se tome → detection, hand_slots, self.step.
                    # Retornos explícitos → self.actions.user32.SetCursorPos.call_args.args[0].
                    def move(t,x,closed):
                        # Llama a «detection» con «left ← 'fist' if closed and side == 'left' else 'pal…,
                        # right ← 'fist' if closed and side == 'right' else 'pa…». Asigna el resultado a
                        # «sample».
                        sample=detection('fist' if closed and side=='left' else 'palm',
                                         # Pasa «'fist' if closed and side == 'right' else 'palm'» a
                                         # «detection».
                                         'fist' if closed and side=='right' else 'palm')
                        # Suma o incorpora «x - 0.33» y actualiza «sample[1][hand_slots()[0], :, 0]».
                        sample[1][hand_slots()[0],:,0]+=x-.33
                        # Llama a «self.step» con «sample, t».
                        self.step(sample,t)
                        # Entrega «self.actions.user32.SetCursorPos.call_args.args[0]» al código que llamó a
                        # la función.
                        return self.actions.user32.SetCursorPos.call_args.args[0]
                    # Llama a «move» con «0, 0.39, False».
                    move(0,.39,False)
                    # Llama a «move» con «0.1, 0.39, False». Asigna el resultado a «start».
                    start=move(.1,.39,False)
                    # Llama a «move» con «0.2, 0.39, True».
                    move(.2,.39,True)
                    # Llama a «move» con «0.3, 0.39, True».
                    move(.3,.39,True)
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «self.sent, [[flags[0]]]».
                    self.assertEqual(self.sent,[[flags[0]]])
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «self.actions.drag, side».
                    self.assertEqual(self.actions.drag,side)
                    # Llama a «move» con «0.5, 0.52, True». Asigna el resultado a «dragged».
                    dragged=move(.5,.52,True)
                    # Llama a «self.assertGreater» con «dragged, start + 200».
                    self.assertGreater(dragged,start+200)
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «self.sent, [[flags[0]]]».
                    self.assertEqual(self.sent,[[flags[0]]])
                    # Llama a «move» con «0.6, 0.52, False».
                    move(.6,.52,False)
                    # Exige que la condición sea falsa mediante «self.assertFalse» con «self.actions.drag».
                    self.assertFalse(self.actions.drag)
                    # Llama a «self.assertGreater» con «move(0.71, 0.57, False), dragged».
                    self.assertGreater(move(.71,.57,False),dragged)
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «self.sent, [[flags[0]], [flags[1]]]».
                    self.assertEqual(self.sent,[[flags[0]],[flags[1]]])

    # MouseModeTests.test_last_move_precedes_release_even_at_low_frame_rate — Comprueba el siguiente
    # comportamiento. Último movimiento antes de soltar a pocos FPS.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → enumerate, self.step, detection,
    # self.actions.user32.reset_mock, hand_slots, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_last_move_precedes_release_even_at_low_frame_rate(self):
        # Recorre «enumerate(['palm', 'palm', 'fist', 'fist'])» y asigna cada elemento a «(i, left)».
        for i,left in enumerate(['palm','palm','fist','fist']):
            # Llama a «self.step» con «sample ← detection(left, 'palm'), t ← 0.11 * i».
            self.step(detection(left,'palm'),.11*i)
        # Llama a «self.actions.user32.reset_mock» sin pasar argumentos.
        self.actions.user32.reset_mock()
        # Llama a «detection» con «left ← 'palm', right ← 'palm'». Asigna el resultado a «end».
        end=detection('palm','palm')
        # Suma o incorpora «0.16» y actualiza «end[1][hand_slots()[0], :, 0]».
        end[1][hand_slots()[0],:,0]+=.16
        # Llama a «self.step» con «sample ← end, t ← 0.55».
        self.step(end,.55)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «[item[0] for
        # item in self.actions.user32.meth…, ['SetCursorPos', 'SendInput']».
        self.assertEqual([item[0] for item in self.actions.user32.method_calls],
                         # Pasa «['SetCursorPos', 'SendInput']» a «self.assertEqual».
                         ['SetCursorPos','SendInput'])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[2], [4]]».
        self.assertEqual(self.sent,[[2],[4]])

    # MouseModeTests.test_grip_jitter_does_not_move_a_click — Comprueba el siguiente comportamiento. Temblor
    # al cerrar el puño.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → enumerate, self.step, detection,
    # self.actions.user32.reset_mock, hand_slots, self.actions.user32.SetCursorPos.assert_not_called,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_grip_jitter_does_not_move_a_click(self):
        # Recorre «enumerate(['palm', 'palm', 'fist', 'fist'])» y asigna cada elemento a «(i, left)».
        for i,left in enumerate(['palm','palm','fist','fist']):
            # Llama a «self.step» con «sample ← detection(left, 'palm'), t ← 0.11 * i».
            self.step(detection(left,'palm'),.11*i)
        # Llama a «self.actions.user32.reset_mock» sin pasar argumentos.
        self.actions.user32.reset_mock()
        # Recorre «enumerate(['fist', 'fist', 'palm'])» y asigna cada elemento a «(i, left)».
        for i,left in enumerate(['fist','fist','palm']):
            # Llama a «detection» con «left, right ← 'palm'». Asigna el resultado a «sample».
            sample=detection(left,'palm')
            # Suma o incorpora «0.004» y actualiza «sample[1][hand_slots()[0], :, 0]».
            sample[1][hand_slots()[0],:,0]+=.004
            # Llama a «self.step» con «sample, t ← 0.55 + 0.1 * i».
            self.step(sample,.55+.1*i)
        # Llama a «self.actions.user32.SetCursorPos.assert_not_called» sin pasar argumentos.
        self.actions.user32.SetCursorPos.assert_not_called()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[2], [4]]».
        self.assertEqual(self.sent,[[2],[4]])

    # MouseModeTests.test_loss_of_right_hand_releases_right_button — Comprueba el siguiente comportamiento.
    # Liberación al perder la derecha.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → enumerate, self.step, detection, self.assertEqual,
    # self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_loss_of_right_hand_releases_right_button(self):
        # Recorre «enumerate(['palm', 'palm', 'fist', 'fist', None, None])» y asigna cada elemento a «(i,
        # right)».
        for i,right in enumerate(['palm','palm','fist','fist',None,None]):
            # Llama a «self.step» con «sample ← detection('palm', right), t ← 0.11 * i».
            self.step(detection('palm',right),.11*i)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[8], [16]]».
        self.assertEqual(self.sent,[[8],[16]])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.actions.drag».
        self.assertFalse(self.actions.drag)

    # MouseModeTests.test_cleanup_only_releases_owned_button — Comprueba el siguiente comportamiento.
    # Liberación limitada al botón propio.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.actions.execute, self.actions.release,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_cleanup_only_releases_owned_button(self):
        # Llama a «self.actions.execute» con «('down', 'right')».
        self.actions.execute(('down','right'))
        # Llama a «self.actions.release» sin pasar argumentos.
        self.actions.release()
        # Llama a «self.actions.release» sin pasar argumentos.
        self.actions.release()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «self.sent,
        # [[8], [16]]».
        self.assertEqual(self.sent,[[8],[16]])

    # MouseModeTests.test_modes_reentry_and_saved_selection — Comprueba el siguiente comportamiento. Reentrada
    # y preferencia persistente.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, save_settings, dict, Path,
    # load_settings, self.assertEqual, PalmPointer, move, self.assertGreater.
    # Al terminar normalmente devuelve None.
    def test_modes_reentry_and_saved_selection(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as temp:
            # Recorre «('ink', 'tablet', 'normal')» y asigna cada elemento a «kind».
            for kind in ('ink','tablet','normal'):
                # Llama a «save_settings» con «settings ← dict(DEFAULTS, mouse_backend=kind, resume=kin…,
                # folder ← Path(temp)».
                save_settings(dict(DEFAULTS,mouse_backend=kind,resume=kind!='normal'),Path(temp))
                # Llama a «load_settings» con «folder ← Path(temp)». Asigna el resultado a «cfg».
                cfg=load_settings(Path(temp))
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «cfg['resume'], kind == 'normal'».
                self.assertEqual(cfg['resume'],kind=='normal')
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «cfg['mouse_backend'], kind».
                self.assertEqual(cfg['mouse_backend'],kind)
                # Llama a «PalmPointer» sin pasar argumentos. Asigna el resultado a «pointer».
                pointer=PalmPointer()
                # MouseModeTests.test_modes_reentry_and_saved_selection.move — Simula un desplazamiento
                # medible para comprobar el puntero.
                # Parámetro x → coordenada horizontal.
                # Llamadas directas según la ruta que se tome → detection, hand_slots, pointer.track.
                # Retornos explícitos → pointer.track(hand, ('palm', None), sample[2], (1920, 1080), cfg, 0,
                # False).
                def move(x):
                    # Llama a «detection» con «left ← 'palm', right ← None». Asigna el resultado a «sample».
                    sample=detection('palm',None)
                    # Lee de «sample[1]» la selección «hand_slots()[0]». Asigna el resultado a «hand».
                    hand=sample[1][hand_slots()[0]]
                    # Suma o incorpora «x - 0.33» y actualiza «hand[:, 0]».
                    hand[:,0]+=x-.33
                    # Llama a «pointer.track» con «hand, ('palm', None), sample[2], (1920, 1080), cfg, 0,
                    # False» y devuelve el resultado.
                    return pointer.track(hand,('palm',None),sample[2],(1920,1080),cfg,0,False)
                # Llama a «move» con «0.36». Asigna el resultado a «prior».
                prior=move(.36)
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «move(0.98), []».
                self.assertEqual(move(.98),[])
                # Llama a «move» con «0.59». Asigna el resultado a «after».
                after=move(.59)
                # Entra en esta rama si se cumple «kind == 'normal'».
                if kind=='normal':
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «prior, after».
                    self.assertEqual(prior,after)
                    # Llama a «self.assertGreater» con «move(0.61)[0][1], prior[0][1]».
                    self.assertGreater(move(.61)[0][1],prior[0][1])
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Llama a «self.assertGreater» con «after[0][1], prior[0][1] + 400».
                    self.assertGreater(after[0][1],prior[0][1]+400)
