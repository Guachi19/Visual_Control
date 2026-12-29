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


class MouseModeTests(unittest.TestCase):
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
        def send(count,events,sz):
            self.assertEqual(sz,40 if ctypes.sizeof(ctypes.c_void_p)==8 else 28)
            self.assertTrue(all(e.kind==0 for e in events))
            self.sent.append([e.mouse.flags for e in events])
            return count
        self.actions.user32.SendInput.side_effect=send

    def step(self,sample,t):
        cfg=self.runtime.settings
        _,events=self.runtime.engine.step(sample,t,(1920,1080),cfg,self.runtime.mode)
        return self.runtime.feedback.route(events,self.actions,Mock(),cfg['testing'])

    def click_pair(self):
        for i,sides in enumerate([('palm','palm'),('fist','palm'),('palm','palm'),('palm','fist')]):
            for dt in [0,.1,.2,.3]:
                totals=self.step(detection(*sides),i*.5+dt)
        self.assertEqual(totals,dict(left=1,right=1,last='right'))

    def test_panel_sends_both_buttons_once_and_keeps_counts(self):
        self.session.dispatch(dict(op='test_mouse',v=True))
        self.click_pair()
        self.assertEqual(self.sent,[[2,4],[8,16]])
        self.session.dispatch(dict(op='test_mouse',v=False))
        self.assertEqual(self.runtime.feedback.counts,dict(left=1,right=1))

    def test_mobile_default_sends_and_simulation_is_explicit(self):
        self.session.dispatch(dict(op='phone',v={'source':'wifi'}))
        self.click_pair()
        self.assertEqual(self.sent,[[2,4],[8,16]])
        self.session.dispatch(dict(op='phone',v={'source':'COM4','test':True}))
        self.sent.clear()
        self.click_pair()
        self.assertEqual(self.sent,[])
        self.session.dispatch(dict(op='test_mouse',v=False))
        self.assertFalse(self.runtime.settings['testing'])

    def test_rejected_click_is_not_counted(self):
        self.actions.user32.SendInput.side_effect=None
        self.actions.user32.SendInput.return_value=0
        with self.assertRaises(OSError):
            self.runtime.feedback.route([('click','left')],self.actions,Mock(),False)
        self.assertEqual(self.runtime.feedback.counts,dict(left=0,right=0))

    def test_tablet_clicks_are_discrete(self):
        self.runtime.configure('mouse',dict(mouse_backend='tablet'))
        self.click_pair()
        self.assertEqual(self.sent,[[2,4],[8,16]])
        self.assertFalse(self.actions.drag)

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

    def test_ink_drag_and_release_on_loss(self):
        self.runtime.configure('mouse',dict(mouse_backend='ink'))
        for i,left in enumerate(['palm','palm','fist','fist','fist',None,None]):
            self.step(detection(left,'palm'),.11*i)
        self.assertEqual(self.sent,[[2],[4]])
        self.assertFalse(self.actions.drag)

    def test_modes_reentry_and_saved_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            for kind in ('ink','tablet','normal'):
                save_settings(dict(DEFAULTS,mouse_backend=kind,resume=kind!='normal'),Path(temp))
                cfg=load_settings(Path(temp))
                self.assertEqual(cfg['resume'],kind=='normal')
                self.assertEqual(cfg['mouse_backend'],kind)
                pointer=PalmPointer()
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
