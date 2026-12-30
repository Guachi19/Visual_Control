"""Estado de la sesión y controles multimedia sin entrada de teclado o mouse."""
import asyncio
import ctypes as c
from datetime import datetime, timezone
from functools import lru_cache
import os
from pathlib import Path
import sys
import threading

from application.controls import FistClick, Media, Thirds, pose
from application.live_gestures import hand_slots


# Representa el inicio de la estructura que devuelve Windows sobre la sesión.
class SessionInfo(c.Structure):
    # Prefijo de WTSINFOEXW. La unión Data se alinea a 8 bytes por LARGE_INTEGER.
    _fields_ = [('level', c.c_uint32), ('padding', c.c_uint32),
                ('session', c.c_uint32), ('state', c.c_int32), ('flags', c.c_int32)]


@lru_cache(maxsize=1)
# Prepara la comunicación con las funciones nativas de sesión.
def _api():
    user = c.WinDLL('user32', use_last_error=True)
    user.OpenInputDesktop.argtypes = [c.c_uint32, c.c_int, c.c_uint32]
    user.OpenInputDesktop.restype = c.c_void_p
    user.GetUserObjectInformationW.argtypes = [c.c_void_p, c.c_int, c.c_void_p,
                                              c.c_uint32, c.POINTER(c.c_uint32)]
    user.CloseDesktop.argtypes = [c.c_void_p]
    wts = c.WinDLL('wtsapi32', use_last_error=True)
    wts.WTSQuerySessionInformationW.argtypes = [c.c_void_p, c.c_uint32, c.c_int,
                                                c.POINTER(c.c_void_p), c.POINTER(c.c_uint32)]
    wts.WTSFreeMemory.argtypes = [c.c_void_p]
    wts.WTSFreeMemory.restype = None
    return user, wts


# Comprueba si se puede usar el escritorio de entrada.
def desktop_available():
    if sys.platform != 'win32':
        return True
    user, _ = _api()
    handle = user.OpenInputDesktop(0, False, 1)  # DESKTOP_READOBJECTS
    if not handle:
        return False
    try:
        name = c.create_unicode_buffer(128)
        length = c.c_uint32()
        ok = user.GetUserObjectInformationW(handle, 2, name, c.sizeof(name), c.byref(length))
        return bool(ok and name.value.casefold() == 'default')
    finally:
        user.CloseDesktop(handle)


# Distingue el escritorio disponible del bloqueo o desconexión.
def desktop_state():
    if sys.platform != 'win32':
        return 'desktop'
    _, wts = _api()
    buf, length = c.c_void_p(), c.c_uint32()
    if wts.WTSQuerySessionInformationW(None, 0xffffffff, 25, c.byref(buf), c.byref(length)):
        try:
            if buf.value and length.value >= c.sizeof(SessionInfo):
                info = SessionInfo.from_address(buf.value)
                if info.level == 1:
                    if info.state != 0:  # Sesión desconectada o cambio de usuario.
                        return 'disconnected'
                    if info.flags == 0:
                        return 'locked'
                    if info.flags != 1:
                        return 'protected'
        finally:
            wts.WTSFreeMemory(buf)
    return 'desktop' if desktop_available() else 'protected'


# Busca el componente de acceso por voz que instala Windows.
def voice_access_path():
    # Usar solamente el componente instalado por Windows en el directorio del sistema.
    buf = c.create_unicode_buffer(32768)
    n = c.WinDLL('kernel32').GetSystemDirectoryW(buf, len(buf))
    if 0 < n < len(buf):
        return Path(buf.value) / 'VoiceAccess.exe'


# Abre una opción del sistema para el inicio de sesión.
def open_signin(option):
    try:
        if option == 'try_voice':
            path = voice_access_path()
            if not path or not path.is_file():
                return 'Usa Ajustes de voz para comprobar si tu versión de Windows incluye Acceso por voz.'
            os.startfile(str(path))
        elif option == 'voice':
            os.startfile('ms-settings:easeofaccess-speechrecognition')
        elif option == 'hello':
            os.startfile('ms-settings:signinoptions-launchfaceenrollment')
        else:
            return 'Opción desconocida.'
    except OSError:
        return 'No se pudo abrir la opción. Revisa la compatibilidad en Configuración de Windows.'
    return 'Continúa en la ventana de Windows.'


# Solo interpreta los controles multimedia permitidos durante el bloqueo.
class LockGestures:
    """Usa únicamente gestos multimedia. El estado se descarta al desbloquear."""
    # Prepara el estado de esos gestos restringidos.
    def __init__(self):
        self.tracks = Thirds()
        self.play = FistClick()
        self.levels = Media()
        self.last = ''

    # Procesa una muestra sin emitir teclado ni ratón al escritorio protegido.
    def step(self, sample, now, cfg):
        _, points, size, valid = sample
        left, right = hand_slots(cfg['swap_hands'])
        a = points[left] if valid[left] else None
        b = points[right] if valid[right] else None
        events = self.levels.update(a, b, size, now, cfg['volume_step'], allow_toggle=False)
        if self.levels.busy:
            self.play = FistClick()
            self.tracks = Thirds()
            for event in events:
                if event[0] == 'adjust':
                    self.last = 'Volumen' if event[1] == 'volume' else 'Brillo'
                    return [('locked_level', *event[1:])]
                if event[0] == 'level_end':
                    self.last = 'Nivel fijado' if event[1] else 'Ajuste cancelado'
                    return [('locked_end', event[1])]
            return []
        shape = pose(a, size)
        direction = self.tracks.update(a if shape == 'palm' else None, now)
        if direction:
            self.play.ready = False
            self.last = 'Anterior' if direction == 'left' else 'Siguiente'
            return [('locked_track', 'prev' if direction == 'left' else 'next')]
        if self.play.update(shape, now):
            self.last = 'Pausa / reproducción'
            return [('locked_track', 'play')]
        return []


# Busca la sesión elegida y verifica su disponibilidad antes de ejecutar un control de
# reproducción.
async def control_player(manager, action, allowed, source=''):
    manager = await manager.request_async()
    if not allowed():
        return False
    if action == 'list':
        return list(dict.fromkeys(s.source_app_user_model_id for s in manager.get_sessions()))
    session = manager.get_current_session()
    if source and (session is None or session.source_app_user_model_id != source):
        session = next((s for s in manager.get_sessions() if s.source_app_user_model_id == source), None)
    if session is None or not allowed():
        return False
    if action in ('rewind', 'forward'):
        info = session.get_playback_info()
        if not info.controls.is_playback_position_enabled:
            return False
        timeline = session.get_timeline_properties()
        position = timeline.position.total_seconds()
        if info.playback_status == 4:  # PLAYING
            elapsed = (datetime.now(timezone.utc) - timeline.last_updated_time).total_seconds()
            if 0 < elapsed < 86400:
                position += elapsed * (info.playback_rate or 1)
        start = max(timeline.min_seek_time, timeline.start_time).total_seconds()
        end = (timeline.max_seek_time or timeline.end_time).total_seconds()
        if end <= start or not allowed():
            return False
        target = min(end, max(start, position + (10 if action == 'forward' else -10)))
        return await session.try_change_playback_position_async(round(target * 10_000_000))
    method = {'prev':'try_skip_previous_async','next':'try_skip_next_async',
              'play':'try_toggle_play_pause_async'}[action]
    return await getattr(session, method)()


# Envía órdenes a la sesión de reproducción elegida.
class Player:
    # Prepara la cola de transporte y el estado del reproductor.
    def __init__(self):
        self.busy = threading.Lock()
        self.error = ''
        self.sources = []
        self.source = ''

    # Encola la acción junto con una condición de vigencia.
    def send(self, action, allowed):
        if action not in ('play','prev','next','rewind','forward','list') or not self.busy.acquire(False):
            return False
        source = self.source
        # Atiende la cola en otro hilo y consulta las sesiones de medios disponibles.
        def run():
            try:
                from winrt.runtime import init_apartment, uninit_apartment, ApartmentType
                init_apartment(ApartmentType.MULTI_THREADED)
                try:
                    from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as Manager
                    # Limita la espera de ejecución de la orden multimedia a tres segundos.
                    async def request():
                        return await asyncio.wait_for(control_player(Manager, action, allowed, source), 3)
                    ok = asyncio.run(request())
                    if allowed() and action == 'list':
                        if isinstance(ok, list):
                            self.sources = ok
                            self.error = '' if ok else 'No se detectaron reproductores. Inicia la reproducción y actualiza.'
                    elif allowed():
                        self.error = '' if ok else 'El reproductor no está disponible o no admite esta orden.'
                finally:
                    uninit_apartment()
            except Exception:
                if allowed():
                    self.error = 'No se pudo controlar la reproducción. Revisa WinRT y el reproductor.'
            finally:
                self.busy.release()
        threading.Thread(target=run, daemon=True, name='VC-media').start()
        return True
