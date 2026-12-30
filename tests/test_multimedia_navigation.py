# Documentación original de test_multimedia_navigation.py.
"""Desplazamientos por tercios, atajos de Windows y conservación de submodo."""
# Carga ctypes para usarlo en este ámbito.
import ctypes
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa Mock, patch desde unittest.mock.
from unittest.mock import Mock, patch
# Importa Path desde pathlib.
from pathlib import Path

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine, Thirds, palm_center desde application.controls.
from application.controls import Engine, Thirds, palm_center
# Importa send_key, CHORDS desde application.desktop.system_io.
from application.desktop.system_io import send_key, CHORDS
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots
# Importa detection desde tests.test_mouse_diagnostics.
from tests.test_mouse_diagnostics import detection


# NavigationTests — Agrupa los casos que comprueban multimedia navigation.
# Hereda de unittest.TestCase.
class NavigationTests(unittest.TestCase):
    # NavigationTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a
    # este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.engine, self.cfg, self.time.
    # Llamadas directas según la ruta que se tome → Engine, Path, self.engine.reset, dict.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Llama a «Engine» con «models ← Path('models/lsc70')». Asigna el resultado a «self.engine».
        self.engine=Engine(Path('models/lsc70'))
        # Llama a «self.engine.reset» con «'multimedia'».
        self.engine.reset('multimedia')
        # Asigna «True» a «self.engine.media.arrows».
        self.engine.media.arrows=True
        # Crea un diccionario con «DEFAULTS, hidden=True». Asigna el resultado a «self.cfg».
        self.cfg=dict(DEFAULTS,hidden=True)
        # Asigna «0» a «self.time».
        self.time=0

    # NavigationTests.step — Avanza la simulación con una entrada controlada y recoge su efecto.
    # Parámetro lx por defecto 0.5 → coordenada horizontal de la mano izquierda.
    # Parámetro rx por defecto 0.5 → coordenada horizontal de la mano derecha.
    # Parámetro lp por defecto 'palm' → postura izquierda simulada.
    # Parámetro rp por defecto 'palm' → postura derecha simulada.
    # Puede modificar self.time.
    # Llamadas directas según la ruta que se tome → detection, zip, hand_slots, palm_center, self.engine.step,
    # events.extend, self.assertFalse, any.
    # Retornos explícitos → (status, events).
    def step(self,lx=.5,rx=.5,lp='palm',rp='palm'):
        # Llama a «detection» con «left ← lp, right ← rp». Asigna el resultado a «sample».
        sample=detection(lp,rp)
        # Recorre «zip(hand_slots(), [lx, rx])» y asigna cada elemento a «(slot, x)».
        for slot,x in zip(hand_slots(),[lx,rx]):
            # Entra en esta rama si se cumple «sample[3][slot]».
            if sample[3][slot]:
                # Suma o incorpora «x - palm_center(sample[1][slot])[0]» y actualiza «sample[1][slot, :, 0]».
                sample[1][slot,:,0]+=x-palm_center(sample[1][slot])[0]
        # Usa «[]». Asigna el resultado a «events».
        events=[]
        # Recorre «(0, 0.13, 0.25)» y asigna cada elemento a «dt».
        for dt in (0,.13,.25):
            # Llama a «self.engine.step» con «sample, self.time + dt, (1920, 1080), self.cfg, 'multimedia'».
            # Asigna el resultado a «(status, out)».
            status,out=self.engine.step(sample,self.time+dt,(1920,1080),self.cfg,'multimedia')
            # Agrega a «events» los elementos de «out». Llamadas de esta línea → events.extend(out).
            events.extend(out)
        # Suma o incorpora «0.4» y actualiza «self.time».
        self.time+=.4
        # Exige que la condición sea falsa mediante «self.assertFalse» con «any((e[0] in ('move', 'click',
        # 'down') for e …».
        self.assertFalse(any(e[0] in ('move','click','down') for e in events))
        # Entrega «(status, events)» al código que llamó a la función.
        return status,events

    # NavigationTests.test_left_rearms_and_right_switches_tabs — Comprueba el siguiente comportamiento. Rearme
    # izquierdo y pestañas con la derecha.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, self.step.
    # Al terminar normalmente devuelve None.
    def test_left_rearms_and_right_switches_tabs(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(lx=0.1)[1], []».
        self.assertEqual(self.step(lx=.1)[1],[])
        # Llama a «self.step» sin pasar argumentos.
        self.step()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(lx=0.1)[1], [('navigate', 'arrow_left')]».
        self.assertEqual(self.step(lx=.1)[1],[('navigate','arrow_left')])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(lx=0.9)[1], []».
        self.assertEqual(self.step(lx=.9)[1],[])
        # Llama a «self.step» sin pasar argumentos.
        self.step()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(lx=0.9)[1], [('navigate', 'arrow_right')]».
        self.assertEqual(self.step(lx=.9)[1],[('navigate','arrow_right')])
        # Llama a «self.step» sin pasar argumentos.
        self.step()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(rx=0.9)[1], [('navigate', 'tab_right')]».
        self.assertEqual(self.step(rx=.9)[1],[('navigate','tab_right')])
        # Llama a «self.step» sin pasar argumentos.
        self.step()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(rx=0.1)[1], [('navigate', 'tab_left')]».
        self.assertEqual(self.step(rx=.1)[1],[('navigate','tab_left')])

    # NavigationTests.test_visible_pointer_and_hidden_lost_hand_disarms — Comprueba el siguiente
    # comportamiento. Puntero visible y desarme al perder la mano.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.step, detection, self.assertTrue, any,
    # self.assertFalse, self.step, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_visible_pointer_and_hidden_lost_hand_disarms(self):
        # Asigna «False» a «self.cfg['hidden']».
        self.cfg['hidden']=False
        # Recorre «(0, 0.15, 0.35)» y asigna cada elemento a «t».
        for t in (0,.15,.35):
            # Llama a «self.engine.step» con «detection('palm', 'palm'), t, (1920, 1080), self.cfg,
            # 'multimedia'». Asigna el resultado a «(_, events)».
            _,events=self.engine.step(detection('palm','palm'),t,(1920,1080),self.cfg,'multimedia')
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «any((e[0] == 'move' for e
            # in events))».
            self.assertTrue(any(e[0]=='move' for e in events))
            # Exige que la condición sea falsa mediante «self.assertFalse» con «any((e[0] == 'navigate' for e
            # in events))».
            self.assertFalse(any(e[0]=='navigate' for e in events))
        # Asigna «True» a «self.cfg['hidden']».
        self.cfg['hidden']=True
        # Llama a «self.step» sin pasar argumentos.
        self.step()
        # Llama a «self.step» con «lp=None».
        self.step(lp=None)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(lx=0.9)[1], []».
        self.assertEqual(self.step(lx=.9)[1],[])
        # Llama a «self.step» sin pasar argumentos.
        self.step()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.step(lx=0.9)[1], [('navigate', 'arrow_right')]».
        self.assertEqual(self.step(lx=.9)[1],[('navigate','arrow_right')])

    # NavigationTests.test_right_v_selects_program_for_both_dominant_settings — Comprueba el siguiente
    # comportamiento. V derecha para programas con ambas dominancias.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.engine.media.reset_navigation, self.step,
    # self.assertEqual, self.assertTrue, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_right_v_selects_program_for_both_dominant_settings(self):
        # Recorre «('right', 'left')» y asigna cada elemento a «dominant».
        for dominant in ('right','left'):
            # Asigna a «self.cfg['dominant']» la referencia actual de «dominant».
            self.cfg['dominant']=dominant
            # Llama a «self.engine.media.reset_navigation» sin pasar argumentos.
            self.engine.media.reset_navigation()
            # Llama a «self.step» sin pasar argumentos.
            self.step()
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(lx=0.9, rp='v')[1], []».
            self.assertEqual(self.step(lx=.9,rp='v')[1],[])
            # Llama a «self.step» con «rp='v'».
            self.step(rp='v')
            # Llama a «self.step» con «lx=0.9, rp='v'». Asigna el resultado a «(status, events)».
            status,events=self.step(lx=.9,rp='v')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
            # [('navigate', 'app_right')]».
            self.assertEqual(events,[('navigate','app_right')])
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «status['app_chord']».
            self.assertTrue(status['app_chord'])
            # Exige que la condición sea falsa mediante «self.assertFalse» con «status['ctrl']».
            self.assertFalse(status['ctrl'])
            # Llama a «self.step» con «rp='v'».
            self.step(rp='v')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(lx=0.1, rp='v')[1], [('navigate', 'app_left')]».
            self.assertEqual(self.step(lx=.1,rp='v')[1],[('navigate','app_left')])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(lx=0.9)[1], []».
            self.assertEqual(self.step(lx=.9)[1],[])

    # NavigationTests.test_two_v_still_uses_global_shortcut — Comprueba el siguiente comportamiento. Doble V
    # como atajo global.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → detection, self.engine.step, events.extend,
    # self.assertEqual, self.assertTrue.
    # Al terminar normalmente devuelve None.
    def test_two_v_still_uses_global_shortcut(self):
        # Llama a «detection» con «left ← 'v', right ← 'v'». Asigna el resultado a «sample».
        sample=detection('v','v')
        # Usa «[]». Asigna el resultado a «events».
        events=[]
        # Recorre «(0, 0.25, 0.5, 0.75)» y asigna cada elemento a «t».
        for t in (0,.25,.5,.75):
            # Llama a «self.engine.step» con «sample, t, (1920, 1080), self.cfg, 'multimedia'». Asigna el
            # resultado a «(_, out)».
            _,out=self.engine.step(sample,t,(1920,1080),self.cfg,'multimedia')
            # Agrega a «events» los elementos de «out». Llamadas de esta línea → events.extend(out).
            events.extend(out)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
        # [('command', 'toggle_window')]».
        self.assertEqual(events,[('command','toggle_window')])
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.engine.media.arrows».
        self.assertTrue(self.engine.media.arrows)

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # Aplica «@patch('app.bridge.Announcer')» a la declaración siguiente.
    @patch('app.bridge.Announcer')
    # Aplica «@patch('app.bridge.Levels')» a la declaración siguiente.
    @patch('app.bridge.Levels')
    # Aplica «@patch('app.bridge.send_key')» a la declaración siguiente.
    @patch('app.bridge.send_key')
    # NavigationTests.test_session_keeps_arrows_on_hide_and_dispatches_real_keys — Comprueba el siguiente
    # comportamiento. Persistencia de Flechas al ocultar.
    # Parámetro key → identificador de la tecla o del campo.
    # Parámetro levels → se acepta para mantener la firma de la llamada.
    # Parámetro voice → se acepta para mantener la firma de la llamada.
    # Parámetro hotkeys → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, Session, session.select,
    # session.engine.engine.reset, session.engine.toggle_media, session.command, self.assertTrue,
    # self.assertFalse, session.dispatch, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_session_keeps_arrows_on_hide_and_dispatches_real_keys(self,key,levels,voice,hotkeys):
        # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «session».
        session=Session(lambda *_:None)
        # Llama a «session.select» con «'multimedia'».
        session.select('multimedia')
        # Llama a «session.engine.engine.reset» con «'multimedia'».
        session.engine.engine.reset('multimedia')
        # Llama a «session.engine.toggle_media» sin pasar argumentos.
        session.engine.toggle_media()
        # Asigna «False» a «session.engine.reset».
        session.engine.reset=False
        # Llama a «session.command» con «'toggle_window'».
        session.command('toggle_window')
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «session.engine.engine.media.arrows».
        self.assertTrue(session.engine.engine.media.arrows)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «session.engine.reset».
        self.assertFalse(session.engine.reset)
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «session.engine.settings['hidden']».
        self.assertTrue(session.engine.settings['hidden'])
        # Recorre «('arrow_left', 'tab_right', 'app_left')» y asigna cada elemento a «action».
        for action in ('arrow_left','tab_right','app_left'):
            # Llama a «session.dispatch» con «('navigate', action)».
            session.dispatch(('navigate',action))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «[c.args[0]
        # for c in key.call_args_list], ['Left', 'tab_right', 'app_left']».
        self.assertEqual([c.args[0] for c in key.call_args_list],['Left','tab_right','app_left'])
        # Llama a «session.command» con «'toggle_window'».
        session.command('toggle_window')
        # Llama a «session.dispatch» con «('navigate', 'tab_right')».
        session.dispatch(('navigate','tab_right'))
        # Llama a «session.dispatch» con «{'op': 'multimedia', 'v': 'arrow_right'}».
        session.dispatch({'op':'multimedia','v':'arrow_right'})
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «[c.args[0]
        # for c in key.call_args_list], ['Left', 'tab_right', 'app_left', 'Right']».
        self.assertEqual([c.args[0] for c in key.call_args_list],['Left','tab_right','app_left','Right'])
        # Llama a «session.command» con «'pause'».
        session.command('pause')
        # Llama a «session.dispatch» con «('navigate', 'arrow_left')».
        session.dispatch(('navigate','arrow_left'))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «key.call_count, 4».
        self.assertEqual(key.call_count,4)

    # NavigationTests.test_right_palm_alone_sends_tab_chords_once — Comprueba el siguiente comportamiento. Una
    # combinación por salida derecha.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, self.step.
    # Al terminar normalmente devuelve None.
    def test_right_palm_alone_sends_tab_chords_once(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «CHORDS['tab_right'], (17, 34)».
        self.assertEqual(CHORDS['tab_right'],(0x11,0x22))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «CHORDS['tab_left'], (17, 33)».
        self.assertEqual(CHORDS['tab_left'],(0x11,0x21))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «CHORDS['app_right'], (18, 9)».
        self.assertEqual(CHORDS['app_right'],(0x12,0x09))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «CHORDS['app_left'], (16, 18, 9)».
        self.assertEqual(CHORDS['app_left'],(0x10,0x12,0x09))
        # Recorre «((0.85, 'tab_right'), (0.15, 'tab_left'))» y asigna cada elemento a «(x, action)».
        for x,action in ((.85,'tab_right'),(.15,'tab_left')):
            # Llama a «self.step» con «lp=None».
            self.step(lp=None)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(lp=None, rx=x)[1], [('navigate', action)]».
            self.assertEqual(self.step(lp=None,rx=x)[1],[('navigate',action)])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «self.step(lp=None, rx=x)[1], []».
            self.assertEqual(self.step(lp=None,rx=x)[1],[])

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # Aplica «@patch('app.bridge.Announcer')» a la declaración siguiente.
    @patch('app.bridge.Announcer')
    # Aplica «@patch('app.bridge.Levels')» a la declaración siguiente.
    @patch('app.bridge.Levels')
    # Aplica «@patch('app.bridge.send_key')» a la declaración siguiente.
    @patch('app.bridge.send_key')
    # Aplica «@patch('app.bridge.foreground')» a la declaración siguiente.
    @patch('app.bridge.foreground')
    # NavigationTests.test_tabs_share_one_window — Comprueba el siguiente comportamiento. Pestañas que
    # comparten ventana.
    # Parámetro fg → color del texto.
    # Parámetro key → objeto de la prueba usado en key.assert_called_once_with('tab_right').
    # Parámetro _ → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, Session, s.select, s.navigate,
    # key.assert_called_once_with, s.check_navigation, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_tabs_share_one_window(self,fg,key,*_):
        # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «s».
        s=Session(lambda *_:None)
        # Llama a «s.select» con «'multimedia'».
        s.select('multimedia')
        # Asigna «True» a «s.hidden».
        s.hidden=True
        # Usa «(1, 'ChatGPT - Chrome')». Asigna el resultado a «fg.return_value».
        fg.return_value=(1,'ChatGPT - Chrome')
        # Llama a «s.navigate» con «'tab_right'».
        s.navigate('tab_right')
        # Llama a «key.assert_called_once_with» con «'tab_right'».
        key.assert_called_once_with('tab_right')
        # Usa «(1, 'YouTube - Chrome')». Asigna el resultado a «fg.return_value».
        fg.return_value=(1,'YouTube - Chrome')
        # Llama a «s.check_navigation» con «s.nav_pending[1]».
        s.check_navigation(s.nav_pending[1])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['result'], 'titulo'».
        self.assertEqual(s.nav_report['result'],'titulo')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['after'], 'YouTube - Chrome'».
        self.assertEqual(s.nav_report['after'],'YouTube - Chrome')
        # Llama a «s.navigate» con «'tab_left'».
        s.navigate('tab_left')
        # Llama a «s.check_navigation» con «s.nav_pending[1]».
        s.check_navigation(s.nav_pending[1])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['result'], 'sin_verificar'».
        self.assertEqual(s.nav_report['result'],'sin_verificar')
        # Llama a «s.navigate» con «'tab_right'».
        s.navigate('tab_right')
        # Usa «(2, 'Spotify')». Asigna el resultado a «fg.return_value».
        fg.return_value=(2,'Spotify')
        # Llama a «s.check_navigation» con «s.nav_pending[1]».
        s.check_navigation(s.nav_pending[1])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['result'], 'sin_verificar'».
        self.assertEqual(s.nav_report['result'],'sin_verificar')

    # NavigationTests.test_chords_press_and_release_all_keys — Comprueba el siguiente comportamiento.
    # Pulsación y liberación de modificadores.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.sent.
    # Llamadas directas según la ruta que se tome → Mock, patch.object, CHORDS.items, send_key,
    # name.startswith, self.assertEqual, reversed.
    # Al terminar normalmente devuelve None.
    def test_chords_press_and_release_all_keys(self):
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «user».
        user=Mock()
        # NavigationTests.test_chords_press_and_release_all_keys.inject — Recoge las teclas que se habrían
        # enviado al sistema.
        # Parámetro n → interviene en «return n».
        # Parámetro batch → interviene en «self.sent.extend((x.data.key.vk,x.data.key.flags) for x in batch)».
        # Parámetro size → se acepta para mantener la firma de la llamada.
        # Llamadas directas según la ruta que se tome → self.sent.extend.
        # Retornos explícitos → n.
        def inject(n,batch,size):
            # Agrega a «self.sent» los elementos de «((x.data.key.vk, x.data.key.flags) for x in b…». Llamadas
            # de esta línea → self.sent.extend(((x.data.key.vk, x.data.key.flags) for x in b…).
            self.sent.extend((x.data.key.vk,x.data.key.flags) for x in batch)
            # Entrega «n» al código que llamó a la función.
            return n
        # Asigna a «user.SendInput.side_effect» la referencia actual de «inject».
        user.SendInput.side_effect=inject
        # Usa «patch.object(ctypes, 'windll', Mock(user32=user), create=True)» durante el bloque y ejecuta su
        # salida incluso si hay un error.
        with patch.object(ctypes,'windll',Mock(user32=user),create=True):
            # Recorre «CHORDS.items()» y asigna cada elemento a «(name, keys)».
            for name,keys in CHORDS.items():
                # Usa «[]». Asigna el resultado a «self.sent».
                self.sent=[]
                # Llama a «send_key» con «value ← name».
                send_key(name)
                # Entra en esta rama si se cumple «name.startswith('tab_')».
                if name.startswith('tab_'):
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «self.sent, [(17, 0), (keys[-1], 1), (keys[-1], 3), (17, …».
                    self.assertEqual(self.sent,[(17,0),(keys[-1],1),(keys[-1],3),(17,2)])
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «self.sent, [(vk, 0) for vk in keys] + [(vk, 2) for vk in…». Llamadas de esta línea →
                    # reversed(keys).
                    self.assertEqual(self.sent,[(vk,0) for vk in keys]+[(vk,2) for vk in reversed(keys)])
            # Recorre «[('Left', 37), ('Right', 39)]» y asigna cada elemento a «(arrow, vk)».
            for arrow,vk in [('Left',37),('Right',39)]:
                # Usa «[]». Asigna el resultado a «self.sent».
                self.sent=[]
                # Llama a «send_key» con «value ← arrow».
                send_key(arrow)
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «self.sent, [(vk, 1), (vk, 3)]».
                self.assertEqual(self.sent,[(vk,1),(vk,3)])

    # NavigationTests.test_hand_diagnostics_show_actual_zone_and_rearm — Comprueba el siguiente
    # comportamiento. Diagnóstico del tercio y del rearme.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.step, self.assertTrue, self.assertEqual,
    # self.assertAlmostEqual, self.assertFalse, self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_hand_diagnostics_show_actual_zone_and_rearm(self):
        # Llama a «self.step» sin pasar argumentos. Asigna el resultado a «(status, _)».
        status,_=self.step()
        # Exige que la condición sea verdadera mediante «self.assertTrue» con
        # «status['nav_hands']['left']['armed']».
        self.assertTrue(status['nav_hands']['left']['armed'])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «status['nav_hands']['right']['zone'], 'center'».
        self.assertEqual(status['nav_hands']['right']['zone'],'center')
        # Llama a «self.step» con «rx=0.9». Asigna el resultado a «(status, events)».
        status,events=self.step(rx=.9)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «events,
        # [('navigate', 'tab_right')]».
        self.assertEqual(events,[('navigate','tab_right')])
        # Lee de «status['nav_hands']» la selección «'right'». Asigna el resultado a «right».
        right=status['nav_hands']['right']
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «right['pose'], 'palm'».
        self.assertEqual(right['pose'],'palm')
        # Comprueba igualdad numérica tolerando pequeñas diferencias mediante «self.assertAlmostEqual» con
        # «right['point'][0], 0.9».
        self.assertAlmostEqual(right['point'][0],.9)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «right['armed']».
        self.assertFalse(right['armed'])
        # Llama a «self.step» con «rp=None». Asigna el resultado a «(status, _)».
        status,_=self.step(rp=None)
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con
        # «status['nav_hands']['right']['point']».
        self.assertIsNone(status['nav_hands']['right']['point'])

    # Aplica «@patch('app.bridge.GlobalHotkeys')» a la declaración siguiente.
    @patch('app.bridge.GlobalHotkeys')
    # Aplica «@patch('app.bridge.Announcer')» a la declaración siguiente.
    @patch('app.bridge.Announcer')
    # Aplica «@patch('app.bridge.Levels')» a la declaración siguiente.
    @patch('app.bridge.Levels')
    # Aplica «@patch('app.bridge.send_key')» a la declaración siguiente.
    @patch('app.bridge.send_key')
    # Aplica «@patch('app.bridge.foreground')» a la declaración siguiente.
    @patch('app.bridge.foreground')
    # NavigationTests.test_window_change_and_injection_failure — Comprueba el siguiente comportamiento. Cambio
    # de ventana y rechazo de entrada.
    # Parámetro fg → color del texto.
    # Parámetro key → identificador de la tecla o del campo.
    # Parámetro _ → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → patch, Session, s.select, s.navigate, self.assertEqual,
    # s.check_navigation, OSError, self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_window_change_and_injection_failure(self,fg,key,*_):
        # Llama a «Session» con «deliver ← lambda *_: None». Asigna el resultado a «s».
        s=Session(lambda *_:None)
        # Llama a «s.select» con «'multimedia'».
        s.select('multimedia')
        # Asigna «True» a «s.hidden».
        s.hidden=True
        # Usa «(1, 'Chrome')». Asigna el resultado a «fg.return_value».
        fg.return_value=(1,'Chrome')
        # Llama a «s.navigate» con «'app_right'».
        s.navigate('app_right')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['result'], 'enviado'».
        self.assertEqual(s.nav_report['result'],'enviado')
        # Usa «(2, 'Bloc de notas')». Asigna el resultado a «fg.return_value».
        fg.return_value=(2,'Bloc de notas')
        # Llama a «s.check_navigation» con «s.nav_pending[1]».
        s.check_navigation(s.nav_pending[1])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['result'], 'cambio'».
        self.assertEqual(s.nav_report['result'],'cambio')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['after'], 'Bloc de notas'».
        self.assertEqual(s.nav_report['after'],'Bloc de notas')
        # Llama a «s.navigate» con «'app_right'».
        s.navigate('app_right')
        # Llama a «s.check_navigation» con «s.nav_pending[1]».
        s.check_navigation(s.nav_pending[1])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['result'], 'sin_cambio'».
        self.assertEqual(s.nav_report['result'],'sin_cambio')
        # Llama a «OSError» con «'rechazado'». Asigna el resultado a «key.side_effect».
        key.side_effect=OSError('rechazado')
        # Llama a «s.navigate» con «'tab_left'».
        s.navigate('tab_left')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.nav_report['result'], 'rechazado'».
        self.assertEqual(s.nav_report['result'],'rechazado')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «s.nav_total,
        # 3».
        self.assertEqual(s.nav_total,3)
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.nav_pending».
        self.assertIsNone(s.nav_pending)

    # NavigationTests.test_partial_chord_releases_every_key — Comprueba el siguiente comportamiento.
    # Liberación tras envío parcial.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Mock, patch.object, self.assertRaises, send_key,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_partial_chord_releases_every_key(self):
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «user».
        user=Mock()
        # Usa «[2, 1, 3]». Asigna el resultado a «user.SendInput.side_effect».
        user.SendInput.side_effect=[2,1,3]
        # Usa «patch.object(ctypes, 'windll', Mock(user32=user), create=True)» durante el bloque y ejecuta su
        # salida incluso si hay un error.
        with patch.object(ctypes,'windll',Mock(user32=user),create=True):
            # Usa «self.assertRaises(OSError)» durante el bloque y ejecuta su salida incluso si hay un error.
            # Llama a «send_key» con «value ← 'app_left'».
            with self.assertRaises(OSError):send_key('app_left')
        # Lee de «user.SendInput.call_args.args» la selección «1». Asigna el resultado a «batch».
        batch=user.SendInput.call_args.args[1]
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «[(e.data.key.vk, e.data.key.flags) for e in b…, [(9, 2), (18, 2), (16, 2)]».
        self.assertEqual([(e.data.key.vk,e.data.key.flags) for e in batch],[(9,2),(18,2),(16,2)])
