"""Atajos globales de Windows y avisos locales. Sin cámara ni servicios web."""
import ctypes
from ctypes import wintypes
import queue
import subprocess
import sys
import threading

from app import LSC_ENABLED
from app.state import MODES

# RegisterHotKey registra atajos concretos, no captura la escritura del usuario.
HOTKEYS = {1: ("V", "toggle_window"), 2: ("0", "pause"),
           3: ("1", "mode:mouse"), 4: ("2", "mode:multimedia"),
           5: ("3", "mode:keyboard"), 6: ("4", "mode:lsc"),
           8: ("N", "cycle_next")}
if not LSC_ENABLED:
    HOTKEYS.pop(6)
IS_WINDOWS = sys.platform == "win32"


# Mantiene los atajos globales aunque la ventana principal esté oculta.
class GlobalHotkeys:
    # Prepara el hilo y el destino de las órdenes.
    def __init__(self, events):
        self.events = events
        self.registered = set()
        self.ready = threading.Event()
        self.thread = None
        self.thread_id = None
        if IS_WINDOWS:
            self.thread = threading.Thread(target=self._run, daemon=True, name="VC-hotkeys")
            self.thread.start()
        else:
            self.ready.set()

    # Registra combinaciones con Windows y entrega sus mensajes a la aplicación.
    def _run(self):
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
        user32.RegisterHotKey.restype = wintypes.BOOL
        user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND,
                                       wintypes.UINT, wintypes.UINT, wintypes.UINT]
        user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND,
                                      wintypes.UINT, wintypes.UINT]
        user32.GetMessageW.restype = ctypes.c_int
        msg = wintypes.MSG()
        self.thread_id = kernel32.GetCurrentThreadId()
        try:
            # Crea la cola de mensajes antes de aceptar un WM_QUIT.
            user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)
            for id_, (key, _) in HOTKEYS.items():
                if user32.RegisterHotKey(None, id_, 0x0001 | 0x0002 | 0x4000, ord(key)):
                    self.registered.add(id_)
            self.ready.set()
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                if msg.message == 0x0312 and msg.wParam in self.registered:
                    self.events.put(HOTKEYS[msg.wParam][1])
        finally:
            self.ready.set()
            for id_ in self.registered:
                user32.UnregisterHotKey(None, id_)
            self.registered.clear()
            self.thread_id = None

    @property
    # Comprueba si se dispone de una forma de recuperar la ventana oculta.
    def can_hide(self):
        return self.ready.is_set() and 1 in self.registered

    # Solicita la salida del hilo de atajos.
    def close(self):
        if self.thread and self.thread.is_alive():
            self.ready.wait(.75)
            if self.thread_id:
                ctypes.WinDLL("user32", use_last_error=True).PostThreadMessageW(
                    self.thread_id, 0x0012, 0, 0)
            self.thread.join(timeout=1)


# Separa los avisos de sonido y voz del trabajo de la cámara.
class Announcer:
    """Un solo trabajador, y la última transición tiene prioridad."""
    # Crea la cola que desacopla la reproducción del cambio de modo.
    def __init__(self, fallback_bell=None):
        self.fallback_bell = fallback_bell
        self.pending = queue.Queue(maxsize=1)
        self.thread = threading.Thread(target=self._run, daemon=True, name="VC-feedback")
        self.thread.start()

    # Solicita un aviso según la preferencia elegida.
    def announce(self, mode, feedback):
        if feedback == "silent":
            return
        if not IS_WINDOWS:
            if self.fallback_bell:
                self.fallback_bell()
            return
        try:
            self.pending.get_nowait()
        except queue.Empty:
            pass
        try:
            self.pending.put_nowait((mode, feedback))
        except queue.Full:
            pass

    # Consume los avisos y reproduce el sonido o la locución.
    def _run(self):
        while True:
            item = self.pending.get()
            if item is None:
                return
            mode, feedback = item
            info = MODES[mode]
            try:
                if feedback == "voice":
                    # Texto exclusivamente interno; no se interpola contenido del usuario.
                    phrase = "Modo " + info.title
                    command = ("Add-Type -AssemblyName System.Speech; "
                               "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                               "try { $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::NotSet, "
                               "[System.Speech.Synthesis.VoiceAge]::NotSet, 0, "
                               "[System.Globalization.CultureInfo]::GetCultureInfo('es-CO')) } catch {}; "
                               "$s.Speak('" + phrase + "'); $s.Dispose()")
                    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                                   timeout=8, check=True, stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL, creationflags=0x08000000)
                    continue
            except (OSError, subprocess.SubprocessError):
                pass
            try:
                import winsound
                winsound.Beep(info.tone, 160)
            except (ImportError, RuntimeError):
                pass

    # Termina el consumidor de avisos.
    def close(self):
        try:
            self.pending.get_nowait()
        except queue.Empty:
            pass
        try:
            self.pending.put_nowait(None)
        except queue.Full:
            pass
