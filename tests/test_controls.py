"""Controles sin cámara ni inyección de entrada real."""
import unittest
from unittest.mock import patch
import numpy as np
from app.preferences import DEFAULTS
from app.bridge import Session
from application.controls import Pointer,Writer,Media,Shortcut,bounds,Engine,pose
from tests.test_release_runtime import sample

size=np.array([640,480])
screen=(1920,1080)

def hand(x=.5,pinch=None):
    h=sample()[1][1].copy()
    h[8,:2]=(x,.50)
    h[4,:2]=(.34,.6)
    if pinch:h[4]=h[pinch]
    return h

class ControlTests(unittest.TestCase):
    def test_clicks_and_drag(self):
        p=Pointer()
        def run(h,backend='normal'):
            return p.update(h,size,screen,dict(DEFAULTS,mouse_backend=backend))
        run(hand())
        self.assertIn(('click','left'),run(hand(pinch=12)))
        self.assertEqual(len(run(hand(pinch=12))),1)
        run(hand())
        self.assertIn(('click','right'),run(hand(pinch=16)))
        run(hand())
        self.assertIn(('down',),run(hand(pinch=12),'ink'))
        self.assertEqual(run(None,'ink'),[('up',)])
        self.assertEqual(run(None,'ink'),[])

    def test_resume(self):
        p=Pointer()
        def move(h):return p.update(h,size,screen,DEFAULTS)
        move(hand(.55))
        before=move(hand(.62))
        self.assertEqual(move(hand(.98)),[])
        self.assertEqual(move(hand(.30)),before)
        self.assertGreater(move(hand(.32))[0][1],before[0][1])
        x,y,w,h=bounds(size,screen,DEFAULTS)
        self.assertAlmostEqual(w/h,16/9,places=2)

    def test_writer(self):
        w=Writer()
        sequence=[('palm','a'),('palm','a'),('fist','h'),('fist','h'),('fist','h'),('fist','o'),
                  ('palm','o'),('palm','o'),('palm','o'),('fist','m'),('fist','m'),('fist','m')]
        out=[w.update(c,l,True,i*.22) for i,(c,l) in enumerate(sequence)]
        self.assertEqual(''.join(x or '' for x in out),'ho m')
        self.assertIsNone(w.update('fist','m',False,3))
        self.assertIsNone(w.update('fist','m',False,4))
        self.assertEqual(w.update('fist','m',True,4.2),'m')

    def test_shortcuts(self):
        s=Shortcut()
        self.assertIsNone(s.update('v','l',0,.45))
        self.assertEqual(s.update('v','l',.5,.45),'mode:lsc')
        self.assertIsNone(s.update('v','l',1,.45))
        s.update(None,None,2,.45)
        s.update(None,None,2.3,.45)
        s.update('v','v',2.4,.45)
        self.assertEqual(s.update('v','v',3,.45),'toggle_window')

    @patch('application.controls.pose',side_effect=lambda h,size:'v' if h[0,0]<.4 else 'other')
    def test_static_d_shortcut(self,_):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder:
            weights=np.zeros((64,2))
            weights[-1,0]=1
            np.savez(Path(folder)/'static_candidate.npz',route='static',schema_version=1,
                     model_type='ridge',mean=np.zeros(63),std=np.ones(63),classes=['d','m'],weights=weights)
            e=Engine(Path(folder))
            frame=sample(right=True)
            frame[1][1,0,0]=.2
            def step(t):return e.step(frame,t,screen,DEFAULTS,'home')
            self.assertEqual(step(0)[0]['letter'],'d')
            self.assertEqual(step(.46)[1],[('command','mode:multimedia')])
            self.assertEqual(step(.95)[1],[])
            self.assertIsNone(e.lsc)
            self.assertNotIn('s',Shortcut.commands)

    def test_media(self):
        m=Media()
        h=hand(pinch=12);h[9,0]=.22
        self.assertEqual(m.update(h,size,0,5),[])
        self.assertEqual(m.update(h,size,.4,5),[('overlay',)])
        h[4,0]+=.03
        result=m.update(h,size,.5,5)
        self.assertEqual(result[0][:2],('adjust','brightness'))
        h[9,0]=.5
        m.update(h,size,.6,5)
        h=hand(pinch=8)
        m.update(h,size,.7,5)
        self.assertTrue(m.arrows)
        self.assertEqual(m.update(h,size,1,5),[])
        h=hand()
        h[:,0]=.5
        m.update(h,size,1.1,5)
        m.navigation(h,None,'palm',None,False,1.1)
        m.navigation(h,None,'palm',None,False,1.3)
        h[:,0]=.78
        m.navigation(h,None,'palm',None,False,1.4)
        self.assertEqual(m.navigation(h,None,'palm',None,False,1.6),[('navigate','arrow_right')])
        self.assertEqual(m.navigation(h,None,'palm',None,False,1.9),[])

    def test_lsc_excludes_control_hand(self):
        engine=Engine(None)
        class Fake:
            static_label='t'
            def update(self,x,t):
                self.mask=x[3].tolist()
                return 't'
            def reset(self):pass
        engine.lsc=Fake()
        engine.step(sample(right=True),0,screen,DEFAULTS,'lsc')
        self.assertEqual(engine.lsc.mask,[True,False])
        engine.step(sample(right=True),.1,screen,dict(DEFAULTS,dominant='left'),'lsc')
        self.assertEqual(engine.lsc.mask,[False,True])

    @patch('app.bridge.GlobalHotkeys')
    @patch('app.bridge.edge',return_value=False)
    @patch('app.bridge.Levels')
    def test_overlays(self,levels,edge,hotkeys):
        hotkeys.return_value.can_hide=True
        changes=[]
        s=Session(lambda target,data:changes.append((target,data)))
        try:
            s.select('multimedia')
            s.hidden=True
            s.until=4
            s.tick(1)
            self.assertEqual(s.last_windows,{'volume','brightness','navigation'})
            s.tick(6)
            self.assertEqual(s.last_windows,{'navigation'})
            edge.return_value=True
            s.tick(7)
            self.assertEqual(s.last_windows,{'volume','brightness','navigation'})
            s.select('keyboard')
            s.tick(8)
            self.assertEqual(s.last_windows,{'keyboard'})
            s.select('lsc')
            self.assertFalse(s.hidden)
            self.assertFalse(s.typing)
        finally:
            s.hotkeys.close()
            s.voice.close()
