"""Gestos de nivel con manos en coordenadas espejo y sin hardware."""
from unittest import TestCase
from unittest.mock import patch

from app.__main__ import meter_position
from app.bridge import Session
from app.preferences import DEFAULTS
from application.controls import Engine, palm_center
from application.desktop.lock_session import LockGestures
from application.desktop.system_io import Levels
from application.live_gestures import hand_slots
from tests.test_mouse_diagnostics import detection


# Prepara una muestra de apertura de dedos para las barras.
def level_frame(side, gap, other='palm', x=None, swap=False):
    left=side=='brightness'
    frame=detection('index' if left else other,other if left else 'index')
    if x is None:x=.22 if left else .78
    hand=frame[1][hand_slots()[0 if left else 1]]
    hand[:,0]+=x-palm_center(hand)[0]
    hand[4,:2]=hand[8,:2]
    hand[4,0]+=gap*.15*(1 if left else -1)
    if swap:
        for arr in (frame[0],frame[1],frame[3]):arr[:]=arr[::-1].copy()
    return frame


# Define el objeto de prueba MediaLevels.
class MediaLevels(TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        self.engine=Engine(None)
        self.cfg=dict(DEFAULTS,hidden=True)
        self.side='brightness'

    # Crea una muestra de cámara con posturas controladas.
    def frame(self,t,gap=.5,other='palm',x=None):
        frame=level_frame(self.side,gap,other,x,self.cfg['swap_hands'])
        status,out=self.engine.step(frame,t,(1920,1080),self.cfg,'multimedia')
        self.assertFalse([e for e in out if e[0] in ('click','move','down','navigate')])
        return status,out

    # Comprueba el siguiente comportamiento. Confirmación sin clic de escritorio.
    def test_open_close_and_confirm_without_click(self):
        for self.side in ('volume','brightness'):
            self.engine=Engine(None)
            self.assertFalse(self.frame(0)[1])
            self.assertEqual(self.frame(.21)[1],[('overlay',)])
            self.assertFalse(self.frame(.32,.51)[1])
            status,out=self.frame(.42,.9)
            self.assertEqual(status['side'],self.side)
            self.assertEqual(out[0][:2],('adjust',self.side))
            self.assertGreater(out[0][2],0)
            self.assertLess(self.frame(.55,.15)[1][0][2],0)
            self.assertEqual(self.frame(.65,0,'fist')[1],[])
            self.assertEqual(self.frame(.77,0,'fist')[1],[('level_end',True)])
            self.assertFalse(self.frame(1.2,.1,'fist')[1])
            self.assertFalse(self.frame(1.5,.7)[1])

    # Comprueba el siguiente comportamiento. Espejo y perfil de índice.
    def test_mirrored_hands_and_index_mouse_profile(self):
        self.cfg.update(swap_hands=True,pointer_mode='index',dominant='left')
        self.frame(0)
        self.assertEqual(self.frame(.25)[0]['side'],'brightness')
        self.assertEqual(self.frame(.35,.8)[1][0][:2],('adjust','brightness'))

    # Comprueba el siguiente comportamiento. Rechazo de tercio incorrecto y puño.
    def test_wrong_third_and_closed_hand_do_not_adjust(self):
        for side,x in (('volume',.25),('brightness',.75),('brightness',.4),('volume',.62)):
            for t in (0,.25,.55):
                _,events=self.engine.step(level_frame(side,.4,x=x),t,(1920,1080),self.cfg,'multimedia')
                self.assertFalse([e for e in events if e[0]=='adjust'])

    # Comprueba el siguiente comportamiento. Ambas pinzas al volver a Niveles.
    def test_both_pinches_after_reentering_levels(self):
        for name in ('brightness','volume'):
            self.engine.media.select('arrows')
            self.engine.media.select('levels')
            for t in (0,.21,.33):
                sample=level_frame('brightness',.3 if t==0 or name=='volume' else .7)
                sample[1][0]=level_frame('volume',.3 if t==0 or name=='brightness' else .7)[1][0]
                status,events=self.engine.step(sample,t,(1920,1080),self.cfg,'multimedia')
                self.assertFalse([e for e in events if e[0] in ('move','down','click')])
            self.assertEqual(status['side'],name)

    # Comprueba el siguiente comportamiento. Cambio de lado tras confirmar.
    def test_confirm_and_use_other_side_without_releasing_first(self):
        for t,shape in [(0,'palm'),(.21,'palm'),(.33,'palm'),(.42,'fist'),(.55,'fist')]:
            _,events=self.frame(t,.3,shape)
        self.assertIn(('level_end',True),events)
        for t in (.7,1.0):
            sample=level_frame('brightness',.3)
            sample[1][0]=level_frame('volume',.4)[1][0]
            status,_=self.engine.step(sample,t,(1920,1080),self.cfg,'multimedia')
        self.assertEqual(status['side'],'volume')

    # Comprueba el siguiente comportamiento. Cancelación sin clic al perder postura.
    def test_lost_pose_cancels_without_click(self):
        self.frame(0)
        self.frame(.25)
        self.frame(.4,.85)
        self.assertFalse(self.frame(.5,x=.5)[1])
        self.assertEqual(self.frame(1.1,x=.5)[1],[('level_end',False)])

    # Comprueba el siguiente comportamiento. Puño aislado sin ajuste.
    def test_fist_alone_is_not_a_level(self):
        for t in (0,.25,.45):
            status,events=self.engine.step(detection('fist','fist'),t,(1920,1080),self.cfg,'multimedia')
            self.assertIsNone(status['side'])
            self.assertFalse([e for e in events if e[0]=='adjust'])

    # Comprueba el siguiente comportamiento. Confirmación sin cambiar música bajo bloqueo.
    def test_locked_confirmation_does_not_toggle_music(self):
        g=LockGestures()
        for t in (0,.24,.36):g.step(level_frame('volume',.4),t,self.cfg)
        self.assertEqual(g.step(level_frame('volume',.9),.5,self.cfg)[0][:2],('locked_level','volume'))
        for t in (.6,.75):
            result=g.step(level_frame('volume',.1,'fist'),t,self.cfg)
            self.assertNotIn(('locked_track','play'),result)
        self.assertEqual(result,[('locked_end',True)])

    @patch('application.desktop.system_io.threading.Thread')
    # Comprueba el siguiente comportamiento. Restauración o confirmación del nivel.
    def test_live_adjustment_rollback_and_commit(self,_):
        l=Levels()
        l.values.update(volume=45,brightness=60)
        l.change('volume',10,relative=True)
        self.assertEqual(l.pending.pop('volume'),55)
        l.change('volume',5,relative=True)
        self.assertEqual(l.pending['volume'],60)
        l.finish(False)
        self.assertEqual(l.pending['volume'],45)
        l.change('volume',-10,relative=True)
        l.finish(True)
        l.finish(False)
        self.assertEqual(l.pending['volume'],35)
        self.assertNotIn('brightness',l.pending)

    @patch('app.bridge.GlobalHotkeys')
    @patch('app.bridge.Announcer')
    @patch('app.bridge.Levels')
    @patch('app.bridge.edge',return_value=False)
    # Comprueba el siguiente comportamiento. Barra visible y clic sin ajuste.
    def test_overlay_stays_visible_and_click_does_not_change_level(self,edge,levels,*_):
        s=Session(lambda *_:None)
        s.select('multimedia')
        s.hidden=True
        s.until=0
        s.engine.status.update(camera='on',side='volume')
        s.tick(30)
        self.assertIn('volume',s.last_windows)
        s.dispatch({'op':'multimedia','v':{'key':'volume','value':0}})
        s.levels.change.assert_not_called()
        s.dispatch(('adjust','volume',5))
        s.dispatch(('level_end',True))
        s.levels.change.assert_called_once_with('volume',5,relative=True)
        s.levels.finish.assert_called_with(True)

    # Comprueba el siguiente comportamiento. Ancho real del medidor.
    def test_meter_uses_actual_width(self):
        for width in (62,72,90,148,185):
            for area in ((0,0,1920,1040),(48,0,1536,864),(0,37,1366,768)):
                x,y=meter_position('volume',area,width,380)
                self.assertEqual(x+width,area[2])
                self.assertEqual(meter_position('brightness',area,width,380),(area[0],y))
                self.assertLessEqual(y+380,area[3])
