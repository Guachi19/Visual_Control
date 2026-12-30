"""Teclado flotante. Solo consulta posición y tipo del control, nunca su texto."""
import ctypes as c
from ctypes import wintypes as w
import queue
import sys
import threading


# Representa la información nativa de foco y cursor de texto.
class GuiInfo(c.Structure):
    _fields_ = [('cbSize', w.DWORD), ('flags', w.DWORD)] + [
        (name, w.HWND) for name in ('active','focus','capture','menu','move','caret')
    ] + [('rect', w.RECT)]


# Obtiene el área útil que excluye la barra de tareas.
def work_area():
    area = w.RECT()
    if sys.platform == 'win32':
        user = c.windll.user32
        if user.SystemParametersInfoW(48, 0, c.byref(area), 0):
            return area.left, area.top, area.right, area.bottom
        return 0, 0, user.GetSystemMetrics(0), user.GetSystemMetrics(1)
    return 0, 0, 1920, 1080


# Calcula el panel superior o inferior y reduce la zona interactiva al tirador al plegar.
def keyboard_bounds(area, side, folded=False):
    left, top, right, bottom = area
    if folded:
        # El área física de la ventana se reduce al tirador, el resto deja pasar clics.
        dpi = c.windll.user32.GetDpiForSystem()/96 if sys.platform == 'win32' else 1
        w, h = min(right-left, round(224*dpi)), min(bottom-top, round(76*dpi))
        return [left+(right-left-w)//2, bottom-h, w, h]
    height = round((bottom-top)*.47)
    return [left, top if side=='top' else bottom-height, right-left, height]


# Comprueba si una coordenada cae en el rectángulo dado.
def contains(rect, point):
    x, y = point
    return rect.left <= x < rect.right and rect.top <= y < rect.bottom


# Consulta la línea del cursor de escritura que Windows expone de forma nativa.
def native_line(user, click):
    info = GuiInfo(cbSize=c.sizeof(GuiInfo))
    if not user.GetGUIThreadInfo(0, c.byref(info)) or not info.caret:
        return None
    hwnd = w.HWND(info.caret)
    rect = w.RECT()
    if click and (not user.GetWindowRect(hwnd, c.byref(rect)) or not contains(rect, click)):
        return None
    pt = w.POINT(info.rect.left, info.rect.top)
    height = info.rect.bottom - info.rect.top
    if height > 0 and user.ClientToScreen(hwnd, c.byref(pt)):
        # Un proveedor web puede conservar un cursor obsoleto al perder el foco.
        if not click or abs(click[1]-pt.y) <= max(48, 2*height):
            return pt.y, pt.y + height
    return None


# Busca la línea mediante accesibilidad cuando el editor no ofrece el cursor nativo.
def accessible_line(automation, types, click):
    element = automation.GetFocusedElement()
    if not element or not element.CurrentIsEnabled:
        return None
    box = element.CurrentBoundingRectangle
    if click and not contains(box, click):
        return None
    # UIA_EditControlTypeId, UIA_DocumentControlTypeId.
    kind = element.CurrentControlType
    if kind not in (50004, 50030):
        return None
    if element.GetCurrentPropertyValue(30046) is True:  # ValueIsReadOnly
        return None
    # TextPattern2 reconoce también editores que no exponen un caret de Win32.
    try:
        raw = element.GetCurrentPattern(10024)
        if raw:
            active, caret = raw.QueryInterface(types.IUIAutomationTextPattern2).GetCaretRange()
            if active and caret:
                bounds = caret.GetBoundingRectangles()
                if not bounds:
                    caret.ExpandToEnclosingUnit(3)  # TextUnit_Line
                    bounds = caret.GetBoundingRectangles()
                if bounds and len(bounds) >= 4 and bounds[3] > 0:
                    return round(bounds[1]), round(bounds[1]+bounds[3])
    except Exception:
        pass  # Algunos proveedores de UI Automation solo exponen el campo.
    if kind == 50004:
        if click:
            return click[1], click[1]+1
        if 0 < box.bottom-box.top <= 100:
            return box.top, box.bottom
    return None


# Aísla las consultas de accesibilidad en otro hilo para no bloquear el puntero.
def read_lines(requests, results):
    """Aislar las llamadas COM de aplicaciones lentas del detector y de la interfaz."""
    try:
        import comtypes
        comtypes.CoInitialize()
    except (ImportError, OSError):
        comtypes = None
    automation = types = None
    try:
        while True:
            item = requests.get()
            if item is None:
                return
            token, click = item
            line = None
            try:
                line = native_line(c.windll.user32, click)
                if line is None and comtypes:
                    if types is None:
                        from comtypes.client import CreateObject, GetModule
                        types = GetModule('UIAutomationCore.dll')
                        automation = CreateObject(types.CUIAutomation, interface=types.IUIAutomation)
                    if automation:
                        line = accessible_line(automation, types, click)
            except Exception:
                # Sin información de accesibilidad queda disponible el cambio manual.
                pass
            results.put((token, line))
    finally:
        if comtypes:
            comtypes.CoUninitialize()


# Decide cuándo desplegar el teclado y en qué borde evitará tapar lo escrito.
class KeyboardDock:
    # Prepara la geometría y las colas para respuestas asíncronas.
    def __init__(self):
        self.active = self.folded = False
        self.side = 'bottom'
        self.area = work_area()
        self.last_line = self.override = None
        self.token = 0
        self.requests = queue.Queue()
        self.results = queue.Queue()
        self.worker = None
        self.busy = False
        self.due = self.retry_until = self.ignore_until = 0
        self.click = None
        self.press_origin = None
        self.dragged = False

    # Invalida consultas al cambiar la activación del teclado.
    def reset(self, active):
        self.active = active
        if active and sys.platform=='win32':
            c.windll.user32.GetAsyncKeyState(1)  # Consumir el clic que abrió la ventana.
        self.folded = False
        self.token += 1
        self.click = self.override = self.last_line = None
        self.side = 'bottom'
        self.due = self.ignore_until = 0
        self.press_origin = None
        self.dragged = False

    # Despliega el teclado para recibir pulsaciones.
    def expand(self):
        self.token += 1
        self.folded = False
        self.press_origin = None
        self.dragged = False
        self.click = None
        self.due = 0
        self.area = work_area()

    # Conserva un tirador y evita que el mismo clic vuelva a abrirlo.
    def fold(self, now):
        self.token += 1
        self.folded = True
        self.override = self.click = None
        self.press_origin = None
        self.dragged = False
        self.ignore_until = now + .16
        if sys.platform == 'win32':
            c.windll.user32.GetAsyncKeyState(1)  # descartar el clic de Ocultar

    # Cambia el borde elegido para el teclado.
    def move(self):
        self.side = 'top' if self.side=='bottom' else 'bottom'
        self.override = self.last_line

    # Pide información del campo tras un clic válido fuera del panel.
    def clicked(self, xy, now):
        if not self.active:
            return
        if not self.folded:
            x,y,wid,ht = keyboard_bounds(self.area, self.side)
            if not (x <= xy[0] < x+wid and y <= xy[1] < y+ht):
                self.fold(now)
            return
        if now < self.ignore_until:
            return
        self.token += 1
        self.click = xy
        self.due, self.retry_until = now+.07, now+.55

    # Ignora respuestas antiguas mediante el identificador de consulta y elige el borde según la
    # línea de texto.
    def apply(self, token, line):
        if token != self.token or not self.active or not line:
            return
        top, bottom = line
        if bottom <= self.area[1] or top >= self.area[3]:
            return
        self.folded = False
        self.click = None
        self.last_line = line
        if self.override and abs(self.override[0]-top) < 6:
            return
        self.override = None
        # No saltar entre bordes al escribir por el centro de la pantalla.
        _, y, _, h = keyboard_bounds(self.area, self.side)
        if bottom+16 > y and top-16 < y+h:
            self.side = 'top' if top+bottom >= self.area[1]+self.area[3] else 'bottom'

    # Sigue la pulsación física y distingue el clic de un desplazamiento.
    def observe_button(self, pressed, xy, now):
        if self.press_origin is None:
            self.press_origin = xy
        if any(abs(x-y)>6 for x,y in zip(self.press_origin, xy)):
            self.dragged = True
        if not pressed:
            if not self.dragged:
                self.clicked(xy, now)
            self.press_origin = None
            self.dragged = False

    # Combina las consultas resueltas con el estado actual de los botones.
    def poll(self, now):
        if not self.active or sys.platform != 'win32':
            return
        user = c.windll.user32
        key = user.GetAsyncKeyState(1)
        if key & 0x8001 or self.press_origin is not None:
            pt = w.POINT()
            if user.GetCursorPos(c.byref(pt)):
                self.observe_button(bool(key & 0x8000), (pt.x, pt.y), now)
        if self.busy and not self.results.empty():
            self.busy = False
            self.apply(*self.results.get_nowait())
        if self.busy or now < self.due:
            return
        if self.folded and (not self.click or now > self.retry_until):
            return
        self.area = work_area()
        self.due = now + (.15 if self.folded else .26)
        if self.worker is None:
            self.worker = threading.Thread(target=read_lines, args=(self.requests,self.results),
                                           daemon=True, name='VC-caret')
            self.worker.start()
        self.busy = True
        self.requests.put((self.token, self.click))

    # Termina el trabajo auxiliar de accesibilidad.
    def close(self):
        if self.worker:
            self.requests.put(None)
