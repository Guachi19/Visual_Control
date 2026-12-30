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

# Construye los puntos de una mano de prueba.
def hand(x=.5,pinch=None):
    h=sample()[1][1].copy()
    h[8,:2]=(x,.50)
    h[4,:2]=(.34,.6)
    if pinch:h[4]=h[pinch]
    return h

# Agrupa los casos que comprueban controls.
class ControlTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Clic y arrastre.
    def test_clicks_and_drag(self):
        p=Pointer()
        # Simula el seguimiento del puntero con las entradas elegidas.
        def run(h,backend='normal'):
            return p.update(h,size,screen,dict(DEFAULTS,mouse_backend=backend))
        run(hand())
        self.assertIn(('down',),run(hand(pinch=12)))
        self.assertEqual(len(run(hand(pinch=12))),1)
        self.assertIn(('up',),run(hand()))
        self.assertIn(('down','right'),run(hand(pinch=16)))
        self.assertIn(('up','right'),run(hand()))
        self.assertIn(('down',),run(hand(pinch=12),'ink'))
        self.assertEqual(run(None,'ink'),[('up',)])
        self.assertEqual(run(None,'ink'),[])

    # Comprueba el siguiente comportamiento. Continuación de trayectoria.
    def test_resume(self):
        p=Pointer()
        # Simula un desplazamiento medible para comprobar el puntero.
        def move(h):return p.update(h,size,screen,DEFAULTS)
        move(hand(.55))
        before=move(hand(.62))
        self.assertEqual(move(hand(.98)),[])
        self.assertEqual(move(hand(.30)),before)
        self.assertGreater(move(hand(.32))[0][1],before[0][1])
        x,y,w,h=bounds(size,screen,DEFAULTS)
        self.assertAlmostEqual(w/h,16/9,places=2)

    # Comprueba el siguiente comportamiento. Escritura por posturas.
    def test_writer(self):
        w=Writer()
        sequence=[('palm','a'),('palm','a'),('fist','h'),('fist','h'),('fist','h'),('fist','o'),
                  ('palm','o'),('palm','o'),('palm','o'),('fist','m'),('fist','m'),('fist','m')]
        out=[w.update(c,l,True,i*.22) for i,(c,l) in enumerate(sequence)]
        self.assertEqual(''.join(x or '' for x in out),'ho m')
        self.assertIsNone(w.update('fist','m',False,3))
        self.assertIsNone(w.update('fist','m',False,4))
        self.assertEqual(w.update('fist','m',True,4.2),'m')

    # Comprueba el siguiente comportamiento. Atajos de modo.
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
    # Comprueba el siguiente comportamiento. D estática para Multimedia.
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
            # Avanza la simulación con una entrada controlada y recoge su efecto.
            def step(t):return e.step(frame,t,screen,DEFAULTS,'home')
            self.assertEqual(step(0)[0]['letter'],'d')
            self.assertEqual(step(.46)[1],[('command','mode:multimedia')])
            self.assertEqual(step(.95)[1],[])
            self.assertIsNone(e.lsc)
            self.assertNotIn('s',Shortcut.commands)

    # Comprueba el siguiente comportamiento. Gestos de medios.
    def test_media(self):
        m=Media()
        from tests.test_mouse_diagnostics import detection
        h=detection(None,'palm')[1][0]
        h[:,0]-=.24
        h[4]=h[20]
        self.assertEqual(m.update(None,h,size,.50,5),[])
        self.assertEqual(m.update(None,h,size,.7,5),[('submode','arrows')])
        self.assertTrue(m.arrows)
        self.assertEqual(m.update(None,h,size,1,5),[])
        h=hand()
        h[:,0]=.5
        m.update(None,h,size,1.1,5)
        m.navigation(h,None,'palm',None,False,1.1)
        m.navigation(h,None,'palm',None,False,1.3)
        h[:,0]=.78
        m.navigation(h,None,'palm',None,False,1.4)
        self.assertEqual(m.navigation(h,None,'palm',None,False,1.6),[('navigate','arrow_right')])
        self.assertEqual(m.navigation(h,None,'palm',None,False,1.9),[])

    # Comprueba el siguiente comportamiento. Exclusión de la mano de control al deletrear.
    def test_lsc_excludes_control_hand(self):
        engine=Engine(None)
        # Define el objeto de prueba Fake.
        class Fake:
            static_label='t'
            # Sustituye la respuesta del modelo para poder probar la decisión del motor.
            def update(self,x,t):
                self.mask=x[3].tolist()
                return 't'
            # Reinicia el objeto simulado.
            def reset(self):pass
        engine.lsc=Fake()
        engine.step(sample(right=True),0,screen,DEFAULTS,'lsc')
        self.assertEqual(engine.lsc.mask,[True,False])
        engine.step(sample(right=True),.1,screen,dict(DEFAULTS,dominant='left'),'lsc')
        self.assertEqual(engine.lsc.mask,[False,True])

    @patch('app.bridge.GlobalHotkeys')
    @patch('app.bridge.edge',return_value=False)
    @patch('app.bridge.Levels')
    # Comprueba el siguiente comportamiento. Ventanas auxiliares.
    def test_overlays(self,levels,edge,hotkeys):
        hotkeys.return_value.can_hide=True
        changes=[]
        s=Session(lambda target,data:changes.append((target,data)))
        try:
            s.select('multimedia')
            s.hidden=True
            s.until=4
            s.tick(1)
            self.assertEqual(s.last_windows,{'volume','brightness','navigation','keyboard'})
            s.tick(6)
            self.assertEqual(s.last_windows,{'navigation','keyboard'})
            edge.return_value=True
            s.tick(7)
            self.assertEqual(s.last_windows,{'volume','brightness','navigation','keyboard'})
            s.select('keyboard')
            s.tick(8)
            self.assertEqual(s.last_windows,{'keyboard'})
            s.select('lsc')
            self.assertFalse(s.hidden)
            self.assertFalse(s.typing)
        finally:
            s.hotkeys.close()
            s.voice.close()
