"""Salida limitada a las acciones de mouse y multimedia aprobadas por el perfil."""
import ctypes
from ctypes import wintypes
import sys


class WindowsActions:
    def __init__(self):
        if sys.platform!="win32":
            raise RuntimeError("El control del sistema requiere Windows.")
        self.user32=ctypes.WinDLL("user32",use_last_error=True)
        self.user32.GetSystemMetrics.argtypes=[ctypes.c_int]
        self.user32.GetSystemMetrics.restype=ctypes.c_int
        self.user32.SetCursorPos.argtypes=[ctypes.c_int,ctypes.c_int]
        self.user32.SetCursorPos.restype=wintypes.BOOL
        self.user32.mouse_event.argtypes=[wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,ctypes.c_size_t]
        self.user32.keybd_event.argtypes=[wintypes.BYTE,wintypes.BYTE,wintypes.DWORD,ctypes.c_size_t]
        self.drag=False
        self.screen=(self.user32.GetSystemMetrics(0),self.user32.GetSystemMetrics(1))

    def release(self):
        if self.drag:self.execute(('up',))

    def execute(self,event):
        kind,*args=event
        if kind=="move":
            self.user32.SetCursorPos(*args)
        elif kind in ("down","up"):
            self.drag=kind=="down"
            self.user32.mouse_event(2 if self.drag else 4,0,0,0,0)
        elif kind=="click":
            flags=(2,4) if args[0]=="left" else (8,16)
            for flag in flags:
                self.user32.mouse_event(flag,0,0,0,0)
        elif kind=="scroll":
            self.user32.mouse_event(0x0800,0,0,(120*args[0]) & 0xffffffff,0)
        elif kind=="media":
            action,step=args
            vk={"volume_up":0xAF,"volume_down":0xAE,"play_pause":0xB3}[action]
            repeats=1 if action=="play_pause" else max(1,min(10,round(step/2)))
            for _ in range(repeats):
                self.user32.keybd_event(vk,0,0,0)
                self.user32.keybd_event(vk,0,2,0)
