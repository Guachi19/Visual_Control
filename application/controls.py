# Documentación original de controls.py.
"""Máquinas de estado independientes de Windows y de la interfaz."""
# Carga numpy como np para usarlo en este ámbito.
import numpy as np
# Importa calcular_area_mouse desde application.desktop.mouse_mapping.
from application.desktop.mouse_mapping import calcular_area_mouse
# Importa pinch_ratios, hand_slots desde application.live_gestures.
from application.live_gestures import pinch_ratios, hand_slots

# bounds — Convierte el área útil calibrada a píxeles de la cámara según la proporción del monitor.
# Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
# Parámetro screen → resolución del monitor en píxeles (ancho, alto).
# Parámetro cfg → preferencias efectivas de la sesión.
# Llamadas directas según la ruta que se tome → map, calcular_area_mouse.
# Devuelve x, y, ancho y alto del área de control, en píxeles del fotograma.
def bounds(size, screen, cfg):
    # map aplica int al ancho y al alto para trabajar con dimensiones enteras de la cámara.
    w,h = map(int,size)
    # calcular_area_mouse recibe ancho y alto de cámara, las dos dimensiones que expande *screen y la fracción
    # mouse_area. Devuelve el mayor rectángulo útil a esa escala.
    r = calcular_area_mouse(w,h,*screen,cfg['mouse_area'])
    # El espacio sobrante en cada eje permite desplazar el área. Si area_x vale 0.5 queda centrada
    # horizontalmente. Devuelve origen, ancho y alto.
    return ((w-r.ancho)*cfg['area_x'], (h-r.alto)*cfg['area_y'], r.ancho, r.alto)


# Pointer — Mantiene separados el destino ideal y el cursor filtrado. Así se puede suavizar sin perder
# distancia.
# Métodos definidos aquí → __init__, press_button, lift_button, release, move, update.
class Pointer:
    # Pointer.__init__ — Empieza sin una referencia de mano ni un botón retenido.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.last, self.pos, self.scroll, self.armed, self.down.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Deja «self.last» y «self.pos» y «self.scroll» sin un valor activo (None).
        self.last = self.pos = self.scroll = None
        # Asigna «False» a «self.armed».
        self.armed = False
        # Deja «self.down» sin un valor activo (None).
        self.down = None

    # Pointer.press_button — Emite la pulsación y recuerda qué botón deberá soltar al abrir la mano.
    # Parámetro button → botón físico que se simula.
    # Puede modificar self.down, self.armed.
    # Retornos explícitos → [('down',)] if button == 'left' else [('down', 'right')].
    def press_button(self, button):
        # Asigna a «self.down» la referencia actual de «button».
        self.down = button
        # Asigna «False» a «self.armed».
        self.armed = False
        # Elige «[('down',)]» si se cumple «button == 'left'» y en otro caso usa «[('down', 'right')]» y
        # devuelve el resultado.
        return [('down',)] if button == 'left' else [('down','right')]

    # Pointer.lift_button — Genera la liberación correspondiente y evita duplicarla en el siguiente fotograma.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.down.
    # Retornos explícitos → [] o [('up',)] if button == 'left' else [('up', 'right')].
    def lift_button(self):
        # Usa «(self.down, None)». Asigna el resultado a «(button, self.down)».
        button, self.down = self.down, None
        # Entra en esta rama si se cumple «not button». Entrega «[]» al código que llamó a la función.
        if not button:return []
        # Elige «[('up',)]» si se cumple «button == 'left'» y en otro caso usa «[('up', 'right')]» y devuelve
        # el resultado.
        return [('up',)] if button == 'left' else [('up','right')]

    # Pointer.release — Olvida las referencias de movimiento y rueda, pero conserva la posición para volver en
    # modo lineal.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.armed, self.last, self.scroll.
    # Llamadas directas según la ruta que se tome → self.lift_button.
    # Retornos explícitos → self.lift_button().
    def release(self):
        # Asigna «False» a «self.armed».
        self.armed = False
        # Deja «self.last» y «self.scroll» sin un valor activo (None).
        self.last = self.scroll = None
        # Llama a «self.lift_button» sin pasar argumentos y devuelve el resultado.
        return self.lift_button()

    # Pointer.move — En tableta o dibujo usa coordenadas absolutas. En lineal acumula desplazamientos y aplica
    # ganancia antes de suavizar.
    # Parámetro point → posición normalizada dentro del área útil, entre 0 y 1 por eje.
    # Parámetro screen → resolución del monitor en píxeles (ancho, alto).
    # Parámetro cfg → preferencias efectivas de la sesión.
    # Puede modificar self.last, self.target, self.pos.
    # Llamadas directas según la ruta que se tome → np.clip, np.linalg.norm, map, np.rint, np.array.
    # Devuelve una lista con la orden move y las coordenadas enteras de destino en el monitor.
    def move(self,point,screen,cfg):
        # La sensibilidad multiplica el desplazamiento relativo de la mano.
        gain = cfg['mouse_sensitivity']
        # Tableta y dibujo usan una posición absoluta. El modo restante acumula el desplazamiento.
        absolute = cfg['mouse_backend'] in ('tablet','ink')
        # Entra en esta rama si se cumple «absolute».
        if absolute:
            # Tableta: cada punto del rectángulo corresponde a un punto del monitor.
            # El destino coincide con las coordenadas normalizadas de la palma o del índice.
            goal = point
        # Si las ramas anteriores fallaron, comprueba «self.pos is None».
        elif self.pos is None:
            # Al iniciar aún no hay una posición previa desde la que acumular movimiento.
            goal = point
        # Si las ramas anteriores fallaron, comprueba «self.last is None».
        elif self.last is None:
            # Si la mano acaba de volver, mantiene la posición anterior del cursor para evitar un salto.
            goal = self.pos
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Suma al objetivo anterior la diferencia entre fotogramas multiplicada por la sensibilidad.
            goal = self.target+(point-self.last)*gain
        # Evalúa la comparación «self.last is None». Asigna el resultado a «reentered».
        reentered = self.last is None
        # Asigna a «self.last» la referencia actual de «point».
        self.last = point
        # Recorta cada eje al intervalo de 0 a 1 para que el cursor no salga del monitor.
        self.target = np.clip(goal,0,1)
        # El primer movimiento y el reingreso en modo absoluto omiten el filtro de suavizado.
        if self.pos is None or (absolute and reentered):self.pos = self.target
        # Al aumentar la distancia entre objetivo y cursor disminuye el peso de la posición anterior. Así el
        # puntero responde más rápido a movimientos amplios.
        lag = cfg['mouse_smoothing']/(1+10*np.linalg.norm(self.target-self.pos))
        # Mezcla la posición anterior y el objetivo. Con lag igual a cero el cursor llega directamente al
        # objetivo.
        self.pos = self.pos*lag + self.target*(1-lag)
        # Convierte de 0…1 a píxeles. Restar uno evita pedir el píxel 1920 en una pantalla de 1920 columnas.
        # Redondea y forma una orden move.
        return [('move',*map(int,np.rint(self.pos*(np.array(screen)-1))))]

    # Pointer.update — Interpreta la punta del índice y las pinzas cuando se elige el control por dedo.
    # Parámetro hand → puntos de la mano que se analiza.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro screen → resolución del monitor en píxeles (ancho, alto).
    # Parámetro cfg → preferencias efectivas de la sesión.
    # Parámetro mouse por defecto True → permite mover el cursor.
    # Parámetro wheel por defecto True → habilita el desplazamiento con la pinza.
    # Puede modificar self.last, self.armed, self.scroll.
    # Llamadas directas según la ruta que se tome → self.release, bounds, pinch_ratios,
    # np.isfinite(point).all, np.isfinite, np.any, min, abs, self.move, self.lift_button, self.press_button.
    # Retornos explícitos → self.release() o [('scroll', step)] o [] o self.release() + result o result.
    def update(self, hand, size, screen, cfg, *, mouse=True, wheel=True):
        # Entra en esta rama si se cumple «hand is None».
        if hand is None:
            # Suelta la entrada que pudiera seguir activa mediante self.release() y devuelve el resultado.
            return self.release()
        # Llama a «bounds» con «size, screen, cfg». Asigna el resultado a «(x, y, w, h)».
        x,y,w,h = bounds(size,screen,cfg)
        # Divide «hand[8, :2] * size - [x, y]» por «[w, h]». Asigna el resultado a «point».
        point = (hand[8,:2]*size-[x,y])/[w,h]
        # Llama a «pinch_ratios» con «points ← hand, size». Asigna el resultado a «r».
        r = pinch_ratios(hand,size)
        # Entra en esta rama si se cumple «not np.isfinite(point).all() or np.any(point < 0) or np.any(point >
        # 1) or (r[3] < 0.24)».
        if not np.isfinite(point).all() or np.any(point<0) or np.any(point>1) or r[3]<.24:
            # Suelta la entrada que pudiera seguir activa mediante self.release() y devuelve el resultado.
            return self.release()
        # Lee de «{'middle_ring': (1, 2), 'index_middle': (0, 1), 'ring_middle': (2…» la selección
        # «cfg['clicks']». Asigna el resultado a «(left, right)».
        left,right = {'middle_ring':(1,2),'index_middle':(0,1),'ring_middle':(2,1)}[cfg['clicks']]
        # Entra en esta rama si se cumple «wheel and left != 0 and (r[0] < 0.24) and (min(r[1:3]) > 0.38) and
        # (not self.down)».
        if wheel and left!=0 and r[0]<.24 and min(r[1:3])>.38 and not self.down:
            # Deja «self.last» sin un valor activo (None).
            self.last = None
            # Asigna «False» a «self.armed».
            self.armed = False
            # Entra en esta rama si se cumple «self.scroll is None». Lee de «point» la selección «1». Asigna
            # el resultado a «self.scroll».
            if self.scroll is None: self.scroll = point[1]
            # Entra en esta rama si se cumple «abs(point[1] - self.scroll) > 0.045».
            if abs(point[1]-self.scroll)>.045:
                # Elige «1» si se cumple «point[1] < self.scroll» y en otro caso usa «-1». Asigna el resultado
                # a «step».
                step = 1 if point[1]<self.scroll else -1
                # Lee de «point» la selección «1». Asigna el resultado a «self.scroll».
                self.scroll = point[1]
                # Entrega «[('scroll', step)]» al código que llamó a la función.
                return [('scroll',step)]
            # Entrega «[]» al código que llamó a la función.
            return []
        # Deja «self.scroll» sin un valor activo (None).
        self.scroll = None
        # Llama a «self.move» con «point, screen, cfg». Asigna el resultado a «result».
        result = self.move(point,screen,cfg)
        # Entra en esta rama si se cumple «not mouse».
        if not mouse:
            # Entrega «self.release() + result» al código que llamó a la función.
            return self.release()+result
        # Entra en esta rama si se cumple «self.down».
        if self.down:
            # Entra en esta rama si se cumple «r[left if self.down == 'left' else right] > 0.4».
            if r[left if self.down=='left' else right]>.40:
                # Suma o incorpora «self.lift_button()» y actualiza «result».
                result+=self.lift_button()
        # Entra en esta rama si se cumple «min(r[left], r[right]) > 0.42».
        if min(r[left],r[right])>.42:
            # Asigna «True» a «self.armed».
            self.armed = True
        # Entra en esta rama si se cumple «self.armed and (not self.down) and ((r[left] < 0.28) != (r[right] <
        # 0.28))».
        if self.armed and not self.down and (r[left]<.28) != (r[right]<.28):
            # Suma o incorpora «self.press_button('left' if r[left] < 0.28 else 'right')» y actualiza
            # «result».
            result+=self.press_button('left' if r[left]<.28 else 'right')
        # Entrega «result» al código que llamó a la función.
        return result


# extended_fingers — Comprueba qué dedos están extendidos en la geometría de la imagen.
# Parámetro hand → puntos de la mano que se analiza.
# Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
# Llamadas directas según la ruta que se tome → np.linalg.norm, np.isfinite(p).all, np.isfinite,
# straight.append, bool, np.dot.
# Retornos explícitos → None o straight.
def extended_fingers(hand,size):
    # Documentación original de extended_fingers.
    """Usa la base, la articulación media y la punta del MISMO dedo."""
    # Entra en esta rama si se cumple «hand is None». Termina esta llamada sin entregar un valor distinto de
    # None.
    if hand is None: return None
    # Multiplica «hand[:, :2]» y «size». Asigna el resultado a «p».
    p=hand[:,:2]*size
    # Calcula la norma de «p[5] - p[17]». Asigna el resultado a «radius». Llamadas de esta línea →
    # np.linalg.norm(p[5] - p[17]).
    radius=np.linalg.norm(p[5]-p[17])
    # Entra en esta rama si se cumple «radius < 4 or not np.isfinite(p).all()». Termina esta llamada sin
    # entregar un valor distinto de None.
    if radius<4 or not np.isfinite(p).all():return None
    # MCP, PIP y TIP. Los índices de la punta menos cuatro pertenecen a otro dedo.
    # Usa «[]». Asigna el resultado a «straight».
    straight=[]
    # Recorre «((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20))» y asigna cada elemento a «(base, pip,
    # tip)».
    for base,pip,tip in ((5,6,8),(9,10,12),(13,14,16),(17,18,20)):
        # Usa «(p[pip] - p[base], p[tip] - p[pip])». Asigna el resultado a «(a, b)».
        a,b=p[pip]-p[base],p[tip]-p[pip]
        # Calcula la diferencia entre «np.linalg.norm(p[tip] - p[0])» y «np.linalg.norm(p[pip] - p[0])».
        # Asigna el resultado a «reach».
        reach=np.linalg.norm(p[tip]-p[0])-np.linalg.norm(p[pip]-p[0])
        # Agrega a «straight» el valor «bool(np.dot(a, b) > 0.25 * np.linalg.norm(a) …». Llamadas de esta
        # línea → straight.append(bool(np.dot(a, b) > 0.25 * np.linalg.norm(a) …).
        straight.append(bool(np.dot(a,b)>.25*np.linalg.norm(a)*np.linalg.norm(b)
                             # Continúa la expresión de extended_fingers con «and reach>.085*radius))».
                             and reach>.085*radius))
    # Entrega «straight» al código que llamó a la función.
    return straight


# pose — Resume la mano como una postura que puedan consumir los controles, por ejemplo palma, puño o V.
# Parámetro hand → puntos de la mano, o None si salió del encuadre.
# Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
# Llamadas directas según la ruta que se tome → extended_fingers, np.linalg.norm, all, any.
# Retornos explícitos → None o 'v' o 'palm' o 'fist' o 'other'.
def pose(hand,size):
    # Llama a «extended_fingers» con «hand, size». Asigna el resultado a «straight».
    straight=extended_fingers(hand,size)
    # Entra en esta rama si se cumple «straight is None». Termina esta llamada sin entregar un valor distinto
    # de None.
    if straight is None:return None
    # Multiplica «hand[:, :2]» y «size». Asigna el resultado a «p».
    p=hand[:,:2]*size
    # Calcula la norma de «p[5] - p[17]». Asigna el resultado a «radius». Llamadas de esta línea →
    # np.linalg.norm(p[5] - p[17]).
    radius=np.linalg.norm(p[5]-p[17])
    # Entra en esta rama si se cumple «straight == [True, True, False, False] and np.linalg.norm(p[8] - p[12])
    # > 0.3 * radius».
    if straight==[True,True,False,False] and np.linalg.norm(p[8]-p[12])>.30*radius:
        # Entrega «'v'» al código que llamó a la función.
        return 'v'
    # Entra en esta rama si se cumple «all(straight) or straight == [True, True, True, False]». Entrega
    # «'palm'» al código que llamó a la función.
    if all(straight) or straight==[True,True,True,False]:return 'palm'
    # Entra en esta rama si se cumple «not any(straight)». Entrega «'fist'» al código que llamó a la función.
    if not any(straight):return 'fist'
    # Entrega «'other'» al código que llamó a la función.
    return 'other'


# Hold — Filtra cambios fugaces midiendo el tiempo de permanencia de una etiqueta.
# Métodos definidos aquí → __init__, get.
class Hold:
    # Hold.__init__ — Prepara la etiqueta candidata y el reloj del filtro.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.label, self.since.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Deja «self.label» sin un valor activo (None).
        self.label = None
        # Asigna «0» a «self.since».
        self.since = 0

    # Hold.get — Al cambiar la etiqueta reinicia el reloj. Solo entrega la postura si supera la espera.
    # Parámetro label → etiqueta asociada al elemento.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro delay → tiempo de espera para confirmar la acción.
    # Puede modificar self.label, self.since.
    # Retornos explícitos → label if now - self.since >= delay else None.
    def get(self,label,now,delay):
        # Cuando cambia la etiqueta, reinicia el reloj de estabilidad con la nueva postura y el instante
        # actual.
        if label != self.label: self.label,self.since = label,now
        # Solo entrega la etiqueta si ya transcurrió delay. Hasta entonces devuelve None.
        return label if now-self.since>=delay else None


# palm_center — Promedia puntos de la palma para reducir la influencia de los dedos al abrir y cerrar.
# Parámetro hand → puntos de la mano que se analiza.
# Llamadas directas según la ruta que se tome → hand[[5, 9, 13, 17], :2].mean.
# Retornos explícitos → 0.35 * hand[0, :2] + 0.65 * hand[[5, 9, 13, 17], :2].mean(axis=0).
def palm_center(hand):
    # Centro entre la muñeca y los nudillos, independiente de las puntas.
    # Entrega «0.35 * hand[0, :2] + 0.65 * hand[[5, 9, 13, 17], :2].mean(axis=0)» al código que llamó a la
    # función.
    return .35*hand[0,:2]+.65*hand[[5,9,13,17],:2].mean(axis=0)


# FistClick — Convierte la secuencia palma y puño en un único inicio de clic.
# Métodos definidos aquí → __init__, update.
class FistClick:
    # FistClick.__init__ — Arranca desarmado para que un puño que entra en cámara no pulse por sorpresa.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.hold, self.ready.
    # Llamadas directas según la ruta que se tome → Hold.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «Hold» sin pasar argumentos. Asigna el resultado a «self.hold».
        self.hold=Hold()
        # Asigna «False» a «self.ready».
        self.ready=False

    # FistClick.update — Espera 85 ms de estabilidad. Una palma habilita el siguiente puño y ese puño consume
    # el permiso.
    # Parámetro shape → postura actual de la mano que controla este botón.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.ready.
    # Llamadas directas según la ruta que se tome → self.hold.get.
    # Devuelve True una vez por cada transición confirmada de palma a puño. En el resto de casos devuelve
    # False.
    def update(self,shape,now):
        # Entra en esta rama si se cumple «shape is None».
        if shape is None:
            # Al perder la mano se exige otra palma visible antes de admitir un clic.
            self.ready=False
        # Hold.get comprueba si la postura observada lleva al menos 85 ms sin cambiar.
        stable=self.hold.get(shape,now,.085)
        # Entra en esta rama si se cumple «stable == 'palm'».
        if stable=='palm':
            # La palma estable deja el detector listo para el siguiente cierre.
            self.ready=True
        # Entra en esta rama si se cumple «stable == 'fist' and self.ready».
        if stable=='fist' and self.ready:
            # Consume la autorización. Un puño que sigue cerrado no debe producir otro clic en cada fotograma.
            self.ready=False
            # Entrega «True» al código que llamó a la función.
            return True
        # Entrega «False» al código que llamó a la función.
        return False


# PalmPointer — Agrega dos botones por postura al movimiento de la palma izquierda.
# Hereda de Pointer.
# Métodos definidos aquí → __init__, reset_buttons, release, track.
class PalmPointer(Pointer):
    # PalmPointer.__init__ — Reutiliza la trayectoria del puntero y añade detectores independientes por mano.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → super().__init__, super, self.reset_buttons.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «super().__init__» sin pasar argumentos.
        super().__init__()
        # Llama a «self.reset_buttons» sin pasar argumentos.
        self.reset_buttons()

    # PalmPointer.reset_buttons — Descarta el inicio del arrastre, la posible apertura y el historial de ambos
    # puños.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.buttons, self.grip_origin, self.opening.
    # Llamadas directas según la ruta que se tome → FistClick.
    # Al terminar normalmente devuelve None.
    def reset_buttons(self):
        # Usa «(FistClick(), FistClick())». Asigna el resultado a «self.buttons».
        self.buttons=(FistClick(),FistClick())
        # Deja «self.grip_origin» sin un valor activo (None).
        self.grip_origin=None
        # Deja «self.opening» sin un valor activo (None).
        self.opening=None

    # PalmPointer.release — Limpia el reconocimiento antes de delegar la liberación real al puntero base.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.reset_buttons, super().release, super.
    # Retornos explícitos → super().release().
    def release(self):
        # Llama a «self.reset_buttons» sin pasar argumentos.
        self.reset_buttons()
        # Llama a «super().release» sin pasar argumentos y devuelve el resultado.
        return super().release()

    # PalmPointer.track — Trata primero una pulsación en curso. Al abrir, entrega el último movimiento antes
    # de soltar para que el arrastre llegue a destino.
    # Parámetro left → puntos de la mano izquierda si está visible.
    # Parámetro shapes → par de posturas en orden izquierda, derecha.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro screen → resolución del monitor en píxeles (ancho, alto).
    # Parámetro cfg → preferencias efectivas de la sesión.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro wheel → habilita el desplazamiento con la pinza.
    # Puede modificar self.opening, self.last, self.target, self.scroll, self.grip_origin.
    # Llamadas directas según la ruta que se tome → self.release, bounds, palm_center, np.isfinite(point).all,
    # np.isfinite, np.any, np.linalg.norm, self.move, dict, self.lift_button, self.reset_buttons, zip,
    # detector.update, self.pos.copy, pinch_ratios, min, abs, det.update, self.press_button.
    # Entrega una lista de órdenes. Una lista vacía indica que este fotograma no debe generar entrada.
    def track(self,left,shapes,size,screen,cfg,now,wheel):
        # Sin la mano que guía el cursor no hay una posición fiable donde seguir arrastrando.
        if left is None or shapes[0] is None:
            # Suelta la entrada que pudiera seguir activa mediante self.release() y devuelve el resultado.
            return self.release()
        # bounds convierte configuración y resolución en origen (x, y), ancho w y alto h del rectángulo útil
        # de cámara.
        x,y,w,h=bounds(size,screen,cfg)
        # Se resta el origen del rectángulo antes de dividir por su tamaño. El centro del área pasa a ser
        # (0.5, 0.5).
        point=(palm_center(left)*size-[x,y])/[w,h]
        # Descarta coordenadas infinitas, indefinidas o fuera del rectángulo antes de mover el cursor.
        if not np.isfinite(point).all() or np.any(point<0) or np.any(point>1):
            # Suelta la entrada que pudiera seguir activa mediante self.release() y devuelve el resultado.
            return self.release()
        # a representa la postura izquierda y b la derecha, en el mismo orden que los detectores de botón.
        a,b=shapes
        # Convierte umbrales de movimiento calibrados a 640 píxeles al ancho real de la cámara.
        scale=size[0]/640
        # Si se mantiene un botón pulsado hay que decidir primero si continúa el arrastre.
        if self.down:
            # Durante el arrastre la postura que importa es la de la mano que apretó el botón.
            shape=a if self.down=='left' else b
            # Si se pierde la mano que mantiene el clic, libera el botón para que no quede atascado.
            if shape is None:return self.release()
            # Entra en esta rama si se cumple «shape != 'fist'».
            if shape!='fist':
                # Tolerar un fotograma de postura ambigua. La palma suelta enseguida.
                # Guarda cuándo empezó la apertura solo en el primer fotograma ambiguo.
                if self.opening is None:self.opening=now
                # Una palma abre de inmediato. Para otra postura espera hasta 90 ms, por si la detección
                # oscila durante el arrastre.
                if shape!='palm' and now-self.opening<.09:return []
                # A pocos FPS el destino puede verse por primera vez al abrir.
                # Entregar ese movimiento antes de soltar, sin amplificar el temblor.
                # Usa «[]». Asigna el resultado a «result».
                result=[]
                # Mide la distancia en píxeles del área útil. Un movimiento de al menos cinco píxeles de
                # referencia cuenta como último tramo del arrastre.
                if self.last is not None and np.linalg.norm((point-self.last)*[w,h])>=5*scale:
                    # Envía ese último movimiento sin suavizar. dict crea ajustes temporales para no cambiar
                    # la preferencia guardada.
                    result=self.move(point,screen,dict(cfg,mouse_smoothing=0))
                # Añade la orden de soltar después del movimiento. Invertirlas soltaría el objeto antes de
                # llegar a destino.
                result+=self.lift_button()
                # Llama a «self.reset_buttons» sin pasar argumentos.
                self.reset_buttons()
                # Recorre «zip(self.buttons, shapes)» y asigna cada elemento a «(detector, current)».
                for detector,current in zip(self.buttons,shapes):
                    # Llama a «detector.update» con «current, now».
                    detector.update(current,now)
                # Retomar aquí sin mover el cursor por el cambio de forma de la mano.
                # Guarda la posición de la mano abierta como origen del siguiente movimiento.
                self.last=point
                # Reinicia el objetivo en el cursor actual para no arrastrar un desplazamiento pendiente.
                self.target=self.pos.copy()
                # Entrega «result» al código que llamó a la función.
                return result
            # Deja «self.opening» sin un valor activo (None).
            self.opening=None
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Entra en esta rama si se cumple «wheel and a != 'fist'».
            if wheel and a!='fist':
                # pinch_ratios calcula las separaciones desde el pulgar a las otras cuatro yemas en relación
                # con la escala de la mano.
                r=pinch_ratios(left,size)
                # Exige índice cerca del pulgar y los demás dedos separados para distinguir el desplazamiento
                # de otros gestos.
                if r[0]<.24 and min(r[1:])>.38:
                    # Deja «self.last» sin un valor activo (None).
                    self.last=None
                    # Llama a «self.reset_buttons» sin pasar argumentos.
                    self.reset_buttons()
                    # Entra en esta rama si se cumple «self.scroll is None». Lee de «point» la selección «1».
                    # Asigna el resultado a «self.scroll».
                    if self.scroll is None:self.scroll=point[1]
                    # Exige un cambio vertical mayor al 4,5 % del área para producir otro paso de rueda.
                    if abs(point[1]-self.scroll)>.045:
                        # En la imagen y crece hacia abajo. Subir la mano produce un paso positivo.
                        step=1 if point[1]<self.scroll else -1
                        # Lee de «point» la selección «1». Asigna el resultado a «self.scroll».
                        self.scroll=point[1]
                        # Entrega «[('scroll', step)]» al código que llamó a la función.
                        return [('scroll',step)]
                    # Entrega «[]» al código que llamó a la función.
                    return []
            # Deja «self.scroll» sin un valor activo (None).
            self.scroll=None
            # Cada detector recibe su propia postura y el mismo instante para decidir qué puño acaba de
            # cerrarse.
            primary,secondary=[det.update(shape,now) for det,shape in zip(self.buttons,shapes)]
            # Dos puños simultáneos son ambiguos. Descarta este intento antes de elegir un botón.
            if a=='fist' and b=='fist':
                # Dos puños coincidentes dejan ambiguo el botón pedido. Se descarta esa pulsación.
                self.reset_buttons()
                # Entrega «[]» al código que llamó a la función.
                return []
            # Acepta una pulsación solo cuando ya existe una posición de cursor a la cual enviarla.
            if (primary or secondary) and self.pos is not None:
                # Presionar en el punto de mira y filtrar el temblor inicial del puño.
                # Recuerda el punto de cierre para distinguir el temblor inicial de un arrastre deliberado.
                self.last=self.grip_origin=point
                # Obtiene una copia de los datos mediante «self.pos.copy». Asigna el resultado a
                # «self.target».
                self.target=self.pos.copy()
                # Llama a «self.press_button» con «'left' if primary else 'right'» y devuelve el resultado.
                return self.press_button('left' if primary else 'right')
            # Entra en esta rama si se cumple «a == 'fist'». Entrega «[]» al código que llamó a la función.
            if a=='fist':return []
        # Umbral inicial para evitar arrastres al hacer clic. Dibujo conserva el trazo fino.
        # Entra en esta rama si se cumple «self.grip_origin is not None».
        if self.grip_origin is not None:
            # Fuera del modo de dibujo suprime desplazamientos menores a cinco píxeles de referencia al
            # comenzar el arrastre.
            if cfg['mouse_backend']!='ink' and np.linalg.norm((point-self.grip_origin)*[w,h])<5*scale:
                # Entrega «[]» al código que llamó a la función.
                return []
            # Deja «self.grip_origin» sin un valor activo (None).
            self.grip_origin=None
        # Si la variación entre fotogramas es menor que el umbral de ruido, conserva la posición anterior.
        if self.last is not None and np.linalg.norm((point-self.last)*[w,h])<2.2*scale:
            # Este segundo umbral frena oscilaciones pequeñas durante el seguimiento normal.
            point=self.last
        # Llama a «self.move» con «point, screen, cfg» y devuelve el resultado.
        return self.move(point,screen,cfg)


# Shortcut — Combina la V de control con la letra de destino. Una orden queda bloqueada hasta soltar.
# Métodos definidos aquí → __init__, clear, update.
class Shortcut:
    # Agrupa 6 entradas en un diccionario. Asigna el resultado a «commands».
    commands={'m':'mode:mouse','d':'mode:multimedia','t':'mode:keyboard','l':'mode:lsc',
              # Guarda en la clave «'v'» el valor «'toggle_window'».
              'p':'pause','v':'toggle_window'}

    # Shortcut.__init__ — Prepara el bloqueo de repetición y el instante en que desaparece la V.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.latched, self.release_at.
    # Llamadas directas según la ruta que se tome → self.clear.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Asigna «False» a «self.latched».
        self.latched=False
        # Deja «self.release_at» sin un valor activo (None).
        self.release_at=None
        # Llama a «self.clear» sin pasar argumentos.
        self.clear()

    # Shortcut.clear — Descarta votos y progreso de la letra sin modificar por sí solo el bloqueo.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.candidate, self.since, self.last_match, self.matches, self.progress.
    # Al terminar normalmente devuelve None.
    def clear(self):
        # Deja «self.candidate» sin un valor activo (None).
        self.candidate=None
        # Deja «self.since» y «self.last_match» sin un valor activo (None).
        self.since=self.last_match=None
        # Asigna «0» a «self.matches».
        self.matches=0
        # Asigna «0» a «self.progress».
        self.progress=0

    # Shortcut.update — Tolera una discrepancia corta y exige tiempo y dos coincidencias. Al aceptar, impide
    # repetir la orden mientras se mantiene la V.
    # Parámetro control → postura de la mano auxiliar.
    # Parámetro letter → letra reconocida en la mano que selecciona el modo.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro delay → tiempo de espera para confirmar la acción.
    # Puede modificar self.release_at, self.latched, self.candidate, self.since, self.last_match,
    # self.matches, self.progress.
    # Llamadas directas según la ruta que se tome → self.clear, min, round.
    # Retornos explícitos → None o self.commands[letter].
    def update(self,control,letter,now,delay):
        # Una pérdida breve de landmarks no obliga a empezar desde cero.
        # Entra en esta rama si se cumple «control != 'v'».
        if control!='v':
            # Entra en esta rama si se cumple «self.release_at is None». Asigna a «self.release_at» la
            # referencia actual de «now».
            if self.release_at is None:self.release_at=now
            # Entra en esta rama si se cumple «now - self.release_at >= 0.18».
            if now-self.release_at>=.18:
                # Asigna «False» a «self.latched».
                self.latched=False
                # Llama a «self.clear» sin pasar argumentos.
                self.clear()
            # Termina esta llamada sin entregar un valor distinto de None.
            return None
        # Entra en esta rama si se cumple «self.release_at is not None and now - self.release_at >= 0.18».
        if self.release_at is not None and now-self.release_at>=.18:
            # Asigna «False» a «self.latched».
            self.latched=False
            # Llama a «self.clear» sin pasar argumentos.
            self.clear()
        # Deja «self.release_at» sin un valor activo (None).
        self.release_at=None
        # El bloqueo impide que mantener la V produzca una secuencia de cambios de ventana.
        if self.latched:return None
        # Entra en esta rama si se cumple «self.candidate and letter != self.candidate».
        if self.candidate and letter!=self.candidate:
            # Entra en esta rama si se cumple «now - self.last_match < 0.1». Termina esta llamada sin entregar
            # un valor distinto de None.
            if now-self.last_match<.10:return None
            # Llama a «self.clear» sin pasar argumentos.
            self.clear()
        # Entra en esta rama si se cumple «letter not in self.commands». Termina esta llamada sin entregar un
        # valor distinto de None.
        if letter not in self.commands:return None
        # Entra en esta rama si se cumple «not self.candidate».
        if not self.candidate:
            # Asigna a «self.candidate» la referencia actual de «letter».
            self.candidate=letter
            # Asigna a «self.since» la referencia actual de «now».
            self.since=now
        # Asigna a «self.last_match» la referencia actual de «now».
        self.last_match=now
        # Suma o incorpora «1» y actualiza «self.matches».
        self.matches+=1
        # Exigir varias observaciones reduce los disparos causados por una única predicción errónea.
        self.progress=min(100,round(100*(now-self.since)/delay))
        # Entra en esta rama si se cumple «now - self.since >= delay and self.matches >= 2».
        if now-self.since>=delay and self.matches>=2:
            # Asigna «True» a «self.latched».
            self.latched=True
            # Entrega «self.commands[letter]» al código que llamó a la función.
            return self.commands[letter]
        # Termina esta llamada sin entregar un valor distinto de None.
        return None


# Writer — Separa la postura que habilita escritura de la mano que produce letras.
# Métodos definidos aquí → __init__, update.
class Writer:
    # Writer.__init__ — Distingue mano cerrada de palabra ya escrita para no crear espacios vacíos.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.control, self.last, self.lost, self.word, self.closed.
    # Llamadas directas según la ruta que se tome → Hold.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «Hold» sin pasar argumentos. Asigna el resultado a «self.control».
        self.control = Hold()
        # Deja «self.last» y «self.lost» sin un valor activo (None).
        self.last = self.lost = None
        # Asigna «False» a «self.word».
        self.word = False
        # Asigna «False» a «self.closed».
        self.closed = False

    # Writer.update — El puño permite letras nuevas. La palma inserta un único espacio si había texto y una
    # pérdida breve conserva la última letra.
    # Parámetro pose_name → nombre de la postura observada.
    # Parámetro letter → letra candidata para la orden o la escritura.
    # Parámetro seen → indica si se ve la mano que escribe.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.closed, self.word, self.last, self.lost.
    # Llamadas directas según la ruta que se tome → self.control.get.
    # Retornos explícitos → ' ' if space else None o None o letter.
    def update(self,pose_name,letter,seen,now):
        # Llama a «self.control.get» con «pose_name, now, 0.16». Asigna el resultado a «stable».
        stable = self.control.get(pose_name,now,.16)
        # Entra en esta rama si se cumple «stable == 'palm'».
        if stable=='palm':
            # Evalúa de izquierda a derecha «self.closed and self.word» hasta el primer valor falso. Asigna el
            # resultado a «space».
            space = self.closed and self.word
            # El espacio solo se justifica si la última postura permitió escribir y la palabra contiene alguna
            # letra.
            self.closed = self.word = False
            # Deja «self.last» sin un valor activo (None).
            self.last = None
            # Elige «' '» si se cumple «space» y en otro caso usa «None» y devuelve el resultado.
            return ' ' if space else None
        # Entra en esta rama si se cumple «stable != 'fist'». Termina esta llamada sin entregar un valor
        # distinto de None.
        if stable!='fist': return None
        # Asigna «True» a «self.closed».
        self.closed = True
        # Entra en esta rama si se cumple «not seen».
        if not seen:
            # Entra en esta rama si se cumple «self.lost is None». Asigna a «self.lost» la referencia actual
            # de «now».
            if self.lost is None: self.lost = now
            # Entra en esta rama si se cumple «now - self.lost > 0.65». Deja «self.last» sin un valor activo
            # (None).
            if now-self.lost>.65: self.last=None
            # Termina esta llamada sin entregar un valor distinto de None.
            return None
        # Deja «self.lost» sin un valor activo (None).
        self.lost=None
        # Entra en esta rama si se cumple «not letter».
        if not letter:
            # Deja «self.last» sin un valor activo (None).
            self.last=None
        # Si las ramas anteriores fallaron, comprueba «letter != self.last».
        elif letter!=self.last:
            # Asigna a «self.last» la referencia actual de «letter».
            self.last=letter
            # Asigna «True» a «self.word».
            self.word=True
            # Entrega «letter» al código que llamó a la función.
            return letter


# Thirds — Reconoce un cruce desde el centro hasta un lateral de la cámara.
# Métodos definidos aquí → __init__, status, update.
class Thirds:
    # Documentación original de Thirds.
    """Una orden al salir del tercio central, con confirmación y rearme."""
    # Thirds.__init__ — Parte sin permiso de cruce hasta ver el centro estable.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.gate, self.armed.
    # Llamadas directas según la ruta que se tome → Hold.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «Hold» sin pasar argumentos. Asigna el resultado a «self.gate».
        self.gate=Hold()
        # Asigna «False» a «self.armed».
        self.armed=False

    # Thirds.status — Entrega coordenadas, tercio y estado de activación para dibujar la guía sin disparar
    # acciones.
    # Parámetro hand → puntos de la mano que se analiza.
    # Parámetro shape → postura observada en este fotograma.
    # Parámetro enabled → indica si la función está habilitada.
    # Llamadas directas según la ruta que se tome → dict, palm_center, float, point.round(4).tolist,
    # point.round.
    # Retornos explícitos → dict(point=None, pose=None, zone=None, armed=False, enabled=enabled) o
    # dict(point=point.round(4).tolist(), pose=shape, zone='left' if x < 1 / 3 else 'right' i…
    def status(self,hand,shape,enabled):
        # Entra en esta rama si se cumple «hand is None». Crea un diccionario con «point=None, pose=None,
        # zone=None, armed=False, enabled=enabled» y devuelve el resultado.
        if hand is None:return dict(point=None,pose=None,zone=None,armed=False,enabled=enabled)
        # Llama a «palm_center» con «hand». Asigna el resultado a «point».
        point=palm_center(hand)
        # Interpreta el valor como número de punto flotante mediante «float» con «point[0]». Asigna el
        # resultado a «x».
        x=float(point[0])
        # Crea un diccionario con «point=point.round(4).tolist(), pose=shape, zone='left' if x < 1 / 3 else
        # 'right' if x > 2 /…, armed=self.armed and enabled, enabled=enabled» y devuelve el resultado.
        return dict(point=point.round(4).tolist(),pose=shape,
                    # Pasa el argumento zone = «'left' if x < 1 / 3 else 'right' if x > 2 / 3 else 'center'» a
                    # «dict».
                    zone='left' if x<1/3 else 'right' if x>2/3 else 'center',
                    # Pasa el argumento enabled = «enabled» a «dict».
                    armed=self.armed and enabled,enabled=enabled)

    # Thirds.update — Exige 120 ms en una zona. El centro arma la siguiente salida y el lateral consume ese
    # permiso.
    # Parámetro hand → puntos de la mano que se analiza.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.gate, self.armed.
    # Llamadas directas según la ruta que se tome → Hold, float, palm_center, self.gate.get.
    # Retornos explícitos → None o stable.
    def update(self,hand,now):
        # Entra en esta rama si se cumple «hand is None».
        if hand is None:
            # Llama a «Hold» sin pasar argumentos. Asigna el resultado a «self.gate».
            self.gate=Hold()
            # Asigna «False» a «self.armed».
            self.armed=False
            # Termina esta llamada sin entregar un valor distinto de None.
            return None
        # Interpreta el valor como número de punto flotante mediante «float» con «palm_center(hand)[0]».
        # Asigna el resultado a «x».
        x=float(palm_center(hand)[0])
        # Dos fronteras horizontales producen tres zonas. Una salida solo vale después de volver al centro.
        zone='left' if x<1/3 else 'right' if x>2/3 else 'center'
        # Llama a «self.gate.get» con «zone, now, 0.12». Asigna el resultado a «stable».
        stable=self.gate.get(zone,now,.12)
        # Entra en esta rama si se cumple «stable == 'center'».
        if stable=='center':
            # Asigna «True» a «self.armed».
            self.armed=True
        # Si las ramas anteriores fallaron, comprueba «stable and self.armed».
        elif stable and self.armed:
            # Asigna «False» a «self.armed».
            self.armed=False
            # Entrega «stable» al código que llamó a la función.
            return stable
        # Termina esta llamada sin entregar un valor distinto de None.
        return None


# SwitchPinch — Distingue la pinza pulgar y meñique de las pinzas de clic y de ajuste.
# Métodos definidos aquí → __init__, clear, measure, update.
class SwitchPinch:
    # Documentación original de SwitchPinch.
    """Una transición por contacto, aun cuando se ven las dos manos."""
    # Asigna «0.14» a «HOLD».
    HOLD=.14
    # Asigna «0.095» a «GAP».
    GAP=.095
    # Asigna «0.56» a «RELEASE».
    RELEASE=.56

    # SwitchPinch.__init__ — Deja el detector listo para su primera medición.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.clear.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «self.clear» sin pasar argumentos.
        self.clear()

    # SwitchPinch.clear — Olvida mano candidata, tiempos y señal visual de aceptación.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.hand, self.started, self.last_seen, self.latched, self.feedback.
    # Al terminar normalmente devuelve None.
    def clear(self):
        # Deja «self.hand» sin un valor activo (None).
        self.hand=None
        # Deja «self.started» y «self.last_seen» sin un valor activo (None).
        self.started=self.last_seen=None
        # Asigna «False» a «self.latched».
        self.latched=False
        # Deja «self.feedback» sin un valor activo (None).
        self.feedback=None

    # Aplica «@staticmethod» a la declaración siguiente.
    @staticmethod
    # SwitchPinch.measure — Divide la distancia entre puntas por una escala de palma y exige que los demás
    # dedos distingan el gesto.
    # Parámetro hand → puntos de la mano que se analiza.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro central → exige que el gesto se inicie en la zona central.
    # Llamadas directas según la ruta que se tome → max, np.linalg.norm, np.isfinite, float, palm_center, min,
    # extended_fingers, sum, pose.
    # Retornos explícitos → None o (gap, False) o (gap, pose(hand, size) != 'v').
    def measure(hand,size,central):
        # Entra en esta rama si se cumple «hand is None». Termina esta llamada sin entregar un valor distinto
        # de None.
        if hand is None:return None
        # Multiplica «hand[:, :2]» y «size». Asigna el resultado a «p».
        p=hand[:,:2]*size
        # Si la palma gira, el ancho de los nudillos se acorta en la imagen.
        # Selecciona el máximo de «np.linalg.norm(p[5] - p[17]), 0.8 * np.linalg.norm(p[0] - p[9])». Asigna el
        # resultado a «scale».
        scale=max(np.linalg.norm(p[5]-p[17]),.8*np.linalg.norm(p[0]-p[9]))
        # Entra en esta rama si se cumple «scale < 5 or not np.isfinite(scale)». Termina esta llamada sin
        # entregar un valor distinto de None.
        if scale<5 or not np.isfinite(scale):return None
        # Los puntos 4 y 20 son las puntas del pulgar y del meñique. Dividir por el tamaño aparente de la mano
        # compensa la distancia a la cámara.
        gap=float(np.linalg.norm(p[4]-p[20])/scale)
        # Entra en esta rama si se cumple «gap > SwitchPinch.RELEASE». Entrega «(gap, False)» al código que
        # llamó a la función.
        if gap>SwitchPinch.RELEASE:return (gap,False)
        # Entra en esta rama si se cumple «central and (not 1 / 3 <= palm_center(hand)[0] <= 2 / 3)». Entrega
        # «(gap, False)» al código que llamó a la función.
        if central and not 1/3<=palm_center(hand)[0]<=2/3:return (gap,False)
        # Divide «np.linalg.norm(p[[8, 12, 16]] - p[4], axis=1)» por «scale». Asigna el resultado a «other».
        other=np.linalg.norm(p[[8,12,16]]-p[4],axis=1)/scale
        # Distinguir la punta del meñique de las pinzas del mouse y de niveles.
        # Evalúa de izquierda a derecha «min(other[:2]) > max(0.32, gap + 0.06) and other[2] + 0.04 > gap»
        # hasta el primer valor falso. Asigna el resultado a «clear».
        clear=min(other[:2])>max(.32,gap+.06) and other[2]+.04>gap
        # Entra en esta rama si se cumple «not clear». Entrega «(gap, False)» al código que llamó a la
        # función.
        if not clear:return gap,False
        # Llama a «extended_fingers» con «hand, size». Asigna el resultado a «fingers».
        fingers=extended_fingers(hand,size)
        # Entra en esta rama si se cumple «not fingers or sum(fingers[:3]) < 2». Entrega «(gap, False)» al
        # código que llamó a la función.
        if not fingers or sum(fingers[:3])<2:return gap,False
        # Entrega «(gap, pose(hand, size) != 'v')» al código que llamó a la función.
        return gap,pose(hand,size)!='v'

    # SwitchPinch.update — Sigue a la mano que empezó la pinza. Usa tolerancias distintas para entrar y salir
    # y evita dos cambios por una sola unión.
    # Parámetro left → puntos de la mano izquierda si está visible.
    # Parámetro right → puntos de la mano derecha si está visible.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro central por defecto False → exige que el gesto se inicie en la zona central.
    # Puede modificar self.hand, self.last_seen, self.feedback, self.started, self.latched.
    # Llamadas directas según la ruta que se tome → self.measure, readings.items, dict, self.clear, min,
    # round.
    # Retornos explícitos → False o self.latched.
    def update(self,left,right,size,now,central=False):
        # Recorre «[('right', right), ('left', left)]» usando «(side, hand)» para producir «side →
        # self.measure(hand, size, central)». Asigna el resultado a «readings».
        readings={side:self.measure(hand,size,central)
                  # Continúa la expresión de SwitchPinch.update con «for side,hand in
                  # [('right',right),('left',left)]}».
                  for side,hand in [('right',right),('left',left)]}
        # Entra en esta rama si se cumple «self.latched».
        if self.latched:
            # La otra mano abierta no debe rearmar una pinza que sigue cerrada.
            # Recorre «readings.items()» usando «(side, m)» para producir «side» cuando se cumple «m and m[0]
            # <= self.RELEASE and m[1]». Asigna el resultado a «held».
            held=[side for side,m in readings.items() if m and m[0]<=self.RELEASE and m[1]]
            # Entra en esta rama si se cumple «not held and readings[self.hand] and (readings[self.hand][0] <=
            # self.RELEASE)».
            if not held and readings[self.hand] and readings[self.hand][0]<=self.RELEASE:
                # Una pinza índice-pulgar o un puño no retienen el cambio de modo.
                # Entra en esta rama si se cumple «now - self.last_seen <= self.GAP». Entrega «False» al
                # código que llamó a la función.
                if now-self.last_seen<=self.GAP:return False
            # Entra en esta rama si se cumple «held».
            if held:
                # Entra en esta rama si se cumple «self.hand not in held». Lee de «held» la selección «0».
                # Asigna el resultado a «self.hand».
                if self.hand not in held:self.hand=held[0]
                # Asigna a «self.last_seen» la referencia actual de «now».
                self.last_seen=now
                # Crea un diccionario con «hand=self.hand, progress=100, accepted=True». Asigna el resultado a
                # «self.feedback».
                self.feedback=dict(hand=self.hand,progress=100,accepted=True)
                # Entrega «False» al código que llamó a la función.
                return False
            # Entra en esta rama si se cumple «readings[self.hand] is None and now - self.last_seen < 0.35».
            # Entrega «False» al código que llamó a la función.
            if readings[self.hand] is None and now-self.last_seen<.35:return False
            # Llama a «self.clear» sin pasar argumentos.
            self.clear()
        # El umbral se relaja para la mano que ya estaba en seguimiento. Así una vibración cerca del límite no
        # interrumpe el contacto.
        candidates=[side for side,m in readings.items()
                    # Completa la expresión con «if m and m[1] and m[0]<=(.47 if self.hand==side else .39)]».
                    if m and m[1] and m[0]<=(.47 if self.hand==side else .39)]
        # Entra en esta rama si se cumple «not candidates».
        if not candidates:
            # Entra en esta rama si se cumple «self.hand and now - self.last_seen <= self.GAP».
            if self.hand and now-self.last_seen<=self.GAP:
                # Lee de «readings» la selección «self.hand». Asigna el resultado a «m».
                m=readings[self.hand]
                # Entra en esta rama si se cumple «m is None or m[0] < self.RELEASE». Entrega «False» al
                # código que llamó a la función.
                if m is None or m[0]<self.RELEASE:return False
            # Entra en esta rama si se cumple «self.hand». Llama a «self.clear» sin pasar argumentos.
            if self.hand:self.clear()
            # Entrega «False» al código que llamó a la función.
            return False
        # Entra en esta rama si se cumple «self.hand not in candidates».
        if self.hand not in candidates:
            # Lee de «candidates» la selección «0». Asigna el resultado a «self.hand».
            self.hand=candidates[0]
            # Asigna a «self.started» la referencia actual de «now».
            self.started=now
        # Asigna a «self.last_seen» la referencia actual de «now».
        self.last_seen=now
        # Selecciona el mínimo de «100, round((now - self.started) * 100 / self.HOLD)». Asigna el resultado a
        # «progress».
        progress=min(100,round((now-self.started)*100/self.HOLD))
        # Evalúa la comparación «now - self.started >= self.HOLD». Asigna el resultado a «self.latched».
        self.latched=now-self.started>=self.HOLD
        # Crea un diccionario con «hand=self.hand, progress=progress, accepted=self.latched». Asigna el
        # resultado a «self.feedback».
        self.feedback=dict(hand=self.hand,progress=progress,accepted=self.latched)
        # Entrega «self.latched» al código que llamó a la función.
        return self.latched


# Media — Coordina Niveles, Flechas y Reproductor. Solo el submodo elegido interpreta el desplazamiento.
class Media:
    # Documentación original de Media.
    """Al separar yemas, fija el lado de inicio hasta salir del ajuste."""
    # Usa «('levels', 'arrows', 'player')». Asigna el resultado a «MODES».
    MODES=('levels','arrows','player')

    # Media.__init__ — Crea el detector de pinza y prepara el submodo inicial.
    # Parámetro sub por defecto 'levels' → submodo multimedia elegido.
    # Puede modificar self.pinch.
    # Llamadas directas según la ruta que se tome → SwitchPinch, self.select.
    # Al terminar normalmente devuelve None.
    def __init__(self,sub='levels'):
        # Llama a «SwitchPinch» sin pasar argumentos. Asigna el resultado a «self.pinch».
        self.pinch=SwitchPinch()
        # Llama a «self.select» con «sub».
        self.select(sub)

    # Aplica «@property» a la declaración siguiente.
    @property
    # Media.arrows — Expone si está activo el submodo de flechas para los consumidores anteriores.
    # Sin argumentos explícitos además de la instancia.
    # Retornos explícitos → self.sub == 'arrows'.
    def arrows(self):
        # Entrega «self.sub == 'arrows'» al código que llamó a la función.
        return self.sub=='arrows'

    # Aplica «@arrows.setter» a la declaración siguiente.
    @arrows.setter
    # Media.arrows — Traduce el indicador booleano a la selección del submodo.
    # Parámetro value → valor que se desea aplicar.
    # Llamadas directas según la ruta que se tome → self.select.
    # Al terminar normalmente devuelve None.
    def arrows(self,value):
        # Llama a «self.select» con «sub ← 'arrows' if value else 'levels'».
        self.select('arrows' if value else 'levels')

    # Media.select — Selecciona o recorre los submodos y limpia los gestos pendientes de la selección
    # anterior.
    # Parámetro sub por defecto None → submodo multimedia elegido.
    # Puede modificar self.sub.
    # Llamadas directas según la ruta que se tome → self.MODES.index, len, self.reset_levels,
    # self.reset_navigation.
    # Retornos explícitos → None.
    def select(self,sub=None):
        # Entra en esta rama si se cumple «sub is None». Lee de «self.MODES» la selección
        # «(self.MODES.index(self.sub) + 1) % len(self.MODES)». Asigna el resultado a «sub».
        if sub is None:sub=self.MODES[(self.MODES.index(self.sub)+1)%len(self.MODES)]
        # Entra en esta rama si se cumple «sub not in self.MODES». Termina la función en este punto y devuelve
        # None.
        if sub not in self.MODES:return
        # Asigna a «self.sub» la referencia actual de «sub».
        self.sub=sub
        # Llama a «self.reset_levels» sin pasar argumentos.
        self.reset_levels()
        # Llama a «self.reset_navigation» sin pasar argumentos.
        self.reset_navigation()

    # Media.reset_navigation — Reinicia los dos tercios y la ventana de tiempo que permite pausar el
    # reproductor.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.left, self.right, self.context, self.last_nav, self.nav_at, self.play_until,
    # self.play_hold.
    # Llamadas directas según la ruta que se tome → Thirds, Hold.
    # Al terminar normalmente devuelve None.
    def reset_navigation(self):
        # Llama a «Thirds» sin pasar argumentos. Asigna el resultado a «self.left».
        self.left=Thirds()
        # Llama a «Thirds» sin pasar argumentos. Asigna el resultado a «self.right».
        self.right=Thirds()
        # Deja «self.context» sin un valor activo (None).
        self.context=None
        # Deja «self.last_nav» sin un valor activo (None).
        self.last_nav=None
        # Asigna «0» a «self.nav_at».
        self.nav_at=0
        # Deja «self.play_until» sin un valor activo (None).
        self.play_until=None
        # Llama a «Hold» sin pasar argumentos. Asigna el resultado a «self.play_hold».
        self.play_hold=Hold()

    # Media.navigation — Da prioridad a V derecha más palma izquierda para programas. En Flechas separa teclas
    # y pestañas, en Reproductor separa pista y avance.
    # Parámetro left → puntos de la mano izquierda si está visible.
    # Parámetro right → puntos de la mano derecha si está visible.
    # Parámetro left_pose → postura detectada en la mano izquierda.
    # Parámetro right_pose → postura detectada en la mano derecha.
    # Parámetro hidden → indica si el panel principal está oculto.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.context, self.play_until, self.last_nav, self.nav_at.
    # Llamadas directas según la ruta que se tome → self.reset_navigation, self.left.update,
    # self.right.update, palm_center, self.play_hold.get.
    # Retornos explícitos → [event] o [].
    def navigation(self,left,right,left_pose,right_pose,hidden,now):
        # Con el panel oculto, la V derecha convierte el movimiento de la palma izquierda en una orden para
        # cambiar de programa.
        chord=hidden and right_pose=='v' and left_pose=='palm'
        # Reúne las tres condiciones que deciden qué significará el próximo cruce de tercio.
        context=(self.sub,hidden,chord)
        # Entra en esta rama si se cumple «self.context != context».
        if self.context!=context:
            # Al cambiar el contexto descarta el movimiento pendiente. Una mano que ya estaba en un lateral no
            # debe activar el modo nuevo.
            self.reset_navigation()
            # Asigna a «self.context» la referencia actual de «context».
            self.context=context
        # El gesto para cambiar de programa tiene prioridad sobre los controles del reproductor.
        player=self.sub=='player' and not chord
        # Evalúa la comparación «left_pose == 'palm'». Asigna el resultado a «use_left».
        use_left=left_pose=='palm'
        # La palma derecha puede actuar en el reproductor o en oculto cuando la V no está reservada para otra
        # acción.
        use_right=right_pose=='palm' and not chord and (player or hidden)
        # Alimenta el detector de tercios izquierdo. Al enviar None cancela los cruces de una mano que ya no
        # está abierta.
        left_dir=self.left.update(left if use_left else None,now)
        # Mantiene independiente el historial de la mano derecha para que no complete un gesto iniciado con la
        # izquierda.
        right_dir=self.right.update(right if use_right else None,now)
        # La combinación de dos manos tiene prioridad sobre los mandos del reproductor.
        event=None
        # Entra en esta rama si se cumple «chord and left_dir».
        if chord and left_dir:
            # Construye app_left o app_right para que la sesión cambie de programa.
            event=('navigate','app_'+left_dir)
        # Si las ramas anteriores fallaron, comprueba «player».
        elif player:
            # Entra en esta rama si se cumple «left_dir».
            if left_dir:
                # En el reproductor, el desplazamiento izquierdo selecciona la pista anterior o siguiente.
                event=('transport','prev' if left_dir=='left' else 'next')
            # Si las ramas anteriores fallaron, comprueba «right_dir».
            elif right_dir:
                # La palma derecha retrocede o adelanta dentro de la pista actual.
                event=('transport','rewind' if right_dir=='left' else 'forward')
            # Una mano tarda varios fotogramas en pasar de palma abierta a puño.
            # Evalúa de izquierda a derecha «left is not None and 1 / 3 <= palm_center(left)[0] <= 2 / 3»
            # hasta el primer valor falso. Asigna el resultado a «centered».
            centered=left is not None and 1/3<=palm_center(left)[0]<=2/3
            # Entra en esta rama si se cumple «event or not centered».
            if event or not centered:
                # Deja «self.play_until» sin un valor activo (None).
                self.play_until=None
            # Si las ramas anteriores fallaron, comprueba «self.left.armed».
            elif self.left.armed:
                # Da 550 ms para pasar de palma abierta en el centro a puño sin confundir la transición con
                # otro gesto.
                self.play_until=now+.55
            # Evalúa de izquierda a derecha «self.play_until is not None and now <= self.play_until» hasta el
            # primer valor falso. Asigna el resultado a «ready».
            ready=self.play_until is not None and now<=self.play_until
            # Confirma el puño durante 120 ms dentro de esa ventana antes de alternar la reproducción.
            if self.play_hold.get('fist' if ready and left_pose=='fist' else None,now,.12):
                # Usa «('transport', 'play')». Asigna el resultado a «event».
                event=('transport','play')
                # Deja «self.play_until» sin un valor activo (None).
                self.play_until=None
        # Si las ramas anteriores fallaron, comprueba «right_dir».
        elif right_dir:
            # Genera tab_left o tab_right para recorrer pestañas de la ventana activa.
            event=('navigate','tab_'+right_dir)
        # Si las ramas anteriores fallaron, comprueba «left_dir».
        elif left_dir:
            # Envía la flecha correspondiente al cruce de la mano izquierda sin desplazar el cursor.
            event=('navigate','arrow_'+left_dir)
        # Entra en esta rama si se cumple «event».
        if event:
            # Conserva la última acción y su instante para que la interfaz pueda resaltarla brevemente.
            self.last_nav,self.nav_at=event[1],now
            # Entrega «[event]» al código que llamó a la función.
            return [event]
        # Entrega «[]» al código que llamó a la función.
        return []

    # Media.diagnostic — Prepara las posiciones y permisos de ambas manos para el monitor.
    # Parámetro left → puntos de la mano izquierda si está visible.
    # Parámetro right → puntos de la mano derecha si está visible.
    # Parámetro left_pose → postura detectada en la mano izquierda.
    # Parámetro right_pose → postura detectada en la mano derecha.
    # Parámetro hidden → indica si el panel principal está oculto.
    # Parámetro chord → indica si se combinan dos gestos.
    # Llamadas directas según la ruta que se tome → dict, self.left.status, self.right.status.
    # Retornos explícitos → dict(left=self.left.status(left, left_pose, self.sub != 'levels' or chord),
    # right=self.…
    def diagnostic(self,left,right,left_pose,right_pose,hidden,chord):
        # Crea un diccionario con «left=self.left.status(left, left_pose, self.sub …,
        # right=self.right.status(right, right_pose, (self.…, chord=chord» y devuelve el resultado.
        return dict(left=self.left.status(left,left_pose,self.sub!='levels' or chord),
                    # Pasa el argumento right = «self.right.status(right, right_pose, (self.sub == 'player' or
                    # (hi…» a «dict».
                    right=self.right.status(right,right_pose,(self.sub=='player' or hidden and self.arrows) and not chord),
                    # Pasa el argumento chord = «chord» a «dict».
                    chord=chord)

    # Media.flash — Mantiene brevemente el nombre de la orden para que se alcance a leer.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Retornos explícitos → self.last_nav if now - self.nav_at < 0.8 else None.
    def flash(self,now):
        # Elige «self.last_nav» si se cumple «now - self.nav_at < 0.8» y en otro caso usa «None» y devuelve el
        # resultado.
        return self.last_nav if now-self.nav_at<.8 else None

    # Media.reset_levels — Limpia la pinza de nivel, su filtro y la posible confirmación de la mano opuesta.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.side, self.gate, self.confirm, self.last, self.filtered, self.lost,
    # self.wait_release, self.candidates, self.hint, self.busy.
    # Llamadas directas según la ruta que se tome → Hold, FistClick.
    # Al terminar normalmente devuelve None.
    def reset_levels(self):
        # Deja «self.side» sin un valor activo (None).
        self.side=None
        # Llama a «Hold» sin pasar argumentos. Asigna el resultado a «self.gate».
        self.gate=Hold()
        # Llama a «FistClick» sin pasar argumentos. Asigna el resultado a «self.confirm».
        self.confirm=FistClick()
        # Deja «self.last» y «self.filtered» sin un valor activo (None).
        self.last=self.filtered=None
        # Deja «self.lost» sin un valor activo (None).
        self.lost=None
        # Deja «self.wait_release» sin un valor activo (None).
        self.wait_release=None
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.candidates».
        self.candidates={}
        # Deja «self.hint» sin un valor activo (None).
        self.hint=None
        # Asigna «False» a «self.busy».
        self.busy=False

    # Media._aperture — Valida el tercio y los dedos antes de medir la apertura entre índice y pulgar.
    # Parámetro hand → puntos de la mano que se analiza.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro left → indica si el ajuste corresponde al lado izquierdo.
    # Llamadas directas según la ruta que se tome → palm_center, extended_fingers, any, sum, np.linalg.norm,
    # max, float.
    # Retornos explícitos → None o float(np.linalg.norm(p[4] - p[8]) / scale).
    def _aperture(self,hand,size,left):
        # Entra en esta rama si se cumple «hand is None». Termina esta llamada sin entregar un valor distinto
        # de None.
        if hand is None:return None
        # Lee la coordenada horizontal del centro de la palma para determinar en qué tercio se encuentra.
        x=palm_center(hand)[0]
        # Un pequeño margen evita cortar un ajuste por temblores en el borde.
        # Al continuar un ajuste concede un margen del 4,5 % para evitar cortes por temblor.
        margin=.045 if self.side==('brightness' if left else 'volume') else 0
        # La mano izquierda debe estar en el primer tercio y la derecha en el último. Si sale del margen deja
        # de aceptar el nivel.
        if not (0<=x<1/3+margin if left else 2/3-margin<x<=1):return None
        # Índice libre, medio/anular/meñique recogidos. Un puño no es un nivel cero.
        # extended_fingers compara las articulaciones con las dimensiones del fotograma para saber qué dedos
        # están extendidos.
        fingers=extended_fingers(hand,size)
        # Entra en esta rama si se cumple «not fingers». Termina esta llamada sin entregar un valor distinto
        # de None.
        if not fingers:return None
        # Entra en esta rama si se cumple «any(fingers[1:])».
        if any(fingers[1:]):
            # Entra en esta rama si se cumple «not self.side or sum(fingers[1:]) > 1 or (not fingers[0])».
            # Termina esta llamada sin entregar un valor distinto de None.
            if not self.side or sum(fingers[1:])>1 or not fingers[0]:return None
            # Una lectura aislada del meñique no debería cancelar el ajuste.
            # Entra en esta rama si se cumple «fingers[1]». Termina esta llamada sin entregar un valor
            # distinto de None.
            if fingers[1]:return None
        # Entra en esta rama si se cumple «not fingers[0]».
        if not fingers[0]:
            # Admitir el índice curvo durante una pinza si la punta sobresale del nudillo.
            # Multiplica «hand[:, :2]» y «size». Asigna el resultado a «p».
            p=hand[:,:2]*size
            # Calcula la diferencia entre «np.linalg.norm(p[8] - p[0])» y «np.linalg.norm(p[5] - p[0])».
            # Asigna el resultado a «reach».
            reach=np.linalg.norm(p[8]-p[0])-np.linalg.norm(p[5]-p[0])
            # Entra en esta rama si se cumple «reach < 0.18 * np.linalg.norm(p[5] - p[17])». Termina esta
            # llamada sin entregar un valor distinto de None.
            if reach<.18*np.linalg.norm(p[5]-p[17]):return None
        # Multiplica «hand[:, :2]» y «size». Asigna el resultado a «p».
        p=hand[:,:2]*size
        # Selecciona el máximo de «np.linalg.norm(p[5] - p[17]), 0.8 * np.linalg.norm(p[0] - p[9])». Asigna el
        # resultado a «scale».
        scale=max(np.linalg.norm(p[5]-p[17]),.8*np.linalg.norm(p[0]-p[9]))
        # Interpreta el valor como número de punto flotante mediante «float» con «np.linalg.norm(p[4] - p[8])
        # / scale» y devuelve el resultado.
        return float(np.linalg.norm(p[4]-p[8])/scale)

    # Media.switch — Consulta el detector de cambio de submodo y conserva su progreso visual.
    # Parámetro right → puntos de la mano derecha si está visible.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro left por defecto None → puntos de la mano izquierda si está visible.
    # Parámetro central por defecto True → exige que el gesto se inicie en la zona central.
    # Puede modificar self.busy.
    # Llamadas directas según la ruta que se tome → self.pinch.update.
    # Retornos explícitos → changed.
    def switch(self,right,size,now,*,left=None,central=True):
        # Llama a «self.pinch.update» con «left, right, size, now, central». Asigna el resultado a «changed».
        changed=self.pinch.update(left,right,size,now,central)
        # Evalúa la comparación «self.pinch.hand is not None». Asigna el resultado a «self.busy».
        self.busy=self.pinch.hand is not None
        # Entrega «changed» al código que llamó a la función.
        return changed

    # Media.update — Elige una sola barra. Convierte cambios de apertura en pasos, confirma con el otro puño y
    # cancela si se pierde la mano.
    # Parámetro left → puntos de la mano izquierda si está visible.
    # Parámetro right → puntos de la mano derecha si está visible.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro step → incremento discreto del nivel multimedia.
    # Parámetro allow_toggle por defecto True → habilita el gesto de cambio de submodo.
    # Puede modificar self.busy, self.hint, self.wait_release, self.side, self.confirm, self.filtered,
    # self.last, self.lost.
    # Llamadas directas según la ruta que se tome → self.switch, self.select, self.candidates.clear,
    # self._aperture, self.gate.get, gaps.items, self.candidates.pop, self.candidates.setdefault, min, len,
    # abs, self.candidates.items, max, FistClick, self.confirm.update, pose, self.reset_levels, int.
    # Retornos explícitos → [('submode', self.sub)] o [] o [('overlay',)] o [('level_end', True)] o
    # [('level_end', False)] o [('adjust', self.side, n * step)].
    def update(self,left,right,size,now,step,*,allow_toggle=True):
        # Asigna «False» a «self.busy».
        self.busy=False
        # Deja «self.hint» sin un valor activo (None).
        self.hint=None
        # Entra en esta rama si se cumple «self.side is None and allow_toggle».
        if self.side is None and allow_toggle:
            # Entra en esta rama si se cumple «self.switch(right, size, now, left=left, central=False)».
            if self.switch(right,size,now,left=left,central=False):
                # Llama a «self.select» sin pasar argumentos.
                self.select()
                # Asigna «True» a «self.busy».
                self.busy=True
                # Entrega «[('submode', self.sub)]» al código que llamó a la función.
                return [('submode',self.sub)]
            # Entra en esta rama si se cumple «self.busy».
            if self.busy:
                # Llama a «self.candidates.clear» sin pasar argumentos.
                self.candidates.clear()
                # Entrega «[]» al código que llamó a la función.
                return []
        # Entra en esta rama si se cumple «self.sub != 'levels'». Entrega «[]» al código que llamó a la
        # función.
        if self.sub!='levels':return []
        # Llama a «self._aperture» con «hand ← left, size, left ← True». Asigna el resultado a «a».
        a=self._aperture(left,size,True)
        # Llama a «self._aperture» con «hand ← right, size, left ← False». Asigna el resultado a «b».
        b=self._aperture(right,size,False)
        # Entra en esta rama si se cumple «self.side is None».
        if self.side is None:
            # Agrupa 2 entradas en un diccionario. Asigna el resultado a «gaps».
            gaps={'brightness':a,'volume':b}
            # Entra en esta rama si se cumple «self.wait_release».
            if self.wait_release:
                # Bloquea solo la mano que acaba de confirmar hasta soltar la postura.
                # Entra en esta rama si se cumple «gaps[self.wait_release] is None».
                if gaps[self.wait_release] is None:
                    # Entra en esta rama si se cumple «self.gate.get('free', now, 0.12)». Deja
                    # «self.wait_release» sin un valor activo (None).
                    if self.gate.get('free',now,.12):self.wait_release=None
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Llama a «self.gate.get» con «None, now, 0».
                    self.gate.get(None,now,0)
                    # Deja «gaps[self.wait_release]» sin un valor activo (None).
                    gaps[self.wait_release]=None
                    # Asigna «True» a «self.busy».
                    self.busy=True
                    # Asigna «'Abre la mano que regulaba para repetir'» a «self.hint».
                    self.hint='Abre la mano que regulaba para repetir'
            # Recorre «gaps.items()» y asigna cada elemento a «(name, value)».
            for name,value in gaps.items():
                # Entra en esta rama si se cumple «value is None».
                if value is None:
                    # Llama a «self.candidates.pop» con «name, None».
                    self.candidates.pop(name,None)
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Llama a «self.candidates.setdefault» con «name, (now, value)».
                    self.candidates.setdefault(name,(now,value))
            # Entra en esta rama si se cumple «not self.candidates». Entrega «[]» al código que llamó a la
            # función.
            if not self.candidates:return []
            # Asigna «True» a «self.busy».
            self.busy=True
            # Selecciona el mínimo de «self.candidates, key=lambda key: self.candidates[key][0]». Asigna el
            # resultado a «zone».
            zone=min(self.candidates,key=lambda key:self.candidates[key][0])
            # Entra en esta rama si se cumple «len(self.candidates) == 2 and self.candidates['brightness'][0]
            # == self.candidates['volu…».
            if len(self.candidates)==2 and self.candidates['brightness'][0]==self.candidates['volume'][0]:
                # Si entran juntas, el primer movimiento de apertura elige el nivel.
                # Recorre «self.candidates.items()» usando «(k, (_, start))» para producir «k → abs(gaps[k] -
                # start)». Asigna el resultado a «movement».
                movement={k:abs(gaps[k]-start) for k,(_,start) in self.candidates.items()}
                # Entra en esta rama si se cumple «abs(movement['volume'] - movement['brightness']) < 0.08».
                if abs(movement['volume']-movement['brightness'])<.08:
                    # Asigna «'Mueve solo la pinza que quieres ajustar'» a «self.hint».
                    self.hint='Mueve solo la pinza que quieres ajustar'
                    # Entrega «[]» al código que llamó a la función.
                    return []
                # Selecciona el máximo de «movement, key=movement.get». Asigna el resultado a «zone».
                zone=max(movement,key=movement.get)
            # Elige «'Mantén la izquierda · brillo'» si se cumple «zone == 'brightness'» y en otro caso usa
            # «'Mantén la derecha · volumen'». Asigna el resultado a «self.hint».
            self.hint='Mantén la izquierda · brillo' if zone=='brightness' else 'Mantén la derecha · volumen'
            # Entra en esta rama si se cumple «now - self.candidates[zone][0] < 0.18». Entrega «[]» al código
            # que llamó a la función.
            if now-self.candidates[zone][0]<.18:return []
            # Deja «self.hint» sin un valor activo (None).
            self.hint=None
            # Asigna a «self.side» la referencia actual de «zone».
            self.side=zone
            # Llama a «FistClick» sin pasar argumentos. Asigna el resultado a «self.confirm».
            self.confirm=FistClick()
            # Lee de «gaps» la selección «zone». Asigna el resultado a «self.filtered» y «self.last».
            self.filtered=self.last=gaps[zone]
            # Llama a «self.confirm.update» con «pose(right if zone == 'brightness' else left,…, now».
            self.confirm.update(pose(right if zone=='brightness' else left,size),now)
            # Entrega «[('overlay',)]» al código que llamó a la función.
            return [('overlay',)]
        # Asigna «True» a «self.busy».
        self.busy=True
        # Elige «(a, right)» si se cumple «self.side == 'brightness'» y en otro caso usa «(b, left)». Asigna
        # el resultado a «(gap, other)».
        gap,other=(a,right) if self.side=='brightness' else (b,left)
        # Llama a «pose» con «hand ← other, size». Asigna el resultado a «shape».
        shape=pose(other,size)
        # Entra en esta rama si se cumple «self.confirm.update(shape, now)».
        if self.confirm.update(shape,now):
            # Asigna a «finished» la referencia actual de «self.side».
            finished=self.side
            # Llama a «self.reset_levels» sin pasar argumentos.
            self.reset_levels()
            # Asigna a «self.wait_release» la referencia actual de «finished».
            self.wait_release=finished
            # Asigna «True» a «self.busy».
            self.busy=True
            # Entrega «[('level_end', True)]» al código que llamó a la función.
            return [('level_end',True)]
        # Entra en esta rama si se cumple «gap is None».
        if gap is None:
            # El último valor se conserva mientras la ausencia siga dentro de la tolerancia. Agotar la espera
            # solicita cancelar el cambio.
            if self.lost is None:self.lost=now
            # Entra en esta rama si se cumple «now - self.lost >= 0.55».
            if now-self.lost>=.55:
                # Llama a «self.reset_levels» sin pasar argumentos.
                self.reset_levels()
                # Asigna «True» a «self.busy».
                self.busy=True
                # Entrega «[('level_end', False)]» al código que llamó a la función.
                return [('level_end',False)]
            # Entrega «[]» al código que llamó a la función.
            return []
        # Entra en esta rama si se cumple «self.lost is not None or shape == 'fist'».
        if self.lost is not None or shape=='fist':
            # Reanclar tras una pérdida breve. Nunca interpretar el clic como descenso.
            # Asigna a «self.last» y «self.filtered» la referencia actual de «gap».
            self.last=self.filtered=gap
            # Deja «self.lost» sin un valor activo (None).
            self.lost=None
            # Entrega «[]» al código que llamó a la función.
            return []
        # El filtro mezcla el 55 % de la apertura nueva con el 45 % de la anterior. El residuo insuficiente
        # para un paso se conserva.
        self.filtered=.55*gap+.45*self.filtered
        # Calcula la diferencia entre «self.filtered» y «self.last». Asigna el resultado a «delta».
        delta=self.filtered-self.last
        # Entra en esta rama si se cumple «abs(delta) >= 0.085».
        if abs(delta)>=.085:
            # Convierte el valor a entero mediante «int» con «delta / 0.075». Asigna el resultado a «n».
            n=int(delta/.075)
            # Suma o incorpora «n * 0.075» y actualiza «self.last».
            self.last+=n*.075
            # Entrega «[('adjust', self.side, n * step)]» al código que llamó a la función.
            return [('adjust',self.side,n*step)]
        # Entrega «[]» al código que llamó a la función.
        return []

# Engine — Arbitra los gestos de un fotograma y devuelve por separado datos para dibujar y acciones para
# ejecutar.
# Métodos definidos aquí → __init__, reset, step.
class Engine:
    # Engine.__init__ — Prepara los detectores y deja la carga de modelos para el primer uso.
    # Parámetro models → directorio de modelos para inferencia.
    # Puede modificar self.models, self.pointer, self.media, self.keys, self.writer, self.lsc,
    # self.shortcut_model, self.legacy_shortcut, self.shortcut_error, self.error, self.mode, self.command,
    # self.was_control.
    # Llamadas directas según la ruta que se tome → PalmPointer, Media, Shortcut, Writer.
    # Al terminar normalmente devuelve None.
    def __init__(self,models):
        # Asigna a «self.models» la referencia actual de «models».
        self.models=models
        # Llama a «PalmPointer» sin pasar argumentos. Asigna el resultado a «self.pointer».
        self.pointer=PalmPointer()
        # Llama a «Media» sin pasar argumentos. Asigna el resultado a «self.media».
        self.media=Media()
        # Llama a «Shortcut» sin pasar argumentos. Asigna el resultado a «self.keys».
        self.keys=Shortcut()
        # Llama a «Writer» sin pasar argumentos. Asigna el resultado a «self.writer».
        self.writer=Writer()
        # Deja «self.lsc» sin un valor activo (None).
        self.lsc=None
        # Deja «self.shortcut_model» sin un valor activo (None).
        self.shortcut_model=None
        # Deja «self.legacy_shortcut» sin un valor activo (None).
        self.legacy_shortcut=None
        # Asigna «''» a «self.shortcut_error».
        self.shortcut_error=''
        # Asigna «''» a «self.error».
        self.error=''
        # Deja «self.mode» sin un valor activo (None).
        self.mode=None
        # Deja «self.command» sin un valor activo (None).
        self.command=None
        # Asigna «False» a «self.was_control».
        self.was_control=False

    # Engine.reset — Corta el arrastre y descarta el historial que no debe pasar de un modo al siguiente.
    # Parámetro mode → modo de trabajo.
    # Puede modificar self.pointer, self.writer, self.media, self.mode, self.writing, self.capturing,
    # self.gate_lost, self.exit_since, self.rotation.
    # Llamadas directas según la ruta que se tome → self.pointer.release, PalmPointer, Writer, Media,
    # self.lsc.reset.
    # Retornos explícitos → actions.
    def reset(self,mode):
        # Llama a «self.pointer.release» sin pasar argumentos. Asigna el resultado a «actions».
        actions=self.pointer.release()
        # Llama a «PalmPointer» sin pasar argumentos. Asigna el resultado a «self.pointer».
        self.pointer=PalmPointer()
        # Llama a «Writer» sin pasar argumentos. Asigna el resultado a «self.writer».
        self.writer=Writer()
        # Asigna a «pinch» la referencia actual de «self.media.pinch».
        pinch=self.media.pinch
        # Llama a «Media» con «sub ← self.media.sub». Asigna el resultado a «self.media».
        self.media=Media(self.media.sub)
        # Entra en esta rama si se cumple «pinch.latched and mode == 'multimedia' and (self.mode in ('mouse',
        # 'home', 'keyboard', …».
        if pinch.latched and mode=='multimedia' and self.mode in ('mouse','home','keyboard','multimedia'):
            # Asigna a «self.media.pinch» la referencia actual de «pinch».
            self.media.pinch=pinch
        # Asigna a «self.mode» la referencia actual de «mode».
        self.mode=mode
        # Asigna «False» a «self.writing».
        self.writing=False
        # Asigna «False» a «self.capturing».
        self.capturing=False
        # Deja «self.gate_lost» sin un valor activo (None).
        self.gate_lost=None
        # Deja «self.exit_since» sin un valor activo (None).
        self.exit_since=None
        # Deja «self.rotation» sin un valor activo (None).
        self.rotation=None
        # Entra en esta rama si se cumple «self.lsc». Llama a «self.lsc.reset» sin pasar argumentos.
        if self.lsc: self.lsc.reset()
        # Entrega «actions» al código que llamó a la función.
        return actions

    # Engine.step — Aplica prioridades. Resuelve atajos y multimedia antes del cursor, aísla la escritura LSC
    # y devuelve estado y órdenes al bucle de cámara.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro screen → resolución del monitor en píxeles (ancho, alto).
    # Parámetro cfg → preferencias efectivas de la sesión.
    # Parámetro mode → modo activo que decide qué gestos pueden producir acciones.
    # Puede modificar self.writing, self.exit_since, self.writer, self.media, self.was_control, self.command,
    # self.shortcut_model, self.shortcut_error, self.legacy_shortcut, self.shortcut_retry, self.cooldown,
    # self.rotation, self.lsc, self.error, self.retry_at, self.capturing, self.gate_lost.
    # Llamadas directas según la ruta que se tome → hand_slots, cfg.get, bool, pose,
    # (palm_center(pointer_hand) if palm else pointer_hand[8, :2]).tolist, palm_center, self.reset, dict,
    # size.tolist, list, min, round, actions.append, self.media.diagnostic, self.pointer.release, Writer,
    # Media, self.lsc.reset, getattr, Candidate, ClasificadorLSC.cargar, f[main].copy,
    # (self.shortcut_model.predict(x).label if self.shortcut_model is not None else self.lega…,
    # self.shortcut_model.predict, self.legacy_shortcut.predecir, data.update, self.keys.update,
    # self.media.switch, self.media.update, self.media.reset_navigation, self.media.navigation,
    # self.media.flash, self.pointer.pos.tolist, self.pointer.track, self.pointer.update, pinch_ratios,
    # hand[8, :2].copy, max, abs, float, LSCProfile, (self.models / (k + '_candidate.npz')).is_file, ',
    # '.join, str, valid.copy, self.lsc.update, sum, int, self.writer.update.
    # Devuelve el estado para la interfaz y la lista de acciones que debe procesar el adaptador.
    def step(self,sample,now,screen,cfg,mode):
        # Importa LSCProfile desde application.live_gestures.
        from application.live_gestures import LSCProfile
        # Separa el vector de rasgos, los puntos tridimensionales, el tamaño de cámara y la máscara de manos
        # detectadas.
        f,p,size,valid=sample
        # MediaPipe recibe imagen espejo. Mantener los slots originales del entrenamiento.
        # Llama a «hand_slots» con «swap ← cfg.get('swap_hands', False)». Asigna el resultado a «(left,
        # right)».
        left,right=hand_slots(cfg.get('swap_hands',False))
        # Elige «(right, left)» si se cumple «cfg['dominant'] == 'right'» y en otro caso usa «(left, right)».
        # Asigna el resultado a «(main, other)».
        main,other=(right,left) if cfg['dominant']=='right' else (left,right)
        # Elige «p[main]» si se cumple «valid[main]» y en otro caso usa «None». Asigna el resultado a «hand».
        hand=p[main] if valid[main] else None
        # Elige «p[other]» si se cumple «valid[other]» y en otro caso usa «None». Asigna el resultado a «aux».
        aux=p[other] if valid[other] else None
        # Evalúa de izquierda a derecha «mode == 'lsc' and bool(cfg.get('typing'))» hasta el primer valor
        # falso. Asigna el resultado a «writing».
        writing=mode=='lsc' and bool(cfg.get('typing'))
        # Evalúa la comparación «cfg.get('pointer_mode', 'palm') == 'palm'». Asigna el resultado a «palm».
        palm=cfg.get('pointer_mode','palm')=='palm'
        # Al escribir se reservan puño y palma a la mano auxiliar. La mano de letras debe poder representar B
        # u O.
        control=pose(aux,size)
        # Entra en esta rama si se cumple «writing and control not in ('fist', 'palm')».
        if writing and control not in ('fist','palm'):
            # Mientras se escribe, solo se aceptan puño y palma de la mano auxiliar para controlar el texto.
            control=None
        # Durante la escritura la mano que deletrea pertenece solo al alfabeto.
        # Al deletrear trata la mano principal como seña para evitar que letras parecidas a una palma o un
        # puño disparen un clic.
        main_pose=('sign' if hand is not None else None) if writing else pose(hand,size)
        # Elige «p[left] if valid[left] else None» si se cumple «palm» y en otro caso usa «hand». Asigna el
        # resultado a «pointer_hand».
        pointer_hand=(p[left] if valid[left] else None) if palm else hand
        # Deja «point» sin un valor activo (None).
        point=None
        # Entra en esta rama si se cumple «pointer_hand is not None and (not writing)».
        if pointer_hand is not None and not writing:
            # Convierte el arreglo a estructuras nativas de Python mediante «(palm_center(pointer_hand) if
            # palm else pointer_hand[8, :2]).tolist». Asigna el resultado a «point».
            point=(palm_center(pointer_hand) if palm else pointer_hand[8,:2]).tolist()
        # Usa «[]». Asigna el resultado a «actions».
        actions=[]
        # Entra en esta rama si se cumple «mode != self.mode or writing != self.writing».
        if mode!=self.mode or writing!=self.writing:
            # Suma o incorpora «self.reset(mode)» y actualiza «actions».
            actions+=self.reset(mode)
            # Asigna a «self.writing» la referencia actual de «writing».
            self.writing=writing
        # Crea un diccionario con «ctrl=control == 'v' and (not cfg.get('testing')), control=control,
        # main_pose=main_pose, letter=None, static=None, sub=self.media.sub, side=None, detail='',
        # point=point, size=size.…». Asigna el resultado a «data».
        data=dict(ctrl=control=='v' and not cfg.get('testing'),control=control,main_pose=main_pose,
                  # Pasa el argumento side = «None» a «dict».
                  letter=None,static=None,sub=self.media.sub,side=None,
                  # Pasa el argumento point = «point» a «dict».
                  detail='',point=point,
                  # Pasa el argumento cursor = «None» a «dict». Llamadas de esta línea → size.tolist().
                  size=size.tolist(),screen=list(screen),cursor=None)
        # Entra en esta rama si se cumple «writing and control == 'palm' and (hand is None)».
        if writing and control=='palm' and hand is None:
            # Si solo queda la palma de control durante dos segundos se pide salir de escritura.
            if self.exit_since is None:self.exit_since=now
            # Calcula la diferencia entre «now» y «self.exit_since». Asigna el resultado a «elapsed».
            elapsed=now-self.exit_since
            # Selecciona el mínimo de «100, round(elapsed * 50)». Asigna el resultado a
            # «data['exit_progress']».
            data['exit_progress']=min(100,round(elapsed*50))
            # Entra en esta rama si se cumple «elapsed >= 2».
            if elapsed>=2:
                # Agrega a «actions» el valor «('stop_typing',)». Llamadas de esta línea →
                # actions.append(('stop_typing',)).
                actions.append(('stop_typing',))
                # Deja «self.exit_since» sin un valor activo (None).
                self.exit_since=None
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Deja «self.exit_since» sin un valor activo (None).
            self.exit_since=None
        # Evalúa la comparación «mode == 'multimedia'». Asigna el resultado a «media_mode».
        media_mode=mode=='multimedia'
        # Convierte el resultado en verdadero o falso mediante «bool» con «cfg.get('hidden')». Asigna el
        # resultado a «hidden».
        hidden=bool(cfg.get('hidden'))
        # Elige «p[left]» si se cumple «valid[left]» y en otro caso usa «None». Asigna el resultado a
        # «left_hand».
        left_hand=p[left] if valid[left] else None
        # Elige «p[right]» si se cumple «valid[right]» y en otro caso usa «None». Asigna el resultado a
        # «right_hand».
        right_hand=p[right] if valid[right] else None
        # Elige «(control, main_pose)» si se cumple «main == right» y en otro caso usa «(main_pose, control)».
        # Asigna el resultado a «(left_pose, right_pose)».
        left_pose,right_pose=(control,main_pose) if main==right else (main_pose,control)
        # Reserva V derecha y palma izquierda para cambiar de programa en oculto si ninguna barra está en uso.
        media_chord=media_mode and hidden and right_pose=='v' and left_pose=='palm' and not self.media.side
        # Entra en esta rama si se cumple «media_mode».
        if media_mode:
            # Llama a «self.media.diagnostic» con «left_hand, right_hand, left_pose, right_pose, hidden,
            # media_chord». Asigna el resultado a «data['nav_hands']».
            data['nav_hands']=self.media.diagnostic(left_hand,right_hand,left_pose,right_pose,hidden,media_chord)
        # El atajo global con V cede prioridad al cambio de programa y al ajuste de niveles en curso.
        if control=='v' and not cfg.get('testing') and not media_chord and not (media_mode and self.media.side):
            # Suma o incorpora «self.pointer.release()» y actualiza «actions».
            actions+=self.pointer.release()
            # Entra en esta rama si se cumple «not self.was_control».
            if not self.was_control:
                # Llama a «Writer» sin pasar argumentos. Asigna el resultado a «self.writer».
                self.writer=Writer()
                # Llama a «Media» con «sub ← self.media.sub». Asigna el resultado a «self.media».
                self.media=Media(self.media.sub)
                # Entra en esta rama si se cumple «self.lsc». Llama a «self.lsc.reset» sin pasar argumentos.
                if self.lsc:self.lsc.reset()
            # Asigna «True» a «self.was_control».
            self.was_control=True
            # Atajos de una postura. El estabilizador temporal se reserva para escritura.
            # Deja «self.command» sin un valor activo (None).
            self.command=None
            # Entra en esta rama si se cumple «data['main_pose'] == 'v'».
            if data['main_pose']=='v':
                # Asigna «'v'» a «self.command».
                self.command='v'
            # Si las ramas anteriores fallaron, comprueba «hand is not None».
            elif hand is not None:
                # Entra en esta rama si se cumple «self.shortcut_model is None and self.legacy_shortcut is
                # None and (now >= getattr(self, …».
                if self.shortcut_model is None and self.legacy_shortcut is None and now>=getattr(self,'shortcut_retry',0):
                    # Importa Candidate desde application.lsc.lsc70_inference.
                    from application.lsc.lsc70_inference import Candidate
                    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                    try:
                        # Elige «self.lsc.static» si se cumple «self.lsc» y en otro caso usa
                        # «Candidate(self.models / 'static_candidate.npz', 'static')». Asigna el resultado a
                        # «self.shortcut_model».
                        self.shortcut_model=(self.lsc.static if self.lsc else
                                             # Continúa la expresión de Engine.step con
                                             # «Candidate(self.models/'static_candidate.npz','static'))».
                                             Candidate(self.models/'static_candidate.npz','static'))
                        # Asigna «''» a «self.shortcut_error».
                        self.shortcut_error=''
                    # Si el candidato estático no existe, el instalador básico puede consultar el clasificador
                    # de vecinos.
                    except FileNotFoundError:
                        # Importa ClasificadorLSC desde application.lsc.lsc_clasificador.
                        from application.lsc.lsc_clasificador import ClasificadorLSC
                        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                        try:
                            # Llama a «ClasificadorLSC.cargar» con «ruta ← self.models.parent /
                            # 'lsc_knn.npz'». Asigna el resultado a «self.legacy_shortcut».
                            self.legacy_shortcut=ClasificadorLSC.cargar(self.models.parent/'lsc_knn.npz')
                            # Asigna «'Atajos con el modelo básico KNN'» a «self.shortcut_error».
                            self.shortcut_error='Atajos con el modelo básico KNN'
                        # Atiende «(ValueError, OSError, KeyError)» en esta rama.
                        except (ValueError,OSError,KeyError):
                            # Combina «now» y «3». Asigna el resultado a «self.shortcut_retry».
                            self.shortcut_retry=now+3
                            # Asigna «'Falta el modelo de atajos.'» a «self.shortcut_error».
                            self.shortcut_error='Falta el modelo de atajos.'
                    # Atiende «(ValueError, OSError, KeyError)» en esta rama.
                    except (ValueError,OSError,KeyError):
                        # Combina «now» y «3». Asigna el resultado a «self.shortcut_retry».
                        self.shortcut_retry=now+3
                        # Asigna «'Para los atajos con letras falta el modelo estático LSC70.'» a
                        # «self.shortcut_error».
                        self.shortcut_error='Para los atajos con letras falta el modelo estático LSC70.'
                # Entra en esta rama si se cumple «self.shortcut_model is not None or self.legacy_shortcut is
                # not None».
                if self.shortcut_model is not None or self.legacy_shortcut is not None:
                    # Obtiene una copia de los datos mediante «f[main].copy». Asigna el resultado a «x».
                    x=f[main].copy()
                    # Cambiar el signo de cada tercera componente refleja las coordenadas X del vector de
                    # puntos XYZ.
                    if main==1:x[::3]*=-1
                    # Llama a «(self.shortcut_model.predict(x).label if self.shortcut_model is n…» sin pasar
                    # argumentos. Asigna el resultado a «label».
                    label=(self.shortcut_model.predict(x).label if self.shortcut_model is not None
                           # Continúa la expresión de Engine.step con «else
                           # self.legacy_shortcut.predecir(x)).casefold()».
                           else self.legacy_shortcut.predecir(x)).casefold()
                    # Entra en esta rama si se cumple «label in self.keys.commands and label != 'v'».
                    if label in self.keys.commands and label!='v':
                        # Asigna a «self.command» la referencia actual de «label».
                        self.command=label
                    # Asigna a «data['candidate']» la referencia actual de «label».
                    data['candidate']=label
            # Actualiza los campos de «data» con «detail=self.shortcut_error if self.command != 'v' …,
            # letter=self.command». Llamadas de esta línea → data.update(detail=self.shortcut_error if
            # self.command != 'v' …, letter=self.co…).
            data.update(detail=self.shortcut_error if self.command!='v' else '',letter=self.command)
            # Llama a «self.keys.update» con «control, self.command, now, cfg['hold_ms'] / 1000». Asigna el
            # resultado a «cmd».
            cmd=self.keys.update(control,self.command,now,cfg['hold_ms']/1000)
            # Actualiza los campos de «data» con «progress=self.keys.progress, accepted=self.keys.latched».
            # Llamadas de esta línea → data.update(progress=self.keys.progress, accepted=self.keys.latched).
            data.update(progress=self.keys.progress,accepted=self.keys.latched)
            # Entra en esta rama si se cumple «cmd». Agrega a «actions» el valor «('command', cmd)». Llamadas
            # de esta línea → actions.append(('command', cmd)).
            if cmd:actions.append(('command',cmd))
            # Entrega «(data, actions)» al código que llamó a la función.
            return data,actions
        # Llama a «self.keys.update» con «None, None, now, 0».
        self.keys.update(None,None,now,0)
        # Entra en esta rama si se cumple «self.was_control».
        if self.was_control:
            # Al terminar un atajo se descartan las posturas residuales durante una fracción de segundo.
            self.was_control=False
            # Entra en esta rama si se cumple «self.lsc». Llama a «self.lsc.reset» sin pasar argumentos.
            if self.lsc:self.lsc.reset()
            # Combina «now» y «0.25». Asigna el resultado a «self.cooldown».
            self.cooldown=now+.25
        # Entra en esta rama si se cumple «now < getattr(self, 'cooldown', 0)». Entrega «(data, actions)» al
        # código que llamó a la función.
        if now<getattr(self,'cooldown',0):return data,actions
        # Entra en esta rama si se cumple «hidden and mode in ('home', 'mouse', 'keyboard') and (not
        # cfg.get('keyboard_open')) and…».
        if (hidden and mode in ('home','mouse','keyboard') and
                # Continúa la expresión de Engine.step con «not cfg.get('keyboard_open') and not
                # cfg.get('testing')):».
                not cfg.get('keyboard_open') and not cfg.get('testing')):
            # Entra en esta rama si se cumple «self.media.switch(right_hand, size, now)».
            if self.media.switch(right_hand,size,now):
                # Agrega a «actions» el valor «('enter_media',)». Llamadas de esta línea →
                # actions.append(('enter_media',)).
                actions.append(('enter_media',))
            # Entra en esta rama si se cumple «self.media.busy».
            if self.media.busy:
                # Suma o incorpora «self.pointer.release()» y actualiza «actions».
                actions+=self.pointer.release()
                # Entrega «(data, actions)» al código que llamó a la función.
                return data,actions
        # Entra en esta rama si se cumple «media_mode».
        if media_mode:
            # Entra en esta rama si se cumple «not media_chord».
            if not media_chord:
                # Suma o incorpora «self.media.update(left_hand, right_hand, size, now, cfg['volume_s…» y
                # actualiza «actions».
                actions+=self.media.update(left_hand,right_hand,size,now,cfg['volume_step'])
                # Entra en esta rama si se cumple «self.media.busy».
                if self.media.busy:
                    # Suma o incorpora «self.pointer.release()» y actualiza «actions».
                    actions+=self.pointer.release()
                    # Llama a «self.media.reset_navigation» sin pasar argumentos.
                    self.media.reset_navigation()
                    # Actualiza los campos de «data» con «ctrl=False, sub=self.media.sub,
                    # pinch=self.media.pinch.feedback, side=self.media.side, level_hint=self.media.hint,
                    # nav_hands=self.media.diagnostic(left_hand, right_hand…». Llamadas de esta línea →
                    # data.update(ctrl=False, sub=self.media.sub, pinch=self.media.pinch.feedback, si…).
                    data.update(ctrl=False,sub=self.media.sub,pinch=self.media.pinch.feedback,
                                # Pasa el argumento nav_hands = «self.media.diagnostic(left_hand, right_hand,
                                # left_pose, right_pos…» a «data.update».
                                side=self.media.side,level_hint=self.media.hint,nav_hands=self.media.diagnostic(
                                    # Pasa «False» a «self.media.diagnostic».
                                    left_hand,right_hand,left_pose,right_pose,hidden,False))
                    # Entrega «(data, actions)» al código que llamó a la función.
                    return data,actions
            # El panel visible siempre conserva el puntero. En oculto una sola
            # máquina consume las palmas y los puños por cada fotograma.
            # Entra en esta rama si se cumple «hidden and (self.media.sub != 'levels' or media_chord)».
            if hidden and (self.media.sub!='levels' or media_chord):
                # Suma o incorpora «self.pointer.release()» y actualiza «actions».
                actions+=self.pointer.release()
                # Suma o incorpora «self.media.navigation(left_hand, right_hand, left_pose, right_pos…» y
                # actualiza «actions».
                actions+=self.media.navigation(left_hand,right_hand,left_pose,right_pose,hidden,now)
                # Actualiza los campos de «data» con «ctrl=False, sub=self.media.sub, side=None,
                # nav=self.media.flash(now), app_chord=media_chord, nav_hands=self.media.diagnostic(left_hand,
                # right_hand…, cursor=self.pointer.pos.tolist() if…». Llamadas de esta línea →
                # data.update(ctrl=False, sub=self.media.sub, side=None, nav=self.media.flash(now…).
                data.update(ctrl=False,sub=self.media.sub,side=None,
                            # Pasa el argumento app_chord = «media_chord» a «data.update». Llamadas de esta
                            # línea → self.media.flash(now).
                            nav=self.media.flash(now),app_chord=media_chord,
                            # Pasa el argumento nav_hands = «self.media.diagnostic(left_hand, right_hand,
                            # left_pose, right_pos…» a «data.update».
                            nav_hands=self.media.diagnostic(left_hand,right_hand,left_pose,right_pose,hidden,media_chord),
                            # Pasa el argumento cursor = «self.pointer.pos.tolist() if self.pointer.pos is not
                            # None else No…» a «data.update».
                            cursor=self.pointer.pos.tolist() if self.pointer.pos is not None else None)
                # Entrega «(data, actions)» al código que llamó a la función.
                return data,actions
            # Llama a «self.media.reset_navigation» sin pasar argumentos.
            self.media.reset_navigation()
        # El modo LSC conserva el puntero hasta que se habilita la escritura.
        if mode in ('mouse','keyboard','multimedia','home') or (mode=='lsc' and not writing):
            # Evalúa la comparación «mode in ('mouse', 'home', 'multimedia', 'keyboard')». Asigna el resultado
            # a «wheel».
            wheel=mode in ('mouse','home','multimedia','keyboard')
            # Entra en esta rama si se cumple «palm».
            if palm:
                # Elige «(control, main_pose)» si se cumple «main == right» y en otro caso usa «(main_pose,
                # control)». Asigna el resultado a «shapes».
                shapes=(control,main_pose) if main==right else (main_pose,control)
                # Suma o incorpora «self.pointer.track(pointer_hand, shapes, size, screen, cfg, now, …» y
                # actualiza «actions».
                actions+=self.pointer.track(pointer_hand,shapes,size,screen,cfg,now,wheel)
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Suma o incorpora «self.pointer.update(hand, size, screen, cfg, wheel=wheel)» y actualiza
                # «actions».
                actions+=self.pointer.update(hand,size,screen,cfg,wheel=wheel)
            # Asigna a «data['pressed']» la referencia actual de «self.pointer.down».
            data['pressed']=self.pointer.down
            # Entra en esta rama si se cumple «self.pointer.pos is not None». Convierte el arreglo a
            # estructuras nativas de Python mediante «self.pointer.pos.tolist». Asigna el resultado a
            # «data['cursor']».
            if self.pointer.pos is not None:data['cursor']=self.pointer.pos.tolist()
            # Entra en esta rama si se cumple «mode == 'multimedia'».
            if mode=='multimedia':
                # Actualiza los campos de «data» con «sub=self.media.sub, side=self.media.side». Llamadas de
                # esta línea → data.update(sub=self.media.sub, side=self.media.side).
                data.update(sub=self.media.sub,side=self.media.side)
        # Si las ramas anteriores fallaron, comprueba «mode == 'cad'».
        elif mode=='cad':
            # Entra en esta rama si se cumple «hand is not None and pinch_ratios(hand, size)[0] < 0.3».
            if hand is not None and pinch_ratios(hand,size)[0]<.30:
                # Obtiene una copia de los datos mediante «hand[8, :2].copy». Asigna el resultado a «point».
                point=hand[8,:2].copy()
                # Entra en esta rama si se cumple «self.rotation is not None».
                if self.rotation is not None:
                    # Calcula la diferencia entre «point» y «self.rotation». Asigna el resultado a «(dx, dy)».
                    dx,dy=point-self.rotation
                    # Entra en esta rama si se cumple «max(abs(dx), abs(dy)) < 0.18».
                    if max(abs(dx),abs(dy))<.18:
                        # Agrega a «actions» el valor «('rotate', float(dx) * cfg['cad_step'], float…».
                        # Llamadas de esta línea → actions.append(('rotate', float(dx) * cfg['cad_step'],
                        # float…).
                        actions.append(('rotate',float(dx)*cfg['cad_step'],float(dy)*cfg['cad_step']))
                # Asigna a «self.rotation» la referencia actual de «point».
                self.rotation=point
            # Deja «self.rotation» sin un valor activo (None).
            else:self.rotation=None
        # Entra en esta rama si se cumple «mode == 'lsc'».
        if mode=='lsc':
            # Entra en esta rama si se cumple «self.lsc is None and now >= getattr(self, 'retry_at', 0)».
            if self.lsc is None and now>=getattr(self,'retry_at',0):
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Llama a «LSCProfile» con «models ← self.models». Asigna el resultado a «self.lsc».
                    self.lsc=LSCProfile(self.models)
                    # Asigna «''» a «self.error».
                    self.error=''
                # Atiende «(ValueError, OSError, KeyError)» en esta rama.
                except (ValueError,OSError,KeyError) as exc:
                    # Recorre «('static', 'temporal')» usando «k» para producir «k + '_candidate.npz'» cuando
                    # se cumple «not (self.models / (k + '_candidate.npz')).is_file()». Asigna el resultado a
                    # «missing».
                    missing=[k+'_candidate.npz' for k in ('static','temporal')
                             # Continúa la expresión de Engine.step con «if not
                             # (self.models/(k+'_candidate.npz')).is_file()]». Llamadas de esta línea →
                             # (self.models / (k + '_candidate.npz')).is_file().
                             if not (self.models/(k+'_candidate.npz')).is_file()]
                    # Elige «'Falta en models/lsc70/ ' + ', '.join(missing)» si se cumple «missing» y en otro
                    # caso usa «'Modelo LSC70 inválido · ' + str(exc)». Asigna el resultado a «self.error».
                    self.error=('Falta en models/lsc70/ '+', '.join(missing)) if missing else 'Modelo LSC70 inválido · '+str(exc)
                    # Combina «now» y «4». Asigna el resultado a «self.retry_at».
                    self.retry_at=now+4
            # Asigna a «data['detail']» la referencia actual de «self.error».
            data['detail']=self.error
            # Entra en esta rama si se cumple «self.lsc».
            if self.lsc:
                # Enmascarar el canal auxiliar evita que el clasificador elija la mano de control por tener
                # mejor visibilidad.
                mask=valid.copy()
                # Asigna «False» a «mask[other]».
                mask[other]=False
                # Entra en esta rama si se cumple «writing».
                if writing:
                    # Empezar limpio al cerrar la mano, sin reiniciar por un
                    # fotograma perdido o por una apertura sin confirmar.
                    # Entra en esta rama si se cumple «control == 'fist'».
                    if control=='fist':
                        # Entra en esta rama si se cumple «not self.capturing».
                        if not self.capturing:
                            # Llama a «self.lsc.reset» sin pasar argumentos.
                            self.lsc.reset()
                        # Asigna «True» a «self.capturing».
                        self.capturing=True
                        # Deja «self.gate_lost» sin un valor activo (None).
                        self.gate_lost=None
                    # Sigue esta alternativa si no se tomó la rama anterior.
                    else:
                        # Entra en esta rama si se cumple «self.gate_lost is None». Asigna a «self.gate_lost»
                        # la referencia actual de «now».
                        if self.gate_lost is None:self.gate_lost=now
                        # Entra en esta rama si se cumple «now - self.gate_lost >= (0.16 if control == 'palm'
                        # else 0.65)».
                        if now-self.gate_lost>=(.16 if control=='palm' else .65):
                            # Asigna «False» a «self.capturing».
                            self.capturing=False
                # Llama a «self.lsc.update» con «(f, p, size, mask), now». Asigna el resultado a «letter».
                letter=self.lsc.update((f,p,size,mask),now)
                # Actualiza los campos de «data» con «letter=letter, static=self.lsc.static_label,
                # route=getattr(self.lsc, 'route', None), model_source=getattr(self.lsc, 'source', None),
                # frames=sum((int(row[3][main]) for row in getattr(s…». Llamadas de esta línea →
                # data.update(letter=letter, static=self.lsc.static_label, route=getattr(self.lsc…).
                data.update(letter=letter,static=self.lsc.static_label,
                            # Pasa el argumento route = «getattr(self.lsc, 'route', None)» a «data.update».
                            route=getattr(self.lsc,'route',None),
                            # Pasa el argumento model_source = «getattr(self.lsc, 'source', None)» a
                            # «data.update».
                            model_source=getattr(self.lsc,'source',None),
                            # Pasa el argumento frames = «sum((int(row[3][main]) for row in getattr(self.lsc,
                            # 'samples', ()…» a «data.update».
                            frames=sum(int(row[3][main]) for row in getattr(self.lsc,'samples',())))
                # Entra en esta rama si se cumple «cfg.get('typing')».
                if cfg.get('typing'):
                    # Llama a «self.writer.update» con «control, letter, hand is not None, now». Asigna el
                    # resultado a «typed».
                    typed=self.writer.update(control,letter,hand is not None,now)
                    # Entra en esta rama si se cumple «typed».
                    if typed:
                        # Agrega a «actions» el valor «('text', typed)». Llamadas de esta línea →
                        # actions.append(('text', typed)).
                        actions.append(('text',typed))
                        # Abrir la palma cierra una palabra. No reutilizar su última letra.
                        # Entra en esta rama si se cumple «typed == ' '».
                        if typed==' ':
                            # Asigna «False» a «self.capturing».
                            self.capturing=False
                            # Llama a «self.lsc.reset» sin pasar argumentos.
                            self.lsc.reset()
        # Entrega «(data, actions)» al código que llamó a la función.
        return data,actions
