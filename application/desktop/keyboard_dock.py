# Documentación original de keyboard_dock.py.
"""Teclado flotante. Solo consulta posición y tipo del control, nunca su texto."""
# Carga ctypes como c para usarlo en este ámbito.
import ctypes as c
# Importa wintypes como w desde ctypes.
from ctypes import wintypes as w
# Carga queue para usarlo en este ámbito.
import queue
# Carga sys para usarlo en este ámbito.
import sys
# Carga threading para usarlo en este ámbito.
import threading


# GuiInfo — Representa la información nativa de foco y cursor de texto.
# Hereda de c.Structure.
class GuiInfo(c.Structure):
    # Combina «[('cbSize', w.DWORD), ('flags', w.DWORD)] + [(name, w.HWND) for name in ('active', 'foc…» y
    # «[('rect', w.RECT)]». Asigna el resultado a «_fields_».
    _fields_ = [('cbSize', w.DWORD), ('flags', w.DWORD)] + [
        # Continúa la expresión de GuiInfo con «(name, w.HWND) for name in
        # ('active','focus','capture','menu','mo…».
        (name, w.HWND) for name in ('active','focus','capture','menu','move','caret')
    # Termina la expresión abierta en las líneas anteriores.
    ] + [('rect', w.RECT)]


# work_area — Obtiene el área útil que excluye la barra de tareas.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → w.RECT, user.SystemParametersInfoW, c.byref,
# user.GetSystemMetrics.
# Retornos explícitos → (area.left, area.top, area.right, area.bottom) o (0, 0, user.GetSystemMetrics(0),
# user.GetSystemMetrics(1)) o (0, 0, 1920, 1080).
def work_area():
    # Llama a «w.RECT» sin pasar argumentos. Asigna el resultado a «area».
    area = w.RECT()
    # Entra en esta rama si se cumple «sys.platform == 'win32'».
    if sys.platform == 'win32':
        # Asigna a «user» la referencia actual de «c.windll.user32».
        user = c.windll.user32
        # Entra en esta rama si se cumple «user.SystemParametersInfoW(48, 0, c.byref(area), 0)».
        if user.SystemParametersInfoW(48, 0, c.byref(area), 0):
            # Entrega «(area.left, area.top, area.right, area.bottom)» al código que llamó a la función.
            return area.left, area.top, area.right, area.bottom
        # Entrega «(0, 0, user.GetSystemMetrics(0), user.GetSystemMetrics(1))» al código que llamó a la
        # función.
        return 0, 0, user.GetSystemMetrics(0), user.GetSystemMetrics(1)
    # Entrega «(0, 0, 1920, 1080)» al código que llamó a la función.
    return 0, 0, 1920, 1080


# keyboard_bounds — Calcula el panel superior o inferior y reduce la zona interactiva al tirador al plegar.
# Parámetro area → espacio de trabajo disponible para el teclado.
# Parámetro side → lado elegido para la operación.
# Parámetro folded por defecto False → indica si el teclado está contraído.
# Llamadas directas según la ruta que se tome → c.windll.user32.GetDpiForSystem, min, round.
# Retornos explícitos → [left + (right - left - w) // 2, bottom - h, w, h] o [left, top if side == 'top' else
# bottom - height, right - left, height].
def keyboard_bounds(area, side, folded=False):
    # Asigna a «(left, top, right, bottom)» la referencia actual de «area».
    left, top, right, bottom = area
    # Entra en esta rama si se cumple «folded».
    if folded:
        # El área física de la ventana se reduce al tirador, el resto deja pasar clics.
        # Elige «c.windll.user32.GetDpiForSystem() / 96» si se cumple «sys.platform == 'win32'» y en otro caso
        # usa «1». Asigna el resultado a «dpi».
        dpi = c.windll.user32.GetDpiForSystem()/96 if sys.platform == 'win32' else 1
        # Usa «(min(right - left, round(224 * dpi)), min(bottom - top, round(76 * dpi)))». Asigna el resultado
        # a «(w, h)».
        w, h = min(right-left, round(224*dpi)), min(bottom-top, round(76*dpi))
        # Entrega «[left + (right - left - w) // 2, bottom - h, w, h]» al código que llamó a la función.
        return [left+(right-left-w)//2, bottom-h, w, h]
    # Redondea el valor con la precisión elegida mediante «round» con «(bottom - top) * 0.47». Asigna el
    # resultado a «height».
    height = round((bottom-top)*.47)
    # Entrega «[left, top if side == 'top' else bottom - height, right - left, height]» al código que llamó a
    # la función.
    return [left, top if side=='top' else bottom-height, right-left, height]


# contains — Comprueba si una coordenada cae en el rectángulo dado.
# Parámetro rect → límites del rectángulo.
# Parámetro point → posición de referencia del puntero.
# Retornos explícitos → rect.left <= x < rect.right and rect.top <= y < rect.bottom.
def contains(rect, point):
    # Asigna a «(x, y)» la referencia actual de «point».
    x, y = point
    # Entrega «rect.left <= x < rect.right and rect.top <= y < rect.bottom» al código que llamó a la función.
    return rect.left <= x < rect.right and rect.top <= y < rect.bottom


# native_line — Consulta la línea del cursor de escritura que Windows expone de forma nativa.
# Parámetro user → interfaz Win32 para consultar la posición del cursor de texto.
# Parámetro click → ubicación donde se hizo clic.
# Llamadas directas según la ruta que se tome → GuiInfo, c.sizeof, user.GetGUIThreadInfo, c.byref, w.HWND,
# w.RECT, user.GetWindowRect, contains, w.POINT, user.ClientToScreen, abs, max.
# Retornos explícitos → None o (pt.y, pt.y + height).
def native_line(user, click):
    # Llama a «GuiInfo» con «cbSize=c.sizeof(GuiInfo)». Asigna el resultado a «info».
    info = GuiInfo(cbSize=c.sizeof(GuiInfo))
    # Entra en esta rama si se cumple «not user.GetGUIThreadInfo(0, c.byref(info)) or not info.caret».
    if not user.GetGUIThreadInfo(0, c.byref(info)) or not info.caret:
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Llama a «w.HWND» con «info.caret». Asigna el resultado a «hwnd».
    hwnd = w.HWND(info.caret)
    # Llama a «w.RECT» sin pasar argumentos. Asigna el resultado a «rect».
    rect = w.RECT()
    # Entra en esta rama si se cumple «click and (not user.GetWindowRect(hwnd, c.byref(rect)) or not
    # contains(rect, click))».
    if click and (not user.GetWindowRect(hwnd, c.byref(rect)) or not contains(rect, click)):
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Llama a «w.POINT» con «info.rect.left, info.rect.top». Asigna el resultado a «pt».
    pt = w.POINT(info.rect.left, info.rect.top)
    # Calcula la diferencia entre «info.rect.bottom» y «info.rect.top». Asigna el resultado a «height».
    height = info.rect.bottom - info.rect.top
    # Entra en esta rama si se cumple «height > 0 and user.ClientToScreen(hwnd, c.byref(pt))».
    if height > 0 and user.ClientToScreen(hwnd, c.byref(pt)):
        # Un proveedor web puede conservar un cursor obsoleto al perder el foco.
        # Entra en esta rama si se cumple «not click or abs(click[1] - pt.y) <= max(48, 2 * height)».
        if not click or abs(click[1]-pt.y) <= max(48, 2*height):
            # Entrega «(pt.y, pt.y + height)» al código que llamó a la función.
            return pt.y, pt.y + height
    # Termina esta llamada sin entregar un valor distinto de None.
    return None


# accessible_line — Busca la línea mediante accesibilidad cuando el editor no ofrece el cursor nativo.
# Parámetro automation → interfaz de accesibilidad de Windows.
# Parámetro types → tipos de Windows UI Automation.
# Parámetro click → ubicación donde se hizo clic.
# Llamadas directas según la ruta que se tome → automation.GetFocusedElement, contains,
# element.GetCurrentPropertyValue, element.GetCurrentPattern,
# raw.QueryInterface(types.IUIAutomationTextPattern2).GetCaretRange, raw.QueryInterface,
# caret.GetBoundingRectangles, caret.ExpandToEnclosingUnit, len, round.
# Retornos explícitos → None o (round(bounds[1]), round(bounds[1] + bounds[3])) o (click[1], click[1] + 1) o
# (box.top, box.bottom).
def accessible_line(automation, types, click):
    # Llama a «automation.GetFocusedElement» sin pasar argumentos. Asigna el resultado a «element».
    element = automation.GetFocusedElement()
    # Entra en esta rama si se cumple «not element or not element.CurrentIsEnabled».
    if not element or not element.CurrentIsEnabled:
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Asigna a «box» la referencia actual de «element.CurrentBoundingRectangle».
    box = element.CurrentBoundingRectangle
    # Entra en esta rama si se cumple «click and (not contains(box, click))».
    if click and not contains(box, click):
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # UIA_EditControlTypeId, UIA_DocumentControlTypeId.
    # Asigna a «kind» la referencia actual de «element.CurrentControlType».
    kind = element.CurrentControlType
    # Entra en esta rama si se cumple «kind not in (50004, 50030)».
    if kind not in (50004, 50030):
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Entra en esta rama si se cumple «element.GetCurrentPropertyValue(30046) is True».
    if element.GetCurrentPropertyValue(30046) is True:  # ValueIsReadOnly
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # TextPattern2 reconoce también editores que no exponen un caret de Win32.
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Llama a «element.GetCurrentPattern» con «10024». Asigna el resultado a «raw».
        raw = element.GetCurrentPattern(10024)
        # Entra en esta rama si se cumple «raw».
        if raw:
            # Llama a «raw.QueryInterface(types.IUIAutomationTextPattern2).GetCaretRange» sin pasar
            # argumentos. Asigna el resultado a «(active, caret)».
            active, caret = raw.QueryInterface(types.IUIAutomationTextPattern2).GetCaretRange()
            # Entra en esta rama si se cumple «active and caret».
            if active and caret:
                # Llama a «caret.GetBoundingRectangles» sin pasar argumentos. Asigna el resultado a «bounds».
                bounds = caret.GetBoundingRectangles()
                # Entra en esta rama si se cumple «not bounds».
                if not bounds:
                    # Llama a «caret.ExpandToEnclosingUnit» con «3».
                    caret.ExpandToEnclosingUnit(3)  # TextUnit_Line
                    # Llama a «caret.GetBoundingRectangles» sin pasar argumentos. Asigna el resultado a
                    # «bounds».
                    bounds = caret.GetBoundingRectangles()
                # Entra en esta rama si se cumple «bounds and len(bounds) >= 4 and (bounds[3] > 0)».
                if bounds and len(bounds) >= 4 and bounds[3] > 0:
                    # Entrega «(round(bounds[1]), round(bounds[1] + bounds[3]))» al código que llamó a la
                    # función.
                    return round(bounds[1]), round(bounds[1]+bounds[3])
    # Atiende «Exception» en esta rama.
    except Exception:
        # Deja esta rama sin acciones adicionales.
        pass  # Algunos proveedores de UI Automation solo exponen el campo.
    # Entra en esta rama si se cumple «kind == 50004».
    if kind == 50004:
        # Entra en esta rama si se cumple «click».
        if click:
            # Entrega «(click[1], click[1] + 1)» al código que llamó a la función.
            return click[1], click[1]+1
        # Entra en esta rama si se cumple «0 < box.bottom - box.top <= 100».
        if 0 < box.bottom-box.top <= 100:
            # Entrega «(box.top, box.bottom)» al código que llamó a la función.
            return box.top, box.bottom
    # Termina esta llamada sin entregar un valor distinto de None.
    return None


# read_lines — Aísla las consultas de accesibilidad en otro hilo para no bloquear el puntero.
# Parámetro requests → cola de peticiones pendientes.
# Parámetro results → resultados que entrega el detector.
# Llamadas directas según la ruta que se tome → comtypes.CoInitialize, requests.get, native_line, GetModule,
# CreateObject, accessible_line, results.put, comtypes.CoUninitialize.
# Retornos explícitos → None.
def read_lines(requests, results):
    # Documentación original de read_lines.
    """Aislar las llamadas COM de aplicaciones lentas del detector y de la interfaz."""
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Carga comtypes para usarlo en este ámbito.
        import comtypes
        # Llama a «comtypes.CoInitialize» sin pasar argumentos.
        comtypes.CoInitialize()
    # Atiende «(ImportError, OSError)» en esta rama.
    except (ImportError, OSError):
        # Deja «comtypes» sin un valor activo (None).
        comtypes = None
    # Deja «automation» y «types» sin un valor activo (None).
    automation = types = None
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Repite el bloque mientras se cumpla «True».
        while True:
            # Llama a «requests.get» sin pasar argumentos. Asigna el resultado a «item».
            item = requests.get()
            # Entra en esta rama si se cumple «item is None».
            if item is None:
                # Termina la función en este punto y devuelve None.
                return
            # Asigna a «(token, click)» la referencia actual de «item».
            token, click = item
            # Deja «line» sin un valor activo (None).
            line = None
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Llama a «native_line» con «user ← c.windll.user32, click». Asigna el resultado a «line».
                line = native_line(c.windll.user32, click)
                # Entra en esta rama si se cumple «line is None and comtypes».
                if line is None and comtypes:
                    # Entra en esta rama si se cumple «types is None».
                    if types is None:
                        # Importa CreateObject, GetModule desde comtypes.client.
                        from comtypes.client import CreateObject, GetModule
                        # Llama a «GetModule» con «'UIAutomationCore.dll'». Asigna el resultado a «types».
                        types = GetModule('UIAutomationCore.dll')
                        # Llama a «CreateObject» con «types.CUIAutomation, interface=types.IUIAutomation».
                        # Asigna el resultado a «automation».
                        automation = CreateObject(types.CUIAutomation, interface=types.IUIAutomation)
                    # Entra en esta rama si se cumple «automation».
                    if automation:
                        # Llama a «accessible_line» con «automation, types, click». Asigna el resultado a
                        # «line».
                        line = accessible_line(automation, types, click)
            # Atiende «Exception» en esta rama.
            except Exception:
                # Sin información de accesibilidad queda disponible el cambio manual.
                # Deja esta rama sin acciones adicionales.
                pass
            # Encola el mensaje para el consumidor mediante «results.put» con «(token, line)».
            results.put((token, line))
    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
    finally:
        # Entra en esta rama si se cumple «comtypes».
        if comtypes:
            # Llama a «comtypes.CoUninitialize» sin pasar argumentos.
            comtypes.CoUninitialize()


# KeyboardDock — Decide cuándo desplegar el teclado y en qué borde evitará tapar lo escrito.
# Métodos definidos aquí → __init__, reset, expand, fold, move, clicked, apply, observe_button, poll, close.
class KeyboardDock:
    # KeyboardDock.__init__ — Prepara la geometría y las colas para respuestas asíncronas.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.active, self.folded, self.side, self.area, self.last_line, self.override,
    # self.token, self.requests, self.results, self.worker, self.busy, self.due, self.retry_until,
    # self.ignore_until, self.click, self.press_origin, self.dragged.
    # Llamadas directas según la ruta que se tome → work_area, queue.Queue.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Asigna «False» a «self.active» y «self.folded».
        self.active = self.folded = False
        # Asigna «'bottom'» a «self.side».
        self.side = 'bottom'
        # Llama a «work_area» sin pasar argumentos. Asigna el resultado a «self.area».
        self.area = work_area()
        # Deja «self.last_line» y «self.override» sin un valor activo (None).
        self.last_line = self.override = None
        # Asigna «0» a «self.token».
        self.token = 0
        # Llama a «queue.Queue» sin pasar argumentos. Asigna el resultado a «self.requests».
        self.requests = queue.Queue()
        # Llama a «queue.Queue» sin pasar argumentos. Asigna el resultado a «self.results».
        self.results = queue.Queue()
        # Deja «self.worker» sin un valor activo (None).
        self.worker = None
        # Asigna «False» a «self.busy».
        self.busy = False
        # Asigna «0» a «self.due» y «self.retry_until» y «self.ignore_until».
        self.due = self.retry_until = self.ignore_until = 0
        # Deja «self.click» sin un valor activo (None).
        self.click = None
        # Deja «self.press_origin» sin un valor activo (None).
        self.press_origin = None
        # Asigna «False» a «self.dragged».
        self.dragged = False

    # KeyboardDock.reset — Invalida consultas al cambiar la activación del teclado.
    # Parámetro active → estado de activación.
    # Puede modificar self.active, self.folded, self.token, self.click, self.override, self.last_line,
    # self.side, self.due, self.ignore_until, self.press_origin, self.dragged.
    # Llamadas directas según la ruta que se tome → c.windll.user32.GetAsyncKeyState.
    # Al terminar normalmente devuelve None.
    def reset(self, active):
        # Asigna a «self.active» la referencia actual de «active».
        self.active = active
        # Entra en esta rama si se cumple «active and sys.platform == 'win32'».
        if active and sys.platform=='win32':
            # Llama a «c.windll.user32.GetAsyncKeyState» con «1».
            c.windll.user32.GetAsyncKeyState(1)  # Consumir el clic que abrió la ventana.
        # Asigna «False» a «self.folded».
        self.folded = False
        # Suma o incorpora «1» y actualiza «self.token».
        self.token += 1
        # Deja «self.click» y «self.override» y «self.last_line» sin un valor activo (None).
        self.click = self.override = self.last_line = None
        # Asigna «'bottom'» a «self.side».
        self.side = 'bottom'
        # Asigna «0» a «self.due» y «self.ignore_until».
        self.due = self.ignore_until = 0
        # Deja «self.press_origin» sin un valor activo (None).
        self.press_origin = None
        # Asigna «False» a «self.dragged».
        self.dragged = False

    # KeyboardDock.expand — Despliega el teclado para recibir pulsaciones.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.token, self.folded, self.press_origin, self.dragged, self.click, self.due,
    # self.area.
    # Llamadas directas según la ruta que se tome → work_area.
    # Al terminar normalmente devuelve None.
    def expand(self):
        # Suma o incorpora «1» y actualiza «self.token».
        self.token += 1
        # Asigna «False» a «self.folded».
        self.folded = False
        # Deja «self.press_origin» sin un valor activo (None).
        self.press_origin = None
        # Asigna «False» a «self.dragged».
        self.dragged = False
        # Deja «self.click» sin un valor activo (None).
        self.click = None
        # Asigna «0» a «self.due».
        self.due = 0
        # Llama a «work_area» sin pasar argumentos. Asigna el resultado a «self.area».
        self.area = work_area()

    # KeyboardDock.fold — Conserva un tirador y evita que el mismo clic vuelva a abrirlo.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.token, self.folded, self.override, self.click, self.press_origin, self.dragged,
    # self.ignore_until.
    # Llamadas directas según la ruta que se tome → c.windll.user32.GetAsyncKeyState.
    # Al terminar normalmente devuelve None.
    def fold(self, now):
        # Suma o incorpora «1» y actualiza «self.token».
        self.token += 1
        # Asigna «True» a «self.folded».
        self.folded = True
        # Deja «self.override» y «self.click» sin un valor activo (None).
        self.override = self.click = None
        # Deja «self.press_origin» sin un valor activo (None).
        self.press_origin = None
        # Asigna «False» a «self.dragged».
        self.dragged = False
        # Combina «now» y «0.16». Asigna el resultado a «self.ignore_until».
        self.ignore_until = now + .16
        # Entra en esta rama si se cumple «sys.platform == 'win32'».
        if sys.platform == 'win32':
            # Llama a «c.windll.user32.GetAsyncKeyState» con «1».
            c.windll.user32.GetAsyncKeyState(1)  # descartar el clic de Ocultar

    # KeyboardDock.move — Cambia el borde elegido para el teclado.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.side, self.override.
    # Al terminar normalmente devuelve None.
    def move(self):
        # Elige «'top'» si se cumple «self.side == 'bottom'» y en otro caso usa «'bottom'». Asigna el
        # resultado a «self.side».
        self.side = 'top' if self.side=='bottom' else 'bottom'
        # Asigna a «self.override» la referencia actual de «self.last_line».
        self.override = self.last_line

    # KeyboardDock.clicked — Pide información del campo tras un clic válido fuera del panel.
    # Parámetro xy → coordenadas del cursor.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.token, self.click, self.due, self.retry_until.
    # Llamadas directas según la ruta que se tome → keyboard_bounds, self.fold.
    # Retornos explícitos → None.
    def clicked(self, xy, now):
        # Entra en esta rama si se cumple «not self.active».
        if not self.active:
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «not self.folded».
        if not self.folded:
            # Llama a «keyboard_bounds» con «area ← self.area, side ← self.side». Asigna el resultado a «(x,
            # y, wid, ht)».
            x,y,wid,ht = keyboard_bounds(self.area, self.side)
            # Comprueba si las coordenadas del clic caen fuera del ancho o alto de la ventana del teclado.
            if not (x <= xy[0] < x+wid and y <= xy[1] < y+ht):
                # Pliega el teclado para dejar el resto del escritorio accesible al puntero.
                self.fold(now)
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «now < self.ignore_until».
        if now < self.ignore_until:
            # Termina la función en este punto y devuelve None.
            return
        # Cada clic tiene su propio identificador. Si una consulta anterior responde tarde se podrá descartar.
        self.token += 1
        # Asigna a «self.click» la referencia actual de «xy».
        self.click = xy
        # Espera 70 ms a que cambie el foco y limita a 550 ms los reintentos de localizar la línea de
        # escritura.
        self.due, self.retry_until = now+.07, now+.55

    # KeyboardDock.apply — Ignora respuestas antiguas mediante el identificador de consulta y elige el borde
    # según la línea de texto.
    # Parámetro token → identificador de la consulta de foco.
    # Parámetro line → límites superior e inferior de la línea de texto.
    # Puede modificar self.folded, self.click, self.last_line, self.override, self.side.
    # Llamadas directas según la ruta que se tome → abs, keyboard_bounds.
    # Retornos explícitos → None.
    def apply(self, token, line):
        # Ignora las respuestas antiguas, una sesión inactiva o una consulta que no encontró una línea
        # editable.
        if token != self.token or not self.active or not line:
            # Termina la función en este punto y devuelve None.
            return
        # Obtiene el límite superior y el inferior del renglón donde se escribe.
        top, bottom = line
        # Entra en esta rama si se cumple «bottom <= self.area[1] or top >= self.area[3]».
        if bottom <= self.area[1] or top >= self.area[3]:
            # Termina la función en este punto y devuelve None.
            return
        # Asigna «False» a «self.folded».
        self.folded = False
        # Deja «self.click» sin un valor activo (None).
        self.click = None
        # Asigna a «self.last_line» la referencia actual de «line».
        self.last_line = line
        # Respeta la ubicación elegida a mano mientras la línea permanezca a menos de seis píxeles de la
        # original.
        if self.override and abs(self.override[0]-top) < 6:
            # Termina la función en este punto y devuelve None.
            return
        # Deja «self.override» sin un valor activo (None).
        self.override = None
        # No saltar entre bordes al escribir por el centro de la pantalla.
        # Llama a «keyboard_bounds» con «area ← self.area, side ← self.side». Asigna el resultado a «(_, y, _,
        # h)».
        _, y, _, h = keyboard_bounds(self.area, self.side)
        # Amplía el renglón en 16 píxeles por lado antes de comprobar si el teclado lo cubriría.
        if bottom+16 > y and top-16 < y+h:
            # Compara los centros verticales sin dividir por dos. Si el texto está abajo, coloca el teclado
            # arriba y viceversa.
            self.side = 'top' if top+bottom >= self.area[1]+self.area[3] else 'bottom'

    # KeyboardDock.observe_button — Sigue la pulsación física y distingue el clic de un desplazamiento.
    # Parámetro pressed → estado de la pulsación.
    # Parámetro xy → coordenadas del cursor.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.press_origin, self.dragged.
    # Llamadas directas según la ruta que se tome → any, abs, zip, self.clicked.
    # Al terminar normalmente devuelve None.
    def observe_button(self, pressed, xy, now):
        # Entra en esta rama si se cumple «self.press_origin is None».
        if self.press_origin is None:
            # Asigna a «self.press_origin» la referencia actual de «xy».
            self.press_origin = xy
        # Si el desplazamiento desde la pulsación supera seis píxeles en algún eje, trátalo como un arrastre.
        if any(abs(x-y)>6 for x,y in zip(self.press_origin, xy)):
            # Asigna «True» a «self.dragged».
            self.dragged = True
        # Entra en esta rama si se cumple «not pressed».
        if not pressed:
            # Entra en esta rama si se cumple «not self.dragged».
            if not self.dragged:
                # Llama a «self.clicked» con «xy, now».
                self.clicked(xy, now)
            # Deja «self.press_origin» sin un valor activo (None).
            self.press_origin = None
            # Asigna «False» a «self.dragged».
            self.dragged = False

    # KeyboardDock.poll — Combina las consultas resueltas con el estado actual de los botones.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.busy, self.area, self.due, self.worker.
    # Llamadas directas según la ruta que se tome → user.GetAsyncKeyState, w.POINT, user.GetCursorPos,
    # c.byref, self.observe_button, bool, self.results.empty, self.apply, self.results.get_nowait, work_area,
    # threading.Thread, self.worker.start, self.requests.put.
    # Retornos explícitos → None.
    def poll(self, now):
        # Entra en esta rama si se cumple «not self.active or sys.platform != 'win32'».
        if not self.active or sys.platform != 'win32':
            # Termina la función en este punto y devuelve None.
            return
        # Asigna a «user» la referencia actual de «c.windll.user32».
        user = c.windll.user32
        # Llama a «user.GetAsyncKeyState» con «1». Asigna el resultado a «key».
        key = user.GetAsyncKeyState(1)
        # Entra en esta rama si se cumple «key & 32769 or self.press_origin is not None».
        if key & 0x8001 or self.press_origin is not None:
            # Llama a «w.POINT» sin pasar argumentos. Asigna el resultado a «pt».
            pt = w.POINT()
            # Entra en esta rama si se cumple «user.GetCursorPos(c.byref(pt))».
            if user.GetCursorPos(c.byref(pt)):
                # Llama a «self.observe_button» con «pressed ← bool(key & 32768), xy ← (pt.x, pt.y), now».
                self.observe_button(bool(key & 0x8000), (pt.x, pt.y), now)
        # Entra en esta rama si se cumple «self.busy and (not self.results.empty())».
        if self.busy and not self.results.empty():
            # Asigna «False» a «self.busy».
            self.busy = False
            # Llama a «self.apply» con «*self.results.get_nowait()».
            self.apply(*self.results.get_nowait())
        # Entra en esta rama si se cumple «self.busy or now < self.due».
        if self.busy or now < self.due:
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «self.folded and (not self.click or now > self.retry_until)».
        if self.folded and (not self.click or now > self.retry_until):
            # Termina la función en este punto y devuelve None.
            return
        # Llama a «work_area» sin pasar argumentos. Asigna el resultado a «self.area».
        self.area = work_area()
        # Combina «now» y «0.15 if self.folded else 0.26». Asigna el resultado a «self.due».
        self.due = now + (.15 if self.folded else .26)
        # Entra en esta rama si se cumple «self.worker is None».
        if self.worker is None:
            # Prepara un hilo para ejecutar el trabajo por separado mediante «threading.Thread» con
            # «target=read_lines, args=(self.requests, self.results), daemon=True, name='VC-caret'». Asigna el
            # resultado a «self.worker».
            self.worker = threading.Thread(target=read_lines, args=(self.requests,self.results),
                                           # Pasa el argumento name = «'VC-caret'» a «threading.Thread».
                                           daemon=True, name='VC-caret')
            # Llama a «self.worker.start» sin pasar argumentos.
            self.worker.start()
        # Asigna «True» a «self.busy».
        self.busy = True
        # Encola el mensaje para el consumidor mediante «self.requests.put» con «(self.token, self.click)».
        self.requests.put((self.token, self.click))

    # KeyboardDock.close — Termina el trabajo auxiliar de accesibilidad.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.requests.put.
    # Al terminar normalmente devuelve None.
    def close(self):
        # Entra en esta rama si se cumple «self.worker».
        if self.worker:
            # Encola el mensaje para el consumidor mediante «self.requests.put» con «None».
            self.requests.put(None)
