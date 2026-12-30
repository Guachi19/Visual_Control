# Documentación original de test_hand_controls.py.
"""De puntos de cámara simulados a comandos y texto, sin emitir entradas de Windows."""
# Carga json para usarlo en este ámbito.
import json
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

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS, load_settings, save_settings desde app.preferences.
from app.preferences import DEFAULTS, load_settings, save_settings
# Importa Engine, pose desde application.controls.
from application.controls import Engine, pose
# Importa frame_samples desde application.live_gestures.
from application.live_gestures import frame_samples


# landmarks — Construye articulaciones de referencia para comprobar la normalización.
# Parámetro x → coordenada horizontal.
# Parámetro name → nombre que identifica el elemento.
# Llamadas directas según la ruta que se tome → pt, enumerate, points.extend.
# Retornos explícitos → points.
def landmarks(x, name):
    # landmarks.pt — Construye un punto de prueba con coordenadas conocidas.
    # Parámetro dx → cambio horizontal.
    # Parámetro y → coordenada vertical.
    # Llamadas directas según la ruta que se tome → Obj.
    # Retornos explícitos → Obj(x=x + dx, y=y, z=0.0).
    def pt(dx,y):
        # Llama a «Obj» con «x=x + dx, y=y, z=0.0» y devuelve el resultado.
        return Obj(x=x+dx,y=y,z=0.)
    # Usa «[pt(0, 0.82), pt(-0.04, 0.72), pt(-0.07, 0.66), pt(-0.1, 0.6), pt(-0.12, 0.56)]». Asigna el
    # resultado a «points».
    points=[pt(0,.82),pt(-.04,.72),pt(-.07,.66),pt(-.1,.6),pt(-.12,.56)]
    # Lee de «{'v': 2, 'palm': 4, 'fist': 0, 'index': 1}» la selección «name». Asigna el resultado a «opened».
    opened={'v':2,'palm':4,'fist':0,'index':1}[name]
    # Recorre «enumerate((-0.075, -0.023, 0.027, 0.075))» y asigna cada elemento a «(i, dx)».
    for i,dx in enumerate((-.075,-.023,.027,.075)):
        # Agrega a «points» los elementos de «[pt(dx, 0.57), pt(dx, 0.46)]». Llamadas de esta línea →
        # points.extend([pt(dx, 0.57), pt(dx, 0.46)]).
        points.extend([pt(dx,.57),pt(dx,.46)])
        # Entra en esta rama si se cumple «i < opened».
        if i<opened:
            # Elige «-0.045 if i == 0 else 0.045» si se cumple «name == 'v'» y en otro caso usa «0». Asigna el
            # resultado a «d».
            d=(-.045 if i==0 else .045) if name=='v' else 0
            # Agrega a «points» los elementos de «[pt(dx + d / 2, 0.37), pt(dx + d, 0.29)]». Llamadas de esta
            # línea → points.extend([pt(dx + d / 2, 0.37), pt(dx + d, 0.29)]).
            points.extend([pt(dx+d/2,.37),pt(dx+d,.29)])
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Agrega a «points» los elementos de «[pt(dx, 0.535), pt(dx, 0.63)]». Llamadas de esta línea →
            # points.extend([pt(dx, 0.535), pt(dx, 0.63)]).
            points.extend([pt(dx,.535),pt(dx,.63)])
    # Entrega «points» al código que llamó a la función.
    return points


# frame — Crea una muestra de cámara con posturas controladas.
# Parámetro left → entrada simulada para la mano izquierda.
# Parámetro right → entrada simulada para la mano derecha.
# Llamadas directas según la ruta que se tome → Obj, landmarks, frame_samples.
# Retornos explícitos → frame_samples(result, 640, 480).
def frame(left,right):
    # Orden inverso de detección y etiqueta duplicada de lateralidad.
    # Llama a «Obj» con «category_name='Right', score=0.91». Asigna el resultado a «side».
    side=Obj(category_name='Right',score=.91)
    # Llama a «Obj» con «hand_landmarks=[landmarks(0.75, right), landmarks(0.25, le…, handedness=[[side],
    # [side]]». Asigna el resultado a «result».
    result=Obj(hand_landmarks=[landmarks(.75,right),landmarks(.25,left)],
               # Pasa el argumento handedness = «[[side], [side]]» a «Obj».
               handedness=[[side],[side]])
    # Llama a «frame_samples» con «results ← result, width ← 640, height ← 480» y devuelve el resultado.
    return frame_samples(result,640,480)


# candidate — Prepara el candidato que sustituye a un modelo entrenado en la prueba.
# Parámetro folder → carpeta de trabajo.
# Parámetro route → variante del clasificador.
# Parámetro label → etiqueta asociada al elemento.
# Llamadas directas según la ruta que se tome → np.zeros, np.savez, np.ones.
# Al terminar normalmente devuelve None.
def candidate(folder,route,label):
    # Elige «63» si se cumple «route == 'static'» y en otro caso usa «396». Asigna el resultado a «n».
    n=63 if route=='static' else 396
    # Prepara una matriz inicializada en cero mediante «np.zeros» con «(n + 1, 2)». Asigna el resultado a «w».
    w=np.zeros((n+1,2))
    # Asigna «1» a «w[-1, 0]».
    w[-1,0]=1
    # Llama a «np.savez» con «folder / (route + '_candidate.npz'), route=route, schema_version=1,
    # model_type='ridge', mean=np.zeros(n), std=np.ones(n), classes=[label, 'b'], weights=w».
    np.savez(folder/(route+'_candidate.npz'),route=route,schema_version=1,model_type='ridge',
             # Pasa el argumento weights = «w» a «np.savez». Llamadas de esta línea → np.zeros(n), np.ones(n).
             mean=np.zeros(n),std=np.ones(n),classes=[label,'b'],weights=w)


# HandTests — Agrupa los casos que comprueban hand controls.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → setUp, step, test_poses_and_duplicate_handedness,
# test_bimanual_hide_and_restore_without_weights, test_static_shortcut_either_hand, test_writing_and_space,
# test_missing_model, test_restore_without_hotkey, test_click_migration.
class HandTests(unittest.TestCase):
    # HandTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.root, self.engine.
    # Llamadas directas según la ruta que se tome → TemporaryDirectory, self.addCleanup, Path, Engine.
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

    # HandTests.step — Avanza la simulación con una entrada controlada y recoge su efecto.
    # Parámetro a → interviene en «return
    # self.engine.step(frame(a,b),t,(1920,1080),dict(DEFAULTS,typing=True,do…».
    # Parámetro b → interviene en «return
    # self.engine.step(frame(a,b),t,(1920,1080),dict(DEFAULTS,typing=True,do…».
    # Parámetro t → interviene en «return
    # self.engine.step(frame(a,b),t,(1920,1080),dict(DEFAULTS,typing=True,do…».
    # Parámetro mode por defecto 'home' → modo de trabajo.
    # Parámetro dominant por defecto 'right' → mano dominante.
    # Llamadas directas según la ruta que se tome → self.engine.step, frame, dict.
    # Retornos explícitos → self.engine.step(frame(a, b), t, (1920, 1080), dict(DEFAULTS, typing=True,
    # dominant=dom…
    def step(self,a,b,t,mode='home',dominant='right'):
        # Llama a «self.engine.step» con «frame(a, b), t, (1920, 1080), dict(DEFAULTS, typing=True,
        # dominant=dominant), mode» y devuelve el resultado.
        return self.engine.step(frame(a,b),t,(1920,1080),dict(DEFAULTS,typing=True,dominant=dominant),mode)

    # HandTests.test_poses_and_duplicate_handedness — Comprueba el siguiente comportamiento. Posturas y
    # lateralidad duplicada.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → frame, self.assertTrue, valid.all, self.assertEqual, pose.
    # Al terminar normalmente devuelve None.
    def test_poses_and_duplicate_handedness(self):
        # Recorre «('v', 'fist', 'palm')» y asigna cada elemento a «name».
        for name in ('v','fist','palm'):
            # Llama a «frame» con «name, 'index'». Asigna el resultado a «(_, points, size, valid)».
            _,points,size,valid=frame(name,'index')
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «valid.all()».
            self.assertTrue(valid.all())
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «pose(points[1], size), name».
            self.assertEqual(pose(points[1],size),name)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «pose(points[0], size), 'other'».
            self.assertEqual(pose(points[0],size),'other')

    # HandTests.test_bimanual_hide_and_restore_without_weights — Comprueba el siguiente comportamiento.
    # Ocultar y volver sin pesos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.step, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_bimanual_hide_and_restore_without_weights(self):
        # Usa «[]». Asigna el resultado a «events».
        events=[]
        # Recorre «(0, 0.1, 0.2, 0.25, 0.31, 0.4, 0.5, 0.8, 1.05, 1.15, 1.3, 1.55, 1.8)» y asigna cada
        # elemento a «t».
        for t in (0,.1,.2,.25,.31,.4,.5,.8,1.05,1.15,1.3,1.55,1.8):
            # Elige «'palm'» si se cumple «t in (0.25, 1.05, 1.15)» y en otro caso usa «'v'». Asigna el
            # resultado a «a».
            a='palm' if t in (.25,1.05,1.15) else 'v'
            # Suma o incorpora «self.step(a, 'v', t)[1]» y actualiza «events».
            events+=self.step(a,'v',t)[1]
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
        # [('command', 'toggle_window')] * 2».
        self.assertEqual(events,[('command','toggle_window')]*2)

    # HandTests.test_static_shortcut_either_hand — Comprueba el siguiente comportamiento. Atajo estático con
    # ambas configuraciones.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → candidate, Engine, self.step, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_static_shortcut_either_hand(self):
        # Llama a «candidate» con «folder ← self.root, route ← 'static', label ← 'D'».
        candidate(self.root,'static','D')
        # Recorre «[('right', 'v', 'index'), ('left', 'index', 'v')]» y asigna cada elemento a «(hand, a, b)».
        for hand,a,b in [('right','v','index'),('left','index','v')]:
            # Llama a «Engine» con «models ← self.root». Asigna el resultado a «self.engine».
            self.engine=Engine(self.root)
            # Llama a «self.step» con «a, b, t ← 0, dominant=hand». Asigna el resultado a «(status, _)».
            status,_=self.step(a,b,0,dominant=hand)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «status['letter'], 'd'».
            self.assertEqual(status['letter'],'d')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(a, b, 0.48, dominant=hand)[1], [('command', 'mode:multimedia')]».
            self.assertEqual(self.step(a,b,.48,dominant=hand)[1],[('command','mode:multimedia')])

    # HandTests.test_writing_and_space — Comprueba el siguiente comportamiento. Escritura y espacio.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine.
    # Llamadas directas según la ruta que se tome → candidate, Engine, range, self.step, self.assertEqual,
    # self.assertIsNone, events.extend.
    # Al terminar normalmente devuelve None.
    def test_writing_and_space(self):
        # Recorre «('static', 'temporal')» y asigna cada elemento a «route». Llama a «candidate» con «folder ←
        # self.root, route, label ← 'a'».
        for route in ('static','temporal'):candidate(self.root,route,'a')
        # Recorre «('right', 'left')» y asigna cada elemento a «hand».
        for hand in ('right','left'):
            # Llama a «Engine» con «models ← self.root». Asigna el resultado a «self.engine».
            self.engine=Engine(self.root)
            # Usa «[]». Asigna el resultado a «events».
            events=[]
            # Recorre «range(13)» y asigna cada elemento a «i».
            for i in range(13):
                # Usa «('fist' if i < 10 else 'palm', 'index')». Asigna el resultado a «(a, b)».
                a,b='fist' if i<10 else 'palm','index'
                # Entra en esta rama si se cumple «hand == 'left'». Usa «(b, a)». Asigna el resultado a «(a,
                # b)».
                if hand=='left':a,b=b,a
                # Llama a «self.step» con «a, b, t ← i * 0.25, mode ← 'lsc', dominant ← hand». Asigna el
                # resultado a «(status, actions)».
                status,actions=self.step(a,b,i*.25,'lsc',hand)
                # Entra en esta rama si se cumple «i == 0».
                if i==0:
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «status['static'], 'a'».
                    self.assertEqual(status['static'],'a')
                    # Comprueba que el resultado sea None mediante «self.assertIsNone» con «status['letter']».
                    self.assertIsNone(status['letter'])
                # Agrega a «events» los elementos de «actions». Llamadas de esta línea →
                # events.extend(actions).
                events.extend(actions)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
            # [('text', 'a'), ('text', ' ')]».
            self.assertEqual(events,[('text','a'),('text',' ')])

    # HandTests.test_missing_model — Comprueba el siguiente comportamiento. Falta de pesos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → candidate, self.step, self.assertIn, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_missing_model(self):
        # Llama a «candidate» con «folder ← self.root, route ← 'static', label ← 'a'».
        candidate(self.root,'static','a')
        # Llama a «self.step» con «a ← 'fist', b ← 'index', t ← 0, mode ← 'lsc'». Asigna el resultado a
        # «(status, actions)».
        status,actions=self.step('fist','index',0,'lsc')
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'temporal_candidate.npz',
        # status['detail']».
        self.assertIn('temporal_candidate.npz',status['detail'])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «actions, []».
        self.assertEqual(actions,[])

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # HandTests.test_restore_without_hotkey — Comprueba el siguiente comportamiento. Recuperación sin atajo de
    # teclado.
    # Parámetro hotkeys → registro de atajos.
    # Llamadas directas según la ruta que se tome → patch, Session, self.addCleanup, session.dispatch,
    # session.tick, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_restore_without_hotkey(self,hotkeys):
        # Asigna «False» a «hotkeys.return_value.can_hide».
        hotkeys.return_value.can_hide=False
        # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «session».
        session=Session(lambda *_:None)
        # Llama a «self.addCleanup» con «session.voice.close».
        self.addCleanup(session.voice.close)
        # Recorre «({'shortcuts', 'keyboard'}, {'main'})» y asigna cada elemento a «expected».
        for expected in ({'shortcuts','keyboard'},{'main'}):
            # Llama a «session.dispatch» con «('command', 'toggle_window')».
            session.dispatch(('command','toggle_window'))
            # Llama a «session.tick» con «0».
            session.tick(0)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «session.last_windows, expected».
            self.assertEqual(session.last_windows,expected)

    # HandTests.test_click_migration — Comprueba el siguiente comportamiento. Migración de los clics.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → path.write_text, json.dumps, dict, load_settings,
    # self.assertEqual, save_settings.
    # Al terminar normalmente devuelve None.
    def test_click_migration(self):
        # Forma la ruta «self.root / 'settings.json'». Asigna el resultado a «path».
        path=self.root/'settings.json'
        # Guarda texto en disco mediante «path.write_text» con «json.dumps(dict(clicks='ring_middle',
        # fps=30)), encoding='utf-8'».
        path.write_text(json.dumps(dict(clicks='ring_middle',fps=30)),encoding='utf-8')
        # Llama a «load_settings» con «folder ← self.root». Asigna el resultado a «cfg».
        cfg=load_settings(self.root)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «(cfg['clicks'], cfg['fps']), ('middle_ring', 30)».
        self.assertEqual((cfg['clicks'],cfg['fps']),('middle_ring',30))
        # Llama a «save_settings» con «settings ← dict(cfg, clicks='ring_middle'), folder ← self.root».
        save_settings(dict(cfg,clicks='ring_middle'),self.root)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «load_settings(self.root)['clicks'], 'ring_middle'».
        self.assertEqual(load_settings(self.root)['clicks'],'ring_middle')
