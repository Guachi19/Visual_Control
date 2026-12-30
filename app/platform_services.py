# Documentación original de platform_services.py.
"""Atajos globales de Windows y avisos locales. Sin cámara ni servicios web."""
# Carga ctypes para usarlo en este ámbito.
import ctypes
# Importa wintypes desde ctypes.
from ctypes import wintypes
# Carga queue para usarlo en este ámbito.
import queue
# Carga subprocess para usarlo en este ámbito.
import subprocess
# Carga sys para usarlo en este ámbito.
import sys
# Carga threading para usarlo en este ámbito.
import threading

# Importa LSC_ENABLED desde app.
from app import LSC_ENABLED
# Importa MODES desde app.state.
from app.state import MODES

# RegisterHotKey registra atajos concretos, no captura la escritura del usuario.
# Agrupa 7 entradas en un diccionario. Asigna el resultado a «HOTKEYS».
HOTKEYS = {1: ("V", "toggle_window"), 2: ("0", "pause"),
           # Guarda en la clave «4» el valor «('2', 'mode:multimedia')».
           3: ("1", "mode:mouse"), 4: ("2", "mode:multimedia"),
           # Guarda en la clave «6» el valor «('4', 'mode:lsc')».
           5: ("3", "mode:keyboard"), 6: ("4", "mode:lsc"),
           # Guarda en la clave «8» el valor «('N', 'cycle_next')».
           8: ("N", "cycle_next")}
# Entra en esta rama si se cumple «not LSC_ENABLED».
if not LSC_ENABLED:
    # Llama a «HOTKEYS.pop» con «6».
    HOTKEYS.pop(6)
# Evalúa la comparación «sys.platform == 'win32'». Asigna el resultado a «IS_WINDOWS».
IS_WINDOWS = sys.platform == "win32"


# GlobalHotkeys — Mantiene los atajos globales aunque la ventana principal esté oculta.
# Métodos definidos aquí → __init__, _run, can_hide, close.
class GlobalHotkeys:
    # GlobalHotkeys.__init__ — Prepara el hilo y el destino de las órdenes.
    # Parámetro events → eventos que se deben distribuir.
    # Puede modificar self.events, self.registered, self.ready, self.thread, self.thread_id.
    # Llamadas directas según la ruta que se tome → set, threading.Event, threading.Thread, self.thread.start,
    # self.ready.set.
    # Al terminar normalmente devuelve None.
    def __init__(self, events):
        # Asigna a «self.events» la referencia actual de «events».
        self.events = events
        # Construye un conjunto sin elementos. Asigna el resultado a «self.registered». Llamadas de esta línea
        # → set().
        self.registered = set()
        # Llama a «threading.Event» sin pasar argumentos. Asigna el resultado a «self.ready».
        self.ready = threading.Event()
        # Deja «self.thread» sin un valor activo (None).
        self.thread = None
        # Deja «self.thread_id» sin un valor activo (None).
        self.thread_id = None
        # Entra en esta rama si se cumple «IS_WINDOWS».
        if IS_WINDOWS:
            # Prepara un hilo para ejecutar el trabajo por separado mediante «threading.Thread» con
            # «target=self._run, daemon=True, name='VC-hotkeys'». Asigna el resultado a «self.thread».
            self.thread = threading.Thread(target=self._run, daemon=True, name="VC-hotkeys")
            # Llama a «self.thread.start» sin pasar argumentos.
            self.thread.start()
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «self.ready.set» sin pasar argumentos.
            self.ready.set()

    # GlobalHotkeys._run — Registra combinaciones con Windows y entrega sus mensajes a la aplicación.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.thread_id.
    # Llamadas directas según la ruta que se tome → ctypes.WinDLL, ctypes.POINTER, wintypes.MSG,
    # kernel32.GetCurrentThreadId, user32.PeekMessageW, ctypes.byref, HOTKEYS.items, user32.RegisterHotKey,
    # ord, self.registered.add, self.ready.set, user32.GetMessageW, self.events.put, user32.UnregisterHotKey,
    # self.registered.clear.
    # Al terminar normalmente devuelve None.
    def _run(self):
        # Llama a «ctypes.WinDLL» con «'user32', use_last_error=True». Asigna el resultado a «user32».
        user32 = ctypes.WinDLL("user32", use_last_error=True)
        # Llama a «ctypes.WinDLL» con «'kernel32', use_last_error=True». Asigna el resultado a «kernel32».
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        # Usa «[wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]». Asigna el resultado a
        # «user32.RegisterHotKey.argtypes».
        user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
        # Asigna a «user32.RegisterHotKey.restype» la referencia actual de «wintypes.BOOL».
        user32.RegisterHotKey.restype = wintypes.BOOL
        # Usa «[wintypes.HWND, ctypes.c_int]». Asigna el resultado a «user32.UnregisterHotKey.argtypes».
        user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
        # Usa «[ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT, wintypes.UI…».
        # Asigna el resultado a «user32.PeekMessageW.argtypes».
        user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND,
                                       # Continúa la expresión de GlobalHotkeys._run con «wintypes.UINT,
                                       # wintypes.UINT, wintypes.UINT]».
                                       wintypes.UINT, wintypes.UINT, wintypes.UINT]
        # Usa «[ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]». Asigna el
        # resultado a «user32.GetMessageW.argtypes».
        user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND,
                                      # Continúa la expresión de GlobalHotkeys._run con «wintypes.UINT,
                                      # wintypes.UINT]».
                                      wintypes.UINT, wintypes.UINT]
        # Asigna a «user32.GetMessageW.restype» la referencia actual de «ctypes.c_int».
        user32.GetMessageW.restype = ctypes.c_int
        # Llama a «wintypes.MSG» sin pasar argumentos. Asigna el resultado a «msg».
        msg = wintypes.MSG()
        # Llama a «kernel32.GetCurrentThreadId» sin pasar argumentos. Asigna el resultado a «self.thread_id».
        self.thread_id = kernel32.GetCurrentThreadId()
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Crea la cola de mensajes antes de aceptar un WM_QUIT.
            # Llama a «user32.PeekMessageW» con «ctypes.byref(msg), None, 0, 0, 0».
            user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)
            # Recorre «HOTKEYS.items()» y asigna cada elemento a «(id_, (key, _))».
            for id_, (key, _) in HOTKEYS.items():
                # Entra en esta rama si se cumple «user32.RegisterHotKey(None, id_, 1 | 2 | 16384, ord(key))».
                if user32.RegisterHotKey(None, id_, 0x0001 | 0x0002 | 0x4000, ord(key)):
                    # Agrega a «self.registered» el valor «id_». Llamadas de esta línea →
                    # self.registered.add(id_).
                    self.registered.add(id_)
            # Llama a «self.ready.set» sin pasar argumentos.
            self.ready.set()
            # Repite el bloque mientras se cumpla «user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0».
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                # Entra en esta rama si se cumple «msg.message == 786 and msg.wParam in self.registered».
                if msg.message == 0x0312 and msg.wParam in self.registered:
                    # Encola el mensaje para el consumidor mediante «self.events.put» con
                    # «HOTKEYS[msg.wParam][1]».
                    self.events.put(HOTKEYS[msg.wParam][1])
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Llama a «self.ready.set» sin pasar argumentos.
            self.ready.set()
            # Recorre «self.registered» y asigna cada elemento a «id_».
            for id_ in self.registered:
                # Llama a «user32.UnregisterHotKey» con «None, id_».
                user32.UnregisterHotKey(None, id_)
            # Llama a «self.registered.clear» sin pasar argumentos.
            self.registered.clear()
            # Deja «self.thread_id» sin un valor activo (None).
            self.thread_id = None

    # Aplica «@property» a la declaración siguiente.
    @property
    # GlobalHotkeys.can_hide — Comprueba si se dispone de una forma de recuperar la ventana oculta.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.ready.is_set.
    # Retornos explícitos → self.ready.is_set() and 1 in self.registered.
    def can_hide(self):
        # Entrega «self.ready.is_set() and 1 in self.registered» al código que llamó a la función.
        return self.ready.is_set() and 1 in self.registered

    # GlobalHotkeys.close — Solicita la salida del hilo de atajos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.thread.is_alive, self.ready.wait,
    # ctypes.WinDLL('user32', use_last_error=True).PostThreadMessageW, ctypes.WinDLL, self.thread.join.
    # Al terminar normalmente devuelve None.
    def close(self):
        # Entra en esta rama si se cumple «self.thread and self.thread.is_alive()».
        if self.thread and self.thread.is_alive():
            # Llama a «self.ready.wait» con «0.75».
            self.ready.wait(.75)
            # Entra en esta rama si se cumple «self.thread_id».
            if self.thread_id:
                # Llama a «ctypes.WinDLL('user32', use_last_error=True).PostThreadMessageW» con
                # «self.thread_id, 18, 0, 0».
                ctypes.WinDLL("user32", use_last_error=True).PostThreadMessageW(
                    # Pasa «0» a «ctypes.WinDLL('user32', use_last_error=True).PostThreadMessageW».
                    self.thread_id, 0x0012, 0, 0)
            # Llama a «self.thread.join» con «timeout=1».
            self.thread.join(timeout=1)


# Announcer — Separa los avisos de sonido y voz del trabajo de la cámara.
# Métodos definidos aquí → __init__, announce, _run, close.
class Announcer:
    # Documentación original de Announcer.
    """Un solo trabajador, y la última transición tiene prioridad."""
    # Announcer.__init__ — Crea la cola que desacopla la reproducción del cambio de modo.
    # Parámetro fallback_bell por defecto None → función que emite el sonido de respaldo.
    # Puede modificar self.fallback_bell, self.pending, self.thread.
    # Llamadas directas según la ruta que se tome → queue.Queue, threading.Thread, self.thread.start.
    # Al terminar normalmente devuelve None.
    def __init__(self, fallback_bell=None):
        # Asigna a «self.fallback_bell» la referencia actual de «fallback_bell».
        self.fallback_bell = fallback_bell
        # Llama a «queue.Queue» con «maxsize=1». Asigna el resultado a «self.pending».
        self.pending = queue.Queue(maxsize=1)
        # Prepara un hilo para ejecutar el trabajo por separado mediante «threading.Thread» con
        # «target=self._run, daemon=True, name='VC-feedback'». Asigna el resultado a «self.thread».
        self.thread = threading.Thread(target=self._run, daemon=True, name="VC-feedback")
        # Llama a «self.thread.start» sin pasar argumentos.
        self.thread.start()

    # Announcer.announce — Solicita un aviso según la preferencia elegida.
    # Parámetro mode → modo de trabajo.
    # Parámetro feedback → forma de avisar al usuario.
    # Llamadas directas según la ruta que se tome → self.fallback_bell, self.pending.get_nowait,
    # self.pending.put_nowait.
    # Retornos explícitos → None.
    def announce(self, mode, feedback):
        # Entra en esta rama si se cumple «feedback == 'silent'».
        if feedback == "silent":
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «not IS_WINDOWS».
        if not IS_WINDOWS:
            # Entra en esta rama si se cumple «self.fallback_bell».
            if self.fallback_bell:
                # Llama a «self.fallback_bell» sin pasar argumentos.
                self.fallback_bell()
            # Termina la función en este punto y devuelve None.
            return
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Extrae un elemento de la cola sin esperar mediante «self.pending.get_nowait».
            self.pending.get_nowait()
        # Atiende «queue.Empty» en esta rama.
        except queue.Empty:
            # Deja esta rama sin acciones adicionales.
            pass
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «self.pending.put_nowait» con «(mode, feedback)».
            self.pending.put_nowait((mode, feedback))
        # Atiende «queue.Full» en esta rama.
        except queue.Full:
            # Deja esta rama sin acciones adicionales.
            pass

    # Announcer._run — Consume los avisos y reproduce el sonido o la locución.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.pending.get, subprocess.run, winsound.Beep.
    # Retornos explícitos → None.
    def _run(self):
        # Repite el bloque mientras se cumpla «True».
        while True:
            # Llama a «self.pending.get» sin pasar argumentos. Asigna el resultado a «item».
            item = self.pending.get()
            # Entra en esta rama si se cumple «item is None».
            if item is None:
                # Termina la función en este punto y devuelve None.
                return
            # Asigna a «(mode, feedback)» la referencia actual de «item».
            mode, feedback = item
            # Lee de «MODES» la selección «mode». Asigna el resultado a «info».
            info = MODES[mode]
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Entra en esta rama si se cumple «feedback == 'voice'».
                if feedback == "voice":
                    # Texto exclusivamente interno; no se interpola contenido del usuario.
                    # Combina «'Modo '» y «info.title». Asigna el resultado a «phrase».
                    phrase = "Modo " + info.title
                    # Combina «"Add-Type -AssemblyName System.Speech; $s = New-Object
                    # System.Speech.Synthesis.SpeechSy…» y «"'); $s.Dispose()"». Asigna el resultado a
                    # «command».
                    command = ("Add-Type -AssemblyName System.Speech; "
                               # Completa la expresión con «"$s = New-Object
                               # System.Speech.Synthesis.SpeechSynthesizer; "».
                               "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                               # Continúa la expresión de Announcer._run con «"try {
                               # $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender…».
                               "try { $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::NotSet, "
                               # Continúa la expresión de Announcer._run con
                               # «"[System.Speech.Synthesis.VoiceAge]::NotSet, 0, "».
                               "[System.Speech.Synthesis.VoiceAge]::NotSet, 0, "
                               # Continúa la expresión de Announcer._run con
                               # «"[System.Globalization.CultureInfo]::GetCultureInfo('es-CO')) } c…».
                               "[System.Globalization.CultureInfo]::GetCultureInfo('es-CO')) } catch {}; "
                               # Continúa la expresión de Announcer._run con «"$s.Speak('" + phrase + "');
                               # $s.Dispose()")».
                               "$s.Speak('" + phrase + "'); $s.Dispose()")
                    # Llama a «subprocess.run» con «['powershell.exe', '-NoProfile', '-NonInterac…, timeout=8,
                    # check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    # creationflags=134217728».
                    subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", command],
                                   # Pasa el argumento stdout = «subprocess.DEVNULL» a «subprocess.run».
                                   timeout=8, check=True, stdout=subprocess.DEVNULL,
                                   # Pasa el argumento creationflags = «134217728» a «subprocess.run».
                                   stderr=subprocess.DEVNULL, creationflags=0x08000000)
                    # Omite el resto de esta vuelta y pasa a la siguiente.
                    continue
            # Atiende «(OSError, subprocess.SubprocessError)» en esta rama.
            except (OSError, subprocess.SubprocessError):
                # Deja esta rama sin acciones adicionales.
                pass
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Carga winsound para usarlo en este ámbito.
                import winsound
                # Llama a «winsound.Beep» con «info.tone, 160».
                winsound.Beep(info.tone, 160)
            # Atiende «(ImportError, RuntimeError)» en esta rama.
            except (ImportError, RuntimeError):
                # Deja esta rama sin acciones adicionales.
                pass

    # Announcer.close — Termina el consumidor de avisos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.pending.get_nowait, self.pending.put_nowait.
    # Al terminar normalmente devuelve None.
    def close(self):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Extrae un elemento de la cola sin esperar mediante «self.pending.get_nowait».
            self.pending.get_nowait()
        # Atiende «queue.Empty» en esta rama.
        except queue.Empty:
            # Deja esta rama sin acciones adicionales.
            pass
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «self.pending.put_nowait» con «None».
            self.pending.put_nowait(None)
        # Atiende «queue.Full» en esta rama.
        except queue.Full:
            # Deja esta rama sin acciones adicionales.
            pass
