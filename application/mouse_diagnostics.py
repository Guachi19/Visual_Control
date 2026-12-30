"""Vista en vivo y prueba de clics. El vídeo se dibuja solo cuando se solicita."""
import base64

from application.live_gestures import hand_slots


# Mantiene contadores y la última acción de diagnóstico.
class MouseFeedback:
    # Prepara contadores independientes para cada botón.
    def __init__(self):
        self.counts={'left':0,'right':0}
        self.last=None
        self.action=None

    # En vivo entrega el evento al sistema antes de contarlo. En simulación registra la acción
    # sin inyectarla.
    def route(self,events,actions,emit,testing):
        for event in events:
            kind=event[0]
            # Un evento de puntero va directamente a la salida nativa. Los demás eventos se
            # envían a la sesión que controla la interfaz.
            # Solo una simulación solicitada explícitamente omite la salida.
            # En vivo, actualizar el contador después de que Windows acepte la acción.
            if not testing:
                if kind in ('move','click','down','up','scroll'):
                    actions.execute(event)
                else:
                    emit(event)
            # El contador se actualiza después del envío. Cuando Windows rechaza la orden, la
            # excepción impide registrar un éxito inexistente.
            if kind in ('click','down'):
                self.last=event[1] if len(event)>1 else 'left'
                self.counts[self.last]+=1
                self.action='drag' if kind=='down' else self.last
            elif kind=='up':self.action='release'
            elif kind=='scroll':self.action='scrollUp' if event[1]>0 else 'scrollDown'
            elif kind in ('transport','navigate'):self.action=event[1]
            elif kind=='adjust':self.action=event[1]
            elif kind=='overlay':self.action=None
        return dict(self.counts,last=self.last)


# Dibuja los nodos sobre una copia de menor tamaño y la comprime en memoria para el monitor.
def camera_preview(cv,frame,sample,swap):
    """JPEG en memoria de la misma imagen espejo usada para la inferencia."""
    _,points,_,valid=sample
    width=480
    height=round(width*frame.shape[0]/frame.shape[1])
    image=cv.resize(frame,(width,height),interpolation=cv.INTER_AREA)
    paths=((0,1,2,3,4),(0,5,6,7,8),(5,9,10,11,12),(9,13,14,15,16),
           (13,17,18,19,20),(0,17))
    for slot,name,color in zip(hand_slots(swap),('Izquierda','Derecha'),((55,221,253),(246,199,167))):
        if not valid[slot]:continue
        xy=(points[slot,:,:2]*(width,height)).round().astype('int32')
        for path in paths:
            line=xy[list(path)]
            cv.polylines(image,[line],False,(39,32,38),4,cv.LINE_AA)
            cv.polylines(image,[line],False,color,2,cv.LINE_AA)
        for point in xy:
            cv.circle(image,tuple(point),3,(38,32,38),-1,cv.LINE_AA)
            cv.circle(image,tuple(point),2,color,-1,cv.LINE_AA)
        x=max(0,min(width-96,int(xy[0,0])-48))
        y=max(0,min(height-25,int(xy[0,1])+6))
        cv.rectangle(image,(x,y),(x+96,y+25),(39,32,38),-1)
        cv.putText(image,name,(x+6,y+18),cv.FONT_HERSHEY_SIMPLEX,.52,color,1,cv.LINE_AA)
    ok,jpeg=cv.imencode('.jpg',image,[cv.IMWRITE_JPEG_QUALITY,72])
    return 'data:image/jpeg;base64,'+base64.b64encode(jpeg).decode('ascii') if ok else None
