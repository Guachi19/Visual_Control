"""Regresiones del mouse de palma y de los dos canales de escritura."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Obj
import unittest
from unittest.mock import patch

import numpy as np

from app.preferences import DEFAULTS
from application.controls import Engine, pose, palm_center
from application.live_gestures import frame_samples, hand_slots

LEFT,RIGHT=hand_slots()
from tests.test_hand_controls import candidate, frame, landmarks


# Define el objeto de prueba PalmAndLSC.
class PalmAndLSC(unittest.TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.engine=Engine(self.root)
        self.cfg=DEFAULTS.copy()
        self.screen=(1920,1080)

    # Entrega un fotograma simulado y devuelve lo que decidió el motor.
    def run_frame(self,sample,t,mode='mouse',typing=False):
        return self.engine.step(sample,t,self.screen,dict(self.cfg,typing=typing),mode)

    # Comprueba el siguiente comportamiento. Estabilidad de palma ante ruido de las puntas.
    def test_palm_suppresses_tip_noise_and_small_camera_movements(self):
        sample=frame('palm','palm')
        data,actions=self.run_frame(sample,0)
        np.testing.assert_allclose(data['point'],palm_center(sample[1][LEFT]))
        sample[1][LEFT,8,0]+=.05
        sample[1][LEFT,:,0]+=.002
        sample[1][RIGHT,:,0]-=.1
        self.assertEqual(self.run_frame(sample,.1)[1],actions)
        sample[1][LEFT,:,0]+=.04
        self.assertGreater(self.run_frame(sample,.2)[1][0][1],actions[0][1])

    # Comprueba el siguiente comportamiento. Un clic por puño.
    def test_click_once_per_fist(self):
        events=[]
        for i,(a,b) in enumerate([('fist','palm'),('palm','palm'),('fist','palm'),
                                   ('palm','palm'),('palm','fist'),('fist','fist'),('palm','palm')]):
            for dt in (0,.04,.11,.22,.33):
                _,out=self.run_frame(frame(a,b),i*.5+dt)
                events.extend(x for x in out if x[0]!='move')
        self.assertEqual(events,[('down',),('up',),('down','right'),('up','right')])

    # Comprueba el siguiente comportamiento. Liberación de dibujo al perder mano.
    def test_draw_releases_on_loss(self):
        self.cfg['mouse_backend']='ink'
        for i,a in enumerate(('palm','palm','fist','fist')):
            _,out=self.run_frame(frame(a,'palm'),i*.11)
        self.assertIn(('down',),out)
        sample=frame('fist','palm')
        sample[3][LEFT]=False
        self.assertEqual(self.run_frame(sample,.55)[1],[('up',)])

    # Comprueba el siguiente comportamiento. Aislamiento entre atajos y escritura.
    def test_stage_switch_and_shortcut_isolation(self):
        candidate(self.root,'static','o')
        candidate(self.root,'temporal','a')
        sample=frame('palm','fist')
        self.assertEqual(self.run_frame(sample,0,'lsc')[1][0][0],'move')
        with patch('application.controls.pose',wraps=pose) as which:
            for i in range(10):
                s,out=self.run_frame(frame('v','v'),1+i*.12,'lsc',True)
                self.assertFalse(s['ctrl'])
                self.assertIsNone(s['control'])
                self.assertEqual(s['main_pose'],'sign')
                self.assertEqual(out,[])
            self.assertEqual(which.call_count,10)
            self.assertTrue(all(call.args[0][0,0]<.5 for call in which.call_args_list))
        self.assertEqual(self.run_frame(sample,3,'lsc')[1][0][0],'move')

    # Comprueba el siguiente comportamiento. Prioridad estática de B y O en reposo.
    def test_static_b_and_o_over_temporal_when_still(self):
        # Una frontera artificial separa dos alturas de la punta del medio.
        w=np.zeros((64,2))
        w[12*3+1,0]=-1
        w[-1,0]=-1.6
        np.savez(self.root/'static_candidate.npz',route='static',schema_version=1,
                 model_type='ridge',mean=np.zeros(63),std=np.ones(63),
                 classes=['b','o'],weights=w)
        candidate(self.root,'temporal','g')
        events=[]
        for i in range(22):
            right='palm' if i<10 else 'fist'
            status,out=self.run_frame(frame('fist',right),i*.25,'lsc',True)
            self.assertEqual(status['main_pose'],'sign')
            events+=out
        self.assertEqual(status['route'],'static')
        self.assertEqual(events,[('text','b'),('text','o')])

    # Comprueba el siguiente comportamiento. Retención de G al detener la mano.
    def test_moving_g_survives_pause(self):
        candidate(self.root,'static','o')
        candidate(self.root,'temporal','g')
        events=[]
        for i in range(17):
            sample=frame('fist','index')
            sample[1][RIGHT,:,0]-=.023*min(i,7)
            _,out=self.run_frame(sample,i*.25,'lsc',True)
            events+=out
        self.assertEqual(events,[('text','g')])

    # Comprueba el siguiente comportamiento. Pérdida breve sin reiniciar palabra.
    def test_short_miss_does_not_restart_word(self):
        candidate(self.root,'static','o')
        candidate(self.root,'temporal','a')
        events=[]
        for i in range(22):
            sample=frame('fist','fist')
            if i in (4,11,14):sample[3][LEFT]=False
            _,out=self.run_frame(sample,i*.125,'lsc',True)
            events+=out
        self.assertEqual(events,[('text','o')])

    # Comprueba el siguiente comportamiento. Identidad de manos al cruzarse.
    def test_crossing_preserves_distinct_handedness(self):
        detections=Obj(hand_landmarks=[landmarks(.68,'palm'),landmarks(.42,'fist')],
                       handedness=[[Obj(category_name=k,score=.97)] for k in ('Left','Right')])
        sample=frame_samples(detections,640,480)
        self.assertAlmostEqual(sample[1][0,0,0],.68,places=5)
        self.assertAlmostEqual(sample[1][1,0,0],.42,places=5)

    # Comprueba el siguiente comportamiento. Salida con solo la palma de control.
    def test_exit_requires_only_open_control_hand(self):
        candidate(self.root,'static','o')
        candidate(self.root,'temporal','a')
        for i in range(30):
            sample=frame('palm','palm')
            sample[3][RIGHT]=i<=3 or i==7
            status,events=self.run_frame(sample,i*.1,'lsc',True)
            if i==7:self.assertNotIn('exit_progress',status)
            self.assertEqual(events,[('stop_typing',)] if i==28 else [])

    @patch('app.bridge.GlobalHotkeys')
    # Comprueba el siguiente comportamiento. Reanudación de cursor al dejar escritura.
    def test_session_stops_typing_and_resumes_pointer(self,hotkeys):
        from app.bridge import Session
        session=Session(lambda *_:None)
        self.addCleanup(session.voice.close)
        session.select('lsc')
        session.dispatch(dict(op='typing',v=True))
        self.assertTrue(session.engine.settings['typing'])
        session.dispatch(('stop_typing',))
        self.assertFalse(session.engine.settings['typing'])
        self.assertEqual(session.engine.mode,'lsc')
