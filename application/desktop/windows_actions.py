"""Salida limitada a las acciones de mouse y multimedia aprobadas por el perfil."""
import ctypes
from ctypes import wintypes
import sys


# INPUT_MOUSE es el miembro mayor de la unión INPUT de Windows.
# El tamaño de ULONG_PTR determina la alineación en x86 y x64.
# Representa movimiento, rueda y botones con el formato de Windows.
class MouseInput(ctypes.Structure):
    _fields_=[('dx',ctypes.c_int32),('dy',ctypes.c_int32),
              ('data',ctypes.c_uint32),('flags',ctypes.c_uint32),
              ('time',ctypes.c_uint32),('extra',ctypes.c_size_t)]


# Envuelve el evento de ratón para la API de entrada.
class Input(ctypes.Structure):
    _fields_=[('kind',ctypes.c_uint32),('mouse',MouseInput)]


BUTTONS={'left':(0x0002,0x0004),'right':(0x0008,0x0010)}


# Mantiene el botón realmente presionado en el sistema.
class WindowsActions:
    # Obtiene las dimensiones y deja los botones libres.
    def __init__(self):
        if sys.platform!="win32":
            raise RuntimeError("El control del sistema requiere Windows.")
        self.user32=ctypes.WinDLL("user32",use_last_error=True)
        self.user32.GetSystemMetrics.argtypes=[ctypes.c_int]
        self.user32.GetSystemMetrics.restype=ctypes.c_int
        self.user32.SetCursorPos.argtypes=[ctypes.c_int,ctypes.c_int]
        self.user32.SetCursorPos.restype=wintypes.BOOL
        self.user32.SendInput.argtypes=[wintypes.UINT,ctypes.POINTER(Input),ctypes.c_int]
        self.user32.SendInput.restype=wintypes.UINT
        self.user32.keybd_event.argtypes=[wintypes.BYTE,wintypes.BYTE,wintypes.DWORD,ctypes.c_size_t]
        self.drag=False
        self.screen=(self.user32.GetSystemMetrics(0),self.user32.GetSystemMetrics(1))

    # Entrega la estructura de ratón a Windows.
    def _send(self,*flags,data=0):
        events=(Input*len(flags))(*(Input(0,MouseInput(flags=f,data=data)) for f in flags))
        sent=self.user32.SendInput(len(events),events,ctypes.sizeof(Input))
        if sent!=len(events):
            # Si solo entró la pulsación, intentar soltar el botón de inmediato.
            if sent==1 and len(events)==2:
                up=Input(0,MouseInput(flags=flags[1]))
                self.user32.SendInput(1,ctypes.byref(up),ctypes.sizeof(Input))
            raise OSError("Windows rechazó la entrada del mouse. Comprueba los permisos de la ventana activa.")

    # Suelta un botón retenido al perder la mano o detener la cámara.
    def release(self):
        if self.drag:self.execute(('up',))

    # Traduce la tupla del motor a movimiento, pulsación, liberación o rueda.
    def execute(self,event):
        kind,*args=event
        if kind=="move":
            if not self.user32.SetCursorPos(*args):
                raise OSError("Windows no permitió mover el cursor.")
        elif kind in ("down","up"):
            if kind=='down':
                if self.drag:return
                button=args[0] if args else 'left'
                self._send(BUTTONS[button][0])
                self.drag=button
            elif self.drag:
                self._send(BUTTONS[self.drag][1])
                self.drag=False
        elif kind=="click":
            self._send(*BUTTONS[args[0]])
        elif kind=="scroll":
            self._send(0x0800,data=(120*args[0]) & 0xffffffff)
        elif kind=="media":
            action,step=args
            vk={"volume_up":0xAF,"volume_down":0xAE,"play_pause":0xB3}[action]
            repeats=1 if action=="play_pause" else max(1,min(10,round(step/2)))
            for _ in range(repeats):
                self.user32.keybd_event(vk,0,0,0)
                self.user32.keybd_event(vk,0,2,0)
