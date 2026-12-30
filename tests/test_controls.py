# Documentación original de test_controls.py.
"""Controles sin cámara ni inyección de entrada real."""
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa patch desde unittest.mock.
from unittest.mock import patch
# Carga numpy como np para usarlo en este ámbito.
import numpy as np
# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Session desde app.bridge.
from app.bridge import Session
# Importa Pointer, Writer, Media, Shortcut, bounds, Engine, pose desde application.controls.
from application.controls import Pointer,Writer,Media,Shortcut,bounds,Engine,pose
# Importa sample desde tests.test_release_runtime.
from tests.test_release_runtime import sample

# Construye un arreglo con los datos recibidos mediante «np.array» con «[640, 480]». Asigna el resultado a
# «size».
size=np.array([640,480])
# Usa «(1920, 1080)». Asigna el resultado a «screen».
screen=(1920,1080)

# hand — Construye los puntos de una mano de prueba.
# Parámetro x por defecto 0.5 → coordenada horizontal.
# Parámetro pinch por defecto None → separación entre las yemas.
# Llamadas directas según la ruta que se tome → sample()[1][1].copy, sample.
# Retornos explícitos → h.
def hand(x=.5,pinch=None):
    # Obtiene una copia de los datos mediante «sample()[1][1].copy». Asigna el resultado a «h».
    h=sample()[1][1].copy()
    # Usa «(x, 0.5)». Asigna el resultado a «h[8, :2]».
    h[8,:2]=(x,.50)
    # Usa «(0.34, 0.6)». Asigna el resultado a «h[4, :2]».
    h[4,:2]=(.34,.6)
    # Entra en esta rama si se cumple «pinch». Lee de «h» la selección «pinch». Asigna el resultado a «h[4]».
    if pinch:h[4]=h[pinch]
    # Entrega «h» al código que llamó a la función.
    return h

# ControlTests — Agrupa los casos que comprueban controls.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_clicks_and_drag, test_resume, test_writer, test_shortcuts,
# test_static_d_shortcut, test_media, test_lsc_excludes_control_hand, test_overlays.
class ControlTests(unittest.TestCase):
    # ControlTests.test_clicks_and_drag — Comprueba el siguiente comportamiento. Clic y arrastre.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Pointer, run, hand, self.assertIn, self.assertEqual, len.
    # Al terminar normalmente devuelve None.
    def test_clicks_and_drag(self):
        # Llama a «Pointer» sin pasar argumentos. Asigna el resultado a «p».
        p=Pointer()
        # ControlTests.test_clicks_and_drag.run — Simula el seguimiento del puntero con las entradas elegidas.
        # Parámetro h → interviene en «return p.update(h,size,screen,dict(DEFAULTS,mouse_backend=backend))».
        # Parámetro backend por defecto 'normal' → implementación seleccionada.
        # Llamadas directas según la ruta que se tome → p.update, dict.
        # Retornos explícitos → p.update(h, size, screen, dict(DEFAULTS, mouse_backend=backend)).
        def run(h,backend='normal'):
            # Llama a «p.update» con «h, size, screen, dict(DEFAULTS, mouse_backend=backend)» y devuelve el
            # resultado.
            return p.update(h,size,screen,dict(DEFAULTS,mouse_backend=backend))
        # Llama a «run» con «hand()».
        run(hand())
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('down',),
        # run(hand(pinch=12))».
        self.assertIn(('down',),run(hand(pinch=12)))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «len(run(hand(pinch=12))), 1».
        self.assertEqual(len(run(hand(pinch=12))),1)
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('up',), run(hand())».
        self.assertIn(('up',),run(hand()))
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('down', 'right'),
        # run(hand(pinch=16))».
        self.assertIn(('down','right'),run(hand(pinch=16)))
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('up', 'right'),
        # run(hand())».
        self.assertIn(('up','right'),run(hand()))
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('down',),
        # run(hand(pinch=12), 'ink')».
        self.assertIn(('down',),run(hand(pinch=12),'ink'))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «run(None,
        # 'ink'), [('up',)]».
        self.assertEqual(run(None,'ink'),[('up',)])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «run(None,
        # 'ink'), []».
        self.assertEqual(run(None,'ink'),[])

    # ControlTests.test_resume — Comprueba el siguiente comportamiento. Continuación de trayectoria.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Pointer, move, hand, self.assertEqual, self.assertGreater,
    # bounds, self.assertAlmostEqual.
    # Al terminar normalmente devuelve None.
    def test_resume(self):
        # Llama a «Pointer» sin pasar argumentos. Asigna el resultado a «p».
        p=Pointer()
        # ControlTests.test_resume.move — Simula un desplazamiento medible para comprobar el puntero.
        # Parámetro h → interviene en «def move(h):return p.update(h,size,screen,DEFAULTS)».
        # Llamadas directas según la ruta que se tome → p.update.
        # Retornos explícitos → p.update(h, size, screen, DEFAULTS).
        def move(h):return p.update(h,size,screen,DEFAULTS)
        # Llama a «move» con «hand(0.55)».
        move(hand(.55))
        # Llama a «move» con «hand(0.62)». Asigna el resultado a «before».
        before=move(hand(.62))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «move(hand(0.98)), []».
        self.assertEqual(move(hand(.98)),[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «move(hand(0.3)), before».
        self.assertEqual(move(hand(.30)),before)
        # Llama a «self.assertGreater» con «move(hand(0.32))[0][1], before[0][1]».
        self.assertGreater(move(hand(.32))[0][1],before[0][1])
        # Llama a «bounds» con «size, screen, cfg ← DEFAULTS». Asigna el resultado a «(x, y, w, h)».
        x,y,w,h=bounds(size,screen,DEFAULTS)
        # Comprueba igualdad numérica tolerando pequeñas diferencias mediante «self.assertAlmostEqual» con «w
        # / h, 16 / 9, places=2».
        self.assertAlmostEqual(w/h,16/9,places=2)

    # ControlTests.test_writer — Comprueba el siguiente comportamiento. Escritura por posturas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Writer, w.update, enumerate, self.assertEqual, ''.join,
    # self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_writer(self):
        # Llama a «Writer» sin pasar argumentos. Asigna el resultado a «w».
        w=Writer()
        # Usa «[('palm', 'a'), ('palm', 'a'), ('fist', 'h'), ('fist', 'h'), ('fist', 'h'), ('fist', 'o…».
        # Asigna el resultado a «sequence».
        sequence=[('palm','a'),('palm','a'),('fist','h'),('fist','h'),('fist','h'),('fist','o'),
                  # Continúa la expresión de ControlTests.test_writer con
                  # «('palm','o'),('palm','o'),('palm','o'),('fist','m'),('fist','m'),…».
                  ('palm','o'),('palm','o'),('palm','o'),('fist','m'),('fist','m'),('fist','m')]
        # Recorre «enumerate(sequence)» usando «(i, (c, l))» para producir «w.update(c, l, True, i * 0.22)».
        # Asigna el resultado a «out».
        out=[w.update(c,l,True,i*.22) for i,(c,l) in enumerate(sequence)]
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «''.join((x or
        # '' for x in out)), 'ho m'».
        self.assertEqual(''.join(x or '' for x in out),'ho m')
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «w.update('fist', 'm', False,
        # 3)».
        self.assertIsNone(w.update('fist','m',False,3))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «w.update('fist', 'm', False,
        # 4)».
        self.assertIsNone(w.update('fist','m',False,4))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «w.update('fist', 'm', True, 4.2), 'm'».
        self.assertEqual(w.update('fist','m',True,4.2),'m')

    # ControlTests.test_shortcuts — Comprueba el siguiente comportamiento. Atajos de modo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Shortcut, self.assertIsNone, s.update, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_shortcuts(self):
        # Llama a «Shortcut» sin pasar argumentos. Asigna el resultado a «s».
        s=Shortcut()
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.update('v', 'l', 0, 0.45)».
        self.assertIsNone(s.update('v','l',0,.45))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «s.update('v',
        # 'l', 0.5, 0.45), 'mode:lsc'».
        self.assertEqual(s.update('v','l',.5,.45),'mode:lsc')
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.update('v', 'l', 1, 0.45)».
        self.assertIsNone(s.update('v','l',1,.45))
        # Llama a «s.update» con «None, None, 2, 0.45».
        s.update(None,None,2,.45)
        # Llama a «s.update» con «None, None, 2.3, 0.45».
        s.update(None,None,2.3,.45)
        # Llama a «s.update» con «'v', 'v', 2.4, 0.45».
        s.update('v','v',2.4,.45)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «s.update('v',
        # 'v', 3, 0.45), 'toggle_window'».
        self.assertEqual(s.update('v','v',3,.45),'toggle_window')

    # Aplica «@patch('application.controls.pose',side_effect=lambda h,size:'v' if h[0,0]<.4 else 'other')» a
    # la declaración siguiente.
    @patch('application.controls.pose',side_effect=lambda h,size:'v' if h[0,0]<.4 else 'other')
    # ControlTests.test_static_d_shortcut — Comprueba el siguiente comportamiento. D estática para Multimedia.
    # Parámetro _ → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, TemporaryDirectory, np.zeros, np.savez, Path,
    # np.ones, Engine, sample, self.assertEqual, step, self.assertIsNone, self.assertNotIn.
    # Al terminar normalmente devuelve None.
    def test_static_d_shortcut(self,_):
        # Importa Path desde pathlib.
        from pathlib import Path
        # Importa TemporaryDirectory desde tempfile.
        from tempfile import TemporaryDirectory
        # Usa «TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with TemporaryDirectory() as folder:
            # Prepara una matriz inicializada en cero mediante «np.zeros» con «(64, 2)». Asigna el resultado a
            # «weights».
            weights=np.zeros((64,2))
            # Asigna «1» a «weights[-1, 0]».
            weights[-1,0]=1
            # Llama a «np.savez» con «Path(folder) / 'static_candidate.npz', route='static', schema_version=1,
            # model_type='ridge', mean=np.zeros(63), std=np.ones(63), classes=['d', 'm'], weights=weights».
            np.savez(Path(folder)/'static_candidate.npz',route='static',schema_version=1,
                     # Pasa el argumento weights = «weights» a «np.savez». Llamadas de esta línea →
                     # np.zeros(63), np.ones(63).
                     model_type='ridge',mean=np.zeros(63),std=np.ones(63),classes=['d','m'],weights=weights)
            # Llama a «Engine» con «models ← Path(folder)». Asigna el resultado a «e».
            e=Engine(Path(folder))
            # Llama a «sample» con «right=True». Asigna el resultado a «frame».
            frame=sample(right=True)
            # Asigna «0.2» a «frame[1][1, 0, 0]».
            frame[1][1,0,0]=.2
            # ControlTests.test_static_d_shortcut.step — Avanza la simulación con una entrada controlada y
            # recoge su efecto.
            # Parámetro t → interviene en «def step(t):return e.step(frame,t,screen,DEFAULTS,'home')».
            # Llamadas directas según la ruta que se tome → e.step.
            # Retornos explícitos → e.step(frame, t, screen, DEFAULTS, 'home').
            def step(t):return e.step(frame,t,screen,DEFAULTS,'home')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «step(0)[0]['letter'], 'd'».
            self.assertEqual(step(0)[0]['letter'],'d')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «step(0.46)[1], [('command', 'mode:multimedia')]».
            self.assertEqual(step(.46)[1],[('command','mode:multimedia')])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «step(0.95)[1], []».
            self.assertEqual(step(.95)[1],[])
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con «e.lsc».
            self.assertIsNone(e.lsc)
            # Llama a «self.assertNotIn» con «'s', Shortcut.commands».
            self.assertNotIn('s',Shortcut.commands)

    # ControlTests.test_media — Comprueba el siguiente comportamiento. Gestos de medios.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Media, detection, self.assertEqual, m.update,
    # self.assertTrue, hand, m.navigation.
    # Al terminar normalmente devuelve None.
    def test_media(self):
        # Llama a «Media» sin pasar argumentos. Asigna el resultado a «m».
        m=Media()
        # Importa detection desde tests.test_mouse_diagnostics.
        from tests.test_mouse_diagnostics import detection
        # Lee de «detection(None, 'palm')[1]» la selección «0». Asigna el resultado a «h».
        h=detection(None,'palm')[1][0]
        # Resta «0.24» y actualiza «h[:, 0]».
        h[:,0]-=.24
        # Lee de «h» la selección «20». Asigna el resultado a «h[4]».
        h[4]=h[20]
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «m.update(None, h, size, 0.5, 5), []».
        self.assertEqual(m.update(None,h,size,.50,5),[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «m.update(None, h, size, 0.7, 5), [('submode', 'arrows')]».
        self.assertEqual(m.update(None,h,size,.7,5),[('submode','arrows')])
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «m.arrows».
        self.assertTrue(m.arrows)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «m.update(None, h, size, 1, 5), []».
        self.assertEqual(m.update(None,h,size,1,5),[])
        # Llama a «hand» sin pasar argumentos. Asigna el resultado a «h».
        h=hand()
        # Asigna «0.5» a «h[:, 0]».
        h[:,0]=.5
        # Llama a «m.update» con «None, h, size, 1.1, 5».
        m.update(None,h,size,1.1,5)
        # Llama a «m.navigation» con «h, None, 'palm', None, False, 1.1».
        m.navigation(h,None,'palm',None,False,1.1)
        # Llama a «m.navigation» con «h, None, 'palm', None, False, 1.3».
        m.navigation(h,None,'palm',None,False,1.3)
        # Asigna «0.78» a «h[:, 0]».
        h[:,0]=.78
        # Llama a «m.navigation» con «h, None, 'palm', None, False, 1.4».
        m.navigation(h,None,'palm',None,False,1.4)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «m.navigation(h, None, 'palm', None, False, 1.…, [('navigate', 'arrow_right')]».
        self.assertEqual(m.navigation(h,None,'palm',None,False,1.6),[('navigate','arrow_right')])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «m.navigation(h, None, 'palm', None, False, 1.…, []».
        self.assertEqual(m.navigation(h,None,'palm',None,False,1.9),[])

    # ControlTests.test_lsc_excludes_control_hand — Comprueba el siguiente comportamiento. Exclusión de la
    # mano de control al deletrear.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Engine, Fake, engine.step, sample, self.assertEqual, dict.
    # Al terminar normalmente devuelve None.
    def test_lsc_excludes_control_hand(self):
        # Llama a «Engine» con «models ← None». Asigna el resultado a «engine».
        engine=Engine(None)
        # ControlTests.test_lsc_excludes_control_hand.Fake — Define el objeto de prueba Fake.
        # Métodos definidos aquí → update, reset.
        class Fake:
            # Asigna «'t'» a «static_label».
            static_label='t'
            # ControlTests.test_lsc_excludes_control_hand.Fake.update — Sustituye la respuesta del modelo para
            # poder probar la decisión del motor.
            # Parámetro x → interviene en «self.mask=x[3].tolist()».
            # Parámetro t → se acepta para mantener la firma de la llamada.
            # Puede modificar self.mask.
            # Llamadas directas según la ruta que se tome → x[3].tolist.
            # Retornos explícitos → 't'.
            def update(self,x,t):
                # Convierte el arreglo a estructuras nativas de Python mediante «x[3].tolist». Asigna el
                # resultado a «self.mask».
                self.mask=x[3].tolist()
                # Entrega «'t'» al código que llamó a la función.
                return 't'
            # ControlTests.test_lsc_excludes_control_hand.Fake.reset — Reinicia el objeto simulado.
            # Sin argumentos explícitos además de la instancia.
            # Al terminar normalmente devuelve None.
            def reset(self):pass
        # Llama a «Fake» sin pasar argumentos. Asigna el resultado a «engine.lsc».
        engine.lsc=Fake()
        # Llama a «engine.step» con «sample(right=True), 0, screen, DEFAULTS, 'lsc'».
        engine.step(sample(right=True),0,screen,DEFAULTS,'lsc')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «engine.lsc.mask, [True, False]».
        self.assertEqual(engine.lsc.mask,[True,False])
        # Llama a «engine.step» con «sample(right=True), 0.1, screen, dict(DEFAULTS, dominant='left'), 'lsc'».
        engine.step(sample(right=True),.1,screen,dict(DEFAULTS,dominant='left'),'lsc')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «engine.lsc.mask, [False, True]».
        self.assertEqual(engine.lsc.mask,[False,True])

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # Aplica «@patch('app.bridge.edge',return_value=False)» a la declaración siguiente.
    @patch('app.bridge.edge',return_value=False)
    # Aplica «@patch('app.bridge.Levels')» a la declaración siguiente.
    @patch('app.bridge.Levels')
    # ControlTests.test_overlays — Comprueba el siguiente comportamiento. Ventanas auxiliares.
    # Parámetro levels → se acepta para mantener la firma de la llamada.
    # Parámetro edge → interviene en «edge.return_value=True».
    # Parámetro hotkeys → registro de atajos.
    # Llamadas directas según la ruta que se tome → patch, Session, s.select, s.tick, self.assertEqual,
    # self.assertFalse, s.hotkeys.close, s.voice.close.
    # Al terminar normalmente devuelve None.
    def test_overlays(self,levels,edge,hotkeys):
        # Asigna «True» a «hotkeys.return_value.can_hide».
        hotkeys.return_value.can_hide=True
        # Usa «[]». Asigna el resultado a «changes».
        changes=[]
        # Llama a «Session» con «deliver ← lambda target, data: changes.append((target, …». Asigna el
        # resultado a «s».
        s=Session(lambda target,data:changes.append((target,data)))
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «s.select» con «'multimedia'».
            s.select('multimedia')
            # Asigna «True» a «s.hidden».
            s.hidden=True
            # Asigna «4» a «s.until».
            s.until=4
            # Llama a «s.tick» con «1».
            s.tick(1)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.last_windows, {'volume', 'brightness', 'navigation', 'keybo…».
            self.assertEqual(s.last_windows,{'volume','brightness','navigation','keyboard'})
            # Llama a «s.tick» con «6».
            s.tick(6)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.last_windows, {'navigation', 'keyboard'}».
            self.assertEqual(s.last_windows,{'navigation','keyboard'})
            # Asigna «True» a «edge.return_value».
            edge.return_value=True
            # Llama a «s.tick» con «7».
            s.tick(7)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.last_windows, {'volume', 'brightness', 'navigation', 'keybo…».
            self.assertEqual(s.last_windows,{'volume','brightness','navigation','keyboard'})
            # Llama a «s.select» con «'keyboard'».
            s.select('keyboard')
            # Llama a «s.tick» con «8».
            s.tick(8)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.last_windows, {'keyboard'}».
            self.assertEqual(s.last_windows,{'keyboard'})
            # Llama a «s.select» con «'lsc'».
            s.select('lsc')
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.hidden».
            self.assertFalse(s.hidden)
            # Exige que la condición sea falsa mediante «self.assertFalse» con «s.typing».
            self.assertFalse(s.typing)
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Llama a «s.hotkeys.close» sin pasar argumentos.
            s.hotkeys.close()
            # Llama a «s.voice.close» sin pasar argumentos.
            s.voice.close()
