"""Controles de Windows. El brillo y el audio se procesan en su propio hilo."""
import ctypes as c
from ctypes import wintypes as w
import threading
import time
import sys

KEYS={'Enter':13,'Backspace':8,'Tab':9,'Escape':27,'Delete':46,
      'Left':37,'Right':39,'Up':38,'Down':40,'Home':36,'End':35,
      'prev':0xB1,'next':0xB0,'play':0xB3}
KEYS.update({'F'+str(i):111+i for i in range(1,13)})

# Define los campos nativos de una pulsación.
class Key(c.Structure):
    _fields_=[('vk',w.WORD),('scan',w.WORD),('flags',w.DWORD),('time',w.DWORD),('extra',c.c_size_t)]

# Reserva el espacio compartido de las variantes de entrada de Windows.
class Payload(c.Union):
    _fields_=[('key',Key),('pad',c.c_byte*(32 if c.sizeof(c.c_void_p)==8 else 24))]

# Asocia el tipo de evento con su carga nativa.
class Input(c.Structure):
    _fields_=[('type',w.DWORD),('data',Payload)]

CHORDS={'tab_left':(0x11,0x21),'tab_right':(0x11,0x22),
        'app_left':(0x10,0x12,0x09),'app_right':(0x12,0x09)}


# Traduce acciones en secuencias de pulsación y liberación, incluidos los modificadores.
def send_key(value):
    if value in CHORDS:
        keys=CHORDS[value]
        # Envía un lote de eventos y comprueba cuántos aceptó Windows.
        def inject(events):
            batch=(Input*len(events))(*(Input(1,Payload(key=Key(vk,0,flag | int(vk in (0x21,0x22)),0,0))) for vk,flag in events))
            if c.windll.user32.SendInput(len(batch),batch,c.sizeof(Input))!=len(batch):
                raise OSError('Windows rechazó el atajo de navegación.')
        try:
            if value.startswith('tab_'):
                # Enviar la combinación completa sin mantener Ctrl entre fotogramas.
                inject([(vk,0) for vk in keys]+[(vk,2) for vk in reversed(keys)])
                return
            inject([(vk,0) for vk in keys[:-1]])
            time.sleep(.025)
            inject([(keys[-1],0),(keys[-1],2)])
            # Dar tiempo al shell para procesar Alt+Tab antes de soltar Alt.
            time.sleep(.09)
        except OSError:
            # Incluso si entró solo la primera mitad de la pulsación.
            try:inject([(vk,2) for vk in reversed(keys)])
            except OSError:pass
            raise
        else:
            inject([(vk,2) for vk in reversed(keys[:-1])])
        return
    if value in KEYS:
        vk,scan,flag=KEYS[value],0,1 if value in ('Left','Right','Up','Down','Delete','Home','End') else 0
    elif len(value)==1 and value.isprintable() and ord(value)<65536:
        vk,scan,flag=0,ord(value),4
    else:raise ValueError('Tecla inválida')
    pair=(Input*2)(*[Input(1,Payload(key=Key(vk,scan,flag|f,0,0))) for f in (0,2)])
    if c.windll.user32.SendInput(2,pair,c.sizeof(Input))!=2:
        raise OSError('Windows rechazó la tecla en la ventana activa.')

# Obtiene identificador y título de la ventana activa para diagnosticar navegación.
def foreground():
    """Consultar solo la ventana activa. El celular vinculado también muestra el título."""
    if sys.platform!='win32':return (0,'')
    user=c.windll.user32
    user.GetForegroundWindow.restype=c.c_void_p
    hwnd=user.GetForegroundWindow()
    if not hwnd:return (0,'')
    buf=c.create_unicode_buffer(180)
    user.GetWindowTextW(c.c_void_p(hwnd),buf,len(buf))
    return int(hwnd),buf.value


# Detecta la proximidad del cursor al borde para mostrar los medidores.
def edge():
    if sys.platform!='win32':return False
    pt=w.POINT()
    user=c.windll.user32
    if not user.GetCursorPos(c.byref(pt)):return False
    gap=round(152*user.GetDpiForSystem()/96) if hasattr(user,"GetDpiForSystem") else 152
    return 0<=pt.x<gap or user.GetSystemMetrics(0)-gap<=pt.x<user.GetSystemMetrics(0)

# Gestiona los niveles físicos de volumen y brillo fuera del hilo de cámara.
class Levels:
    # Inicializa valores, cola y sincronización de niveles.
    def __init__(self):
        self.values={'volume':None,'brightness':None}
        self.pending={}
        self.original={}
        self.target={}
        self.lock=threading.Lock()
        self.active=False
        self.closed=False
        self.errors={}
        if sys.platform=='win32':threading.Thread(target=self.run,daemon=True).start()

    # Aplica un valor absoluto o un incremento al control seleccionado.
    def change(self,k,value,relative=False):
        if k not in self.values:return
        with self.lock:
            if relative:
                base=self.target.get(k,self.values[k])
                if base is None:return
                self.original.setdefault(k,base)
                value+=base
            else:
                self.original.pop(k,None)
            self.pending[k]=self.target[k]=int(max(0,min(100,value)))

    # Acepta el nivel provisional o solicita restaurar el original.
    def finish(self,keep):
        with self.lock:
            if not keep:
                for k,value in self.original.items():
                    self.pending[k]=self.target[k]=value
            self.original.clear()

    # Consume cambios de nivel y sincroniza el estado con los dispositivos.
    def run(self):
        import comtypes
        comtypes.CoInitialize()
        try:
            poll=0
            while not self.closed:
                time.sleep(.09 if self.active else .30)
                if not self.active and not self.pending:continue
                refresh=self.active and time.monotonic()>poll
                if refresh:poll=time.monotonic()+3
                for k in self.values:
                    with self.lock:v=self.pending.pop(k,None)
                    if v is None and not refresh:continue
                    try:
                        if k=='volume':
                            from pycaw.pycaw import AudioUtilities
                            device=AudioUtilities.GetSpeakers()
                            if hasattr(device,'EndpointVolume'):volume=device.EndpointVolume
                            else:
                                from pycaw.pycaw import IAudioEndpointVolume
                                volume=device.Activate(IAudioEndpointVolume._iid_,comtypes.CLSCTX_ALL,None).QueryInterface(IAudioEndpointVolume)
                            if v is not None:volume.SetMasterVolumeLevelScalar(v/100,None)
                            self.values[k]=round(volume.GetMasterVolumeLevelScalar()*100)
                        else:
                            import screen_brightness_control as sbc
                            if v is not None:sbc.set_brightness(v,display=0)
                            self.values[k]=int(sbc.get_brightness(display=0)[0])
                        self.errors.pop(k,None)
                    except Exception:
                        self.values[k]=None
                        self.errors[k]='Sin acceso al brillo del monitor' if k=='brightness' else 'Audio no disponible'
                    finally:
                        with self.lock:
                            if k not in self.pending:self.target.pop(k,None)
        finally:comtypes.CoUninitialize()

# Abre el selector nativo para adjuntar un archivo a un reporte.
def pick_attachment():
    """Selector local de Windows. Nunca aceptar una ruta de archivos desde JS."""
    # Define los campos del diálogo de archivos que espera la API de Windows.
    class OpenFile(c.Structure):
        _fields_=[('size',w.DWORD),('owner',w.HWND),('instance',w.HINSTANCE),
            ('filter',w.LPCWSTR),('custom',w.LPWSTR),('maxCustom',w.DWORD),
            ('index',w.DWORD),('file',w.LPWSTR),('maxFile',w.DWORD),
            ('titleFile',w.LPWSTR),('maxTitle',w.DWORD),('initial',w.LPCWSTR),
            ('title',w.LPCWSTR),('flags',w.DWORD),('offset',w.WORD),('ext',w.WORD),
            ('defaultExt',w.LPCWSTR),('data',c.c_void_p),('hook',c.c_void_p),
            ('template',w.LPCWSTR),('reserved',c.c_void_p),('dwReserved',w.DWORD),
            ('flagsEx',w.DWORD)]
    buf=c.create_unicode_buffer(32768)
    opts=OpenFile()
    opts.size=c.sizeof(opts)
    opts.file=c.cast(buf,w.LPWSTR)
    opts.maxFile=len(buf)
    opts.title='Adjuntar al borrador local'
    opts.flags=0x1000|0x800|0x8|0x80000
    if c.windll.comdlg32.GetOpenFileNameW(c.byref(opts)):return buf.value
