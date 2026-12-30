"""De puntos de cámara simulados a comandos y texto, sin emitir entradas de Windows."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Obj
import unittest
from unittest.mock import patch

import numpy as np

from app.bridge import Session
from app.preferences import DEFAULTS, load_settings, save_settings
from application.controls import Engine, pose
from application.live_gestures import frame_samples


# Construye articulaciones de referencia para comprobar la normalización.
def landmarks(x, name):
    # Construye un punto de prueba con coordenadas conocidas.
    def pt(dx,y):
        return Obj(x=x+dx,y=y,z=0.)
    points=[pt(0,.82),pt(-.04,.72),pt(-.07,.66),pt(-.1,.6),pt(-.12,.56)]
    opened={'v':2,'palm':4,'fist':0,'index':1}[name]
    for i,dx in enumerate((-.075,-.023,.027,.075)):
        points.extend([pt(dx,.57),pt(dx,.46)])
        if i<opened:
            d=(-.045 if i==0 else .045) if name=='v' else 0
            points.extend([pt(dx+d/2,.37),pt(dx+d,.29)])
        else:
            points.extend([pt(dx,.535),pt(dx,.63)])
    return points


# Crea una muestra de cámara con posturas controladas.
def frame(left,right):
    # Orden inverso de detección y etiqueta duplicada de lateralidad.
    side=Obj(category_name='Right',score=.91)
    result=Obj(hand_landmarks=[landmarks(.75,right),landmarks(.25,left)],
               handedness=[[side],[side]])
    return frame_samples(result,640,480)


# Prepara el candidato que sustituye a un modelo entrenado en la prueba.
def candidate(folder,route,label):
    n=63 if route=='static' else 396
    w=np.zeros((n+1,2))
    w[-1,0]=1
    np.savez(folder/(route+'_candidate.npz'),route=route,schema_version=1,model_type='ridge',
             mean=np.zeros(n),std=np.ones(n),classes=[label,'b'],weights=w)


# Agrupa los casos que comprueban hand controls.
class HandTests(unittest.TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.engine=Engine(self.root)

    # Avanza la simulación con una entrada controlada y recoge su efecto.
    def step(self,a,b,t,mode='home',dominant='right'):
        return self.engine.step(frame(a,b),t,(1920,1080),dict(DEFAULTS,typing=True,dominant=dominant),mode)

    # Comprueba el siguiente comportamiento. Posturas y lateralidad duplicada.
    def test_poses_and_duplicate_handedness(self):
        for name in ('v','fist','palm'):
            _,points,size,valid=frame(name,'index')
            self.assertTrue(valid.all())
            self.assertEqual(pose(points[1],size),name)
            self.assertEqual(pose(points[0],size),'other')

    # Comprueba el siguiente comportamiento. Ocultar y volver sin pesos.
    def test_bimanual_hide_and_restore_without_weights(self):
        events=[]
        for t in (0,.1,.2,.25,.31,.4,.5,.8,1.05,1.15,1.3,1.55,1.8):
            a='palm' if t in (.25,1.05,1.15) else 'v'
            events+=self.step(a,'v',t)[1]
        self.assertEqual(events,[('command','toggle_window')]*2)

    # Comprueba el siguiente comportamiento. Atajo estático con ambas configuraciones.
    def test_static_shortcut_either_hand(self):
        candidate(self.root,'static','D')
        for hand,a,b in [('right','v','index'),('left','index','v')]:
            self.engine=Engine(self.root)
            status,_=self.step(a,b,0,dominant=hand)
            self.assertEqual(status['letter'],'d')
            self.assertEqual(self.step(a,b,.48,dominant=hand)[1],[('command','mode:multimedia')])

    # Comprueba el siguiente comportamiento. Escritura y espacio.
    def test_writing_and_space(self):
        for route in ('static','temporal'):candidate(self.root,route,'a')
        for hand in ('right','left'):
            self.engine=Engine(self.root)
            events=[]
            for i in range(13):
                a,b='fist' if i<10 else 'palm','index'
                if hand=='left':a,b=b,a
                status,actions=self.step(a,b,i*.25,'lsc',hand)
                if i==0:
                    self.assertEqual(status['static'],'a')
                    self.assertIsNone(status['letter'])
                events.extend(actions)
            self.assertEqual(events,[('text','a'),('text',' ')])

    # Comprueba el siguiente comportamiento. Falta de pesos.
    def test_missing_model(self):
        candidate(self.root,'static','a')
        status,actions=self.step('fist','index',0,'lsc')
        self.assertIn('temporal_candidate.npz',status['detail'])
        self.assertEqual(actions,[])

    @patch('app.bridge.GlobalHotkeys')
    # Comprueba el siguiente comportamiento. Recuperación sin atajo de teclado.
    def test_restore_without_hotkey(self,hotkeys):
        hotkeys.return_value.can_hide=False
        session=Session(lambda *_:None)
        self.addCleanup(session.voice.close)
        for expected in ({'shortcuts','keyboard'},{'main'}):
            session.dispatch(('command','toggle_window'))
            session.tick(0)
            self.assertEqual(session.last_windows,expected)

    # Comprueba el siguiente comportamiento. Migración de los clics.
    def test_click_migration(self):
        path=self.root/'settings.json'
        path.write_text(json.dumps(dict(clicks='ring_middle',fps=30)),encoding='utf-8')
        cfg=load_settings(self.root)
        self.assertEqual((cfg['clicks'],cfg['fps']),('middle_ring',30))
        save_settings(dict(cfg,clicks='ring_middle'),self.root)
        self.assertEqual(load_settings(self.root)['clicks'],'ring_middle')
