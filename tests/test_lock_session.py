"""Simulación de Win + L sin capturar imágenes ni enviar entradas al equipo."""
import asyncio
import ctypes as c
from unittest import TestCase
from unittest.mock import AsyncMock, Mock, patch

from app.bridge import Session
from app.preferences import DEFAULTS, normalize_settings
from application.controls import palm_center
from application.desktop import lock_session as lock
from application.live_gestures import hand_slots
from tests.test_mouse_diagnostics import detection


class LockTests(TestCase):
    def setUp(self):
        for name in ('GlobalHotkeys', 'Announcer', 'Levels', 'load_settings', 'desktop_state', 'edge'):
            p = patch('app.bridge.' + name)
            setattr(self, name, p.start())
            self.addCleanup(p.stop)
        self.desktop_state.return_value = 'desktop'
        self.load_settings.return_value = dict(DEFAULTS, lock_media=True)
        self.out = Mock()
        s = self.s = Session(self.out)
        s.select('multimedia')
        s.levels.errors = {}
        s.engine.status.update(camera='on')
        s.engine.start = Mock(return_value=True)
        s.engine.stop = Mock()
        s.player.send = Mock()
        s.monitor = True
        s.configure()
        s.tick(1)

    def change(self, access):
        self.desktop_state.return_value = access
        self.s.tick(2)

    def test_only_media_while_locked(self):
        s = self.s
        self.change('locked')
        self.assertTrue(s.lock_active)
        self.assertFalse(s.engine.settings['preview'])
        self.out.assert_called_with('windows', [])
        s.engine.stop.assert_not_called()
        with patch('app.bridge.send_key') as key, patch.object(s, 'navigate') as nav:
            for evt in ('mode:keyboard', ('command', 'toggle_window'), ('transport', 'play'),
                        ('navigate','window_left'), ('text','x'), {'op':'mode','v':'mouse'},
                        ('adjust','volume',10), ('locked_track','next',s.epoch-1)):
                s.dispatch(evt)
            key.assert_not_called()
            nav.assert_not_called()
        self.assertEqual(s.mode,'multimedia')
        self.assertFalse(s.hidden)
        s.player.send.assert_not_called()
        s.levels.change.assert_not_called()
        s.dispatch(('locked_level','volume',5,s.epoch))
        s.levels.change.assert_called_once_with('volume',5,relative=True)
        prev = ('locked_track','next',s.epoch)
        s.dispatch(prev)
        allowed = s.player.send.call_args.args[1]
        self.assertTrue(allowed())
        self.change('desktop')
        self.assertTrue(s.engine.settings['preview'])
        self.assertFalse(allowed())
        s.dispatch(prev)
        self.change('locked')
        s.dispatch(prev)
        s.player.send.assert_called_once()

    def test_default_releases_camera_and_resumes(self):
        self.assertFalse(normalize_settings({'lock_media': 'yes'})['lock_media'])
        s = self.s
        s.settings['lock_media'] = False
        self.change('locked')
        s.engine.stop.assert_called_once()
        s.engine.status.update(camera='stopping')
        self.change('desktop')
        s.engine.start.assert_not_called()
        s.engine.status.update(camera='off')
        s.tick(4)
        s.engine.start.assert_called_once_with()

    def test_no_media_on_other_desktop_or_disconnect(self):
        self.change('protected')
        self.assertFalse(self.s.lock_active)
        self.change('locked')
        self.assertTrue(self.s.lock_active)
        self.change('disconnected')
        self.assertFalse(self.s.lock_active)
        self.s.engine.stop.assert_called_once()

    def test_no_typing_after_unlock(self):
        s = self.s
        s.select('lsc')
        s.typing = True
        self.change('locked')
        self.assertFalse(s.lock_active)
        s.engine.stop.assert_called_once()
        self.change('desktop')
        self.assertEqual(s.mode,'lsc')
        self.assertFalse(s.typing)

    def test_paused_and_simulated_do_not_control_media(self):
        for flag in ('paused','testing','cad'):
            setattr(self.s,flag,True)
            self.change('locked')
            self.assertFalse(self.s.lock_active)
            self.change('desktop')
            setattr(self.s,flag,False)

    @patch('app.bridge.open_signin')
    @patch('app.bridge.sys.platform','win32')
    def test_signin_only_from_desktop(self, launch):
        self.s.dispatch({'op':'signin','v':'bad'})
        self.desktop_state.return_value='locked'
        self.s.dispatch({'op':'signin','v':'hello'})
        launch.assert_not_called()
        self.desktop_state.return_value='desktop'
        self.s.dispatch({'op':'signin','v':'try_voice'})
        launch.assert_called_once_with('try_voice')


class GestureTests(TestCase):
    def setUp(self):
        self.g = lock.LockGestures()

    def left(self, x, t, shape='palm'):
        frame = detection(shape,None)
        hand = frame[1][hand_slots()[0]]
        hand[:,0] += x - palm_center(hand)[0]
        return self.g.step(frame,t,DEFAULTS) + self.g.step(frame,t+.15,DEFAULTS)

    def test_tracks_require_rearming(self):
        self.assertEqual(self.left(.16,0),[])
        self.left(.5,.3)
        self.assertEqual(self.left(.2,.6),[('locked_track','prev')])
        self.assertEqual(self.left(.8,.9),[])
        self.left(.5,1.2)
        self.assertEqual(self.left(.8,1.5),[('locked_track','next')])

    def test_fist_once_after_open(self):
        self.assertEqual(self.left(.5,0,'fist'),[])
        self.left(.5,.3)
        self.assertEqual(self.left(.5,.55,'fist'),[('locked_track','play')])
        self.assertEqual(self.left(.5,.8,'fist'),[])

    def test_right_hand_pinches(self):
        for x, name in ((.25,'brightness'),(.75,'volume')):
            g = lock.LockGestures()
            frame = detection(None,'palm')
            hand = frame[1][hand_slots()[1]]
            hand[:,0] += x-hand[9,0]
            hand[4,:2] = hand[12,:2]
            # Con el índice demasiado cerca, no armar el ajuste.
            g.step(frame,-1,DEFAULTS)
            g.step(frame,-.6,DEFAULTS)
            self.assertIsNone(g.levels.side)
            hand[8,0] -= .04
            self.assertEqual(g.step(frame,0,DEFAULTS),[])
            self.assertEqual(g.step(frame,.3,DEFAULTS),[])
            hand[4,1] += .05
            event, = g.step(frame,.4,DEFAULTS)
            self.assertEqual(event[:2],('locked_level',name))
            self.assertGreater(event[2],0)


class PlatformTests(TestCase):
    def test_session_checked_before_playback(self):
        session = Mock(try_toggle_play_pause_async=AsyncMock(return_value=True))
        manager = Mock(request_async=AsyncMock(return_value=Mock(get_current_session=lambda:session)))
        for allowed in (True,False):
            self.assertEqual(asyncio.run(lock.control_player(manager,'play',lambda:allowed)),allowed)
        session.try_toggle_play_pause_async.assert_awaited_once()

    @patch.object(lock, '_api')
    @patch.object(lock, 'desktop_available', return_value=True)
    @patch.object(lock.sys,'platform','win32')
    def test_session_info(self, available, api):
        wts = Mock()
        api.return_value = None,wts
        rec = lock.SessionInfo(1,0,3,0,0)
        def query(server, sid, kind, ptr, size):
            self.assertEqual(kind,25)
            c.cast(ptr,c.POINTER(c.c_void_p))[0]=c.addressof(rec)
            c.cast(size,c.POINTER(c.c_uint32))[0]=c.sizeof(rec)
            return True
        wts.WTSQuerySessionInformationW.side_effect=query
        self.assertEqual(lock.desktop_state(),'locked')
        rec.flags=1
        self.assertEqual(lock.desktop_state(),'desktop')
        available.return_value=False
        self.assertEqual(lock.desktop_state(),'protected')
        rec.state=4
        self.assertEqual(lock.desktop_state(),'disconnected')
        self.assertEqual(wts.WTSFreeMemory.call_count,4)

    @patch.object(lock.os,'startfile',create=True)
    @patch.object(lock,'voice_access_path')
    def test_native_tools(self,path,start):
        path.return_value=None
        lock.open_signin('try_voice')
        lock.open_signin('other')
        start.assert_not_called()
        lock.open_signin('hello')
        start.assert_called_with('ms-settings:signinoptions-launchfaceenrollment')
        lock.open_signin('voice')
        start.assert_called_with('ms-settings:easeofaccess-speechrecognition')
        path.return_value=Mock()
        lock.open_signin('try_voice')
        start.assert_called_with(str(path.return_value))
