# Documentación original de test_media_levels.py.
"""Gestos de nivel con manos en coordenadas espejo y sin hardware."""
# Importa TestCase desde unittest.
from unittest import TestCase
# Importa patch desde unittest.mock.
from unittest.mock import patch

# Importa meter_position desde app.__main__.
from app.__main__ import meter_position
# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine, palm_center desde application.controls.
from application.controls import Engine, palm_center
# Importa LockGestures desde application.desktop.lock_session.
from application.desktop.lock_session import LockGestures
# Importa Levels desde application.desktop.system_io.
from application.desktop.system_io import Levels
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots
# Importa detection desde tests.test_mouse_diagnostics.
from tests.test_mouse_diagnostics import detection


# level_frame — Prepara una muestra de apertura de dedos para las barras.
# Parámetro side → lado elegido para la operación.
# Parámetro gap → distancia entre los dedos.
# Parámetro other por defecto 'palm' → interviene en «frame=detection('index' if left else other,other if left
# else 'index')».
# Parámetro x por defecto None → coordenada horizontal.
# Parámetro swap por defecto False → indica si se intercambia la asignación izquierda/derecha.
# Llamadas directas según la ruta que se tome → detection, hand_slots, palm_center, arr[::-1].copy.
# Retornos explícitos → frame.
def level_frame(side, gap, other='palm', x=None, swap=False):
    # Evalúa la comparación «side == 'brightness'». Asigna el resultado a «left».
    left=side=='brightness'
    # Llama a «detection» con «left ← 'index' if left else other, right ← other if left else 'index'». Asigna
    # el resultado a «frame».
    frame=detection('index' if left else other,other if left else 'index')
    # Entra en esta rama si se cumple «x is None». Elige «0.22» si se cumple «left» y en otro caso usa «0.78».
    # Asigna el resultado a «x».
    if x is None:x=.22 if left else .78
    # Lee de «frame[1]» la selección «hand_slots()[0 if left else 1]». Asigna el resultado a «hand».
    hand=frame[1][hand_slots()[0 if left else 1]]
    # Suma o incorpora «x - palm_center(hand)[0]» y actualiza «hand[:, 0]».
    hand[:,0]+=x-palm_center(hand)[0]
    # Lee de «hand» la selección «(8, :2)». Asigna el resultado a «hand[4, :2]».
    hand[4,:2]=hand[8,:2]
    # Suma o incorpora «gap * 0.15 * (1 if left else -1)» y actualiza «hand[4, 0]».
    hand[4,0]+=gap*.15*(1 if left else -1)
    # Entra en esta rama si se cumple «swap».
    if swap:
        # Recorre «(frame[0], frame[1], frame[3])» y asigna cada elemento a «arr». Obtiene una copia de los
        # datos mediante «arr[::-1].copy». Asigna el resultado a «arr[:]».
        for arr in (frame[0],frame[1],frame[3]):arr[:]=arr[::-1].copy()
    # Entrega «frame» al código que llamó a la función.
    return frame


# MediaLevels — Define el objeto de prueba MediaLevels.
# Hereda de TestCase.
class MediaLevels(TestCase):
    # MediaLevels.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine, self.cfg, self.side.
    # Llamadas directas según la ruta que se tome → Engine, dict.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
        self.engine=Engine(None)
        # Crea un diccionario con «DEFAULTS, hidden=True». Asigna el resultado a «self.cfg».
        self.cfg=dict(DEFAULTS,hidden=True)
        # Asigna «'brightness'» a «self.side».
        self.side='brightness'

    # MediaLevels.frame — Crea una muestra de cámara con posturas controladas.
    # Parámetro t → interviene en «status,out=self.engine.step(frame,t,(1920,1080),self.cfg,'multimedia')».
    # Parámetro gap por defecto 0.5 → distancia entre los dedos.
    # Parámetro other por defecto 'palm' → interviene en
    # «frame=level_frame(self.side,gap,other,x,self.cfg['swap_hands'])».
    # Parámetro x por defecto None → coordenada horizontal.
    # Llamadas directas según la ruta que se tome → level_frame, self.engine.step, self.assertFalse.
    # Retornos explícitos → (status, out).
    def frame(self,t,gap=.5,other='palm',x=None):
        # Llama a «level_frame» con «side ← self.side, gap, other, x, swap ← self.cfg['swap_hands']». Asigna
        # el resultado a «frame».
        frame=level_frame(self.side,gap,other,x,self.cfg['swap_hands'])
        # Llama a «self.engine.step» con «frame, t, (1920, 1080), self.cfg, 'multimedia'». Asigna el resultado
        # a «(status, out)».
        status,out=self.engine.step(frame,t,(1920,1080),self.cfg,'multimedia')
        # Exige que la condición sea falsa mediante «self.assertFalse» con «[e for e in out if e[0] in
        # ('click', 'move', …».
        self.assertFalse([e for e in out if e[0] in ('click','move','down','navigate')])
        # Entrega «(status, out)» al código que llamó a la función.
        return status,out

    # MediaLevels.test_open_close_and_confirm_without_click — Comprueba el siguiente comportamiento.
    # Confirmación sin clic de escritorio.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.side, self.engine.
    # Llamadas directas según la ruta que se tome → Engine, self.assertFalse, self.frame, self.assertEqual,
    # self.assertGreater, self.assertLess.
    # Al terminar normalmente devuelve None.
    def test_open_close_and_confirm_without_click(self):
        # Recorre «('volume', 'brightness')» y asigna cada elemento a «self.side».
        for self.side in ('volume','brightness'):
            # Llama a «Engine» con «models ← None». Asigna el resultado a «self.engine».
            self.engine=Engine(None)
            # Exige que la condición sea falsa mediante «self.assertFalse» con «self.frame(0)[1]».
            self.assertFalse(self.frame(0)[1])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.frame(0.21)[1], [('overlay',)]».
            self.assertEqual(self.frame(.21)[1],[('overlay',)])
            # Exige que la condición sea falsa mediante «self.assertFalse» con «self.frame(0.32, 0.51)[1]».
            self.assertFalse(self.frame(.32,.51)[1])
            # Llama a «self.frame» con «t ← 0.42, gap ← 0.9». Asigna el resultado a «(status, out)».
            status,out=self.frame(.42,.9)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «status['side'], self.side».
            self.assertEqual(status['side'],self.side)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «out[0][:2], ('adjust', self.side)».
            self.assertEqual(out[0][:2],('adjust',self.side))
            # Llama a «self.assertGreater» con «out[0][2], 0».
            self.assertGreater(out[0][2],0)
            # Llama a «self.assertLess» con «self.frame(0.55, 0.15)[1][0][2], 0».
            self.assertLess(self.frame(.55,.15)[1][0][2],0)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.frame(0.65, 0, 'fist')[1], []».
            self.assertEqual(self.frame(.65,0,'fist')[1],[])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.frame(0.77, 0, 'fist')[1], [('level_end', True)]».
            self.assertEqual(self.frame(.77,0,'fist')[1],[('level_end',True)])
            # Exige que la condición sea falsa mediante «self.assertFalse» con «self.frame(1.2, 0.1,
            # 'fist')[1]».
            self.assertFalse(self.frame(1.2,.1,'fist')[1])
            # Exige que la condición sea falsa mediante «self.assertFalse» con «self.frame(1.5, 0.7)[1]».
            self.assertFalse(self.frame(1.5,.7)[1])

    # MediaLevels.test_mirrored_hands_and_index_mouse_profile — Comprueba el siguiente comportamiento. Espejo
    # y perfil de índice.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.cfg.update, self.frame, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_mirrored_hands_and_index_mouse_profile(self):
        # Actualiza los campos de «self.cfg» con «swap_hands=True, pointer_mode='index', dominant='left'».
        # Llamadas de esta línea → self.cfg.update(swap_hands=True, pointer_mode='index', dominant='left').
        self.cfg.update(swap_hands=True,pointer_mode='index',dominant='left')
        # Llama a «self.frame» con «t ← 0».
        self.frame(0)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.frame(0.25)[0]['side'], 'brightness'».
        self.assertEqual(self.frame(.25)[0]['side'],'brightness')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.frame(0.35, 0.8)[1][0][:2], ('adjust', 'brightness')».
        self.assertEqual(self.frame(.35,.8)[1][0][:2],('adjust','brightness'))

    # MediaLevels.test_wrong_third_and_closed_hand_do_not_adjust — Comprueba el siguiente comportamiento.
    # Rechazo de tercio incorrecto y puño.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.step, level_frame, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_wrong_third_and_closed_hand_do_not_adjust(self):
        # Recorre «(('volume', 0.25), ('brightness', 0.75), ('brightness', 0.4), ('volume', 0.62))» y asigna
        # cada elemento a «(side, x)».
        for side,x in (('volume',.25),('brightness',.75),('brightness',.4),('volume',.62)):
            # Recorre «(0, 0.25, 0.55)» y asigna cada elemento a «t».
            for t in (0,.25,.55):
                # Llama a «self.engine.step» con «level_frame(side, 0.4, x=x), t, (1920, 1080), self.cfg,
                # 'multimedia'». Asigna el resultado a «(_, events)».
                _,events=self.engine.step(level_frame(side,.4,x=x),t,(1920,1080),self.cfg,'multimedia')
                # Exige que la condición sea falsa mediante «self.assertFalse» con «[e for e in events if e[0]
                # == 'adjust']».
                self.assertFalse([e for e in events if e[0]=='adjust'])

    # MediaLevels.test_both_pinches_after_reentering_levels — Comprueba el siguiente comportamiento. Ambas
    # pinzas al volver a Niveles.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.media.select, level_frame, self.engine.step,
    # self.assertFalse, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_both_pinches_after_reentering_levels(self):
        # Recorre «('brightness', 'volume')» y asigna cada elemento a «name».
        for name in ('brightness','volume'):
            # Llama a «self.engine.media.select» con «'arrows'».
            self.engine.media.select('arrows')
            # Llama a «self.engine.media.select» con «'levels'».
            self.engine.media.select('levels')
            # Recorre «(0, 0.21, 0.33)» y asigna cada elemento a «t».
            for t in (0,.21,.33):
                # Llama a «level_frame» con «side ← 'brightness', gap ← 0.3 if t == 0 or name == 'volume' else
                # 0.7». Asigna el resultado a «sample».
                sample=level_frame('brightness',.3 if t==0 or name=='volume' else .7)
                # Lee de «level_frame('volume', 0.3 if t == 0 or name == 'brightness' else …» la selección
                # «0». Asigna el resultado a «sample[1][0]».
                sample[1][0]=level_frame('volume',.3 if t==0 or name=='brightness' else .7)[1][0]
                # Llama a «self.engine.step» con «sample, t, (1920, 1080), self.cfg, 'multimedia'». Asigna el
                # resultado a «(status, events)».
                status,events=self.engine.step(sample,t,(1920,1080),self.cfg,'multimedia')
                # Exige que la condición sea falsa mediante «self.assertFalse» con «[e for e in events if e[0]
                # in ('move', 'down'…».
                self.assertFalse([e for e in events if e[0] in ('move','down','click')])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «status['side'], name».
            self.assertEqual(status['side'],name)

    # MediaLevels.test_confirm_and_use_other_side_without_releasing_first — Comprueba el siguiente
    # comportamiento. Cambio de lado tras confirmar.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.frame, self.assertIn, level_frame, self.engine.step,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_confirm_and_use_other_side_without_releasing_first(self):
        # Recorre «[(0, 'palm'), (0.21, 'palm'), (0.33, 'palm'), (0.42, 'fist'), (0.55, 'fist')]» y asigna
        # cada elemento a «(t, shape)».
        for t,shape in [(0,'palm'),(.21,'palm'),(.33,'palm'),(.42,'fist'),(.55,'fist')]:
            # Llama a «self.frame» con «t, gap ← 0.3, other ← shape». Asigna el resultado a «(_, events)».
            _,events=self.frame(t,.3,shape)
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('level_end', True),
        # events».
        self.assertIn(('level_end',True),events)
        # Recorre «(0.7, 1.0)» y asigna cada elemento a «t».
        for t in (.7,1.0):
            # Llama a «level_frame» con «side ← 'brightness', gap ← 0.3». Asigna el resultado a «sample».
            sample=level_frame('brightness',.3)
            # Lee de «level_frame('volume', 0.4)[1]» la selección «0». Asigna el resultado a «sample[1][0]».
            sample[1][0]=level_frame('volume',.4)[1][0]
            # Llama a «self.engine.step» con «sample, t, (1920, 1080), self.cfg, 'multimedia'». Asigna el
            # resultado a «(status, _)».
            status,_=self.engine.step(sample,t,(1920,1080),self.cfg,'multimedia')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «status['side'], 'volume'».
        self.assertEqual(status['side'],'volume')

    # MediaLevels.test_lost_pose_cancels_without_click — Comprueba el siguiente comportamiento. Cancelación
    # sin clic al perder postura.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.frame, self.assertFalse, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_lost_pose_cancels_without_click(self):
        # Llama a «self.frame» con «t ← 0».
        self.frame(0)
        # Llama a «self.frame» con «t ← 0.25».
        self.frame(.25)
        # Llama a «self.frame» con «t ← 0.4, gap ← 0.85».
        self.frame(.4,.85)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.frame(0.5, x=0.5)[1]».
        self.assertFalse(self.frame(.5,x=.5)[1])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.frame(1.1, x=0.5)[1], [('level_end', False)]».
        self.assertEqual(self.frame(1.1,x=.5)[1],[('level_end',False)])

    # MediaLevels.test_fist_alone_is_not_a_level — Comprueba el siguiente comportamiento. Puño aislado sin
    # ajuste.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.step, detection, self.assertIsNone,
    # self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_fist_alone_is_not_a_level(self):
        # Recorre «(0, 0.25, 0.45)» y asigna cada elemento a «t».
        for t in (0,.25,.45):
            # Llama a «self.engine.step» con «detection('fist', 'fist'), t, (1920, 1080), self.cfg,
            # 'multimedia'». Asigna el resultado a «(status, events)».
            status,events=self.engine.step(detection('fist','fist'),t,(1920,1080),self.cfg,'multimedia')
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con «status['side']».
            self.assertIsNone(status['side'])
            # Exige que la condición sea falsa mediante «self.assertFalse» con «[e for e in events if e[0] ==
            # 'adjust']».
            self.assertFalse([e for e in events if e[0]=='adjust'])

    # MediaLevels.test_locked_confirmation_does_not_toggle_music — Comprueba el siguiente comportamiento.
    # Confirmación sin cambiar música bajo bloqueo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → LockGestures, g.step, level_frame, self.assertEqual,
    # self.assertNotIn.
    # Al terminar normalmente devuelve None.
    def test_locked_confirmation_does_not_toggle_music(self):
        # Llama a «LockGestures» sin pasar argumentos. Asigna el resultado a «g».
        g=LockGestures()
        # Recorre «(0, 0.24, 0.36)» y asigna cada elemento a «t». Llama a «g.step» con «level_frame('volume',
        # 0.4), t, self.cfg».
        for t in (0,.24,.36):g.step(level_frame('volume',.4),t,self.cfg)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «g.step(level_frame('volume', 0.9), 0.5, self.…, ('locked_level', 'volume')».
        self.assertEqual(g.step(level_frame('volume',.9),.5,self.cfg)[0][:2],('locked_level','volume'))
        # Recorre «(0.6, 0.75)» y asigna cada elemento a «t».
        for t in (.6,.75):
            # Llama a «g.step» con «level_frame('volume', 0.1, 'fist'), t, self.cfg». Asigna el resultado a
            # «result».
            result=g.step(level_frame('volume',.1,'fist'),t,self.cfg)
            # Llama a «self.assertNotIn» con «('locked_track', 'play'), result».
            self.assertNotIn(('locked_track','play'),result)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «result,
        # [('locked_end', True)]».
        self.assertEqual(result,[('locked_end',True)])

    # Aplica «@patch('application.desktop.system_io.threading.Thread')» a la declaración siguiente.
    @patch('application.desktop.system_io.threading.Thread')
    # MediaLevels.test_live_adjustment_rollback_and_commit — Comprueba el siguiente comportamiento.
    # Restauración o confirmación del nivel.
    # Parámetro _ → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, Levels, l.values.update, l.change,
    # self.assertEqual, l.pending.pop, l.finish, self.assertNotIn.
    # Al terminar normalmente devuelve None.
    def test_live_adjustment_rollback_and_commit(self,_):
        # Llama a «Levels» sin pasar argumentos. Asigna el resultado a «l».
        l=Levels()
        # Actualiza los campos de «l.values» con «volume=45, brightness=60». Llamadas de esta línea →
        # l.values.update(volume=45, brightness=60).
        l.values.update(volume=45,brightness=60)
        # Llama a «l.change» con «'volume', 10, relative=True».
        l.change('volume',10,relative=True)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «l.pending.pop('volume'), 55».
        self.assertEqual(l.pending.pop('volume'),55)
        # Llama a «l.change» con «'volume', 5, relative=True».
        l.change('volume',5,relative=True)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «l.pending['volume'], 60».
        self.assertEqual(l.pending['volume'],60)
        # Llama a «l.finish» con «False».
        l.finish(False)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «l.pending['volume'], 45».
        self.assertEqual(l.pending['volume'],45)
        # Llama a «l.change» con «'volume', -10, relative=True».
        l.change('volume',-10,relative=True)
        # Llama a «l.finish» con «True».
        l.finish(True)
        # Llama a «l.finish» con «False».
        l.finish(False)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «l.pending['volume'], 35».
        self.assertEqual(l.pending['volume'],35)
        # Llama a «self.assertNotIn» con «'brightness', l.pending».
        self.assertNotIn('brightness',l.pending)

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # Aplica «@patch('app.bridge.Announcer')» a la declaración siguiente.
    @patch('app.bridge.Announcer')
    # Aplica «@patch('app.bridge.Levels')» a la declaración siguiente.
    @patch('app.bridge.Levels')
    # Aplica «@patch('app.bridge.edge',return_value=False)» a la declaración siguiente.
    @patch('app.bridge.edge',return_value=False)
    # MediaLevels.test_overlay_stays_visible_and_click_does_not_change_level — Comprueba el siguiente
    # comportamiento. Barra visible y clic sin ajuste.
    # Parámetro edge → se acepta para mantener la firma de la llamada.
    # Parámetro levels → se acepta para mantener la firma de la llamada.
    # Parámetro _ → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, Session, s.select, s.engine.status.update, s.tick,
    # self.assertIn, s.dispatch, s.levels.change.assert_not_called, s.levels.change.assert_called_once_with,
    # s.levels.finish.assert_called_with.
    # Al terminar normalmente devuelve None.
    def test_overlay_stays_visible_and_click_does_not_change_level(self,edge,levels,*_):
        # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «s».
        s=Session(lambda *_:None)
        # Llama a «s.select» con «'multimedia'».
        s.select('multimedia')
        # Asigna «True» a «s.hidden».
        s.hidden=True
        # Asigna «0» a «s.until».
        s.until=0
        # Actualiza los campos de «s.engine.status» con «camera='on', side='volume'». Llamadas de esta línea →
        # s.engine.status.update(camera='on', side='volume').
        s.engine.status.update(camera='on',side='volume')
        # Llama a «s.tick» con «30».
        s.tick(30)
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'volume', s.last_windows».
        self.assertIn('volume',s.last_windows)
        # Llama a «s.dispatch» con «{'op': 'multimedia', 'v': {'key': 'volume', '…».
        s.dispatch({'op':'multimedia','v':{'key':'volume','value':0}})
        # Llama a «s.levels.change.assert_not_called» sin pasar argumentos.
        s.levels.change.assert_not_called()
        # Llama a «s.dispatch» con «('adjust', 'volume', 5)».
        s.dispatch(('adjust','volume',5))
        # Llama a «s.dispatch» con «('level_end', True)».
        s.dispatch(('level_end',True))
        # Llama a «s.levels.change.assert_called_once_with» con «'volume', 5, relative=True».
        s.levels.change.assert_called_once_with('volume',5,relative=True)
        # Llama a «s.levels.finish.assert_called_with» con «True».
        s.levels.finish.assert_called_with(True)

    # MediaLevels.test_meter_uses_actual_width — Comprueba el siguiente comportamiento. Ancho real del
    # medidor.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → meter_position, self.assertEqual, self.assertLessEqual.
    # Al terminar normalmente devuelve None.
    def test_meter_uses_actual_width(self):
        # Recorre «(62, 72, 90, 148, 185)» y asigna cada elemento a «width».
        for width in (62,72,90,148,185):
            # Recorre «((0, 0, 1920, 1040), (48, 0, 1536, 864), (0, 37, 1366, 768))» y asigna cada elemento a
            # «area».
            for area in ((0,0,1920,1040),(48,0,1536,864),(0,37,1366,768)):
                # Llama a «meter_position» con «role ← 'volume', area, width, height ← 380». Asigna el
                # resultado a «(x, y)».
                x,y=meter_position('volume',area,width,380)
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «x +
                # width, area[2]».
                self.assertEqual(x+width,area[2])
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «meter_position('brightness', area, width, 380), (area[0], y)».
                self.assertEqual(meter_position('brightness',area,width,380),(area[0],y))
                # Llama a «self.assertLessEqual» con «y + 380, area[3]».
                self.assertLessEqual(y+380,area[3])
