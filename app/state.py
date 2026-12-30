"""Máquina de estados independiente de Tkinter y del motor de visión."""
from dataclasses import dataclass
from enum import Enum


# Enumera los modos que entiende la interfaz clásica.
class Mode(str, Enum):
    MOUSE = "mouse"
    LSC = "lsc"
    KEYBOARD = "keyboard"
    CAD = "cad"
    MULTIMEDIA = "multimedia"
    PAUSED = "paused"


@dataclass(frozen=True)
# Relaciona cada modo con texto, icono, tecla y tono.
class ModeInfo:
    title: str
    subtitle: str
    icon: str
    key: str
    tone: int


MODES = {
    Mode.MOUSE: ModeInfo("Mouse", "Cursor · clics · desplazamiento", "mouse-pointer-2", "1", 440),
    Mode.LSC: ModeInfo("Lengua de señas", "Reconocimiento del alfabeto LSC", "hand", "2", 523),
    Mode.KEYBOARD: ModeInfo("Teclado", "Composición · números · portapapeles", "keyboard", "3", 587),
    Mode.CAD: ModeInfo("Espacio 3D", "Visor STL · rotación gestual", "box", "4", 659),
    Mode.MULTIMEDIA: ModeInfo("Multimedia", "Volumen · reproducción", "volume-2", "5", 784),
    Mode.PAUSED: ModeInfo("Reposo", "Suspender acciones de control", "pause", "0", 330),
}
ACTIVE_MODES = tuple(m for m in MODES if m != Mode.PAUSED)


# Conserva por separado el modo activo y la visibilidad en la interfaz clásica.
class Controller:
    """Toda transición pasa por aquí. La visibilidad es un estado ortogonal."""

    # Arranca en Mouse con la ventana visible.
    def __init__(self):
        self.mode = Mode.MOUSE
        self.last_mode = Mode.MOUSE
        self.hidden = False

    # Valida el modo y recuerda el último modo que no era pausa.
    def select(self, mode):
        mode = Mode(mode)
        if mode == self.mode:
            return False
        if mode != Mode.PAUSED:
            self.last_mode = mode
        self.mode = mode
        return True

    # Alterna entre pausa y el modo guardado.
    def toggle_pause(self):
        return self.select(self.last_mode if self.mode == Mode.PAUSED else Mode.PAUSED)

    # Calcula el siguiente índice circular o recupera el último modo.
    def cycle(self, direction=1):
        if self.mode == Mode.PAUSED:
            return self.select(self.last_mode)
        index = ACTIVE_MODES.index(self.mode)
        return self.select(ACTIVE_MODES[(index + direction) % len(ACTIVE_MODES)])

    # Convierte un nombre de evento en una transición permitida.
    def dispatch(self, event):
        """Contrato para futuros eventos del detector: sin eventos OS ni cámara."""
        if event == "cycle_next":
            return self.cycle()
        if event == "cycle_previous":
            return self.cycle(-1)
        if event == "pause":
            return self.toggle_pause()
        if event.startswith("mode:"):
            return self.select(event.partition(":")[2])
        if event == "toggle_window":
            self.hidden = not self.hidden
            return True
        raise ValueError("Evento no soportado: " + event)


# Convierte un gesto sostenido en un solo cambio de estado.
class GestureGate:
    """Adapta comandos gestuales ya reconocidos; no detecta landmarks por sí mismo.

    Un gesto estable emite un único evento, incluso si se sigue sosteniendo.
    Debe soltarse durante release_ms antes de permitir otra transición.
    """
    VALID = {"control_bimanual": "toggle_window", "siguiente_modo": "cycle_next",
             "modo_anterior": "cycle_previous", "reposo": "pause"}

    # Convierte los tiempos de configuración de milisegundos a segundos.
    def __init__(self, hold_ms=450, release_ms=150):
        self.hold = hold_ms / 1000
        self.release = release_ms / 1000
        self.candidate = None
        self.since = None
        self.released_at = None
        self.latched = False

    # Compara permanencia y liberación para no repetir comandos sostenidos.
    def observe(self, command, now):
        if command not in self.VALID:
            self.candidate = None
            self.since = None
            if self.latched:
                if self.released_at is None:
                    self.released_at = now
                if now - self.released_at >= self.release:
                    self.latched = False
            return None
        self.released_at = None
        if self.latched:
            return None
        if command != self.candidate:
            self.candidate, self.since = command, now
            return None
        if now - self.since >= self.hold:
            self.latched = True
            return self.VALID[command]
        return None
