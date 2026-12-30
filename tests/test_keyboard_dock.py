"""Cambios de perfil y teclado sobre aplicaciones externas, sin tocar el escritorio."""
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from app.bridge import Session
from app.preferences import DEFAULTS
from application.controls import Engine
from application.desktop.keyboard_dock import accessible_line, keyboard_bounds
from application.live_gestures import hand_slots
from tests.test_mouse_diagnostics import detection


# Agrupa los casos que comprueban keyboard dock.
class ProfileTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Persistencia de tableta y lineal.
    def test_tablet_and_linear_in_every_view(self):
        for backend in ('tablet','normal','ink'):
            cfg=dict(DEFAULTS, mouse_backend=backend)
            engine=Engine(None)
            engine.lsc=Mock(samples=[])
            for mode in ('mouse','home','multimedia','keyboard','lsc'):
                with self.subTest(backend=backend,mode=mode):
                    # Avanza la simulación con una entrada controlada y recoge su efecto.
                    def step(at,t):
                        sample=detection('palm',None)
                        sample[1][hand_slots()[0],:,0]+=at-.33
                        return engine.step(sample,t,(1920,1080),cfg,mode)[1]
                    start=step(.33,0)
                    self.assertEqual(step(.99,.1),[])
                    returned=step(.59,.2)
                    if backend=='normal':
                        self.assertEqual(returned,start)
                    else:
                        self.assertEqual(len(returned),1)
                        self.assertGreater(returned[0][1],start[0][1]+500)

    # Comprueba el siguiente comportamiento. Fin de dibujo al cambiar de modo.
    def test_drawing_in_keyboard_and_release_on_mode_switch(self):
        cfg=dict(DEFAULTS,mouse_backend='ink')
        engine=Engine(None)
        for t,pose in enumerate(['palm','palm','fist','fist']):
            _,events=engine.step(detection(pose,None),t*.1,(1280,720),cfg,'keyboard')
        self.assertIn(('down',),events)
        _,events=engine.step(detection('palm',None),.5,(1280,720),cfg,'home')
        self.assertEqual(events[0],('up',))


# Agrupa los casos que comprueban keyboard dock.
class KeyboardTests(unittest.TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        self.out=[]
        with patch('app.bridge.GlobalHotkeys'),patch('app.bridge.Announcer'),patch('app.bridge.load_settings',return_value=dict(DEFAULTS,mouse_backend='tablet')):
            self.session=Session(lambda *args:self.out.append(args))
        self.s=self.session
        self.s.hotkeys.can_hide=True
        self.dock=self.s.keyboard
        self.dock.area=(0,0,1920,1040)
        self.dock.poll=Mock()
        self.s.select('keyboard')
        self.s.command('toggle_window')
        self.s.tick(1)

    # Comprueba el siguiente comportamiento. Área útil y línea de texto visible.
    def test_uses_work_area_and_keeps_line_clear(self):
        for area in [(0,0,1920,1040),(48,0,1366,768),(0,50,1200,900)]:
            self.dock.area=area
            for y in (area[3]-36,area[1]+23,area[3]//2):
                self.dock.apply(self.dock.token,(y,y+20))
                x,top,width,height=keyboard_bounds(area,self.dock.side)
                self.assertEqual((x,width),(area[0],area[2]-area[0]))
                self.assertTrue(top>=y+20 or top+height<=y)
                self.assertTrue(area[1]<=top<top+height<=area[3])

    @patch('app.bridge.send_key')
    # Comprueba el siguiente comportamiento. Plegado y reapertura al escribir.
    def test_fold_select_input_reopen_and_type(self,send):
        token=self.dock.token
        self.s.dispatch({'op':'open_keyboard'})
        self.assertFalse(self.dock.folded)
        self.s.dispatch({'op':'fold_keyboard'})
        self.s.tick(2)
        self.assertEqual(self.s.last_windows,{'keyboard'})
        self.assertTrue(self.dock.folded)
        self.assertLess(self.s.keyboard_rect[2],300)
        self.assertEqual(self.s.engine.mode,'mouse')
        self.assertEqual(self.s.engine.settings['mouse_backend'],'tablet')
        self.s.dispatch(dict(op='key',v='x'))
        send.assert_not_called()
        self.dock.apply(token,(125,140))
        self.assertTrue(self.dock.folded)
        self.dock.ignore_until=0
        self.s.dispatch(('keyboard_click',[.5,.9],(1920,1080)))
        self.assertEqual(self.dock.click,(960,971))
        self.dock.apply(self.dock.token,None)
        self.assertTrue(self.dock.folded)
        self.dock.apply(self.dock.token,(960,982))
        self.s.tick(3)
        self.assertEqual(self.s.last_windows,{'keyboard'})
        self.assertEqual(dict(self.out)['keyboard_bounds'][1],0)
        self.s.dispatch(dict(op='key',v='ñ'))
        send.assert_called_once_with('ñ')
        self.dock.apply(self.dock.token,(12,34))
        self.s.tick(4)
        self.assertGreater(dict(self.out)['keyboard_bounds'][1],500)

    # Comprueba el siguiente comportamiento. Clic externo que vuelve al mouse.
    def test_outside_click_returns_to_mouse_even_without_auto(self):
        self.s.settings['keyboard_auto']=False
        self.s.dispatch(('keyboard_click',[.5,.9],(1920,1080)))
        self.assertFalse(self.dock.folded)
        self.s.dispatch(('keyboard_click',[.5,.1],(1920,1080)))
        self.assertTrue(self.dock.folded)
        self.assertEqual(self.s.engine.mode,'mouse')

    # Comprueba el siguiente comportamiento. Clic físico fuera del panel y arrastre.
    def test_physical_click_outside_top_and_drag(self):
        self.dock.side='top'
        self.dock.observe_button(True,(200,100),1)
        self.dock.observe_button(False,(200,980),1.2)
        self.assertFalse(self.dock.folded)
        self.dock.poll.side_effect=lambda now:self.dock.observe_button(False,(200,980),now)
        self.s.tick(2)
        self.assertTrue(self.dock.folded)
        self.assertEqual(self.s.engine.mode,'mouse')

    # Comprueba el siguiente comportamiento. Arrastre sobre texto sin reapertura.
    def test_drag_across_text_is_not_a_request_to_open(self):
        self.dock.fold(0)
        self.dock.ignore_until=0
        self.dock.observe_button(True,(100,200),1)
        self.dock.observe_button(True,(150,290),1.2)
        self.dock.observe_button(False,(100,200),1.3)
        self.assertIsNone(self.dock.click)
        self.dock.observe_button(True,(100,200),2)
        self.dock.observe_button(False,(102,201),2.3)
        self.assertEqual(self.dock.click,(102,201))

    # Comprueba el siguiente comportamiento. Controles manuales y pausa.
    def test_manual_controls_and_pause(self):
        self.dock.apply(self.dock.token,(900,924))
        self.s.dispatch(dict(op='move_keyboard'))
        self.dock.apply(self.dock.token,(900,924))
        self.assertEqual(self.dock.side,'bottom')
        self.s.dispatch(dict(op='fold_keyboard'))
        self.s.tick(2)
        self.s.dispatch(('command','mode:keyboard'))
        self.s.tick(3)
        self.assertEqual(self.s.last_windows,{'keyboard'})
        self.s.command('pause')
        self.s.tick(4)
        self.assertFalse(self.dock.active)
        self.assertNotIn('keyboard',self.s.last_windows)

    # Comprueba el siguiente comportamiento. Distinción entre editor web y otros controles.
    def test_editable_web_field_and_non_text_controls(self):
        api=Mock()
        el=api.GetFocusedElement.return_value
        el.CurrentIsEnabled=True
        el.CurrentBoundingRectangle=SimpleNamespace(left=100,right=500,top=500,bottom=540)
        el.CurrentControlType=50004
        el.GetCurrentPropertyValue.return_value=False
        el.GetCurrentPattern.return_value=None
        self.assertEqual(accessible_line(api,None,(120,510)),(510,511))
        self.assertIsNone(accessible_line(api,None,(90,510)))
        el.GetCurrentPropertyValue.return_value=True
        self.assertIsNone(accessible_line(api,None,(150,524)))
        el.GetCurrentPropertyValue.return_value=False
        el.CurrentControlType=50000
        self.assertIsNone(accessible_line(api,None,(150,524)))
        el.CurrentControlType=50030
        el.GetCurrentPattern.return_value=Mock()
        caret=Mock()
        caret.GetBoundingRectangles.return_value=(120,515,1,16)
        el.GetCurrentPattern.return_value.QueryInterface.return_value.GetCaretRange.return_value=(True,caret)
        self.assertEqual(accessible_line(api,Mock(),(120,520)),(515,531))
