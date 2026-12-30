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


# Agrupa los casos que comprueban multimedia navigation.
class NavigationTests(unittest.TestCase):
    # Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    def setUp(self):
        self.engine=Engine(Path('models/lsc70'))
        self.engine.reset('multimedia')
        self.engine.media.arrows=True
        self.cfg=dict(DEFAULTS,hidden=True)
        self.time=0

    # Avanza la simulación con una entrada controlada y recoge su efecto.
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

    # Comprueba el siguiente comportamiento. Rearme izquierdo y pestañas con la derecha.
    def test_left_rearms_and_right_switches_tabs(self):
        self.assertEqual(self.step(lx=.1)[1],[])
        self.step()
        self.assertEqual(self.step(lx=.1)[1],[('navigate','arrow_left')])
        self.assertEqual(self.step(lx=.9)[1],[])
        self.step()
        self.assertEqual(self.step(lx=.9)[1],[('navigate','arrow_right')])
        self.step()
        self.assertEqual(self.step(rx=.9)[1],[('navigate','tab_right')])
        self.step()
        self.assertEqual(self.step(rx=.1)[1],[('navigate','tab_left')])

    # Comprueba el siguiente comportamiento. Puntero visible y desarme al perder la mano.
    def test_visible_pointer_and_hidden_lost_hand_disarms(self):
        self.cfg['hidden']=False
        for t in (0,.15,.35):
            _,events=self.engine.step(detection('palm','palm'),t,(1920,1080),self.cfg,'multimedia')
            self.assertTrue(any(e[0]=='move' for e in events))
            self.assertFalse(any(e[0]=='navigate' for e in events))
        self.cfg['hidden']=True
        self.step()
        self.step(lp=None)
        self.assertEqual(self.step(lx=.9)[1],[])
        self.step()
        self.assertEqual(self.step(lx=.9)[1],[('navigate','arrow_right')])

    # Comprueba el siguiente comportamiento. V derecha para programas con ambas dominancias.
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

    # Comprueba el siguiente comportamiento. Doble V como atajo global.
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
    # Comprueba el siguiente comportamiento. Persistencia de Flechas al ocultar.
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
        for action in ('arrow_left','tab_right','app_left'):
            session.dispatch(('navigate',action))
        self.assertEqual([c.args[0] for c in key.call_args_list],['Left','tab_right','app_left'])
        session.command('toggle_window')
        session.dispatch(('navigate','tab_right'))
        session.dispatch({'op':'multimedia','v':'arrow_right'})
        self.assertEqual([c.args[0] for c in key.call_args_list],['Left','tab_right','app_left','Right'])
        session.command('pause')
        session.dispatch(('navigate','arrow_left'))
        self.assertEqual(key.call_count,4)

    # Comprueba el siguiente comportamiento. Una combinación por salida derecha.
    def test_right_palm_alone_sends_tab_chords_once(self):
        self.assertEqual(CHORDS['tab_right'],(0x11,0x22))
        self.assertEqual(CHORDS['tab_left'],(0x11,0x21))
        self.assertEqual(CHORDS['app_right'],(0x12,0x09))
        self.assertEqual(CHORDS['app_left'],(0x10,0x12,0x09))
        for x,action in ((.85,'tab_right'),(.15,'tab_left')):
            self.step(lp=None)
            self.assertEqual(self.step(lp=None,rx=x)[1],[('navigate',action)])
            self.assertEqual(self.step(lp=None,rx=x)[1],[])

    @patch('app.bridge.GlobalHotkeys')
    @patch('app.bridge.Announcer')
    @patch('app.bridge.Levels')
    @patch('app.bridge.send_key')
    @patch('app.bridge.foreground')
    # Comprueba el siguiente comportamiento. Pestañas que comparten ventana.
    def test_tabs_share_one_window(self,fg,key,*_):
        s=Session(lambda *_:None)
        s.select('multimedia')
        s.hidden=True
        fg.return_value=(1,'ChatGPT - Chrome')
        s.navigate('tab_right')
        key.assert_called_once_with('tab_right')
        fg.return_value=(1,'YouTube - Chrome')
        s.check_navigation(s.nav_pending[1])
        self.assertEqual(s.nav_report['result'],'titulo')
        self.assertEqual(s.nav_report['after'],'YouTube - Chrome')
        s.navigate('tab_left')
        s.check_navigation(s.nav_pending[1])
        self.assertEqual(s.nav_report['result'],'sin_verificar')
        s.navigate('tab_right')
        fg.return_value=(2,'Spotify')
        s.check_navigation(s.nav_pending[1])
        self.assertEqual(s.nav_report['result'],'sin_verificar')

    # Comprueba el siguiente comportamiento. Pulsación y liberación de modificadores.
    def test_chords_press_and_release_all_keys(self):
        user=Mock()
        # Recoge las teclas que se habrían enviado al sistema.
        def inject(n,batch,size):
            self.sent.extend((x.data.key.vk,x.data.key.flags) for x in batch)
            return n
        user.SendInput.side_effect=inject
        with patch.object(ctypes,'windll',Mock(user32=user),create=True):
            for name,keys in CHORDS.items():
                self.sent=[]
                send_key(name)
                if name.startswith('tab_'):
                    self.assertEqual(self.sent,[(17,0),(keys[-1],1),(keys[-1],3),(17,2)])
                else:
                    self.assertEqual(self.sent,[(vk,0) for vk in keys]+[(vk,2) for vk in reversed(keys)])
            for arrow,vk in [('Left',37),('Right',39)]:
                self.sent=[]
                send_key(arrow)
                self.assertEqual(self.sent,[(vk,1),(vk,3)])

    # Comprueba el siguiente comportamiento. Diagnóstico del tercio y del rearme.
    def test_hand_diagnostics_show_actual_zone_and_rearm(self):
        status,_=self.step()
        self.assertTrue(status['nav_hands']['left']['armed'])
        self.assertEqual(status['nav_hands']['right']['zone'],'center')
        status,events=self.step(rx=.9)
        self.assertEqual(events,[('navigate','tab_right')])
        right=status['nav_hands']['right']
        self.assertEqual(right['pose'],'palm')
        self.assertAlmostEqual(right['point'][0],.9)
        self.assertFalse(right['armed'])
        status,_=self.step(rp=None)
        self.assertIsNone(status['nav_hands']['right']['point'])

    @patch('app.bridge.GlobalHotkeys')
    @patch('app.bridge.Announcer')
    @patch('app.bridge.Levels')
    @patch('app.bridge.send_key')
    @patch('app.bridge.foreground')
    # Comprueba el siguiente comportamiento. Cambio de ventana y rechazo de entrada.
    def test_window_change_and_injection_failure(self,fg,key,*_):
        s=Session(lambda *_:None)
        s.select('multimedia')
        s.hidden=True
        fg.return_value=(1,'Chrome')
        s.navigate('app_right')
        self.assertEqual(s.nav_report['result'],'enviado')
        fg.return_value=(2,'Bloc de notas')
        s.check_navigation(s.nav_pending[1])
        self.assertEqual(s.nav_report['result'],'cambio')
        self.assertEqual(s.nav_report['after'],'Bloc de notas')
        s.navigate('app_right')
        s.check_navigation(s.nav_pending[1])
        self.assertEqual(s.nav_report['result'],'sin_cambio')
        key.side_effect=OSError('rechazado')
        s.navigate('tab_left')
        self.assertEqual(s.nav_report['result'],'rechazado')
        self.assertEqual(s.nav_total,3)
        self.assertIsNone(s.nav_pending)

    # Comprueba el siguiente comportamiento. Liberación tras envío parcial.
    def test_partial_chord_releases_every_key(self):
        user=Mock()
        user.SendInput.side_effect=[2,1,3]
        with patch.object(ctypes,'windll',Mock(user32=user),create=True):
            with self.assertRaises(OSError):send_key('app_left')
        batch=user.SendInput.call_args.args[1]
        self.assertEqual([(e.data.key.vk,e.data.key.flags) for e in batch],[(9,2),(18,2),(16,2)])
