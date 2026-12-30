"""Recorridos de escritorio sin cámara, foco ni entradas de Windows reales."""
from datetime import timedelta
from types import SimpleNamespace
from unittest import TestCase, IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, Mock, patch

from app.bridge import Session
from app.preferences import DEFAULTS
from application.controls import Engine, palm_center
from application.desktop.lock_session import control_player
from application.live_gestures import hand_slots
from tests.test_mouse_diagnostics import detection


# Crea una muestra de cámara con posturas controladas.
def frame(lp='palm',rp='palm',lx=.5,rx=.5,pinch=False):
    sample=detection(lp,rp)
    for slot,x in zip(hand_slots(),(lx,rx)):
        if sample[3][slot]:
            hand=sample[1][slot]
            hand[:,0]+=x-palm_center(hand)[0]
    if pinch:
        hand=sample[1][hand_slots()[1]]
        hand[4]=hand[20]
    return sample


# Agrupa los casos que comprueban shared desktop.
class DesktopTests(TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        self.engine=Engine(None)
        self.cfg=dict(DEFAULTS,hidden=True)
        self.mode='multimedia'
        self.now=0

    # Avanza la simulación con una entrada controlada y recoge su efecto.
    def step(self,dt=.21,**opts):
        events=self.engine.step(frame(**opts),self.now,(1920,1080),self.cfg,self.mode)[1]
        self.now+=dt
        return events

    # Simula mantener el contacto durante varios fotogramas.
    def hold(self,**opts):
        return self.step(**opts)+self.step(**opts)

    # Comprueba el siguiente comportamiento. Un cambio por contacto con pérdida breve.
    def test_one_switch_per_contact_even_with_short_dropout(self):
        self.mode='mouse'
        self.assertEqual(self.hold(pinch=True),[('enter_media',)])
        self.mode='multimedia'
        self.assertEqual(self.hold(pinch=True),[])
        self.step(.05,rp=None)
        self.assertEqual(self.hold(pinch=True),[])
        for sub in ('arrows','player','levels'):
            self.step()
            self.assertEqual(self.hold(pinch=True),[('submode',sub)])
            self.assertEqual(self.hold(pinch=True),[])
        self.assertEqual(self.step()[0][0],'move')

    # Comprueba el siguiente comportamiento. V y puño sin cambio accidental.
    def test_v_and_fist_cannot_trigger_the_switch(self):
        self.engine.media.select('arrows')
        for shape in ('v','fist'):
            self.assertEqual(self.hold(lp=None,rp=shape,pinch=True),[])
            self.assertEqual(self.engine.media.sub,'arrows')
        self.assertEqual(self.hold(rp='v',pinch=True),[])
        self.assertEqual(self.hold(rp='v',pinch=True,lx=.85),[('navigate','app_right')])

    # Comprueba el siguiente comportamiento. Liberación única al entrar a Flechas.
    def test_drag_ends_once_when_entering_hidden_arrows(self):
        self.engine.media.select('arrows')
        self.cfg.update(hidden=False,mouse_backend='ink')
        self.hold()
        self.assertIn(('down',),self.hold(lp='fist'))
        self.cfg['hidden']=True
        self.assertEqual(self.hold(lp='fist'),[('up',)])
        self.assertEqual(self.hold(),[])
        self.cfg['hidden']=False
        self.assertEqual(self.step()[0][0],'move')

    # Comprueba el siguiente comportamiento. Teclado sin cambio de submodo al escribir.
    def test_keyboard_does_not_switch_while_typing(self):
        self.mode='keyboard'
        self.cfg['keyboard_open']=True
        self.assertTrue(all(e[0]=='move' for e in self.hold(pinch=True)))
        self.cfg['keyboard_open']=False
        self.assertEqual(self.hold(pinch=True),[('enter_media',)])

    # Comprueba el siguiente comportamiento. Reproducción sin mover el cursor.
    def test_player_tracks_seek_and_pause_without_mouse(self):
        self.engine.media.select('player')
        for args,name in [({'lx':.1},'prev'),({'lx':.8},'next'),({'rx':.1},'rewind'),({'rx':.9},'forward')]:
            self.assertEqual(self.hold(),[])
            self.assertEqual(self.hold(**args),[('transport',name)])
            self.assertEqual(self.hold(**args),[])
        self.hold()
        self.step(.05,lp='index')
        self.assertEqual(self.hold(lp='fist'),[('transport','play')])
        self.assertEqual(self.hold(lp='fist'),[])
        self.hold()
        self.assertEqual(self.hold(lp='fist',lx=.2),[])
        self.assertEqual(self.hold(lp='fist'),[])

    # Comprueba el siguiente comportamiento. Retorno al mouse con ambas dominancias.
    def test_shortcut_returns_mouse_for_either_dominant_hand(self):
        for dominant in ('left','right'):
            for sub in ('arrows','player'):
                self.mode='multimedia'
                self.engine=Engine(None)
                self.engine.media.select(sub)
                self.cfg['dominant']=dominant
                self.engine.shortcut_model=Mock()
                self.engine.shortcut_model.predict.return_value.label='M'
                poses=dict(lp='v',rp='fist') if dominant=='right' else dict(lp='fist',rp='v')
                self.assertEqual(self.step(.48,**poses)+self.step(**poses),[('command','mode:mouse')])
                self.mode='mouse'
                self.step(.30)
                self.assertEqual(self.step()[0][0],'move')

    # Comprueba el siguiente comportamiento. Restauración del submodo y teclado oculto.
    def test_hidden_session_keyboard_and_submode_restore(self):
        for name in ('GlobalHotkeys','Announcer','Levels','edge','desktop_state','load_settings'):
            p=patch('app.bridge.'+name)
            self.addCleanup(p.stop)
            mock=p.start()
            if name=='load_settings':mock.return_value=dict(DEFAULTS,keyboard_auto=False)
            if name=='desktop_state':mock.return_value='desktop'
            if name=='edge':mock.return_value=False
        with patch('app.bridge.Session.transport'),patch('application.desktop.keyboard_dock.KeyboardDock.poll'):
            s=Session(Mock())
            s.select('multimedia')
            s.engine.toggle_media('player')
            s.command('toggle_window')
            s.tick(1)
            self.assertIn('navigation',s.last_windows)
            self.assertTrue(s.keyboard.folded)
            s.dispatch(('command','mode:mouse'))
            s.tick(2)
            self.assertEqual(s.last_windows,{'keyboard'})
            self.assertEqual(s.engine.mode,'mouse')
            s.dispatch(('keyboard_click',(.5,.5),(1920,1080)))
            self.assertIsNone(s.keyboard.click)
            s.dispatch(('command','mode:multimedia'))
            s.tick(3)
            self.assertEqual(s.engine.snapshot()['sub'],'player')
            s.dispatch(('command','mode:keyboard'))
            s.tick(4)
            self.assertEqual(s.last_windows,{'keyboard'})
            self.assertTrue(s.engine.settings['keyboard_open'])
            s.dispatch({'op':'fold_keyboard'})
            s.tick(5)
            self.assertFalse(s.engine.settings['keyboard_open'])
            s.dispatch({'op':'open_keyboard'})
            s.tick(6)
            self.assertFalse(s.keyboard.folded)
            s.command('pause')
            s.tick(7)
            self.assertFalse(s.last_windows)


# Agrupa los casos que comprueban shared desktop.
class PlayerTests(IsolatedAsyncioTestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        self.browser=Mock(source_app_user_model_id='Chrome')
        self.music=Mock(source_app_user_model_id='Spotify')
        mgr=Mock()
        mgr.get_current_session.return_value=self.browser
        mgr.get_sessions.return_value=[self.browser,self.music,self.browser]
        self.manager=Mock(request_async=AsyncMock(return_value=mgr))

    # Comprueba el siguiente comportamiento. Control exclusivo del reproductor elegido.
    async def test_routes_only_to_chosen_player(self):
        self.music.try_skip_next_async=AsyncMock(return_value=True)
        self.assertEqual(await control_player(self.manager,'list',lambda:True),['Chrome','Spotify'])
        self.assertTrue(await control_player(self.manager,'next',lambda:True,'Spotify'))
        self.assertFalse(await control_player(self.manager,'next',lambda:True,'Closed'))
        self.assertFalse(await control_player(self.manager,'next',lambda:False,'Spotify'))
        self.music.try_skip_next_async.assert_awaited_once()
        self.browser.try_skip_next_async.assert_not_called()

    # Comprueba el siguiente comportamiento. Avance limitado por duración y capacidades.
    async def test_seek_respects_capability_and_duration(self):
        info=self.music.get_playback_info.return_value
        info.playback_status=5
        info.controls.is_playback_position_enabled=True
        self.music.get_timeline_properties.return_value=SimpleNamespace(
            position=timedelta(seconds=95),min_seek_time=timedelta(),start_time=timedelta(),
            max_seek_time=timedelta(seconds=100),end_time=timedelta(seconds=100))
        seek=self.music.try_change_playback_position_async=AsyncMock(return_value=True)
        for cmd,seconds in [('forward',100),('rewind',85)]:
            self.assertTrue(await control_player(self.manager,cmd,lambda:True,'Spotify'))
            seek.assert_awaited_with(seconds*10_000_000)
        info.controls.is_playback_position_enabled=False
        self.assertFalse(await control_player(self.manager,'forward',lambda:True,'Spotify'))
        self.assertEqual(seek.await_count,2)
