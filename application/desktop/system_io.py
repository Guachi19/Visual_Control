# Documentación original de system_io.py.
"""Controles de Windows. El brillo y el audio se procesan en su propio hilo."""
# Carga ctypes como c para usarlo en este ámbito.
import ctypes as c
# Importa wintypes como w desde ctypes.
from ctypes import wintypes as w
# Carga threading para usarlo en este ámbito.
import threading
# Carga time para usarlo en este ámbito.
import time
# Carga sys para usarlo en este ámbito.
import sys

# Agrupa 14 entradas en un diccionario. Asigna el resultado a «KEYS».
KEYS={'Enter':13,'Backspace':8,'Tab':9,'Escape':27,'Delete':46,
      # Guarda en la clave «'End'» el valor «35».
      'Left':37,'Right':39,'Up':38,'Down':40,'Home':36,'End':35,
      # Guarda en la clave «'play'» el valor «179».
      'prev':0xB1,'next':0xB0,'play':0xB3}
# Llama a «KEYS.update» con «{'F' + str(i): 111 + i for i in range(1, 13)}».
KEYS.update({'F'+str(i):111+i for i in range(1,13)})

# Key — Define los campos nativos de una pulsación.
# Hereda de c.Structure.
class Key(c.Structure):
    # Usa «[('vk', w.WORD), ('scan', w.WORD), ('flags', w.DWORD), ('time', w.DWORD), ('extra', c.c…». Asigna
    # el resultado a «_fields_».
    _fields_=[('vk',w.WORD),('scan',w.WORD),('flags',w.DWORD),('time',w.DWORD),('extra',c.c_size_t)]

# Payload — Reserva el espacio compartido de las variantes de entrada de Windows.
# Hereda de c.Union.
class Payload(c.Union):
    # Usa «[('key', Key), ('pad', c.c_byte * (32 if c.sizeof(c.c_void_p) == 8 else 24))]». Asigna el resultado
    # a «_fields_».
    _fields_=[('key',Key),('pad',c.c_byte*(32 if c.sizeof(c.c_void_p)==8 else 24))]

# Input — Asocia el tipo de evento con su carga nativa.
# Hereda de c.Structure.
class Input(c.Structure):
    # Usa «[('type', w.DWORD), ('data', Payload)]». Asigna el resultado a «_fields_».
    _fields_=[('type',w.DWORD),('data',Payload)]

# Agrupa 4 entradas en un diccionario. Asigna el resultado a «CHORDS».
CHORDS={'tab_left':(0x11,0x21),'tab_right':(0x11,0x22),
        # Guarda en la clave «'app_right'» el valor «(18, 9)».
        'app_left':(0x10,0x12,0x09),'app_right':(0x12,0x09)}


# send_key — Traduce acciones en secuencias de pulsación y liberación, incluidos los modificadores.
# Parámetro value → valor que se desea aplicar.
# Llamadas directas según la ruta que se tome → value.startswith, inject, reversed, time.sleep, len,
# value.isprintable, ord, ValueError, Input * 2, Input, Payload, Key, c.windll.user32.SendInput, c.sizeof,
# OSError.
# Retornos explícitos → None.
def send_key(value):
    # Entra en esta rama si se cumple «value in CHORDS».
    if value in CHORDS:
        # Lee de «CHORDS» la selección «value». Asigna el resultado a «keys».
        keys=CHORDS[value]
        # send_key.inject — Envía un lote de eventos y comprueba cuántos aceptó Windows.
        # Parámetro events → eventos que se deben distribuir.
        # Llamadas directas según la ruta que se tome → Input * len(events), len, Input, Payload, Key, int,
        # c.windll.user32.SendInput, c.sizeof, OSError.
        # Al terminar normalmente devuelve None.
        def inject(events):
            # Llama a «Input * len(events)» con «*(Input(1, Payload(key=Key(vk, 0, flag | int(…». Asigna el
            # resultado a «batch».
            batch=(Input*len(events))(*(Input(1,Payload(key=Key(vk,0,flag | int(vk in (0x21,0x22)),0,0))) for vk,flag in events))
            # Entra en esta rama si se cumple «c.windll.user32.SendInput(len(batch), batch, c.sizeof(Input))
            # != len(batch)».
            if c.windll.user32.SendInput(len(batch),batch,c.sizeof(Input))!=len(batch):
                # Interrumpe el flujo y comunica «OSError('Windows rechazó el atajo de navegación.')».
                raise OSError('Windows rechazó el atajo de navegación.')
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Entra en esta rama si se cumple «value.startswith('tab_')».
            if value.startswith('tab_'):
                # Enviar la combinación completa sin mantener Ctrl entre fotogramas.
                # Llama a «inject» con «[(vk, 0) for vk in keys] + [(vk, 2) for vk in…». Llamadas de esta
                # línea → reversed(keys).
                inject([(vk,0) for vk in keys]+[(vk,2) for vk in reversed(keys)])
                # Termina la función en este punto y devuelve None.
                return
            # Llama a «inject» con «[(vk, 0) for vk in keys[:-1]]».
            inject([(vk,0) for vk in keys[:-1]])
            # Suspende este hilo durante el intervalo indicado mediante «time.sleep» con «0.025».
            time.sleep(.025)
            # Llama a «inject» con «[(keys[-1], 0), (keys[-1], 2)]».
            inject([(keys[-1],0),(keys[-1],2)])
            # Dar tiempo al shell para procesar Alt+Tab antes de soltar Alt.
            # Suspende este hilo durante el intervalo indicado mediante «time.sleep» con «0.09».
            time.sleep(.09)
        # Atiende «OSError» en esta rama.
        except OSError:
            # Incluso si entró solo la primera mitad de la pulsación.
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes. Llama a «inject» con «[(vk,
            # 2) for vk in reversed(keys)]».
            try:inject([(vk,2) for vk in reversed(keys)])
            # Atiende «OSError» en esta rama. Deja esta rama sin acciones adicionales.
            except OSError:pass
            # Vuelve a propagar el error recibido.
            raise
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «inject» con «[(vk, 2) for vk in reversed(keys[:-1])]».
            inject([(vk,2) for vk in reversed(keys[:-1])])
        # Termina la función en este punto y devuelve None.
        return
    # Entra en esta rama si se cumple «value in KEYS».
    if value in KEYS:
        # Usa «(KEYS[value], 0, 1 if value in ('Left', 'Right', 'Up', 'Down', 'Delete', 'Home', 'End')…».
        # Asigna el resultado a «(vk, scan, flag)».
        vk,scan,flag=KEYS[value],0,1 if value in ('Left','Right','Up','Down','Delete','Home','End') else 0
    # Si las ramas anteriores fallaron, comprueba «len(value) == 1 and value.isprintable() and (ord(value) <
    # 65536)».
    elif len(value)==1 and value.isprintable() and ord(value)<65536:
        # Usa «(0, ord(value), 4)». Asigna el resultado a «(vk, scan, flag)».
        vk,scan,flag=0,ord(value),4
    # Interrumpe el flujo y comunica «ValueError('Tecla inválida')».
    else:raise ValueError('Tecla inválida')
    # Llama a «Input * 2» con «*[Input(1, Payload(key=Key(vk, scan, flag | f…». Asigna el resultado a «pair».
    pair=(Input*2)(*[Input(1,Payload(key=Key(vk,scan,flag|f,0,0))) for f in (0,2)])
    # Entra en esta rama si se cumple «c.windll.user32.SendInput(2, pair, c.sizeof(Input)) != 2».
    if c.windll.user32.SendInput(2,pair,c.sizeof(Input))!=2:
        # Interrumpe el flujo y comunica «OSError('Windows rechazó la tecla en la ventana activa.')».
        raise OSError('Windows rechazó la tecla en la ventana activa.')

# foreground — Obtiene identificador y título de la ventana activa para diagnosticar navegación.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → user.GetForegroundWindow, c.create_unicode_buffer,
# user.GetWindowTextW, c.c_void_p, len, int.
# Retornos explícitos → (0, '') o (int(hwnd), buf.value).
def foreground():
    # Documentación original de foreground.
    """Consultar solo la ventana activa. El celular vinculado también muestra el título."""
    # Entra en esta rama si se cumple «sys.platform != 'win32'». Entrega «(0, '')» al código que llamó a la
    # función.
    if sys.platform!='win32':return (0,'')
    # Asigna a «user» la referencia actual de «c.windll.user32».
    user=c.windll.user32
    # Asigna a «user.GetForegroundWindow.restype» la referencia actual de «c.c_void_p».
    user.GetForegroundWindow.restype=c.c_void_p
    # Llama a «user.GetForegroundWindow» sin pasar argumentos. Asigna el resultado a «hwnd».
    hwnd=user.GetForegroundWindow()
    # Entra en esta rama si se cumple «not hwnd». Entrega «(0, '')» al código que llamó a la función.
    if not hwnd:return (0,'')
    # Llama a «c.create_unicode_buffer» con «180». Asigna el resultado a «buf».
    buf=c.create_unicode_buffer(180)
    # Llama a «user.GetWindowTextW» con «c.c_void_p(hwnd), buf, len(buf)».
    user.GetWindowTextW(c.c_void_p(hwnd),buf,len(buf))
    # Entrega «(int(hwnd), buf.value)» al código que llamó a la función.
    return int(hwnd),buf.value


# edge — Detecta la proximidad del cursor al borde para mostrar los medidores.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → w.POINT, user.GetCursorPos, c.byref, hasattr, round,
# user.GetDpiForSystem, user.GetSystemMetrics.
# Retornos explícitos → False o 0 <= pt.x < gap or user.GetSystemMetrics(0) - gap <= pt.x <
# user.GetSystemMetrics(0).
def edge():
    # Entra en esta rama si se cumple «sys.platform != 'win32'». Entrega «False» al código que llamó a la
    # función.
    if sys.platform!='win32':return False
    # Llama a «w.POINT» sin pasar argumentos. Asigna el resultado a «pt».
    pt=w.POINT()
    # Asigna a «user» la referencia actual de «c.windll.user32».
    user=c.windll.user32
    # Entra en esta rama si se cumple «not user.GetCursorPos(c.byref(pt))». Entrega «False» al código que
    # llamó a la función.
    if not user.GetCursorPos(c.byref(pt)):return False
    # Elige «round(152 * user.GetDpiForSystem() / 96)» si se cumple «hasattr(user, 'GetDpiForSystem')» y en
    # otro caso usa «152». Asigna el resultado a «gap».
    gap=round(152*user.GetDpiForSystem()/96) if hasattr(user,"GetDpiForSystem") else 152
    # Entrega «0 <= pt.x < gap or user.GetSystemMetrics(0) - gap <= pt.x < user.GetSystemMetrics(0)» al código
    # que llamó a la función.
    return 0<=pt.x<gap or user.GetSystemMetrics(0)-gap<=pt.x<user.GetSystemMetrics(0)

# Levels — Gestiona los niveles físicos de volumen y brillo fuera del hilo de cámara.
# Métodos definidos aquí → __init__, change, finish, run.
class Levels:
    # Levels.__init__ — Inicializa valores, cola y sincronización de niveles.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.values, self.pending, self.original, self.target, self.lock, self.active,
    # self.closed, self.errors.
    # Llamadas directas según la ruta que se tome → threading.Lock, threading.Thread(target=self.run,
    # daemon=True).start, threading.Thread.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Agrupa 2 entradas en un diccionario. Asigna el resultado a «self.values».
        self.values={'volume':None,'brightness':None}
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.pending».
        self.pending={}
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.original».
        self.original={}
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.target».
        self.target={}
        # Llama a «threading.Lock» sin pasar argumentos. Asigna el resultado a «self.lock».
        self.lock=threading.Lock()
        # Asigna «False» a «self.active».
        self.active=False
        # Asigna «False» a «self.closed».
        self.closed=False
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.errors».
        self.errors={}
        # Entra en esta rama si se cumple «sys.platform == 'win32'». Llama a
        # «threading.Thread(target=self.run, daemon=True).start» sin pasar argumentos.
        if sys.platform=='win32':threading.Thread(target=self.run,daemon=True).start()

    # Levels.change — Aplica un valor absoluto o un incremento al control seleccionado.
    # Parámetro k → nivel que se está ajustando.
    # Parámetro value → valor que se desea aplicar.
    # Parámetro relative por defecto False → indica si el cambio es relativo al valor anterior.
    # Llamadas directas según la ruta que se tome → self.target.get, self.original.setdefault,
    # self.original.pop, int, max, min.
    # Retornos explícitos → None.
    def change(self,k,value,relative=False):
        # Entra en esta rama si se cumple «k not in self.values». Termina la función en este punto y devuelve
        # None.
        if k not in self.values:return
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Entra en esta rama si se cumple «relative».
            if relative:
                # Llama a «self.target.get» con «k, self.values[k]». Asigna el resultado a «base».
                base=self.target.get(k,self.values[k])
                # Entra en esta rama si se cumple «base is None». Termina la función en este punto y devuelve
                # None.
                if base is None:return
                # Llama a «self.original.setdefault» con «k, base».
                self.original.setdefault(k,base)
                # Suma o incorpora «base» y actualiza «value».
                value+=base
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Llama a «self.original.pop» con «k, None».
                self.original.pop(k,None)
            # Convierte el valor a entero mediante «int» con «max(0, min(100, value))». Asigna el resultado a
            # «self.pending[k]» y «self.target[k]».
            self.pending[k]=self.target[k]=int(max(0,min(100,value)))

    # Levels.finish — Acepta el nivel provisional o solicita restaurar el original.
    # Parámetro keep → indica si se conserva el ajuste.
    # Llamadas directas según la ruta que se tome → self.original.items, self.original.clear.
    # Al terminar normalmente devuelve None.
    def finish(self,keep):
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Entra en esta rama si se cumple «not keep».
            if not keep:
                # Recorre «self.original.items()» y asigna cada elemento a «(k, value)».
                for k,value in self.original.items():
                    # Asigna a «self.pending[k]» y «self.target[k]» la referencia actual de «value».
                    self.pending[k]=self.target[k]=value
            # Llama a «self.original.clear» sin pasar argumentos.
            self.original.clear()

    # Levels.run — Consume cambios de nivel y sincroniza el estado con los dispositivos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → comtypes.CoInitialize, time.sleep, time.monotonic,
    # self.pending.pop, AudioUtilities.GetSpeakers, hasattr, device.Activate(IAudioEndpointVolume._iid_,
    # comtypes.CLSCTX_ALL, None).QueryInterface, device.Activate, volume.SetMasterVolumeLevelScalar, round,
    # volume.GetMasterVolumeLevelScalar, sbc.set_brightness, int, sbc.get_brightness, self.errors.pop,
    # self.target.pop, comtypes.CoUninitialize.
    # Al terminar normalmente devuelve None.
    def run(self):
        # Carga comtypes para usarlo en este ámbito.
        import comtypes
        # Llama a «comtypes.CoInitialize» sin pasar argumentos.
        comtypes.CoInitialize()
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Asigna «0» a «poll».
            poll=0
            # Repite el bloque mientras se cumpla «not self.closed».
            while not self.closed:
                # Suspende este hilo durante el intervalo indicado mediante «time.sleep» con «0.09 if
                # self.active else 0.3».
                time.sleep(.09 if self.active else .30)
                # Entra en esta rama si se cumple «not self.active and (not self.pending)». Omite el resto de
                # esta vuelta y pasa a la siguiente.
                if not self.active and not self.pending:continue
                # Evalúa de izquierda a derecha «self.active and time.monotonic() > poll» hasta el primer
                # valor falso. Asigna el resultado a «refresh».
                refresh=self.active and time.monotonic()>poll
                # Entra en esta rama si se cumple «refresh». Combina «time.monotonic()» y «3». Asigna el
                # resultado a «poll».
                if refresh:poll=time.monotonic()+3
                # Recorre «self.values» y asigna cada elemento a «k».
                for k in self.values:
                    # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error. Llama a
                    # «self.pending.pop» con «k, None». Asigna el resultado a «v».
                    with self.lock:v=self.pending.pop(k,None)
                    # Entra en esta rama si se cumple «v is None and (not refresh)». Omite el resto de esta
                    # vuelta y pasa a la siguiente.
                    if v is None and not refresh:continue
                    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                    try:
                        # Entra en esta rama si se cumple «k == 'volume'».
                        if k=='volume':
                            # Importa AudioUtilities desde pycaw.pycaw.
                            from pycaw.pycaw import AudioUtilities
                            # Llama a «AudioUtilities.GetSpeakers» sin pasar argumentos. Asigna el resultado a
                            # «device».
                            device=AudioUtilities.GetSpeakers()
                            # Entra en esta rama si se cumple «hasattr(device, 'EndpointVolume')». Asigna a
                            # «volume» la referencia actual de «device.EndpointVolume».
                            if hasattr(device,'EndpointVolume'):volume=device.EndpointVolume
                            # Sigue esta alternativa si no se tomó la rama anterior.
                            else:
                                # Importa IAudioEndpointVolume desde pycaw.pycaw.
                                from pycaw.pycaw import IAudioEndpointVolume
                                # Llama a «device.Activate(IAudioEndpointVolume._iid_, comtypes.CLSCTX_ALL, …»
                                # con «IAudioEndpointVolume». Asigna el resultado a «volume».
                                volume=device.Activate(IAudioEndpointVolume._iid_,comtypes.CLSCTX_ALL,None).QueryInterface(IAudioEndpointVolume)
                            # Entra en esta rama si se cumple «v is not None». Llama a
                            # «volume.SetMasterVolumeLevelScalar» con «v / 100, None».
                            if v is not None:volume.SetMasterVolumeLevelScalar(v/100,None)
                            # Redondea el valor con la precisión elegida mediante «round» con
                            # «volume.GetMasterVolumeLevelScalar() * 100». Asigna el resultado a
                            # «self.values[k]».
                            self.values[k]=round(volume.GetMasterVolumeLevelScalar()*100)
                        # Sigue esta alternativa si no se tomó la rama anterior.
                        else:
                            # Carga screen_brightness_control como sbc para usarlo en este ámbito.
                            import screen_brightness_control as sbc
                            # Entra en esta rama si se cumple «v is not None». Llama a «sbc.set_brightness»
                            # con «v, display=0».
                            if v is not None:sbc.set_brightness(v,display=0)
                            # Convierte el valor a entero mediante «int» con
                            # «sbc.get_brightness(display=0)[0]». Asigna el resultado a «self.values[k]».
                            self.values[k]=int(sbc.get_brightness(display=0)[0])
                        # Llama a «self.errors.pop» con «k, None».
                        self.errors.pop(k,None)
                    # Atiende «Exception» en esta rama.
                    except Exception:
                        # Deja «self.values[k]» sin un valor activo (None).
                        self.values[k]=None
                        # Elige «'Sin acceso al brillo del monitor'» si se cumple «k == 'brightness'» y en
                        # otro caso usa «'Audio no disponible'». Asigna el resultado a «self.errors[k]».
                        self.errors[k]='Sin acceso al brillo del monitor' if k=='brightness' else 'Audio no disponible'
                    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
                    finally:
                        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
                        with self.lock:
                            # Entra en esta rama si se cumple «k not in self.pending». Llama a
                            # «self.target.pop» con «k, None».
                            if k not in self.pending:self.target.pop(k,None)
        # Llama a «comtypes.CoUninitialize» sin pasar argumentos.
        finally:comtypes.CoUninitialize()

# pick_attachment — Abre el selector nativo para adjuntar un archivo a un reporte.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → c.create_unicode_buffer, OpenFile, c.sizeof, c.cast, len,
# c.windll.comdlg32.GetOpenFileNameW, c.byref.
# Retornos explícitos → buf.value.
def pick_attachment():
    # Documentación original de pick_attachment.
    """Selector local de Windows. Nunca aceptar una ruta de archivos desde JS."""
    # pick_attachment.OpenFile — Define los campos del diálogo de archivos que espera la API de Windows.
    # Hereda de c.Structure.
    class OpenFile(c.Structure):
        # Usa «[('size', w.DWORD), ('owner', w.HWND), ('instance', w.HINSTANCE), ('filter', w.LPCWSTR)…».
        # Asigna el resultado a «_fields_».
        _fields_=[('size',w.DWORD),('owner',w.HWND),('instance',w.HINSTANCE),
            # Continúa la expresión de pick_attachment.OpenFile con
            # «('filter',w.LPCWSTR),('custom',w.LPWSTR),('maxCustom',w.DWORD),».
            ('filter',w.LPCWSTR),('custom',w.LPWSTR),('maxCustom',w.DWORD),
            # Continúa la expresión de pick_attachment.OpenFile con
            # «('index',w.DWORD),('file',w.LPWSTR),('maxFile',w.DWORD),».
            ('index',w.DWORD),('file',w.LPWSTR),('maxFile',w.DWORD),
            # Continúa la expresión de pick_attachment.OpenFile con
            # «('titleFile',w.LPWSTR),('maxTitle',w.DWORD),('initial',w.LPCWSTR),».
            ('titleFile',w.LPWSTR),('maxTitle',w.DWORD),('initial',w.LPCWSTR),
            # Continúa la expresión de pick_attachment.OpenFile con
            # «('title',w.LPCWSTR),('flags',w.DWORD),('offset',w.WORD),('ext',w.…».
            ('title',w.LPCWSTR),('flags',w.DWORD),('offset',w.WORD),('ext',w.WORD),
            # Continúa la expresión de pick_attachment.OpenFile con
            # «('defaultExt',w.LPCWSTR),('data',c.c_void_p),('hook',c.c_void_p),».
            ('defaultExt',w.LPCWSTR),('data',c.c_void_p),('hook',c.c_void_p),
            # Continúa la expresión de pick_attachment.OpenFile con
            # «('template',w.LPCWSTR),('reserved',c.c_void_p),('dwReserved',w.DW…».
            ('template',w.LPCWSTR),('reserved',c.c_void_p),('dwReserved',w.DWORD),
            # Continúa la expresión de pick_attachment.OpenFile con «('flagsEx',w.DWORD)]».
            ('flagsEx',w.DWORD)]
    # Llama a «c.create_unicode_buffer» con «32768». Asigna el resultado a «buf».
    buf=c.create_unicode_buffer(32768)
    # Llama a «OpenFile» sin pasar argumentos. Asigna el resultado a «opts».
    opts=OpenFile()
    # Llama a «c.sizeof» con «opts». Asigna el resultado a «opts.size».
    opts.size=c.sizeof(opts)
    # Llama a «c.cast» con «buf, w.LPWSTR». Asigna el resultado a «opts.file».
    opts.file=c.cast(buf,w.LPWSTR)
    # Cuenta los elementos mediante «len» con «buf». Asigna el resultado a «opts.maxFile».
    opts.maxFile=len(buf)
    # Asigna «'Adjuntar al borrador local'» a «opts.title».
    opts.title='Adjuntar al borrador local'
    # Opera con «4096 | 2048 | 8» y «524288». Asigna el resultado a «opts.flags».
    opts.flags=0x1000|0x800|0x8|0x80000
    # Entra en esta rama si se cumple «c.windll.comdlg32.GetOpenFileNameW(c.byref(opts))». Entrega «buf.value»
    # al código que llamó a la función.
    if c.windll.comdlg32.GetOpenFileNameW(c.byref(opts)):return buf.value
