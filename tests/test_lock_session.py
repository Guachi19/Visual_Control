# Documentación original de test_lock_session.py.
"""Simulación de Win + L sin capturar imágenes ni enviar entradas al equipo."""
# Carga asyncio para usarlo en este ámbito.
import asyncio
# Carga ctypes como c para usarlo en este ámbito.
import ctypes as c
# Importa TestCase desde unittest.
from unittest import TestCase
# Importa AsyncMock, Mock, patch desde unittest.mock.
from unittest.mock import AsyncMock, Mock, patch

# Importa Session desde app.bridge.
from app.bridge import Session
# Importa DEFAULTS, normalize_settings desde app.preferences.
from app.preferences import DEFAULTS, normalize_settings
# Importa palm_center desde application.controls.
from application.controls import palm_center
# Importa lock_session como lock desde application.desktop.
from application.desktop import lock_session as lock
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots
# Importa detection desde tests.test_mouse_diagnostics.
from tests.test_mouse_diagnostics import detection


# LockTests — Agrupa los casos que comprueban lock session.
# Hereda de TestCase.
# Métodos definidos aquí → setUp, change, test_only_media_while_locked,
# test_default_releases_camera_and_resumes, test_no_media_on_other_desktop_or_disconnect,
# test_no_typing_after_unlock, test_paused_and_simulated_do_not_control_media, test_signin_only_from_desktop.
class LockTests(TestCase):
    # LockTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.out, self.s.
    # Llamadas directas según la ruta que se tome → patch, setattr, p.start, self.addCleanup, dict, Mock,
    # Session, s.select, s.engine.status.update, s.configure, s.tick.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Recorre «('GlobalHotkeys', 'Announcer', 'Levels', 'load_settings', 'desktop_state', 'edge')» y
        # asigna cada elemento a «name».
        for name in ('GlobalHotkeys', 'Announcer', 'Levels', 'load_settings', 'desktop_state', 'edge'):
            # Llama a «patch» con «'app.bridge.' + name». Asigna el resultado a «p».
            p = patch('app.bridge.' + name)
            # Llama a «setattr» con «self, name, p.start()».
            setattr(self, name, p.start())
            # Llama a «self.addCleanup» con «p.stop».
            self.addCleanup(p.stop)
        # Asigna «'desktop'» a «self.desktop_state.return_value».
        self.desktop_state.return_value = 'desktop'
        # Crea un diccionario con «DEFAULTS, lock_media=True». Asigna el resultado a
        # «self.load_settings.return_value».
        self.load_settings.return_value = dict(DEFAULTS, lock_media=True)
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «self.out».
        self.out = Mock()
        # Llama a «Session» con «deliver ← self.out». Asigna el resultado a «s» y «self.s».
        s = self.s = Session(self.out)
        # Llama a «s.select» con «'multimedia'».
        s.select('multimedia')
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «s.levels.errors».
        s.levels.errors = {}
        # Actualiza los campos de «s.engine.status» con «camera='on'». Llamadas de esta línea →
        # s.engine.status.update(camera='on').
        s.engine.status.update(camera='on')
        # Llama a «Mock» con «return_value=True». Asigna el resultado a «s.engine.start».
        s.engine.start = Mock(return_value=True)
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «s.engine.stop».
        s.engine.stop = Mock()
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «s.player.send».
        s.player.send = Mock()
        # Asigna «True» a «s.monitor».
        s.monitor = True
        # Llama a «s.configure» sin pasar argumentos.
        s.configure()
        # Llama a «s.tick» con «1».
        s.tick(1)

    # LockTests.change — Registra o aplica un cambio de nivel en el dispositivo simulado.
    # Parámetro access → interviene en «self.desktop_state.return_value = access».
    # Llamadas directas según la ruta que se tome → self.s.tick.
    # Al terminar normalmente devuelve None.
    def change(self, access):
        # Asigna a «self.desktop_state.return_value» la referencia actual de «access».
        self.desktop_state.return_value = access
        # Llama a «self.s.tick» con «2».
        self.s.tick(2)

    # LockTests.test_only_media_while_locked — Comprueba el siguiente comportamiento. Exclusividad de
    # multimedia en bloqueo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.change, self.assertTrue, self.assertFalse,
    # self.out.assert_called_with, s.engine.stop.assert_not_called, patch, patch.object, s.dispatch,
    # key.assert_not_called, nav.assert_not_called, self.assertEqual, s.player.send.assert_not_called,
    # s.levels.change.assert_not_called, s.levels.change.assert_called_once_with, allowed,
    # s.player.send.assert_called_once.
    # Al terminar normalmente devuelve None.
    def test_only_media_while_locked(self):
        # Asigna a «s» la referencia actual de «self.s».
        s = self.s
        # Llama a «self.change» con «access ← 'locked'».
        self.change('locked')
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «s.lock_active».
        self.assertTrue(s.lock_active)
        # Exige que la condición sea falsa mediante «self.assertFalse» con «s.engine.settings['preview']».
        self.assertFalse(s.engine.settings['preview'])
        # Llama a «self.out.assert_called_with» con «'windows', []».
        self.out.assert_called_with('windows', [])
        # Llama a «s.engine.stop.assert_not_called» sin pasar argumentos.
        s.engine.stop.assert_not_called()
        # Usa «patch('app.bridge.send_key')» durante el bloque y ejecuta su salida incluso si hay un error.
        # Llamadas de esta línea → patch.object(s, 'navigate').
        with patch('app.bridge.send_key') as key, patch.object(s, 'navigate') as nav:
            # Recorre «('mode:keyboard', ('command', 'toggle_window'), ('transport', 'play'), ('navigate',
            # 'ta…» y asigna cada elemento a «evt».
            for evt in ('mode:keyboard', ('command', 'toggle_window'), ('transport', 'play'),
                        # Continúa la expresión de LockTests.test_only_media_while_locked con
                        # «('navigate','tab_left'), ('text','x'), {'op':'mode','v':'mouse'},».
                        ('navigate','tab_left'), ('text','x'), {'op':'mode','v':'mouse'},
                        # Continúa la expresión de LockTests.test_only_media_while_locked con
                        # «('adjust','volume',10), ('locked_track','next',s.epoch-1)):».
                        ('adjust','volume',10), ('locked_track','next',s.epoch-1)):
                # Llama a «s.dispatch» con «evt».
                s.dispatch(evt)
            # Llama a «key.assert_not_called» sin pasar argumentos.
            key.assert_not_called()
            # Llama a «nav.assert_not_called» sin pasar argumentos.
            nav.assert_not_called()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «s.mode,
        # 'multimedia'».
        self.assertEqual(s.mode,'multimedia')
        # Exige que la condición sea falsa mediante «self.assertFalse» con «s.hidden».
        self.assertFalse(s.hidden)
        # Llama a «s.player.send.assert_not_called» sin pasar argumentos.
        s.player.send.assert_not_called()
        # Llama a «s.levels.change.assert_not_called» sin pasar argumentos.
        s.levels.change.assert_not_called()
        # Llama a «s.dispatch» con «('locked_level', 'volume', 5, s.epoch)».
        s.dispatch(('locked_level','volume',5,s.epoch))
        # Llama a «s.levels.change.assert_called_once_with» con «'volume', 5, relative=True».
        s.levels.change.assert_called_once_with('volume',5,relative=True)
        # Usa «('locked_track', 'next', s.epoch)». Asigna el resultado a «prev».
        prev = ('locked_track','next',s.epoch)
        # Llama a «s.dispatch» con «prev».
        s.dispatch(prev)
        # Lee de «s.player.send.call_args.args» la selección «1». Asigna el resultado a «allowed».
        allowed = s.player.send.call_args.args[1]
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «allowed()».
        self.assertTrue(allowed())
        # Llama a «self.change» con «access ← 'desktop'».
        self.change('desktop')
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «s.engine.settings['preview']».
        self.assertTrue(s.engine.settings['preview'])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «allowed()».
        self.assertFalse(allowed())
        # Llama a «s.dispatch» con «prev».
        s.dispatch(prev)
        # Llama a «self.change» con «access ← 'locked'».
        self.change('locked')
        # Llama a «s.dispatch» con «prev».
        s.dispatch(prev)
        # Llama a «s.player.send.assert_called_once» sin pasar argumentos.
        s.player.send.assert_called_once()

    # LockTests.test_default_releases_camera_and_resumes — Comprueba el siguiente comportamiento. Liberación y
    # recuperación de cámara.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertFalse, normalize_settings, self.change,
    # s.engine.stop.assert_called_once, s.engine.status.update, s.engine.start.assert_not_called, s.tick,
    # s.engine.start.assert_called_once_with.
    # Al terminar normalmente devuelve None.
    def test_default_releases_camera_and_resumes(self):
        # Exige que la condición sea falsa mediante «self.assertFalse» con «normalize_settings({'lock_media':
        # 'yes'})['lo…».
        self.assertFalse(normalize_settings({'lock_media': 'yes'})['lock_media'])
        # Asigna a «s» la referencia actual de «self.s».
        s = self.s
        # Asigna «False» a «s.settings['lock_media']».
        s.settings['lock_media'] = False
        # Llama a «self.change» con «access ← 'locked'».
        self.change('locked')
        # Llama a «s.engine.stop.assert_called_once» sin pasar argumentos.
        s.engine.stop.assert_called_once()
        # Actualiza los campos de «s.engine.status» con «camera='stopping'». Llamadas de esta línea →
        # s.engine.status.update(camera='stopping').
        s.engine.status.update(camera='stopping')
        # Llama a «self.change» con «access ← 'desktop'».
        self.change('desktop')
        # Llama a «s.engine.start.assert_not_called» sin pasar argumentos.
        s.engine.start.assert_not_called()
        # Actualiza los campos de «s.engine.status» con «camera='off'». Llamadas de esta línea →
        # s.engine.status.update(camera='off').
        s.engine.status.update(camera='off')
        # Llama a «s.tick» con «4».
        s.tick(4)
        # Llama a «s.engine.start.assert_called_once_with» sin pasar argumentos.
        s.engine.start.assert_called_once_with()

    # LockTests.test_no_media_on_other_desktop_or_disconnect — Comprueba el siguiente comportamiento.
    # Inactividad al desconectar la sesión.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.change, self.assertFalse, self.assertTrue,
    # self.s.engine.stop.assert_called_once.
    # Al terminar normalmente devuelve None.
    def test_no_media_on_other_desktop_or_disconnect(self):
        # Llama a «self.change» con «access ← 'protected'».
        self.change('protected')
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.s.lock_active».
        self.assertFalse(self.s.lock_active)
        # Llama a «self.change» con «access ← 'locked'».
        self.change('locked')
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «self.s.lock_active».
        self.assertTrue(self.s.lock_active)
        # Llama a «self.change» con «access ← 'disconnected'».
        self.change('disconnected')
        # Exige que la condición sea falsa mediante «self.assertFalse» con «self.s.lock_active».
        self.assertFalse(self.s.lock_active)
        # Llama a «self.s.engine.stop.assert_called_once» sin pasar argumentos.
        self.s.engine.stop.assert_called_once()

    # LockTests.test_no_typing_after_unlock — Comprueba el siguiente comportamiento. Ausencia de escritura
    # residual al desbloquear.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → s.select, self.change, self.assertFalse,
    # s.engine.stop.assert_called_once, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_no_typing_after_unlock(self):
        # Asigna a «s» la referencia actual de «self.s».
        s = self.s
        # Llama a «s.select» con «'lsc'».
        s.select('lsc')
        # Asigna «True» a «s.typing».
        s.typing = True
        # Llama a «self.change» con «access ← 'locked'».
        self.change('locked')
        # Exige que la condición sea falsa mediante «self.assertFalse» con «s.lock_active».
        self.assertFalse(s.lock_active)
        # Llama a «s.engine.stop.assert_called_once» sin pasar argumentos.
        s.engine.stop.assert_called_once()
        # Llama a «self.change» con «access ← 'desktop'».
        self.change('desktop')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «s.mode,
        # 'lsc'».
        self.assertEqual(s.mode,'lsc')
        # Exige que la condición sea falsa mediante «self.assertFalse» con «s.typing».
        self.assertFalse(s.typing)

    # LockTests.test_paused_and_simulated_do_not_control_media — Comprueba el siguiente comportamiento. Pausa
    # y simulación sin acciones físicas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → setattr, self.change, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_paused_and_simulated_do_not_control_media(self):
        # Recorre «('paused', 'testing', 'cad')» y asigna cada elemento a «flag».
        for flag in ('paused','testing','cad'):
            # Llama a «setattr» con «self.s, flag, True».
            setattr(self.s,flag,True)
            # Llama a «self.change» con «access ← 'locked'».
            self.change('locked')
            # Exige que la condición sea falsa mediante «self.assertFalse» con «self.s.lock_active».
            self.assertFalse(self.s.lock_active)
            # Llama a «self.change» con «access ← 'desktop'».
            self.change('desktop')
            # Llama a «setattr» con «self.s, flag, False».
            setattr(self.s,flag,False)

    # Aplica «@patch('app.bridge.open_signin')» a la declaración siguiente.
    @patch('app.bridge.open_signin')
    # Aplica «@patch('app.bridge.sys.platform','win32')» a la declaración siguiente.
    @patch('app.bridge.sys.platform','win32')
    # LockTests.test_signin_only_from_desktop — Comprueba el siguiente comportamiento. Acceso a inicio de
    # sesión solo desde el escritorio.
    # Parámetro launch → objeto de la prueba usado en launch.assert_not_called().
    # Llamadas directas según la ruta que se tome → patch, self.s.dispatch, launch.assert_not_called,
    # launch.assert_called_once_with.
    # Al terminar normalmente devuelve None.
    def test_signin_only_from_desktop(self, launch):
        # Llama a «self.s.dispatch» con «{'op': 'signin', 'v': 'bad'}».
        self.s.dispatch({'op':'signin','v':'bad'})
        # Asigna «'locked'» a «self.desktop_state.return_value».
        self.desktop_state.return_value='locked'
        # Llama a «self.s.dispatch» con «{'op': 'signin', 'v': 'hello'}».
        self.s.dispatch({'op':'signin','v':'hello'})
        # Llama a «launch.assert_not_called» sin pasar argumentos.
        launch.assert_not_called()
        # Asigna «'desktop'» a «self.desktop_state.return_value».
        self.desktop_state.return_value='desktop'
        # Llama a «self.s.dispatch» con «{'op': 'signin', 'v': 'try_voice'}».
        self.s.dispatch({'op':'signin','v':'try_voice'})
        # Llama a «launch.assert_called_once_with» con «'try_voice'».
        launch.assert_called_once_with('try_voice')


# GestureTests — Agrupa los casos que comprueban lock session.
# Hereda de TestCase.
# Métodos definidos aquí → setUp, left, test_tracks_require_rearming, test_fist_once_after_open,
# test_each_hand_adjusts_its_own_side.
class GestureTests(TestCase):
    # GestureTests.setUp — Crea un escenario limpio para que los estados del caso anterior no afecten a este.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.g.
    # Llamadas directas según la ruta que se tome → lock.LockGestures.
    # Al terminar normalmente devuelve None.
    def setUp(self):
        # Llama a «lock.LockGestures» sin pasar argumentos. Asigna el resultado a «self.g».
        self.g = lock.LockGestures()

    # GestureTests.left — Genera la entrada sintética de la mano izquierda.
    # Parámetro x → coordenada horizontal.
    # Parámetro t → interviene en «return self.g.step(frame,t,DEFAULTS) + self.g.step(frame,t+.15,DEFAULTS)».
    # Parámetro shape por defecto 'palm' → postura observada en este fotograma.
    # Llamadas directas según la ruta que se tome → detection, hand_slots, palm_center, self.g.step.
    # Retornos explícitos → self.g.step(frame, t, DEFAULTS) + self.g.step(frame, t + 0.15, DEFAULTS).
    def left(self, x, t, shape='palm'):
        # Llama a «detection» con «left ← shape, right ← None». Asigna el resultado a «frame».
        frame = detection(shape,None)
        # Lee de «frame[1]» la selección «hand_slots()[0]». Asigna el resultado a «hand».
        hand = frame[1][hand_slots()[0]]
        # Suma o incorpora «x - palm_center(hand)[0]» y actualiza «hand[:, 0]».
        hand[:,0] += x - palm_center(hand)[0]
        # Entrega «self.g.step(frame, t, DEFAULTS) + self.g.step(frame, t + 0.15, DEFAULTS)» al código que
        # llamó a la función.
        return self.g.step(frame,t,DEFAULTS) + self.g.step(frame,t+.15,DEFAULTS)

    # GestureTests.test_tracks_require_rearming — Comprueba el siguiente comportamiento. Rearme del cambio de
    # pista.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, self.left.
    # Al terminar normalmente devuelve None.
    def test_tracks_require_rearming(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.left(0.16, 0), []».
        self.assertEqual(self.left(.16,0),[])
        # Llama a «self.left» con «x ← 0.5, t ← 0.3».
        self.left(.5,.3)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.left(0.2, 0.6), [('locked_track', 'prev')]».
        self.assertEqual(self.left(.2,.6),[('locked_track','prev')])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.left(0.8, 0.9), []».
        self.assertEqual(self.left(.8,.9),[])
        # Llama a «self.left» con «x ← 0.5, t ← 1.2».
        self.left(.5,1.2)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.left(0.8, 1.5), [('locked_track', 'next')]».
        self.assertEqual(self.left(.8,1.5),[('locked_track','next')])

    # GestureTests.test_fist_once_after_open — Comprueba el siguiente comportamiento. Una orden por puño tras
    # abrir.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, self.left.
    # Al terminar normalmente devuelve None.
    def test_fist_once_after_open(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.left(0.5, 0, 'fist'), []».
        self.assertEqual(self.left(.5,0,'fist'),[])
        # Llama a «self.left» con «x ← 0.5, t ← 0.3».
        self.left(.5,.3)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.left(0.5, 0.55, 'fist'), [('locked_track', 'play')]».
        self.assertEqual(self.left(.5,.55,'fist'),[('locked_track','play')])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.left(0.5, 0.8, 'fist'), []».
        self.assertEqual(self.left(.5,.8,'fist'),[])

    # GestureTests.test_each_hand_adjusts_its_own_side — Comprueba el siguiente comportamiento. Asignación de
    # manos a cada barra.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → lock.LockGestures, self.assertEqual, g.step, level_frame,
    # self.assertGreater.
    # Al terminar normalmente devuelve None.
    def test_each_hand_adjusts_its_own_side(self):
        # Importa level_frame desde tests.test_media_levels.
        from tests.test_media_levels import level_frame
        # Recorre «('brightness', 'volume')» y asigna cada elemento a «name».
        for name in ('brightness','volume'):
            # Llama a «lock.LockGestures» sin pasar argumentos. Asigna el resultado a «g».
            g = lock.LockGestures()
            # Recorre «(0, 0.3)» y asigna cada elemento a «t».
            for t in (0,.3):
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «g.step(level_frame(name, 0.3), t, DEFAULTS), []».
                self.assertEqual(g.step(level_frame(name,.3),t,DEFAULTS),[])
            # Llama a «g.step» con «level_frame(name, 0.75), 0.4, DEFAULTS». Asigna el resultado a «(event,)».
            event, = g.step(level_frame(name,.75),.4,DEFAULTS)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «event[:2], ('locked_level', name)».
            self.assertEqual(event[:2],('locked_level',name))
            # Llama a «self.assertGreater» con «event[2], 0».
            self.assertGreater(event[2],0)


# PlatformTests — Agrupa los casos que comprueban lock session.
# Hereda de TestCase.
# Métodos definidos aquí → test_session_checked_before_playback, test_session_info, test_native_tools.
class PlatformTests(TestCase):
    # PlatformTests.test_session_checked_before_playback — Comprueba el siguiente comportamiento. Vigencia de
    # sesión antes de reproducir.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Mock, AsyncMock, self.assertEqual, asyncio.run,
    # lock.control_player, session.try_toggle_play_pause_async.assert_awaited_once.
    # Al terminar normalmente devuelve None.
    def test_session_checked_before_playback(self):
        # Llama a «Mock» con «try_toggle_play_pause_async=AsyncMock(return_value=True)». Asigna el resultado a
        # «session».
        session = Mock(try_toggle_play_pause_async=AsyncMock(return_value=True))
        # Llama a «Mock» con «request_async=AsyncMock(return_value=Mock(get_current_ses…». Asigna el resultado
        # a «manager».
        manager = Mock(request_async=AsyncMock(return_value=Mock(get_current_session=lambda:session)))
        # Recorre «(True, False)» y asigna cada elemento a «allowed».
        for allowed in (True,False):
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «asyncio.run(lock.control_player(manager, 'pla…, allowed».
            self.assertEqual(asyncio.run(lock.control_player(manager,'play',lambda:allowed)),allowed)
        # Llama a «session.try_toggle_play_pause_async.assert_awaited_once» sin pasar argumentos.
        session.try_toggle_play_pause_async.assert_awaited_once()

    # Aplica «@patch.object(lock, '_api')» a la declaración siguiente.
    @patch.object(lock, '_api')
    # Aplica «@patch.object(lock, 'desktop_available', return_value=True)» a la declaración siguiente.
    @patch.object(lock, 'desktop_available', return_value=True)
    # Aplica «@patch.object(lock.sys,'platform','win32')» a la declaración siguiente.
    @patch.object(lock.sys,'platform','win32')
    # PlatformTests.test_session_info — Comprueba el siguiente comportamiento. Estado de sesión comunicado por
    # Windows.
    # Parámetro available → interviene en «available.return_value=False».
    # Parámetro api → interviene en «api.return_value = None,wts».
    # Llamadas directas según la ruta que se tome → patch.object, Mock, lock.SessionInfo, self.assertEqual,
    # lock.desktop_state.
    # Al terminar normalmente devuelve None.
    def test_session_info(self, available, api):
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «wts».
        wts = Mock()
        # Usa «(None, wts)». Asigna el resultado a «api.return_value».
        api.return_value = None,wts
        # Llama a «lock.SessionInfo» con «1, 0, 3, 0, 0». Asigna el resultado a «rec».
        rec = lock.SessionInfo(1,0,3,0,0)
        # PlatformTests.test_session_info.query — Sustituye la consulta al sistema por una respuesta de
        # prueba.
        # Parámetro server → se acepta para mantener la firma de la llamada.
        # Parámetro sid → se acepta para mantener la firma de la llamada.
        # Parámetro kind → variante de la operación.
        # Parámetro ptr → interviene en «c.cast(ptr,c.POINTER(c.c_void_p))[0]=c.addressof(rec)».
        # Parámetro size → tamaño de la información devuelta por el sistema.
        # Llamadas directas según la ruta que se tome → self.assertEqual, c.cast, c.POINTER, c.addressof,
        # c.sizeof.
        # Retornos explícitos → True.
        def query(server, sid, kind, ptr, size):
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «kind,
            # 25».
            self.assertEqual(kind,25)
            # Llama a «c.addressof» con «rec». Asigna el resultado a «c.cast(ptr, c.POINTER(c.c_void_p))[0]».
            c.cast(ptr,c.POINTER(c.c_void_p))[0]=c.addressof(rec)
            # Llama a «c.sizeof» con «rec». Asigna el resultado a «c.cast(size, c.POINTER(c.c_uint32))[0]».
            c.cast(size,c.POINTER(c.c_uint32))[0]=c.sizeof(rec)
            # Entrega «True» al código que llamó a la función.
            return True
        # Asigna a «wts.WTSQuerySessionInformationW.side_effect» la referencia actual de «query».
        wts.WTSQuerySessionInformationW.side_effect=query
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «lock.desktop_state(), 'locked'».
        self.assertEqual(lock.desktop_state(),'locked')
        # Asigna «1» a «rec.flags».
        rec.flags=1
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «lock.desktop_state(), 'desktop'».
        self.assertEqual(lock.desktop_state(),'desktop')
        # Asigna «False» a «available.return_value».
        available.return_value=False
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «lock.desktop_state(), 'protected'».
        self.assertEqual(lock.desktop_state(),'protected')
        # Asigna «4» a «rec.state».
        rec.state=4
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «lock.desktop_state(), 'disconnected'».
        self.assertEqual(lock.desktop_state(),'disconnected')
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «wts.WTSFreeMemory.call_count, 4».
        self.assertEqual(wts.WTSFreeMemory.call_count,4)

    # Aplica «@patch.object(lock.os,'startfile',create=True)» a la declaración siguiente.
    @patch.object(lock.os,'startfile',create=True)
    # Aplica «@patch.object(lock,'voice_access_path')» a la declaración siguiente.
    @patch.object(lock,'voice_access_path')
    # PlatformTests.test_native_tools — Comprueba el siguiente comportamiento. Herramientas nativas.
    # Parámetro path → ruta en el sistema de archivos.
    # Parámetro start → objeto de la prueba usado en start.assert_not_called().
    # Llamadas directas según la ruta que se tome → patch.object, lock.open_signin, start.assert_not_called,
    # start.assert_called_with, Mock, str.
    # Al terminar normalmente devuelve None.
    def test_native_tools(self,path,start):
        # Deja «path.return_value» sin un valor activo (None).
        path.return_value=None
        # Llama a «lock.open_signin» con «'try_voice'».
        lock.open_signin('try_voice')
        # Llama a «lock.open_signin» con «'other'».
        lock.open_signin('other')
        # Llama a «start.assert_not_called» sin pasar argumentos.
        start.assert_not_called()
        # Llama a «lock.open_signin» con «'hello'».
        lock.open_signin('hello')
        # Llama a «start.assert_called_with» con «'ms-settings:signinoptions-launchfaceenrollme…».
        start.assert_called_with('ms-settings:signinoptions-launchfaceenrollment')
        # Llama a «lock.open_signin» con «'voice'».
        lock.open_signin('voice')
        # Llama a «start.assert_called_with» con «'ms-settings:easeofaccess-speechrecognition'».
        start.assert_called_with('ms-settings:easeofaccess-speechrecognition')
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «path.return_value».
        path.return_value=Mock()
        # Llama a «lock.open_signin» con «'try_voice'».
        lock.open_signin('try_voice')
        # Llama a «start.assert_called_with» con «str(path.return_value)».
        start.assert_called_with(str(path.return_value))
