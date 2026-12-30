"""Perfiles gestuales sin dependencias de GUI ni eventos del sistema."""
from collections import deque
from pathlib import Path
import json
import numpy as np

from application.desktop.mouse_mapping import calcular_area_mouse
from application.lsc.lsc70_inference import Candidate, sequence_features, HAND_SLOTS
from application.lsc.lsc_clasificador import normalizar_landmarks
from application.lsc.temporal_features import DYNAMIC, TemporalStabilizer, motion_steps


# Asigna los dos canales de la muestra a manos físicas según la inversión configurada.
def hand_slots(swap=False):
    """Índices físicos (izquierda, derecha) sin reordenar los vectores de LSC70."""
    # El arreglo de entrenamiento conserva derecha en 0 e izquierda en 1. Intercambiar la
    # interpretación del usuario no debe modificar los pesos.
    left,right=HAND_SLOTS.index('Izq'),HAND_SLOTS.index('Der')
    return (right,left) if swap else (left,right)


# Ordena detecciones en dos canales y conserva puntos, rasgos normalizados, tamaño y máscara de
# validez.
def frame_samples(results,width,height,swap=False):
    """Mismo espejo, slots y 63 características que LSC70."""
    # Dos filas de 63 números guardan 21 puntos con tres coordenadas por mano. NaN marca los
    # huecos antes de detectar.
    features=np.full((2,63),np.nan,np.float32)
    points=np.full((2,21,3),np.nan,np.float32)
    valid=np.zeros(2,bool)
    detections=[]
    for hand,categories in zip(results.hand_landmarks,results.handedness):
        if not categories or len(hand)!=21:
            continue
        # La cámara ya se reflejó. Esta tabla traduce las categorías del detector a la
        # convención del entrenamiento.
        category=categories[0]
        side={"Left":"Der","Right":"Izq"}.get(category.category_name)
        if side is None:
            continue
        h=HAND_SLOTS.index(side)
        try:
            # El clasificador compara puntos normalizados. El puntero usará aparte las
            # posiciones originales en la pantalla.
            f=normalizar_landmarks(hand,width,height)
        except ValueError:
            continue
        p=np.asarray([(q.x,q.y,q.z) for q in hand],np.float32)
        if np.isfinite(f).all() and np.isfinite(p).all():
            detections.append((h,f,p,category.score))
    # Una mano puede recorrer todo el rectángulo y cruzar el centro. Respetar
    # la lateralidad del módulo de entrenamiento salvo si hay duplicados.
    if len(detections)==2 and detections[0][0]==detections[1][0]:
        detections.sort(key=lambda row:float(row[2][0,0]))
        a,b=detections
        if abs(float(a[2][0,0]-b[2][0,0]))>.09:
            detections=[(i,*row[1:]) for i,row in zip(hand_slots(swap),detections)]
        else:
            detections=[max(detections,key=lambda row:row[3])]
    for h,f,p,_ in detections:
        features[h],points[h],valid[h]=f,p,True
    return features,points,np.asarray([width,height],np.int32),valid


# Expresa las distancias de las yemas al pulgar en unidades relativas a la mano.
def pinch_ratios(points,size):
    xy=points[:,:2]*size
    palm=np.linalg.norm(xy[5]-xy[17])
    if not np.isfinite(palm) or palm<=1:
        return np.full(4,np.inf)
    return np.asarray([np.linalg.norm(xy[4]-xy[i])/palm for i in (8,12,16,20)])


# Interpreta la postura de mando de la ruta de gestos clásica.
def command_gesture(sample):
    _,p,size,valid=sample
    if not valid.all():
        return None
    a,b=(pinch_ratios(p[i],size) for i in range(2))
    if a[3]<.28 and b[3]<.28 and min(a[:3])>.35 and min(b[:3])>.35:
        return "control_bimanual"
    if a[0]<.23 and b[0]<.23 and min(a[1:3])>.35 and min(b[1:3])>.35:
        return "siguiente_modo"
    return None


# Perfil anterior de ratón basado en la geometría de los dedos.
class MouseProfile:
    # Inicializa su seguimiento de pinzas.
    def __init__(self):
        self.reset()

    # Elimina referencias del movimiento previo.
    def reset(self):
        self.position=None
        self.armed=False
        self.pressed=[False,False]
        self.scroll_y=None

    # Calcula movimiento y pinzas con límites que evitan repetir el clic.
    def update(self,sample,settings,screen):
        _,p,size,valid=sample
        if not valid[1]:
            self.reset();return []
        ratios=pinch_ratios(p[1],size)
        if ratios[3]<.30:
            self.reset();return []
        if ratios[0]<.25 and min(ratios[1:3])>.35:
            y=float(p[1,8,1])
            if self.scroll_y is None:self.scroll_y=y
            delta=y-self.scroll_y
            if abs(delta)>.035:
                self.scroll_y=y
                return [("scroll",-1 if delta>0 else 1)]
            return []
        self.scroll_y=None
        w,h=map(int,size);sw,sh=screen
        sensitivity=float(settings.get("mouse_sensitivity",1))
        fraction=float(np.clip(settings.get("mouse_area",.6)/sensitivity,.25,1.0))
        area=calcular_area_mouse(w,h,sw,sh,fraction)
        xy=np.asarray(area.mapear(float(p[1,8,0])*w,float(p[1,8,1])*h,sw,sh),dtype=float)
        smoothing=float(np.clip(settings.get("mouse_smoothing",.65),0,.95))
        self.position=xy if self.position is None else smoothing*self.position+(1-smoothing)*xy
        events=[("move",int(round(self.position[0])),int(round(self.position[1])))]
        if not self.armed:
            if min(ratios[1:3])>.4:
                self.armed=True
            return events
        # Mantener una pinza no repite. No emitir dos clics simultáneos.
        closed=[ratios[1]<=.30,ratios[2]<=.30]
        for i in range(2):
            if ratios[i+1]>.40:
                self.pressed[i]=False
        if sum(closed)==1:
            i=closed.index(True)
            if not self.pressed[i]:
                self.pressed[i]=True
                events.append(("click","left" if i==0 else "right"))
        return events


# Perfil anterior de multimedia basado en apertura.
class MultimediaProfile:
    # Prepara la referencia de apertura.
    def __init__(self):
        self.armed=False

    # Olvida la apertura anterior.
    def reset(self):
        self.armed=False

    # Transforma el cambio de apertura en una orden multimedia.
    def update(self,sample,settings):
        _,p,size,valid=sample
        if not valid[1]:
            self.reset();return []
        ratios=pinch_ratios(p[1],size)
        if min(ratios)>.40:
            self.armed=True
            return []
        closed=[i for i,r in enumerate(ratios[:3]) if r<.26]
        if not self.armed or len(closed)!=1 or ratios[3]<.3:
            return []
        self.armed=False
        return [("media",("volume_up","volume_down","play_pause")[closed[0]],
                 int(settings.get("volume_step",5)))]


# Cuenta dedos a partir de las articulaciones visibles.
def finger_number(points,size):
    """Número binario de cinco dedos. Geometría orientativa, no LSC numérica."""
    xy=points[:,:2]*size
    palm=max(float(np.linalg.norm(xy[5]-xy[17])),1.)
    thumb=np.linalg.norm(xy[4]-xy[5])>.55*palm
    flags=[thumb]
    for base,pip,tip in ((5,6,8),(9,10,12),(13,14,16),(17,18,20)):
        flags.append(np.linalg.norm(xy[tip]-xy[0])>np.linalg.norm(xy[pip]-xy[0])+.12*palm)
    return sum((1<<i) for i,flag in enumerate(flags) if flag)


# Integra las posturas y la trayectoria temporal de la mano que deletrea.
class LSCProfile:
    # Carga ambos candidatos y fija la separación temporal de las muestras.
    def __init__(self,models,interval_ms=240):
        models=Path(models)
        self.static=Candidate(models/"static_candidate.npz","static")
        self.temporal=Candidate(models/"temporal_candidate.npz","temporal")
        self.source=None
        try:
            manifest=json.loads((models/'manifest.json').read_text(encoding='utf-8'))
            if isinstance(manifest,dict) and isinstance(manifest.get('source_run'),str):
                self.source=manifest['source_run'][:80]
        except (ValueError,OSError):
            pass  # La atribución es opcional para ejecutar pares de pesos locales.
        self.interval=interval_ms/1000.
        self.samples=deque(maxlen=6)
        self.stable=TemporalStabilizer()
        self.reset()

    # Vacía la secuencia y la predicción para empezar una seña nueva.
    def reset(self):
        self.samples.clear()
        self.stable.reset()
        self.due=self.raw=self.static_label=self.route=None
        self.lost=None

    # Reúne seis muestras, obtiene las dos predicciones y exige movimiento sostenido para elegir
    # la dinámica.
    def update(self,sample,now):
        if self.due is not None and now-self.due>1.5*self.interval:
            self.reset()
        seen=sample[3].any()
        if not seen:
            if self.lost is None:self.lost=now
            if now-self.lost>=self.stable.lost_seconds:
                self.reset()
                return None
            self.static_label=None
            self.stable.missing(now)
        else:
            self.lost=None
        if self.due is not None and now<self.due:
            return self.stable.label
        self.due=now+self.interval
        self.samples.append(sample)
        vectors=None
        if len(self.samples)==6 and seen:
            vectors=sequence_features(*(np.stack(a) for a in zip(*self.samples)))
        if vectors is None:
            if seen:
                slot=int(np.flatnonzero(sample[3])[0])
                x=sample[0][slot].copy()
                if slot==1:x[::3]*=-1
                self.static_label=self.static.predict(x).label
            self.raw=self.route=None
            return self.stable.missing(now)
        # Ambos modelos reciben exactamente los vectores del módulo 16.
        static=self.static.predict(vectors.static)
        temporal=self.temporal.predict(vectors.temporal)
        self.static_label=static.label
        self.raw=temporal.label
        steps=motion_steps(vectors.temporal)
        # Un único salto al cambiar de letra no es una trayectoria. Exigir
        # movimiento en dos intervalos antes de fijar una seña dinámica.
        trajectory=(steps.sum()>=self.stable.motion_threshold and
                    np.count_nonzero(steps>=.8*self.stable.step_threshold)>=2)
        temporal_route=(temporal.label in DYNAMIC and trajectory) or self.stable.latched
        self.route='temporal' if temporal_route else 'static'
        return self.stable.update(temporal if temporal_route else static,vectors,now)


# Interpreta una pinza como giro del visor.
class CADProfile:
    # Prepara la referencia de giro.
    def __init__(self):
        self.last=None
    # Descarta el punto de giro previo.
    def reset(self):
        self.last=None
    # Devuelve el desplazamiento que se puede aplicar a la malla.
    def update(self,sample):
        _,p,size,valid=sample
        if not valid[1] or pinch_ratios(p[1],size)[0]>.30:
            self.reset();return []
        point=p[1,8,:2].copy()
        if self.last is None:
            self.last=point;return []
        dx,dy=point-self.last
        self.last=point
        if max(abs(dx),abs(dy))>.18:
            return []
        return [("cad_rotate",float(dx)*5,float(dy)*5)]
