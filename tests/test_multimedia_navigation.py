"""Desplazamientos por tercios, atajos de Windows y conservación de submodo."""
import ctypes
import unittest
from unittest.mock import Mock, patch
from pathlib import Path

from app.bridge import Session
from app.preferences import DEFAULTS
from application.controls import Engine, Thirds, palm_center
from application.desktop.system_io import send_key, CHORDS
from application.live_gestures import hand_slots
from tests.test_mouse_diagnostics import detection


class NavigationTests(unittest.TestCase):
    def setUp(self):
        self.engine=Engine(Path('models/lsc70'))
        self.engine.reset('multimedia')
        self.engine.media.arrows=True
        self.cfg=dict(DEFAULTS,hidden=True)
        self.time=0

    def step(self,lx=.5,rx=.5,lp='palm',rp='palm'):
        sample=detection(lp,rp)
        for slot,x in zip(hand_slots(),[lx,rx]):
            if sample[3][slot]:
                sample[1][slot,:,0]+=x-palm_center(sample[1][slot])[0]
        events=[]
        for dt in (0,.13,.25):
            status,out=self.engine.step(sample,self.time+dt,(1920,1080),self.cfg,'multimedia')
            events.extend(out)
        self.time+=.4
        self.assertFalse(any(e[0] in ('move','click','down') for e in events))
        return status,events

    def test_left_rearms_and_right_switches_windows(self):
        self.assertEqual(self.step(lx=.1)[1],[])
        self.step()
        self.assertEqual(self.step(lx=.1)[1],[('navigate','arrow_left')])
        self.assertEqual(self.step(lx=.9)[1],[])
        self.step()
        self.assertEqual(self.step(lx=.9)[1],[('navigate','arrow_right')])
        self.step()
        self.assertEqual(self.step(rx=.9)[1],[('navigate','window_right')])
        self.step()
        self.assertEqual(self.step(rx=.1)[1],[('navigate','window_left')])

    def test_right_window_requires_hidden_and_lost_hand_disarms(self):
        self.cfg['hidden']=False
        self.step()
        self.assertEqual(self.step(rx=.1)[1],[])
        self.assertEqual(self.step(lx=.1)[1],[('navigate','arrow_left')])
        self.step()
        self.step(lp=None)
        self.assertEqual(self.step(lx=.9)[1],[])
        self.step()
        self.assertEqual(self.step(lx=.9)[1],[('navigate','arrow_right')])

    def test_right_v_selects_program_for_both_dominant_settings(self):
        for dominant in ('right','left'):
            self.cfg['dominant']=dominant
            self.engine.media.reset_navigation()
            self.step()
            self.assertEqual(self.step(lx=.9,rp='v')[1],[])
            self.step(rp='v')
            status,events=self.step(lx=.9,rp='v')
            self.assertEqual(events,[('navigate','app_right')])
            self.assertTrue(status['app_chord'])
            self.assertFalse(status['ctrl'])
            self.step(rp='v')
            self.assertEqual(self.step(lx=.1,rp='v')[1],[('navigate','app_left')])
            self.assertEqual(self.step(lx=.9)[1],[])

    def test_two_v_still_uses_global_shortcut(self):
        sample=detection('v','v')
        events=[]
        for t in (0,.25,.5,.75):
            _,out=self.engine.step(sample,t,(1920,1080),self.cfg,'multimedia')
            events.extend(out)
        self.assertEqual(events,[('command','toggle_window')])
        self.assertTrue(self.engine.media.arrows)

    @patch('app.bridge.GlobalHotkeys')
    @patch('app.bridge.Announcer')
    @patch('app.bridge.Levels')
    @patch('app.bridge.send_key')
    def test_session_keeps_arrows_on_hide_and_dispatches_real_keys(self,key,levels,voice,hotkeys):
        session=Session(lambda *_:None)
        session.select('multimedia')
        session.engine.engine.reset('multimedia')
        session.engine.toggle_media()
        session.engine.reset=False
        session.command('toggle_window')
        self.assertTrue(session.engine.engine.media.arrows)
        self.assertFalse(session.engine.reset)
        self.assertTrue(session.engine.settings['hidden'])
        for action in ('arrow_left','window_right','app_left'):
            session.dispatch(('navigate',action))
        self.assertEqual([c.args[0] for c in key.call_args_list],['Left','window_right','app_left'])
        session.command('toggle_window')
        session.dispatch(('navigate','window_right'))
        session.dispatch({'op':'multimedia','v':'arrow_right'})
        self.assertEqual([c.args[0] for c in key.call_args_list],['Left','window_right','app_left','Right'])
        session.command('pause')
        session.dispatch(('navigate','arrow_left'))
        self.assertEqual(key.call_count,4)

    def test_chords_press_and_release_all_keys(self):
        user=Mock()
        def inject(n,batch,size):
            self.sent=[(x.data.key.vk,x.data.key.flags) for x in batch]
            return n
        user.SendInput.side_effect=inject
        with patch.object(ctypes,'windll',Mock(user32=user),create=True):
            for name,keys in CHORDS.items():
                send_key(name)
                self.assertEqual(self.sent,[(vk,0) for vk in keys]+[(vk,2) for vk in reversed(keys)])
            for arrow,vk in [('Left',37),('Right',39)]:
                send_key(arrow)
                self.assertEqual(self.sent,[(vk,1),(vk,3)])
