# Documentación original de mouse_diagnostics.py.
"""Vista en vivo y prueba de clics. El vídeo se dibuja solo cuando se solicita."""
# Carga base64 para usarlo en este ámbito.
import base64

# Importa hand_slots desde application.live_gestures.
from application.live_gestures import hand_slots


# MouseFeedback — Mantiene contadores y la última acción de diagnóstico.
# Métodos definidos aquí → __init__, route.
class MouseFeedback:
    # MouseFeedback.__init__ — Prepara contadores independientes para cada botón.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.counts, self.last, self.action.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Agrupa 2 entradas en un diccionario. Asigna el resultado a «self.counts».
        self.counts={'left':0,'right':0}
        # Deja «self.last» sin un valor activo (None).
        self.last=None
        # Deja «self.action» sin un valor activo (None).
        self.action=None

    # MouseFeedback.route — En vivo entrega el evento al sistema antes de contarlo. En simulación registra la
    # acción sin inyectarla.
    # Parámetro events → eventos que se deben distribuir.
    # Parámetro actions → adaptador que envía acciones a Windows.
    # Parámetro emit → función que envía órdenes al resto de la aplicación.
    # Parámetro testing → activa el diagnóstico sin enviar clics al sistema.
    # Puede modificar self.last, self.action.
    # Llamadas directas según la ruta que se tome → actions.execute, emit, len, dict.
    # Devuelve una copia de los contadores junto con el último botón detectado.
    def route(self,events,actions,emit,testing):
        # Recorre «events» y asigna cada elemento a «event».
        for event in events:
            # Lee de «event» la selección «0». Asigna el resultado a «kind».
            kind=event[0]
            # Solo una simulación solicitada explícitamente omite la salida.
            # En vivo, actualizar el contador después de que Windows acepte la acción.
            # Entra en esta rama si se cumple «not testing».
            if not testing:
                # Entra en esta rama si se cumple «kind in ('move', 'click', 'down', 'up', 'scroll')».
                if kind in ('move','click','down','up','scroll'):
                    # Llama a «actions.execute» con «event».
                    actions.execute(event)
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Llama a «emit» con «event».
                    emit(event)
            # El contador se actualiza después del envío. Cuando Windows rechaza la orden, la excepción impide
            # registrar un éxito inexistente.
            if kind in ('click','down'):
                # Elige «event[1]» si se cumple «len(event) > 1» y en otro caso usa «'left'». Asigna el
                # resultado a «self.last».
                self.last=event[1] if len(event)>1 else 'left'
                # Suma o incorpora «1» y actualiza «self.counts[self.last]».
                self.counts[self.last]+=1
                # Elige «'drag'» si se cumple «kind == 'down'» y en otro caso usa «self.last». Asigna el
                # resultado a «self.action».
                self.action='drag' if kind=='down' else self.last
            # Si las ramas anteriores fallaron, comprueba «kind == 'up'». Asigna «'release'» a «self.action».
            elif kind=='up':self.action='release'
            # Si las ramas anteriores fallaron, comprueba «kind == 'scroll'». Elige «'scrollUp'» si se cumple
            # «event[1] > 0» y en otro caso usa «'scrollDown'». Asigna el resultado a «self.action».
            elif kind=='scroll':self.action='scrollUp' if event[1]>0 else 'scrollDown'
            # Si las ramas anteriores fallaron, comprueba «kind in ('transport', 'navigate')». Lee de «event»
            # la selección «1». Asigna el resultado a «self.action».
            elif kind in ('transport','navigate'):self.action=event[1]
            # Si las ramas anteriores fallaron, comprueba «kind == 'adjust'». Lee de «event» la selección «1».
            # Asigna el resultado a «self.action».
            elif kind=='adjust':self.action=event[1]
            # Si las ramas anteriores fallaron, comprueba «kind == 'overlay'». Deja «self.action» sin un valor
            # activo (None).
            elif kind=='overlay':self.action=None
        # Crea un diccionario con «self.counts, last=self.last» y devuelve el resultado.
        return dict(self.counts,last=self.last)


# camera_preview — Dibuja los nodos sobre una copia de menor tamaño y la comprime en memoria para el monitor.
# Parámetro cv → módulo de visión usado por la rutina.
# Parámetro frame → imagen actual de la cámara.
# Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
# Parámetro swap → indica si se intercambia la asignación izquierda/derecha.
# Llamadas directas según la ruta que se tome → round, cv.resize, zip, hand_slots, (points[slot, :, :2] *
# (width, height)).round().astype, (points[slot, :, :2] * (width, height)).round, list, cv.polylines,
# cv.circle, tuple, max, min, int, cv.rectangle, cv.putText, cv.imencode, base64.b64encode(jpeg).decode,
# base64.b64encode.
# Retornos explícitos → 'data:image/jpeg;base64,' + base64.b64encode(jpeg).decode('ascii') if ok else None.
def camera_preview(cv,frame,sample,swap):
    # Documentación original de camera_preview.
    """JPEG en memoria de la misma imagen espejo usada para la inferencia."""
    # Asigna a «(_, points, _, valid)» la referencia actual de «sample».
    _,points,_,valid=sample
    # Asigna «480» a «width».
    width=480
    # Redondea el valor con la precisión elegida mediante «round» con «width * frame.shape[0] /
    # frame.shape[1]». Asigna el resultado a «height».
    height=round(width*frame.shape[0]/frame.shape[1])
    # Cambia el tamaño de la imagen o matriz mediante «cv.resize» con «frame, (width, height),
    # interpolation=cv.INTER_AREA». Asigna el resultado a «image».
    image=cv.resize(frame,(width,height),interpolation=cv.INTER_AREA)
    # Usa «((0, 1, 2, 3, 4), (0, 5, 6, 7, 8), (5, 9, 10, 11, 12), (9, 13, 14, 15, 16), (13, 17, 18…». Asigna
    # el resultado a «paths».
    paths=((0,1,2,3,4),(0,5,6,7,8),(5,9,10,11,12),(9,13,14,15,16),
           # Continúa la expresión de camera_preview con «(13,17,18,19,20),(0,17))».
           (13,17,18,19,20),(0,17))
    # Recorre «zip(hand_slots(swap), ('Izquierda', 'Derecha'), ((55, 221, 253), (246, 199, 167)))» y asigna
    # cada elemento a «(slot, name, color)».
    for slot,name,color in zip(hand_slots(swap),('Izquierda','Derecha'),((55,221,253),(246,199,167))):
        # Entra en esta rama si se cumple «not valid[slot]». Omite el resto de esta vuelta y pasa a la
        # siguiente.
        if not valid[slot]:continue
        # Convierte el tipo de los elementos del arreglo mediante «(points[slot, :, :2] * (width,
        # height)).round().astype» con «'int32'». Asigna el resultado a «xy».
        xy=(points[slot,:,:2]*(width,height)).round().astype('int32')
        # Recorre «paths» y asigna cada elemento a «path».
        for path in paths:
            # Lee de «xy» la selección «list(path)». Asigna el resultado a «line».
            line=xy[list(path)]
            # Llama a «cv.polylines» con «image, [line], False, (39, 32, 38), 4, cv.LINE_AA».
            cv.polylines(image,[line],False,(39,32,38),4,cv.LINE_AA)
            # Llama a «cv.polylines» con «image, [line], False, color, 2, cv.LINE_AA».
            cv.polylines(image,[line],False,color,2,cv.LINE_AA)
        # Recorre «xy» y asigna cada elemento a «point».
        for point in xy:
            # Llama a «cv.circle» con «image, tuple(point), 3, (38, 32, 38), -1, cv.LINE_AA».
            cv.circle(image,tuple(point),3,(38,32,38),-1,cv.LINE_AA)
            # Llama a «cv.circle» con «image, tuple(point), 2, color, -1, cv.LINE_AA».
            cv.circle(image,tuple(point),2,color,-1,cv.LINE_AA)
        # Selecciona el máximo de «0, min(width - 96, int(xy[0, 0]) - 48)». Asigna el resultado a «x».
        x=max(0,min(width-96,int(xy[0,0])-48))
        # Selecciona el máximo de «0, min(height - 25, int(xy[0, 1]) + 6)». Asigna el resultado a «y».
        y=max(0,min(height-25,int(xy[0,1])+6))
        # Llama a «cv.rectangle» con «image, (x, y), (x + 96, y + 25), (39, 32, 38), -1».
        cv.rectangle(image,(x,y),(x+96,y+25),(39,32,38),-1)
        # Dibuja la etiqueta sobre el fotograma mediante «cv.putText» con «image, name, (x + 6, y + 18),
        # cv.FONT_HERSHEY_SIMPLEX, 0.52, color, 1, cv.LINE_AA».
        cv.putText(image,name,(x+6,y+18),cv.FONT_HERSHEY_SIMPLEX,.52,color,1,cv.LINE_AA)
    # Comprime la imagen en memoria mediante «cv.imencode» con «'.jpg', image, [cv.IMWRITE_JPEG_QUALITY, 72]».
    # Asigna el resultado a «(ok, jpeg)».
    ok,jpeg=cv.imencode('.jpg',image,[cv.IMWRITE_JPEG_QUALITY,72])
    # Elige «'data:image/jpeg;base64,' + base64.b64encode(jpeg).decode('ascii')» si se cumple «ok» y en otro
    # caso usa «None» y devuelve el resultado.
    return 'data:image/jpeg;base64,'+base64.b64encode(jpeg).decode('ascii') if ok else None
