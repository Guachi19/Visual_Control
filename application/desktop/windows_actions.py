# Documentación original de windows_actions.py.
"""Salida limitada a las acciones de mouse y multimedia aprobadas por el perfil."""
# Carga ctypes para usarlo en este ámbito.
import ctypes
# Importa wintypes desde ctypes.
from ctypes import wintypes
# Carga sys para usarlo en este ámbito.
import sys


# INPUT_MOUSE es el miembro mayor de la unión INPUT de Windows.
# El tamaño de ULONG_PTR determina la alineación en x86 y x64.
# MouseInput — Representa movimiento, rueda y botones con el formato de Windows.
# Hereda de ctypes.Structure.
class MouseInput(ctypes.Structure):
    # Usa «[('dx', ctypes.c_int32), ('dy', ctypes.c_int32), ('data', ctypes.c_uint32), ('flags', c…». Asigna
    # el resultado a «_fields_».
    _fields_=[('dx',ctypes.c_int32),('dy',ctypes.c_int32),
              # Continúa la expresión de MouseInput con «('data',ctypes.c_uint32),('flags',ctypes.c_uint32),».
              ('data',ctypes.c_uint32),('flags',ctypes.c_uint32),
              # Continúa la expresión de MouseInput con «('time',ctypes.c_uint32),('extra',ctypes.c_size_t)]».
              ('time',ctypes.c_uint32),('extra',ctypes.c_size_t)]


# Input — Envuelve el evento de ratón para la API de entrada.
# Hereda de ctypes.Structure.
class Input(ctypes.Structure):
    # Usa «[('kind', ctypes.c_uint32), ('mouse', MouseInput)]». Asigna el resultado a «_fields_».
    _fields_=[('kind',ctypes.c_uint32),('mouse',MouseInput)]


# Agrupa 2 entradas en un diccionario. Asigna el resultado a «BUTTONS».
BUTTONS={'left':(0x0002,0x0004),'right':(0x0008,0x0010)}


# WindowsActions — Mantiene el botón realmente presionado en el sistema.
# Métodos definidos aquí → __init__, _send, release, execute.
class WindowsActions:
    # WindowsActions.__init__ — Obtiene las dimensiones y deja los botones libres.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.user32, self.drag, self.screen.
    # Llamadas directas según la ruta que se tome → RuntimeError, ctypes.WinDLL, ctypes.POINTER,
    # self.user32.GetSystemMetrics.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Entra en esta rama si se cumple «sys.platform != 'win32'».
        if sys.platform!="win32":
            # Interrumpe el flujo y comunica «RuntimeError('El control del sistema requiere Windows.')».
            raise RuntimeError("El control del sistema requiere Windows.")
        # Llama a «ctypes.WinDLL» con «'user32', use_last_error=True». Asigna el resultado a «self.user32».
        self.user32=ctypes.WinDLL("user32",use_last_error=True)
        # Usa «[ctypes.c_int]». Asigna el resultado a «self.user32.GetSystemMetrics.argtypes».
        self.user32.GetSystemMetrics.argtypes=[ctypes.c_int]
        # Asigna a «self.user32.GetSystemMetrics.restype» la referencia actual de «ctypes.c_int».
        self.user32.GetSystemMetrics.restype=ctypes.c_int
        # Usa «[ctypes.c_int, ctypes.c_int]». Asigna el resultado a «self.user32.SetCursorPos.argtypes».
        self.user32.SetCursorPos.argtypes=[ctypes.c_int,ctypes.c_int]
        # Asigna a «self.user32.SetCursorPos.restype» la referencia actual de «wintypes.BOOL».
        self.user32.SetCursorPos.restype=wintypes.BOOL
        # Usa «[wintypes.UINT, ctypes.POINTER(Input), ctypes.c_int]». Asigna el resultado a
        # «self.user32.SendInput.argtypes».
        self.user32.SendInput.argtypes=[wintypes.UINT,ctypes.POINTER(Input),ctypes.c_int]
        # Asigna a «self.user32.SendInput.restype» la referencia actual de «wintypes.UINT».
        self.user32.SendInput.restype=wintypes.UINT
        # Usa «[wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t]». Asigna el resultado a
        # «self.user32.keybd_event.argtypes».
        self.user32.keybd_event.argtypes=[wintypes.BYTE,wintypes.BYTE,wintypes.DWORD,ctypes.c_size_t]
        # Asigna «False» a «self.drag».
        self.drag=False
        # Usa «(self.user32.GetSystemMetrics(0), self.user32.GetSystemMetrics(1))». Asigna el resultado a
        # «self.screen».
        self.screen=(self.user32.GetSystemMetrics(0),self.user32.GetSystemMetrics(1))

    # WindowsActions._send — Entrega la estructura de ratón a Windows.
    # Parámetro flags → indicadores de estado de la operación.
    # Parámetro data por defecto 0 → datos de entrada.
    # Llamadas directas según la ruta que se tome → Input * len(flags), len, Input, MouseInput,
    # self.user32.SendInput, ctypes.sizeof, ctypes.byref, OSError.
    # Al terminar normalmente devuelve None.
    def _send(self,*flags,data=0):
        # Llama a «Input * len(flags)» con «*(Input(0, MouseInput(flags=f, data=data)) fo…». Asigna el
        # resultado a «events».
        events=(Input*len(flags))(*(Input(0,MouseInput(flags=f,data=data)) for f in flags))
        # Llama a «self.user32.SendInput» con «len(events), events, ctypes.sizeof(Input)». Asigna el resultado
        # a «sent».
        sent=self.user32.SendInput(len(events),events,ctypes.sizeof(Input))
        # Entra en esta rama si se cumple «sent != len(events)».
        if sent!=len(events):
            # Si solo entró la pulsación, intentar soltar el botón de inmediato.
            # Entra en esta rama si se cumple «sent == 1 and len(events) == 2».
            if sent==1 and len(events)==2:
                # Llama a «Input» con «0, MouseInput(flags=flags[1])». Asigna el resultado a «up».
                up=Input(0,MouseInput(flags=flags[1]))
                # Llama a «self.user32.SendInput» con «1, ctypes.byref(up), ctypes.sizeof(Input)».
                self.user32.SendInput(1,ctypes.byref(up),ctypes.sizeof(Input))
            # Interrumpe el flujo y comunica «OSError('Windows rechazó la entrada del mouse. Comprueba los
            # permisos de la ventana act…».
            raise OSError("Windows rechazó la entrada del mouse. Comprueba los permisos de la ventana activa.")

    # WindowsActions.release — Suelta un botón retenido al perder la mano o detener la cámara.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.execute.
    # Al terminar normalmente devuelve None.
    def release(self):
        # Entra en esta rama si se cumple «self.drag». Llama a «self.execute» con «event ← ('up',)».
        if self.drag:self.execute(('up',))

    # WindowsActions.execute — Traduce la tupla del motor a movimiento, pulsación, liberación o rueda.
    # Parámetro event → evento que desencadenó la operación.
    # Puede modificar self.drag.
    # Llamadas directas según la ruta que se tome → self.user32.SetCursorPos, OSError, self._send, max, min,
    # round, range, self.user32.keybd_event.
    # Retornos explícitos → None.
    def execute(self,event):
        # Desempaqueta la operación del primer campo y deja en args los parámetros propios de esa orden.
        kind,*args=event
        # Entra en esta rama si se cumple «kind == 'move'».
        if kind=="move":
            # Expande las coordenadas como x e y. SetCursorPos devuelve cero cuando Windows rechaza el
            # movimiento.
            if not self.user32.SetCursorPos(*args):
                # Interrumpe el flujo y comunica «OSError('Windows no permitió mover el cursor.')».
                raise OSError("Windows no permitió mover el cursor.")
        # Si las ramas anteriores fallaron, comprueba «kind in ('down', 'up')».
        elif kind in ("down","up"):
            # Entra en esta rama si se cumple «kind == 'down'».
            if kind=='down':
                # Evita pulsar por segunda vez un botón que el sistema ya tiene presionado.
                if self.drag:return
                # Una orden down sin botón explícito significa clic izquierdo.
                button=args[0] if args else 'left'
                # El primer indicador de la pareja corresponde al inicio de la pulsación.
                self._send(BUTTONS[button][0])
                # Guarda el botón pulsado para que la apertura libere exactamente ese mismo botón.
                self.drag=button
            # Si las ramas anteriores fallaron, comprueba «self.drag».
            elif self.drag:
                # Envía el segundo indicador de la pareja, que finaliza el arrastre en la posición actual.
                self._send(BUTTONS[self.drag][1])
                # Asigna «False» a «self.drag».
                self.drag=False
        # Si las ramas anteriores fallaron, comprueba «kind == 'click'».
        elif kind=="click":
            # Un clic instantáneo manda juntos los indicadores de pulsación y liberación del botón solicitado.
            self._send(*BUTTONS[args[0]])
        # Si las ramas anteriores fallaron, comprueba «kind == 'scroll'».
        elif kind=="scroll":
            # Usa la marca de rueda y multiplica por 120 unidades cada paso. La máscara conserva los 32 bits
            # del desplazamiento, incluso si es negativo.
            self._send(0x0800,data=(120*args[0]) & 0xffffffff)
        # Si las ramas anteriores fallaron, comprueba «kind == 'media'».
        elif kind=="media":
            # Asigna a «(action, step)» la referencia actual de «args».
            action,step=args
            # Lee de «{'volume_up': 175, 'volume_down': 174, 'play_pause': 179}» la selección «action». Asigna
            # el resultado a «vk».
            vk={"volume_up":0xAF,"volume_down":0xAE,"play_pause":0xB3}[action]
            # Elige «1» si se cumple «action == 'play_pause'» y en otro caso usa «max(1, min(10, round(step /
            # 2)))». Asigna el resultado a «repeats».
            repeats=1 if action=="play_pause" else max(1,min(10,round(step/2)))
            # Recorre «range(repeats)» y asigna cada elemento a «_».
            for _ in range(repeats):
                # Llama a «self.user32.keybd_event» con «vk, 0, 0, 0».
                self.user32.keybd_event(vk,0,0,0)
                # Llama a «self.user32.keybd_event» con «vk, 0, 2, 0».
                self.user32.keybd_event(vk,0,2,0)
