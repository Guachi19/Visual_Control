# Documentación original de lock_session.py.
"""Estado de la sesión y controles multimedia sin entrada de teclado o mouse."""
# Carga asyncio para usarlo en este ámbito.
import asyncio
# Carga ctypes como c para usarlo en este ámbito.
import ctypes as c
# Importa datetime, timezone desde datetime.
from datetime import datetime, timezone
# Importa lru_cache desde functools.
from functools import lru_cache
# Carga os para usarlo en este ámbito.
import os
# Importa Path desde pathlib.
from pathlib import Path
# Carga sys para usarlo en este ámbito.
import sys
# Carga threading para usarlo en este ámbito.
import threading

# Importa FistClick, Media, Thirds, pose desde application.controls.
from application.controls import FistClick, Media, Thirds, pose
# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots


# SessionInfo — Representa el inicio de la estructura que devuelve Windows sobre la sesión.
# Hereda de c.Structure.
class SessionInfo(c.Structure):
    # Prefijo de WTSINFOEXW. La unión Data se alinea a 8 bytes por LARGE_INTEGER.
    # Usa «[('level', c.c_uint32), ('padding', c.c_uint32), ('session', c.c_uint32), ('state', c.c…». Asigna
    # el resultado a «_fields_».
    _fields_ = [('level', c.c_uint32), ('padding', c.c_uint32),
                # Continúa la expresión de SessionInfo con «('session', c.c_uint32), ('state', c.c_int32),
                # ('flags', c.c_int3…».
                ('session', c.c_uint32), ('state', c.c_int32), ('flags', c.c_int32)]


# Aplica «@lru_cache(maxsize=1)» a la declaración siguiente.
@lru_cache(maxsize=1)
# _api — Prepara la comunicación con las funciones nativas de sesión.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → lru_cache, c.WinDLL, c.POINTER.
# Retornos explícitos → (user, wts).
def _api():
    # Llama a «c.WinDLL» con «'user32', use_last_error=True». Asigna el resultado a «user».
    user = c.WinDLL('user32', use_last_error=True)
    # Usa «[c.c_uint32, c.c_int, c.c_uint32]». Asigna el resultado a «user.OpenInputDesktop.argtypes».
    user.OpenInputDesktop.argtypes = [c.c_uint32, c.c_int, c.c_uint32]
    # Asigna a «user.OpenInputDesktop.restype» la referencia actual de «c.c_void_p».
    user.OpenInputDesktop.restype = c.c_void_p
    # Usa «[c.c_void_p, c.c_int, c.c_void_p, c.c_uint32, c.POINTER(c.c_uint32)]». Asigna el resultado a
    # «user.GetUserObjectInformationW.argtypes».
    user.GetUserObjectInformationW.argtypes = [c.c_void_p, c.c_int, c.c_void_p,
                                              # Continúa la expresión de _api con «c.c_uint32,
                                              # c.POINTER(c.c_uint32)]».
                                              c.c_uint32, c.POINTER(c.c_uint32)]
    # Usa «[c.c_void_p]». Asigna el resultado a «user.CloseDesktop.argtypes».
    user.CloseDesktop.argtypes = [c.c_void_p]
    # Llama a «c.WinDLL» con «'wtsapi32', use_last_error=True». Asigna el resultado a «wts».
    wts = c.WinDLL('wtsapi32', use_last_error=True)
    # Usa «[c.c_void_p, c.c_uint32, c.c_int, c.POINTER(c.c_void_p), c.POINTER(c.c_uint32)]». Asigna el
    # resultado a «wts.WTSQuerySessionInformationW.argtypes».
    wts.WTSQuerySessionInformationW.argtypes = [c.c_void_p, c.c_uint32, c.c_int,
                                                # Continúa la expresión de _api con «c.POINTER(c.c_void_p),
                                                # c.POINTER(c.c_uint32)]».
                                                c.POINTER(c.c_void_p), c.POINTER(c.c_uint32)]
    # Usa «[c.c_void_p]». Asigna el resultado a «wts.WTSFreeMemory.argtypes».
    wts.WTSFreeMemory.argtypes = [c.c_void_p]
    # Deja «wts.WTSFreeMemory.restype» sin un valor activo (None).
    wts.WTSFreeMemory.restype = None
    # Entrega «(user, wts)» al código que llamó a la función.
    return user, wts


# desktop_available — Comprueba si se puede usar el escritorio de entrada.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → _api, user.OpenInputDesktop, c.create_unicode_buffer,
# c.c_uint32, user.GetUserObjectInformationW, c.sizeof, c.byref, bool, name.value.casefold, user.CloseDesktop.
# Retornos explícitos → True o False o bool(ok and name.value.casefold() == 'default').
def desktop_available():
    # Entra en esta rama si se cumple «sys.platform != 'win32'».
    if sys.platform != 'win32':
        # Entrega «True» al código que llamó a la función.
        return True
    # Llama a «_api» sin pasar argumentos. Asigna el resultado a «(user, _)».
    user, _ = _api()
    # Llama a «user.OpenInputDesktop» con «0, False, 1». Asigna el resultado a «handle».
    handle = user.OpenInputDesktop(0, False, 1)  # DESKTOP_READOBJECTS
    # Entra en esta rama si se cumple «not handle».
    if not handle:
        # Entrega «False» al código que llamó a la función.
        return False
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Llama a «c.create_unicode_buffer» con «128». Asigna el resultado a «name».
        name = c.create_unicode_buffer(128)
        # Llama a «c.c_uint32» sin pasar argumentos. Asigna el resultado a «length».
        length = c.c_uint32()
        # Llama a «user.GetUserObjectInformationW» con «handle, 2, name, c.sizeof(name), c.byref(length)».
        # Asigna el resultado a «ok».
        ok = user.GetUserObjectInformationW(handle, 2, name, c.sizeof(name), c.byref(length))
        # Convierte el resultado en verdadero o falso mediante «bool» con «ok and name.value.casefold() ==
        # 'default'» y devuelve el resultado.
        return bool(ok and name.value.casefold() == 'default')
    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
    finally:
        # Llama a «user.CloseDesktop» con «handle».
        user.CloseDesktop(handle)


# desktop_state — Distingue el escritorio disponible del bloqueo o desconexión.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → _api, c.c_void_p, c.c_uint32, wts.WTSQuerySessionInformationW,
# c.byref, c.sizeof, SessionInfo.from_address, wts.WTSFreeMemory, desktop_available.
# Retornos explícitos → 'desktop' o 'disconnected' o 'locked' o 'protected' o 'desktop' if desktop_available()
# else 'protected'.
def desktop_state():
    # Entra en esta rama si se cumple «sys.platform != 'win32'».
    if sys.platform != 'win32':
        # Entrega «'desktop'» al código que llamó a la función.
        return 'desktop'
    # Llama a «_api» sin pasar argumentos. Asigna el resultado a «(_, wts)».
    _, wts = _api()
    # Usa «(c.c_void_p(), c.c_uint32())». Asigna el resultado a «(buf, length)».
    buf, length = c.c_void_p(), c.c_uint32()
    # Entra en esta rama si se cumple «wts.WTSQuerySessionInformationW(None, 4294967295, 25, c.byref(buf),
    # c.byref(length))».
    if wts.WTSQuerySessionInformationW(None, 0xffffffff, 25, c.byref(buf), c.byref(length)):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Entra en esta rama si se cumple «buf.value and length.value >= c.sizeof(SessionInfo)».
            if buf.value and length.value >= c.sizeof(SessionInfo):
                # Llama a «SessionInfo.from_address» con «buf.value». Asigna el resultado a «info».
                info = SessionInfo.from_address(buf.value)
                # Entra en esta rama si se cumple «info.level == 1».
                if info.level == 1:
                    # Entra en esta rama si se cumple «info.state != 0».
                    if info.state != 0:  # Sesión desconectada o cambio de usuario.
                        # Entrega «'disconnected'» al código que llamó a la función.
                        return 'disconnected'
                    # Entra en esta rama si se cumple «info.flags == 0».
                    if info.flags == 0:
                        # Entrega «'locked'» al código que llamó a la función.
                        return 'locked'
                    # Entra en esta rama si se cumple «info.flags != 1».
                    if info.flags != 1:
                        # Entrega «'protected'» al código que llamó a la función.
                        return 'protected'
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Llama a «wts.WTSFreeMemory» con «buf».
            wts.WTSFreeMemory(buf)
    # Elige «'desktop'» si se cumple «desktop_available()» y en otro caso usa «'protected'» y devuelve el
    # resultado.
    return 'desktop' if desktop_available() else 'protected'


# voice_access_path — Busca el componente de acceso por voz que instala Windows.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → c.create_unicode_buffer,
# c.WinDLL('kernel32').GetSystemDirectoryW, c.WinDLL, len, Path.
# Retornos explícitos → Path(buf.value) / 'VoiceAccess.exe'.
def voice_access_path():
    # Usar solamente el componente instalado por Windows en el directorio del sistema.
    # Llama a «c.create_unicode_buffer» con «32768». Asigna el resultado a «buf».
    buf = c.create_unicode_buffer(32768)
    # Llama a «c.WinDLL('kernel32').GetSystemDirectoryW» con «buf, len(buf)». Asigna el resultado a «n».
    n = c.WinDLL('kernel32').GetSystemDirectoryW(buf, len(buf))
    # Entra en esta rama si se cumple «0 < n < len(buf)».
    if 0 < n < len(buf):
        # Entrega «Path(buf.value) / 'VoiceAccess.exe'» al código que llamó a la función.
        return Path(buf.value) / 'VoiceAccess.exe'


# open_signin — Abre una opción del sistema para el inicio de sesión.
# Parámetro option → acción de inicio de sesión seleccionada.
# Llamadas directas según la ruta que se tome → voice_access_path, path.is_file, os.startfile, str.
# Retornos explícitos → 'Usa Ajustes de voz para comprobar si tu versión de Windows incluye Acceso por voz.' o
# 'Opción desconocida.' o 'No se pudo abrir la opción. Revisa la compatibilidad en Configuración de Windows.'
# o 'Continúa en la ventana de Windows.'.
def open_signin(option):
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Entra en esta rama si se cumple «option == 'try_voice'».
        if option == 'try_voice':
            # Llama a «voice_access_path» sin pasar argumentos. Asigna el resultado a «path».
            path = voice_access_path()
            # Entra en esta rama si se cumple «not path or not path.is_file()».
            if not path or not path.is_file():
                # Entrega «'Usa Ajustes de voz para comprobar si tu versión de Windows incluye Acceso por
                # voz.'» al código que llamó a la función.
                return 'Usa Ajustes de voz para comprobar si tu versión de Windows incluye Acceso por voz.'
            # Llama a «os.startfile» con «str(path)».
            os.startfile(str(path))
        # Si las ramas anteriores fallaron, comprueba «option == 'voice'».
        elif option == 'voice':
            # Llama a «os.startfile» con «'ms-settings:easeofaccess-speechrecognition'».
            os.startfile('ms-settings:easeofaccess-speechrecognition')
        # Si las ramas anteriores fallaron, comprueba «option == 'hello'».
        elif option == 'hello':
            # Llama a «os.startfile» con «'ms-settings:signinoptions-launchfaceenrollme…».
            os.startfile('ms-settings:signinoptions-launchfaceenrollment')
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Entrega «'Opción desconocida.'» al código que llamó a la función.
            return 'Opción desconocida.'
    # Atiende «OSError» en esta rama.
    except OSError:
        # Entrega «'No se pudo abrir la opción. Revisa la compatibilidad en Configuración de Windows.'» al
        # código que llamó a la función.
        return 'No se pudo abrir la opción. Revisa la compatibilidad en Configuración de Windows.'
    # Entrega «'Continúa en la ventana de Windows.'» al código que llamó a la función.
    return 'Continúa en la ventana de Windows.'


# LockGestures — Solo interpreta los controles multimedia permitidos durante el bloqueo.
# Métodos definidos aquí → __init__, step.
class LockGestures:
    # Documentación original de LockGestures.
    """Usa únicamente gestos multimedia. El estado se descarta al desbloquear."""
    # LockGestures.__init__ — Prepara el estado de esos gestos restringidos.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.tracks, self.play, self.levels, self.last.
    # Llamadas directas según la ruta que se tome → Thirds, FistClick, Media.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «Thirds» sin pasar argumentos. Asigna el resultado a «self.tracks».
        self.tracks = Thirds()
        # Llama a «FistClick» sin pasar argumentos. Asigna el resultado a «self.play».
        self.play = FistClick()
        # Llama a «Media» sin pasar argumentos. Asigna el resultado a «self.levels».
        self.levels = Media()
        # Asigna «''» a «self.last».
        self.last = ''

    # LockGestures.step — Procesa una muestra sin emitir teclado ni ratón al escritorio protegido.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro cfg → preferencias efectivas de la sesión.
    # Puede modificar self.play, self.tracks, self.last.
    # Llamadas directas según la ruta que se tome → hand_slots, self.levels.update, FistClick, Thirds, pose,
    # self.tracks.update, self.play.update.
    # Retornos explícitos → [('locked_level', *event[1:])] o [('locked_end', event[1])] o [] o
    # [('locked_track', 'prev' if direction == 'left' else 'next')] o [('locked_track', 'play')].
    def step(self, sample, now, cfg):
        # Asigna a «(_, points, size, valid)» la referencia actual de «sample».
        _, points, size, valid = sample
        # Llama a «hand_slots» con «swap ← cfg['swap_hands']». Asigna el resultado a «(left, right)».
        left, right = hand_slots(cfg['swap_hands'])
        # Elige «points[left]» si se cumple «valid[left]» y en otro caso usa «None». Asigna el resultado a
        # «a».
        a = points[left] if valid[left] else None
        # Elige «points[right]» si se cumple «valid[right]» y en otro caso usa «None». Asigna el resultado a
        # «b».
        b = points[right] if valid[right] else None
        # Actualiza los campos de «self.levels» con «a, b, size, now, cfg['volume_step'], allow_toggle=False».
        # Asigna el resultado a «events». Llamadas de esta línea → self.levels.update(a, b, size, now,
        # cfg['volume_step'], allow_toggle=False).
        events = self.levels.update(a, b, size, now, cfg['volume_step'], allow_toggle=False)
        # Entra en esta rama si se cumple «self.levels.busy».
        if self.levels.busy:
            # Llama a «FistClick» sin pasar argumentos. Asigna el resultado a «self.play».
            self.play = FistClick()
            # Llama a «Thirds» sin pasar argumentos. Asigna el resultado a «self.tracks».
            self.tracks = Thirds()
            # Recorre «events» y asigna cada elemento a «event».
            for event in events:
                # Entra en esta rama si se cumple «event[0] == 'adjust'».
                if event[0] == 'adjust':
                    # Elige «'Volumen'» si se cumple «event[1] == 'volume'» y en otro caso usa «'Brillo'».
                    # Asigna el resultado a «self.last».
                    self.last = 'Volumen' if event[1] == 'volume' else 'Brillo'
                    # Entrega «[('locked_level', *event[1:])]» al código que llamó a la función.
                    return [('locked_level', *event[1:])]
                # Entra en esta rama si se cumple «event[0] == 'level_end'».
                if event[0] == 'level_end':
                    # Elige «'Nivel fijado'» si se cumple «event[1]» y en otro caso usa «'Ajuste cancelado'».
                    # Asigna el resultado a «self.last».
                    self.last = 'Nivel fijado' if event[1] else 'Ajuste cancelado'
                    # Entrega «[('locked_end', event[1])]» al código que llamó a la función.
                    return [('locked_end', event[1])]
            # Entrega «[]» al código que llamó a la función.
            return []
        # Llama a «pose» con «hand ← a, size». Asigna el resultado a «shape».
        shape = pose(a, size)
        # Llama a «self.tracks.update» con «a if shape == 'palm' else None, now». Asigna el resultado a
        # «direction».
        direction = self.tracks.update(a if shape == 'palm' else None, now)
        # Entra en esta rama si se cumple «direction».
        if direction:
            # Asigna «False» a «self.play.ready».
            self.play.ready = False
            # Elige «'Anterior'» si se cumple «direction == 'left'» y en otro caso usa «'Siguiente'». Asigna
            # el resultado a «self.last».
            self.last = 'Anterior' if direction == 'left' else 'Siguiente'
            # Entrega «[('locked_track', 'prev' if direction == 'left' else 'next')]» al código que llamó a la
            # función.
            return [('locked_track', 'prev' if direction == 'left' else 'next')]
        # Entra en esta rama si se cumple «self.play.update(shape, now)».
        if self.play.update(shape, now):
            # Asigna «'Pausa / reproducción'» a «self.last».
            self.last = 'Pausa / reproducción'
            # Entrega «[('locked_track', 'play')]» al código que llamó a la función.
            return [('locked_track', 'play')]
        # Entrega «[]» al código que llamó a la función.
        return []


# control_player — Busca la sesión elegida y verifica su disponibilidad antes de ejecutar un control de
# reproducción.
# Parámetro manager → administrador de las sesiones multimedia.
# Parámetro action → acción solicitada.
# Parámetro allowed → función que confirma que la operación sigue autorizada.
# Parámetro source por defecto '' → identificador de la sesión de reproducción.
# Llamadas directas según la ruta que se tome → manager.request_async, allowed, list, dict.fromkeys,
# manager.get_sessions, manager.get_current_session, next, session.get_playback_info,
# session.get_timeline_properties, timeline.position.total_seconds, (datetime.now(timezone.utc) -
# timeline.last_updated_time).total_seconds, datetime.now, max(timeline.min_seek_time,
# timeline.start_time).total_seconds, max, (timeline.max_seek_time or timeline.end_time).total_seconds, min,
# session.try_change_playback_position_async, round, getattr(session, method), getattr.
# Retornos explícitos → False o list(dict.fromkeys((s.source_app_user_model_id for s in
# manager.get_sessions()))) o await session.try_change_playback_position_async(round(target * 10000000)) o
# await getattr(session, method)().
# Se ejecuta como corrutina cuando el llamador la espera o la programa.
async def control_player(manager, action, allowed, source=''):
    # Espera el resultado de «manager.request_async()» sin bloquear el bucle asíncrono. Asigna el resultado a
    # «manager».
    manager = await manager.request_async()
    # Entra en esta rama si se cumple «not allowed()».
    if not allowed():
        # Entrega «False» al código que llamó a la función.
        return False
    # Entra en esta rama si se cumple «action == 'list'».
    if action == 'list':
        # Construye una lista a partir de «dict.fromkeys((s.source_app_user_model_id for…» y devuelve el
        # resultado. Llamadas de esta línea → manager.get_sessions().
        return list(dict.fromkeys(s.source_app_user_model_id for s in manager.get_sessions()))
    # Llama a «manager.get_current_session» sin pasar argumentos. Asigna el resultado a «session».
    session = manager.get_current_session()
    # Entra en esta rama si se cumple «source and (session is None or session.source_app_user_model_id !=
    # source)».
    if source and (session is None or session.source_app_user_model_id != source):
        # Llama a «next» con «(s for s in manager.get_sessions() if s.sourc…, None». Asigna el resultado a
        # «session».
        session = next((s for s in manager.get_sessions() if s.source_app_user_model_id == source), None)
    # Entra en esta rama si se cumple «session is None or not allowed()».
    if session is None or not allowed():
        # Entrega «False» al código que llamó a la función.
        return False
    # Entra en esta rama si se cumple «action in ('rewind', 'forward')».
    if action in ('rewind', 'forward'):
        # Llama a «session.get_playback_info» sin pasar argumentos. Asigna el resultado a «info».
        info = session.get_playback_info()
        # Entra en esta rama si se cumple «not info.controls.is_playback_position_enabled».
        if not info.controls.is_playback_position_enabled:
            # Entrega «False» al código que llamó a la función.
            return False
        # Llama a «session.get_timeline_properties» sin pasar argumentos. Asigna el resultado a «timeline».
        timeline = session.get_timeline_properties()
        # Llama a «timeline.position.total_seconds» sin pasar argumentos. Asigna el resultado a «position».
        position = timeline.position.total_seconds()
        # Entra en esta rama si se cumple «info.playback_status == 4».
        if info.playback_status == 4:  # PLAYING
            # Llama a «(datetime.now(timezone.utc) - timeline.last_updated_time).total_s…» sin pasar
            # argumentos. Asigna el resultado a «elapsed».
            elapsed = (datetime.now(timezone.utc) - timeline.last_updated_time).total_seconds()
            # Entra en esta rama si se cumple «0 < elapsed < 86400».
            if 0 < elapsed < 86400:
                # Suma o incorpora «elapsed * (info.playback_rate or 1)» y actualiza «position».
                position += elapsed * (info.playback_rate or 1)
        # Llama a «max(timeline.min_seek_time, timeline.start_time).total_seconds» sin pasar argumentos.
        # Asigna el resultado a «start».
        start = max(timeline.min_seek_time, timeline.start_time).total_seconds()
        # Llama a «(timeline.max_seek_time or timeline.end_time).total_seconds» sin pasar argumentos. Asigna
        # el resultado a «end».
        end = (timeline.max_seek_time or timeline.end_time).total_seconds()
        # Entra en esta rama si se cumple «end <= start or not allowed()».
        if end <= start or not allowed():
            # Entrega «False» al código que llamó a la función.
            return False
        # Selecciona el mínimo de «end, max(start, position + (10 if action == 'forwa…». Asigna el resultado a
        # «target».
        target = min(end, max(start, position + (10 if action == 'forward' else -10)))
        # Entrega «await session.try_change_playback_position_async(round(target * 10000000))» al código que
        # llamó a la función.
        return await session.try_change_playback_position_async(round(target * 10_000_000))
    # Lee de «{'prev': 'try_skip_previous_async', 'next': 'try_skip_next_async'…» la selección «action».
    # Asigna el resultado a «method».
    method = {'prev':'try_skip_previous_async','next':'try_skip_next_async',
              # Guarda en la clave «'play'» el valor «'try_toggle_play_pause_async'».
              'play':'try_toggle_play_pause_async'}[action]
    # Entrega «await getattr(session, method)()» al código que llamó a la función.
    return await getattr(session, method)()


# Player — Envía órdenes a la sesión de reproducción elegida.
# Métodos definidos aquí → __init__, send.
class Player:
    # Player.__init__ — Prepara la cola de transporte y el estado del reproductor.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.busy, self.error, self.sources, self.source.
    # Llamadas directas según la ruta que se tome → threading.Lock.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «threading.Lock» sin pasar argumentos. Asigna el resultado a «self.busy».
        self.busy = threading.Lock()
        # Asigna «''» a «self.error».
        self.error = ''
        # Usa «[]». Asigna el resultado a «self.sources».
        self.sources = []
        # Asigna «''» a «self.source».
        self.source = ''

    # Player.send — Encola la acción junto con una condición de vigencia.
    # Parámetro action → acción solicitada.
    # Parámetro allowed → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → self.busy.acquire, threading.Thread(target=run,
    # daemon=True, name='VC-media').start, threading.Thread.
    # Retornos explícitos → False o True.
    def send(self, action, allowed):
        # Entra en esta rama si se cumple «action not in ('play', 'prev', 'next', 'rewind', 'forward', 'list')
        # or not self.busy.ac…». Llamadas de esta línea → self.busy.acquire(False).
        if action not in ('play','prev','next','rewind','forward','list') or not self.busy.acquire(False):
            # Entrega «False» al código que llamó a la función.
            return False
        # Asigna a «source» la referencia actual de «self.source».
        source = self.source
        # Player.send.run — Atiende la cola en otro hilo y consulta las sesiones de medios disponibles.
        # Sin argumentos explícitos.
        # Llamadas directas según la ruta que se tome → init_apartment, asyncio.run, request, allowed,
        # isinstance, uninit_apartment, self.busy.release.
        # Al terminar normalmente devuelve None.
        def run():
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Importa init_apartment, uninit_apartment, ApartmentType desde winrt.runtime.
                from winrt.runtime import init_apartment, uninit_apartment, ApartmentType
                # Llama a «init_apartment» con «ApartmentType.MULTI_THREADED».
                init_apartment(ApartmentType.MULTI_THREADED)
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Importa GlobalSystemMediaTransportControlsSessionManager como Manager desde
                    # winrt.windows.media.control.
                    from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as Manager
                    # Player.send.run.request — Limita la espera de ejecución de la orden multimedia a tres
                    # segundos.
                    # Sin argumentos explícitos.
                    # Llamadas directas según la ruta que se tome → asyncio.wait_for, control_player.
                    # Retornos explícitos → await asyncio.wait_for(control_player(Manager, action, allowed,
                    # source), 3).
                    # Se ejecuta como corrutina cuando el llamador la espera o la programa.
                    async def request():
                        # Entrega «await asyncio.wait_for(control_player(Manager, action, allowed, source),
                        # 3)» al código que llamó a la función.
                        return await asyncio.wait_for(control_player(Manager, action, allowed, source), 3)
                    # Llama a «asyncio.run» con «request()». Asigna el resultado a «ok».
                    ok = asyncio.run(request())
                    # Entra en esta rama si se cumple «allowed() and action == 'list'».
                    if allowed() and action == 'list':
                        # Entra en esta rama si se cumple «isinstance(ok, list)».
                        if isinstance(ok, list):
                            # Asigna a «self.sources» la referencia actual de «ok».
                            self.sources = ok
                            # Elige «''» si se cumple «ok» y en otro caso usa «'No se detectaron
                            # reproductores. Inicia la reproducción y actualiza.'». Asigna el resultado a
                            # «self.error».
                            self.error = '' if ok else 'No se detectaron reproductores. Inicia la reproducción y actualiza.'
                    # Si las ramas anteriores fallaron, comprueba «allowed()».
                    elif allowed():
                        # Elige «''» si se cumple «ok» y en otro caso usa «'El reproductor no está disponible
                        # o no admite esta orden.'». Asigna el resultado a «self.error».
                        self.error = '' if ok else 'El reproductor no está disponible o no admite esta orden.'
                # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
                finally:
                    # Llama a «uninit_apartment» sin pasar argumentos.
                    uninit_apartment()
            # Atiende «Exception» en esta rama.
            except Exception:
                # Entra en esta rama si se cumple «allowed()».
                if allowed():
                    # Asigna «'No se pudo controlar la reproducción. Revisa WinRT y el reproductor.'» a
                    # «self.error».
                    self.error = 'No se pudo controlar la reproducción. Revisa WinRT y el reproductor.'
            # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
            finally:
                # Llama a «self.busy.release» sin pasar argumentos.
                self.busy.release()
        # Llama a «threading.Thread(target=run, daemon=True, name='VC-media').start» sin pasar argumentos.
        threading.Thread(target=run, daemon=True, name='VC-media').start()
        # Entrega «True» al código que llamó a la función.
        return True
