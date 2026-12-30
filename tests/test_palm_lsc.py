# Documentación original de test_palm_lsc.py.
"""Regresiones del mouse de palma y de los dos canales de escritura."""
# Importa Path desde pathlib.
from pathlib import Path
# Importa TemporaryDirectory desde tempfile.
from tempfile import TemporaryDirectory
# Importa SimpleNamespace como Obj desde types.
from types import SimpleNamespace as Obj
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa patch desde unittest.mock.
from unittest.mock import patch

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine, pose, palm_center desde application.controls.
from application.controls import Engine, pose, palm_center
# Importa frame_samples, hand_slots desde application.live_gestures.
from application.live_gestures import frame_samples, hand_slots

# Llama a «hand_slots» sin pasar argumentos. Asigna el resultado a «(LEFT, RIGHT)».
LEFT,RIGHT=hand_slots()
# Importa candidate, frame, landmarks desde tests.test_hand_controls.
from tests.test_hand_controls import candidate, frame, landmarks


# PalmAndLSC — Define el objeto de prueba PalmAndLSC.
# Hereda de unittest.TestCase.
class PalmAndLSC(unittest.TestCase):
    # PalmAndLSC.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.root, self.engine, self.cfg, self.screen.
    # Llamadas directas según la ruta que se tome → TemporaryDirectory, self.addCleanup, Path, Engine,
    # DEFAULTS.copy.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Llama a «TemporaryDirectory» sin pasar argumentos. Asigna el resultado a «tmp».
        tmp=TemporaryDirectory()
        # Llama a «self.addCleanup» con «tmp.cleanup».
        self.addCleanup(tmp.cleanup)
        # Llama a «Path» con «tmp.name». Asigna el resultado a «self.root».
        self.root=Path(tmp.name)
        # Llama a «Engine» con «models ← self.root». Asigna el resultado a «self.engine».
        self.engine=Engine(self.root)
        # Obtiene una copia de los datos mediante «DEFAULTS.copy». Asigna el resultado a «self.cfg».
        self.cfg=DEFAULTS.copy()
        # Usa «(1920, 1080)». Asigna el resultado a «self.screen».
        self.screen=(1920,1080)

    # PalmAndLSC.run_frame — Entrega un fotograma simulado y devuelve lo que decidió el motor.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro t → interviene en «return
    # self.engine.step(sample,t,self.screen,dict(self.cfg,typing=typing),mod…».
    # Parámetro mode por defecto 'mouse' → modalidad de la seña, estática o temporal.
    # Parámetro typing por defecto False → indica si se está escribiendo.
    # Llamadas directas según la ruta que se tome → self.engine.step, dict.
    # Retornos explícitos → self.engine.step(sample, t, self.screen, dict(self.cfg, typing=typing), mode).
    def run_frame(self,sample,t,mode='mouse',typing=False):
        # Llama a «self.engine.step» con «sample, t, self.screen, dict(self.cfg, typing=typing), mode» y
        # devuelve el resultado.
        return self.engine.step(sample,t,self.screen,dict(self.cfg,typing=typing),mode)

    # PalmAndLSC.test_palm_suppresses_tip_noise_and_small_camera_movements — Comprueba el siguiente
    # comportamiento. Estabilidad de palma ante ruido de las puntas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → frame, self.run_frame, np.testing.assert_allclose,
    # palm_center, self.assertEqual, self.assertGreater.
    # Al terminar normalmente devuelve None.
    def test_palm_suppresses_tip_noise_and_small_camera_movements(self):
        # Llama a «frame» con «'palm', 'palm'». Asigna el resultado a «sample».
        sample=frame('palm','palm')
        # Llama a «self.run_frame» con «sample, t ← 0». Asigna el resultado a «(data, actions)».
        data,actions=self.run_frame(sample,0)
        # Compara arreglos con tolerancia al redondeo mediante «np.testing.assert_allclose» con
        # «data['point'], palm_center(sample[1][LEFT])».
        np.testing.assert_allclose(data['point'],palm_center(sample[1][LEFT]))
        # Suma o incorpora «0.05» y actualiza «sample[1][LEFT, 8, 0]».
        sample[1][LEFT,8,0]+=.05
        # Suma o incorpora «0.002» y actualiza «sample[1][LEFT, :, 0]».
        sample[1][LEFT,:,0]+=.002
        # Resta «0.1» y actualiza «sample[1][RIGHT, :, 0]».
        sample[1][RIGHT,:,0]-=.1
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.run_frame(sample, 0.1)[1], actions».
        self.assertEqual(self.run_frame(sample,.1)[1],actions)
        # Suma o incorpora «0.04» y actualiza «sample[1][LEFT, :, 0]».
        sample[1][LEFT,:,0]+=.04
        # Llama a «self.assertGreater» con «self.run_frame(sample, 0.2)[1][0][1], actions[0][1]».
        self.assertGreater(self.run_frame(sample,.2)[1][0][1],actions[0][1])

    # PalmAndLSC.test_click_once_per_fist — Comprueba el siguiente comportamiento. Un clic por puño.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → enumerate, self.run_frame, frame, events.extend,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_click_once_per_fist(self):
        # Usa «[]». Asigna el resultado a «events».
        events=[]
        # Recorre «enumerate([('fist', 'palm'), ('palm', 'palm'), ('fist', 'palm'), ('palm', 'palm'), ('pa…» y
        # asigna cada elemento a «(i, (a, b))».
        for i,(a,b) in enumerate([('fist','palm'),('palm','palm'),('fist','palm'),
                                   # Continúa la expresión de PalmAndLSC.test_click_once_per_fist con
                                   # «('palm','palm'),('palm','fist'),('fist','fist'),('palm','palm')]):».
                                   ('palm','palm'),('palm','fist'),('fist','fist'),('palm','palm')]):
            # Recorre «(0, 0.04, 0.11, 0.22, 0.33)» y asigna cada elemento a «dt».
            for dt in (0,.04,.11,.22,.33):
                # Llama a «self.run_frame» con «sample ← frame(a, b), t ← i * 0.5 + dt». Asigna el resultado a
                # «(_, out)».
                _,out=self.run_frame(frame(a,b),i*.5+dt)
                # Agrega a «events» los elementos de «(x for x in out if x[0] != 'move')». Llamadas de esta
                # línea → events.extend((x for x in out if x[0] != 'move')).
                events.extend(x for x in out if x[0]!='move')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
        # [('down',), ('up',), ('down', 'right'), ('up'…».
        self.assertEqual(events,[('down',),('up',),('down','right'),('up','right')])

    # PalmAndLSC.test_draw_releases_on_loss — Comprueba el siguiente comportamiento. Liberación de dibujo al
    # perder mano.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → enumerate, self.run_frame, frame, self.assertIn,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_draw_releases_on_loss(self):
        # Asigna «'ink'» a «self.cfg['mouse_backend']».
        self.cfg['mouse_backend']='ink'
        # Recorre «enumerate(('palm', 'palm', 'fist', 'fist'))» y asigna cada elemento a «(i, a)».
        for i,a in enumerate(('palm','palm','fist','fist')):
            # Llama a «self.run_frame» con «sample ← frame(a, 'palm'), t ← i * 0.11». Asigna el resultado a
            # «(_, out)».
            _,out=self.run_frame(frame(a,'palm'),i*.11)
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('down',), out».
        self.assertIn(('down',),out)
        # Llama a «frame» con «'fist', 'palm'». Asigna el resultado a «sample».
        sample=frame('fist','palm')
        # Asigna «False» a «sample[3][LEFT]».
        sample[3][LEFT]=False
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.run_frame(sample, 0.55)[1], [('up',)]».
        self.assertEqual(self.run_frame(sample,.55)[1],[('up',)])

    # PalmAndLSC.test_stage_switch_and_shortcut_isolation — Comprueba el siguiente comportamiento. Aislamiento
    # entre atajos y escritura.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → candidate, frame, self.assertEqual, self.run_frame, patch,
    # range, self.assertFalse, self.assertIsNone, self.assertTrue, all.
    # Al terminar normalmente devuelve None.
    def test_stage_switch_and_shortcut_isolation(self):
        # Llama a «candidate» con «folder ← self.root, route ← 'static', label ← 'o'».
        candidate(self.root,'static','o')
        # Llama a «candidate» con «folder ← self.root, route ← 'temporal', label ← 'a'».
        candidate(self.root,'temporal','a')
        # Llama a «frame» con «'palm', 'fist'». Asigna el resultado a «sample».
        sample=frame('palm','fist')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.run_frame(sample, 0, 'lsc')[1][0][0], 'move'».
        self.assertEqual(self.run_frame(sample,0,'lsc')[1][0][0],'move')
        # Usa «patch('application.controls.pose', wraps=pose)» durante el bloque y ejecuta su salida incluso
        # si hay un error.
        with patch('application.controls.pose',wraps=pose) as which:
            # Recorre «range(10)» y asigna cada elemento a «i».
            for i in range(10):
                # Llama a «self.run_frame» con «sample ← frame('v', 'v'), t ← 1 + i * 0.12, mode ← 'lsc',
                # typing ← True». Asigna el resultado a «(s, out)».
                s,out=self.run_frame(frame('v','v'),1+i*.12,'lsc',True)
                # Exige que la condición sea falsa mediante «self.assertFalse» con «s['ctrl']».
                self.assertFalse(s['ctrl'])
                # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s['control']».
                self.assertIsNone(s['control'])
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «s['main_pose'], 'sign'».
                self.assertEqual(s['main_pose'],'sign')
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «out,
                # []».
                self.assertEqual(out,[])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «which.call_count, 10».
            self.assertEqual(which.call_count,10)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «all((call.args[0][0, 0] <
            # 0.5 for call in whi…».
            self.assertTrue(all(call.args[0][0,0]<.5 for call in which.call_args_list))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.run_frame(sample, 3, 'lsc')[1][0][0], 'move'».
        self.assertEqual(self.run_frame(sample,3,'lsc')[1][0][0],'move')

    # PalmAndLSC.test_static_b_and_o_over_temporal_when_still — Comprueba el siguiente comportamiento.
    # Prioridad estática de B y O en reposo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → np.zeros, np.savez, np.ones, candidate, range,
    # self.run_frame, frame, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_static_b_and_o_over_temporal_when_still(self):
        # Una frontera artificial separa dos alturas de la punta del medio.
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «(64, 2)». Asigna el resultado a
        # «w».
        w=np.zeros((64,2))
        # Usa «-1». Asigna el resultado a «w[12 * 3 + 1, 0]».
        w[12*3+1,0]=-1
        # Usa «-1.6». Asigna el resultado a «w[-1, 0]».
        w[-1,0]=-1.6
        # Llama a «np.savez» con «self.root / 'static_candidate.npz', route='static', schema_version=1,
        # model_type='ridge', mean=np.zeros(63), std=np.ones(63), classes=['b', 'o'], weights=w».
        np.savez(self.root/'static_candidate.npz',route='static',schema_version=1,
                 # Pasa el argumento std = «np.ones(63)» a «np.savez». Llamadas de esta línea → np.zeros(63).
                 model_type='ridge',mean=np.zeros(63),std=np.ones(63),
                 # Pasa el argumento weights = «w» a «np.savez».
                 classes=['b','o'],weights=w)
        # Llama a «candidate» con «folder ← self.root, route ← 'temporal', label ← 'g'».
        candidate(self.root,'temporal','g')
        # Usa «[]». Asigna el resultado a «events».
        events=[]
        # Recorre «range(22)» y asigna cada elemento a «i».
        for i in range(22):
            # Elige «'palm'» si se cumple «i < 10» y en otro caso usa «'fist'». Asigna el resultado a «right».
            right='palm' if i<10 else 'fist'
            # Llama a «self.run_frame» con «sample ← frame('fist', right), t ← i * 0.25, mode ← 'lsc', typing
            # ← True». Asigna el resultado a «(status, out)».
            status,out=self.run_frame(frame('fist',right),i*.25,'lsc',True)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «status['main_pose'], 'sign'».
            self.assertEqual(status['main_pose'],'sign')
            # Suma o incorpora «out» y actualiza «events».
            events+=out
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «status['route'], 'static'».
        self.assertEqual(status['route'],'static')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
        # [('text', 'b'), ('text', 'o')]».
        self.assertEqual(events,[('text','b'),('text','o')])

    # PalmAndLSC.test_moving_g_survives_pause — Comprueba el siguiente comportamiento. Retención de G al
    # detener la mano.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → candidate, range, frame, min, self.run_frame,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_moving_g_survives_pause(self):
        # Llama a «candidate» con «folder ← self.root, route ← 'static', label ← 'o'».
        candidate(self.root,'static','o')
        # Llama a «candidate» con «folder ← self.root, route ← 'temporal', label ← 'g'».
        candidate(self.root,'temporal','g')
        # Usa «[]». Asigna el resultado a «events».
        events=[]
        # Recorre «range(17)» y asigna cada elemento a «i».
        for i in range(17):
            # Llama a «frame» con «'fist', 'index'». Asigna el resultado a «sample».
            sample=frame('fist','index')
            # Resta «0.023 * min(i, 7)» y actualiza «sample[1][RIGHT, :, 0]».
            sample[1][RIGHT,:,0]-=.023*min(i,7)
            # Llama a «self.run_frame» con «sample, t ← i * 0.25, mode ← 'lsc', typing ← True». Asigna el
            # resultado a «(_, out)».
            _,out=self.run_frame(sample,i*.25,'lsc',True)
            # Suma o incorpora «out» y actualiza «events».
            events+=out
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
        # [('text', 'g')]».
        self.assertEqual(events,[('text','g')])

    # PalmAndLSC.test_short_miss_does_not_restart_word — Comprueba el siguiente comportamiento. Pérdida breve
    # sin reiniciar palabra.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → candidate, range, frame, self.run_frame, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_short_miss_does_not_restart_word(self):
        # Llama a «candidate» con «folder ← self.root, route ← 'static', label ← 'o'».
        candidate(self.root,'static','o')
        # Llama a «candidate» con «folder ← self.root, route ← 'temporal', label ← 'a'».
        candidate(self.root,'temporal','a')
        # Usa «[]». Asigna el resultado a «events».
        events=[]
        # Recorre «range(22)» y asigna cada elemento a «i».
        for i in range(22):
            # Llama a «frame» con «'fist', 'fist'». Asigna el resultado a «sample».
            sample=frame('fist','fist')
            # Entra en esta rama si se cumple «i in (4, 11, 14)». Asigna «False» a «sample[3][LEFT]».
            if i in (4,11,14):sample[3][LEFT]=False
            # Llama a «self.run_frame» con «sample, t ← i * 0.125, mode ← 'lsc', typing ← True». Asigna el
            # resultado a «(_, out)».
            _,out=self.run_frame(sample,i*.125,'lsc',True)
            # Suma o incorpora «out» y actualiza «events».
            events+=out
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
        # [('text', 'o')]».
        self.assertEqual(events,[('text','o')])

    # PalmAndLSC.test_crossing_preserves_distinct_handedness — Comprueba el siguiente comportamiento.
    # Identidad de manos al cruzarse.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Obj, landmarks, frame_samples, self.assertAlmostEqual.
    # Al terminar normalmente devuelve None.
    def test_crossing_preserves_distinct_handedness(self):
        # Llama a «Obj» con «hand_landmarks=[landmarks(0.68, 'palm'), landmarks(0.42, '…,
        # handedness=[[Obj(category_name=k, score=0.97)] for k i…». Asigna el resultado a «detections».
        detections=Obj(hand_landmarks=[landmarks(.68,'palm'),landmarks(.42,'fist')],
                       # Pasa el argumento handedness = «[[Obj(category_name=k, score=0.97)] for k in ('Left',
                       # 'Right')]» a «Obj».
                       handedness=[[Obj(category_name=k,score=.97)] for k in ('Left','Right')])
        # Llama a «frame_samples» con «results ← detections, width ← 640, height ← 480». Asigna el resultado a
        # «sample».
        sample=frame_samples(detections,640,480)
        # Comprueba igualdad numérica tolerando pequeñas diferencias mediante «self.assertAlmostEqual» con
        # «sample[1][0, 0, 0], 0.68, places=5».
        self.assertAlmostEqual(sample[1][0,0,0],.68,places=5)
        # Comprueba igualdad numérica tolerando pequeñas diferencias mediante «self.assertAlmostEqual» con
        # «sample[1][1, 0, 0], 0.42, places=5».
        self.assertAlmostEqual(sample[1][1,0,0],.42,places=5)

    # PalmAndLSC.test_exit_requires_only_open_control_hand — Comprueba el siguiente comportamiento. Salida con
    # solo la palma de control.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → candidate, range, frame, self.run_frame, self.assertNotIn,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_exit_requires_only_open_control_hand(self):
        # Llama a «candidate» con «folder ← self.root, route ← 'static', label ← 'o'».
        candidate(self.root,'static','o')
        # Llama a «candidate» con «folder ← self.root, route ← 'temporal', label ← 'a'».
        candidate(self.root,'temporal','a')
        # Recorre «range(30)» y asigna cada elemento a «i».
        for i in range(30):
            # Llama a «frame» con «'palm', 'palm'». Asigna el resultado a «sample».
            sample=frame('palm','palm')
            # Evalúa de izquierda a derecha «i <= 3 or i == 7» hasta el primer valor verdadero. Asigna el
            # resultado a «sample[3][RIGHT]».
            sample[3][RIGHT]=i<=3 or i==7
            # Llama a «self.run_frame» con «sample, t ← i * 0.1, mode ← 'lsc', typing ← True». Asigna el
            # resultado a «(status, events)».
            status,events=self.run_frame(sample,i*.1,'lsc',True)
            # Entra en esta rama si se cumple «i == 7». Llama a «self.assertNotIn» con «'exit_progress',
            # status».
            if i==7:self.assertNotIn('exit_progress',status)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
            # [('stop_typing',)] if i == 28 else []».
            self.assertEqual(events,[('stop_typing',)] if i==28 else [])

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # PalmAndLSC.test_session_stops_typing_and_resumes_pointer — Comprueba el siguiente comportamiento.
    # Reanudación de cursor al dejar escritura.
    # Parámetro hotkeys → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, Session, self.addCleanup, session.select,
    # session.dispatch, dict, self.assertTrue, self.assertFalse, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_session_stops_typing_and_resumes_pointer(self,hotkeys):
        # Importa Session desde app.bridge.
        from app.bridge import Session
        # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «session».
        session=Session(lambda *_:None)
        # Llama a «self.addCleanup» con «session.voice.close».
        self.addCleanup(session.voice.close)
        # Llama a «session.select» con «'lsc'».
        session.select('lsc')
        # Llama a «session.dispatch» con «dict(op='typing', v=True)».
        session.dispatch(dict(op='typing',v=True))
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «session.engine.settings['typing']».
        self.assertTrue(session.engine.settings['typing'])
        # Llama a «session.dispatch» con «('stop_typing',)».
        session.dispatch(('stop_typing',))
        # Exige que la condición sea falsa mediante «self.assertFalse» con
        # «session.engine.settings['typing']».
        self.assertFalse(session.engine.settings['typing'])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «session.engine.mode, 'lsc'».
        self.assertEqual(session.engine.mode,'lsc')
