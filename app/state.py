# Documentación original de state.py.
"""Máquina de estados independiente de Tkinter y del motor de visión."""
# Importa dataclass desde dataclasses.
from dataclasses import dataclass
# Importa Enum desde enum.
from enum import Enum


# Mode — Enumera los modos que entiende la interfaz clásica.
# Hereda de str, Enum.
class Mode(str, Enum):
    # Asigna «'mouse'» a «MOUSE».
    MOUSE = "mouse"
    # Asigna «'lsc'» a «LSC».
    LSC = "lsc"
    # Asigna «'keyboard'» a «KEYBOARD».
    KEYBOARD = "keyboard"
    # Asigna «'cad'» a «CAD».
    CAD = "cad"
    # Asigna «'multimedia'» a «MULTIMEDIA».
    MULTIMEDIA = "multimedia"
    # Asigna «'paused'» a «PAUSED».
    PAUSED = "paused"


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# ModeInfo — Relaciona cada modo con texto, icono, tecla y tono.
class ModeInfo:
    # Declara «title» de tipo «str».
    title: str
    # Declara «subtitle» de tipo «str».
    subtitle: str
    # Declara «icon» de tipo «str».
    icon: str
    # Declara «key» de tipo «str».
    key: str
    # Declara «tone» de tipo «int».
    tone: int


# Agrupa 6 entradas en un diccionario. Asigna el resultado a «MODES».
MODES = {
    # Guarda en la clave «Mode.MOUSE» el valor «ModeInfo('Mouse', 'Cursor · clics · desplazamiento',
    # 'mouse-point…».
    Mode.MOUSE: ModeInfo("Mouse", "Cursor · clics · desplazamiento", "mouse-pointer-2", "1", 440),
    # Guarda en la clave «Mode.LSC» el valor «ModeInfo('Lengua de señas', 'Reconocimiento del alfabeto LSC',
    # 'h…».
    Mode.LSC: ModeInfo("Lengua de señas", "Reconocimiento del alfabeto LSC", "hand", "2", 523),
    # Guarda en la clave «Mode.KEYBOARD» el valor «ModeInfo('Teclado', 'Composición · números · portapapeles',
    # 'keyb…».
    Mode.KEYBOARD: ModeInfo("Teclado", "Composición · números · portapapeles", "keyboard", "3", 587),
    # Guarda en la clave «Mode.CAD» el valor «ModeInfo('Espacio 3D', 'Visor STL · rotación gestual', 'box',
    # '4'…».
    Mode.CAD: ModeInfo("Espacio 3D", "Visor STL · rotación gestual", "box", "4", 659),
    # Guarda en la clave «Mode.MULTIMEDIA» el valor «ModeInfo('Multimedia', 'Volumen · reproducción',
    # 'volume-2', '5',…».
    Mode.MULTIMEDIA: ModeInfo("Multimedia", "Volumen · reproducción", "volume-2", "5", 784),
    # Guarda en la clave «Mode.PAUSED» el valor «ModeInfo('Reposo', 'Suspender acciones de control', 'pause',
    # '0',…».
    Mode.PAUSED: ModeInfo("Reposo", "Suspender acciones de control", "pause", "0", 330),
# Termina la expresión abierta en las líneas anteriores.
}
# Construye una tupla a partir de «(m for m in MODES if m != Mode.PAUSED)». Asigna el resultado a
# «ACTIVE_MODES».
ACTIVE_MODES = tuple(m for m in MODES if m != Mode.PAUSED)


# Controller — Conserva por separado el modo activo y la visibilidad en la interfaz clásica.
# Métodos definidos aquí → __init__, select, toggle_pause, cycle, dispatch.
class Controller:
    # Documentación original de Controller.
    """Toda transición pasa por aquí. La visibilidad es un estado ortogonal."""

    # Controller.__init__ — Arranca en Mouse con la ventana visible.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.mode, self.last_mode, self.hidden.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Asigna a «self.mode» la referencia actual de «Mode.MOUSE».
        self.mode = Mode.MOUSE
        # Asigna a «self.last_mode» la referencia actual de «Mode.MOUSE».
        self.last_mode = Mode.MOUSE
        # Asigna «False» a «self.hidden».
        self.hidden = False

    # Controller.select — Valida el modo y recuerda el último modo que no era pausa.
    # Parámetro mode → modo de trabajo.
    # Puede modificar self.last_mode, self.mode.
    # Llamadas directas según la ruta que se tome → Mode.
    # Retornos explícitos → False o True.
    def select(self, mode):
        # Llama a «Mode» con «mode». Asigna el resultado a «mode».
        mode = Mode(mode)
        # Entra en esta rama si se cumple «mode == self.mode».
        if mode == self.mode:
            # Entrega «False» al código que llamó a la función.
            return False
        # Entra en esta rama si se cumple «mode != Mode.PAUSED».
        if mode != Mode.PAUSED:
            # Asigna a «self.last_mode» la referencia actual de «mode».
            self.last_mode = mode
        # Asigna a «self.mode» la referencia actual de «mode».
        self.mode = mode
        # Entrega «True» al código que llamó a la función.
        return True

    # Controller.toggle_pause — Alterna entre pausa y el modo guardado.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.select.
    # Retornos explícitos → self.select(self.last_mode if self.mode == Mode.PAUSED else Mode.PAUSED).
    def toggle_pause(self):
        # Llama a «self.select» con «mode ← self.last_mode if self.mode == Mode.PAUSED el…» y devuelve el
        # resultado.
        return self.select(self.last_mode if self.mode == Mode.PAUSED else Mode.PAUSED)

    # Controller.cycle — Calcula el siguiente índice circular o recupera el último modo.
    # Parámetro direction por defecto 1 → sentido del cambio.
    # Llamadas directas según la ruta que se tome → self.select, ACTIVE_MODES.index, len.
    # Retornos explícitos → self.select(self.last_mode) o self.select(ACTIVE_MODES[(index + direction) %
    # len(ACTIVE_MODES)]).
    def cycle(self, direction=1):
        # Entra en esta rama si se cumple «self.mode == Mode.PAUSED».
        if self.mode == Mode.PAUSED:
            # Llama a «self.select» con «mode ← self.last_mode» y devuelve el resultado.
            return self.select(self.last_mode)
        # Llama a «ACTIVE_MODES.index» con «self.mode». Asigna el resultado a «index».
        index = ACTIVE_MODES.index(self.mode)
        # Llama a «self.select» con «mode ← ACTIVE_MODES[(index + direction) % len(ACTIVE…» y devuelve el
        # resultado.
        return self.select(ACTIVE_MODES[(index + direction) % len(ACTIVE_MODES)])

    # Controller.dispatch — Convierte un nombre de evento en una transición permitida.
    # Parámetro event → evento que desencadenó la operación.
    # Puede modificar self.hidden.
    # Llamadas directas según la ruta que se tome → self.cycle, self.toggle_pause, event.startswith,
    # self.select, event.partition, ValueError.
    # Retornos explícitos → self.cycle() o self.cycle(-1) o self.toggle_pause() o
    # self.select(event.partition(':')[2]) o True.
    def dispatch(self, event):
        # Documentación original de Controller.dispatch.
        """Contrato para futuros eventos del detector: sin eventos OS ni cámara."""
        # Entra en esta rama si se cumple «event == 'cycle_next'».
        if event == "cycle_next":
            # Llama a «self.cycle» sin pasar argumentos y devuelve el resultado.
            return self.cycle()
        # Entra en esta rama si se cumple «event == 'cycle_previous'».
        if event == "cycle_previous":
            # Llama a «self.cycle» con «direction ← -1» y devuelve el resultado.
            return self.cycle(-1)
        # Entra en esta rama si se cumple «event == 'pause'».
        if event == "pause":
            # Llama a «self.toggle_pause» sin pasar argumentos y devuelve el resultado.
            return self.toggle_pause()
        # Entra en esta rama si se cumple «event.startswith('mode:')».
        if event.startswith("mode:"):
            # Llama a «self.select» con «mode ← event.partition(':')[2]» y devuelve el resultado.
            return self.select(event.partition(":")[2])
        # Entra en esta rama si se cumple «event == 'toggle_window'».
        if event == "toggle_window":
            # Invierte el valor lógico de «self.hidden». Asigna el resultado a «self.hidden».
            self.hidden = not self.hidden
            # Entrega «True» al código que llamó a la función.
            return True
        # Interrumpe el flujo y comunica «ValueError('Evento no soportado: ' + event)».
        raise ValueError("Evento no soportado: " + event)


# GestureGate — Convierte un gesto sostenido en un solo cambio de estado.
# Métodos definidos aquí → __init__, observe.
class GestureGate:
    # L78 · Documentación original de GestureGate.
    # L80 · Parte del texto de varias líneas iniciado en la línea 78.
    # L81 · Parte del texto de varias líneas iniciado en la línea 78.
    # L82 · Parte del texto de varias líneas iniciado en la línea 78.
    """Adapta comandos gestuales ya reconocidos; no detecta landmarks por sí mismo.

    Un gesto estable emite un único evento, incluso si se sigue sosteniendo.
    Debe soltarse durante release_ms antes de permitir otra transición.
    """
    # Agrupa 4 entradas en un diccionario. Asigna el resultado a «VALID».
    VALID = {"control_bimanual": "toggle_window", "siguiente_modo": "cycle_next",
             # Guarda en la clave «'reposo'» el valor «'pause'».
             "modo_anterior": "cycle_previous", "reposo": "pause"}

    # GestureGate.__init__ — Convierte los tiempos de configuración de milisegundos a segundos.
    # Parámetro hold_ms por defecto 450 → milisegundos necesarios para confirmar.
    # Parámetro release_ms por defecto 150 → milisegundos de liberación antes de reactivar.
    # Puede modificar self.hold, self.release, self.candidate, self.since, self.released_at, self.latched.
    # Al terminar normalmente devuelve None.
    def __init__(self, hold_ms=450, release_ms=150):
        # Divide «hold_ms» por «1000». Asigna el resultado a «self.hold».
        self.hold = hold_ms / 1000
        # Divide «release_ms» por «1000». Asigna el resultado a «self.release».
        self.release = release_ms / 1000
        # Deja «self.candidate» sin un valor activo (None).
        self.candidate = None
        # Deja «self.since» sin un valor activo (None).
        self.since = None
        # Deja «self.released_at» sin un valor activo (None).
        self.released_at = None
        # Asigna «False» a «self.latched».
        self.latched = False

    # GestureGate.observe — Compara permanencia y liberación para no repetir comandos sostenidos.
    # Parámetro command → orden que se va a ejecutar.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.candidate, self.since, self.released_at, self.latched.
    # Retornos explícitos → None o self.VALID[command].
    def observe(self, command, now):
        # Entra en esta rama si se cumple «command not in self.VALID».
        if command not in self.VALID:
            # Deja «self.candidate» sin un valor activo (None).
            self.candidate = None
            # Deja «self.since» sin un valor activo (None).
            self.since = None
            # Entra en esta rama si se cumple «self.latched».
            if self.latched:
                # Entra en esta rama si se cumple «self.released_at is None».
                if self.released_at is None:
                    # Asigna a «self.released_at» la referencia actual de «now».
                    self.released_at = now
                # Entra en esta rama si se cumple «now - self.released_at >= self.release».
                if now - self.released_at >= self.release:
                    # Asigna «False» a «self.latched».
                    self.latched = False
            # Termina esta llamada sin entregar un valor distinto de None.
            return None
        # Deja «self.released_at» sin un valor activo (None).
        self.released_at = None
        # Entra en esta rama si se cumple «self.latched».
        if self.latched:
            # Termina esta llamada sin entregar un valor distinto de None.
            return None
        # Entra en esta rama si se cumple «command != self.candidate».
        if command != self.candidate:
            # Usa «(command, now)». Asigna el resultado a «(self.candidate, self.since)».
            self.candidate, self.since = command, now
            # Termina esta llamada sin entregar un valor distinto de None.
            return None
        # Entra en esta rama si se cumple «now - self.since >= self.hold».
        if now - self.since >= self.hold:
            # Asigna «True» a «self.latched».
            self.latched = True
            # Entrega «self.VALID[command]» al código que llamó a la función.
            return self.VALID[command]
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
