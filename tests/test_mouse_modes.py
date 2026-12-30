"""Recorrido de cada gesto hasta los eventos que se entregan a SendInput."""
import ctypes
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from app.bridge import Session
from app.preferences import DEFAULTS, save_settings, load_settings
from application.controls import PalmPointer
from application.desktop.windows_actions import Input, WindowsActions
from application.live_gestures import hand_slots
from tests.test_mouse_diagnostics import detection


# Agrupa los casos que comprueban mouse modes.
class MouseModeTests(unittest.TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        with patch('app.bridge.GlobalHotkeys'),patch('app.bridge.Announcer'),patch('app.bridge.load_settings',return_value=DEFAULTS.copy()):
            self.session=Session(lambda *_:None)
        self.runtime=self.session.engine
        self.runtime.start=Mock(return_value=True)
        self.session.select('mouse')
        self.actions=WindowsActions.__new__(WindowsActions)
        self.actions.drag=False
        self.actions.user32=Mock()
        self.sent=[]
        # Registra las órdenes en la prueba sin usar el dispositivo real.
        def send(count,events,sz):
            self.assertEqual(sz,40 if ctypes.sizeof(ctypes.c_void_p)==8 else 28)
            self.assertTrue(all(e.kind==0 for e in events))
            self.sent.append([e.mouse.flags for e in events])
            return count
        self.actions.user32.SendInput.side_effect=send

    # Avanza la simulación con una entrada controlada y recoge su efecto.
    def step(self,sample,t):
        cfg=self.runtime.settings
        _,events=self.runtime.engine.step(sample,t,(1920,1080),cfg,self.runtime.mode)
        return self.runtime.feedback.route(events,self.actions,Mock(),cfg['testing'])

    # Genera los estados de mano necesarios para probar un clic completo.
    def click_pair(self):
        for i,sides in enumerate([('palm','palm'),('fist','palm'),('palm','palm'),('palm','fist'),('palm','palm')]):
            for dt in [0,.1,.2,.3]:
                totals=self.step(detection(*sides),i*.5+dt)
        self.assertEqual(totals,dict(left=1,right=1,last='right'))

    # Comprueba el siguiente comportamiento. Contador y pulsación única por botón.
    def test_panel_sends_both_buttons_once_and_keeps_counts(self):
        self.session.dispatch(dict(op='test_mouse',v=True))
        self.click_pair()
        self.assertEqual(self.sent,[[2],[4],[8],[16]])
        self.session.dispatch(dict(op='test_mouse',v=False))
        self.assertEqual(self.runtime.feedback.counts,dict(left=1,right=1))

    # Comprueba el siguiente comportamiento. Envío real y simulación explícita.
    def test_mobile_default_sends_and_simulation_is_explicit(self):
        self.session.dispatch(dict(op='phone',v={'source':'wifi'}))
        self.click_pair()
        self.assertEqual(self.sent,[[2],[4],[8],[16]])
        self.session.dispatch(dict(op='phone',v={'source':'COM4','test':True}))
        self.sent.clear()
        self.click_pair()
        self.assertEqual(self.sent,[])
        self.session.dispatch(dict(op='test_mouse',v=False))
        self.assertFalse(self.runtime.settings['testing'])

    # Comprueba el siguiente comportamiento. Clic rechazado sin incremento.
    def test_rejected_click_is_not_counted(self):
        self.actions.user32.SendInput.side_effect=None
        self.actions.user32.SendInput.return_value=0
        with self.assertRaises(OSError):
            self.runtime.feedback.route([('down',)],self.actions,Mock(),False)
        self.assertEqual(self.runtime.feedback.counts,dict(left=0,right=0))

    # Comprueba el siguiente comportamiento. Liberación única en tableta.
    def test_tablet_lifts_each_button_once(self):
        self.runtime.configure('mouse',dict(mouse_backend='tablet'))
        self.click_pair()
        self.assertEqual(self.sent,[[2],[4],[8],[16]])
        self.assertFalse(self.actions.drag)

    # Comprueba el siguiente comportamiento. Reentrada absoluta sin pulsar.
    def test_tablet_reentry_moves_immediately_without_clicking(self):
        from tests.test_controls import hand,screen,size
        from application.controls import Pointer,bounds
        cfg=dict(DEFAULTS,mouse_backend='tablet',mouse_sensitivity=2.5)
        pointer=Pointer()
        x,_,w,_=bounds(size,screen,cfg)
        for x_fraction in (.25,.75):
            self.assertEqual(pointer.update(None,size,screen,cfg),[])
            events=pointer.update(hand((x+x_fraction*w)/size[0]),size,screen,cfg)
            self.assertEqual(events,[('move',round(x_fraction*1919),540)])

    # Comprueba el siguiente comportamiento. Soltar al perder la mano en dibujo.
    def test_ink_drag_and_release_on_loss(self):
        self.runtime.configure('mouse',dict(mouse_backend='ink'))
        for i,left in enumerate(['palm','palm','fist','fist','fist',None,None]):
            self.step(detection(left,'palm'),.11*i)
        self.assertEqual(self.sent,[[2],[4]])
        self.assertFalse(self.actions.drag)

    # Comprueba el siguiente comportamiento. Arrastre sin recentrar.
    def test_hold_to_drag_then_continue_without_recentering(self):
        for backend in ('normal','tablet','ink'):
            for side,flags in [('left',[2,4]),('right',[8,16])]:
                with self.subTest(backend=backend,side=side):
                    self.runtime.configure('mouse',dict(mouse_backend=backend))
                    self.runtime.engine.reset('mouse')
                    self.sent.clear()
                    # Simula un desplazamiento medible para comprobar el puntero.
                    def move(t,x,closed):
                        sample=detection('fist' if closed and side=='left' else 'palm',
                                         'fist' if closed and side=='right' else 'palm')
                        sample[1][hand_slots()[0],:,0]+=x-.33
                        self.step(sample,t)
                        return self.actions.user32.SetCursorPos.call_args.args[0]
                    move(0,.39,False)
                    start=move(.1,.39,False)
                    move(.2,.39,True)
                    move(.3,.39,True)
                    self.assertEqual(self.sent,[[flags[0]]])
                    self.assertEqual(self.actions.drag,side)
                    dragged=move(.5,.52,True)
                    self.assertGreater(dragged,start+200)
                    self.assertEqual(self.sent,[[flags[0]]])
                    move(.6,.52,False)
                    self.assertFalse(self.actions.drag)
                    self.assertGreater(move(.71,.57,False),dragged)
                    self.assertEqual(self.sent,[[flags[0]],[flags[1]]])

    # Comprueba el siguiente comportamiento. Último movimiento antes de soltar a pocos FPS.
    def test_last_move_precedes_release_even_at_low_frame_rate(self):
        for i,left in enumerate(['palm','palm','fist','fist']):
            self.step(detection(left,'palm'),.11*i)
        self.actions.user32.reset_mock()
        end=detection('palm','palm')
        end[1][hand_slots()[0],:,0]+=.16
        self.step(end,.55)
        self.assertEqual([item[0] for item in self.actions.user32.method_calls],
                         ['SetCursorPos','SendInput'])
        self.assertEqual(self.sent,[[2],[4]])

    # Comprueba el siguiente comportamiento. Temblor al cerrar el puño.
    def test_grip_jitter_does_not_move_a_click(self):
        for i,left in enumerate(['palm','palm','fist','fist']):
            self.step(detection(left,'palm'),.11*i)
        self.actions.user32.reset_mock()
        for i,left in enumerate(['fist','fist','palm']):
            sample=detection(left,'palm')
            sample[1][hand_slots()[0],:,0]+=.004
            self.step(sample,.55+.1*i)
        self.actions.user32.SetCursorPos.assert_not_called()
        self.assertEqual(self.sent,[[2],[4]])

    # Comprueba el siguiente comportamiento. Liberación al perder la derecha.
    def test_loss_of_right_hand_releases_right_button(self):
        for i,right in enumerate(['palm','palm','fist','fist',None,None]):
            self.step(detection('palm',right),.11*i)
        self.assertEqual(self.sent,[[8],[16]])
        self.assertFalse(self.actions.drag)

    # Comprueba el siguiente comportamiento. Liberación limitada al botón propio.
    def test_cleanup_only_releases_owned_button(self):
        self.actions.execute(('down','right'))
        self.actions.release()
        self.actions.release()
        self.assertEqual(self.sent,[[8],[16]])

    # Comprueba el siguiente comportamiento. Reentrada y preferencia persistente.
    def test_modes_reentry_and_saved_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            for kind in ('ink','tablet','normal'):
                save_settings(dict(DEFAULTS,mouse_backend=kind,resume=kind!='normal'),Path(temp))
                cfg=load_settings(Path(temp))
                self.assertEqual(cfg['resume'],kind=='normal')
                self.assertEqual(cfg['mouse_backend'],kind)
                pointer=PalmPointer()
                # Simula un desplazamiento medible para comprobar el puntero.
                def move(x):
                    sample=detection('palm',None)
                    hand=sample[1][hand_slots()[0]]
                    hand[:,0]+=x-.33
                    return pointer.track(hand,('palm',None),sample[2],(1920,1080),cfg,0,False)
                prior=move(.36)
                self.assertEqual(move(.98),[])
                after=move(.59)
                if kind=='normal':
                    self.assertEqual(prior,after)
                    self.assertGreater(move(.61)[0][1],prior[0][1])
                else:
                    self.assertGreater(after[0][1],prior[0][1]+400)
