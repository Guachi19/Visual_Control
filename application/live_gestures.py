"""Perfiles gestuales sin dependencias de GUI ni eventos del sistema."""
from collections import deque
from pathlib import Path
import numpy as np

from application.desktop.mouse_mapping import calcular_area_mouse
from application.lsc.lsc70_inference import Candidate, sequence_features, HAND_SLOTS
from application.lsc.lsc_clasificador import normalizar_landmarks
from application.lsc.temporal_features import TemporalStabilizer


def frame_samples(results,width,height):
    """Mismo espejo, slots y 63 características que LSC70."""
    features=np.full((2,63),np.nan,np.float32)
    points=np.full((2,21,3),np.nan,np.float32)
    valid=np.zeros(2,bool)
    detections=[]
    for hand,categories in zip(results.hand_landmarks,results.handedness):
        if not categories or len(hand)!=21:
            continue
        category=categories[0]
        side={"Left":"Der","Right":"Izq"}.get(category.category_name)
        if side is None:
            continue
        h=HAND_SLOTS.index(side)
        try:
            f=normalizar_landmarks(hand,width,height)
        except ValueError:
            continue
        p=np.asarray([(q.x,q.y,q.z) for q in hand],np.float32)
        if np.isfinite(f).all() and np.isfinite(p).all():
            detections.append((h,f,p,category.score))
    # En la imagen espejo el lado izquierdo corresponde al slot 0. Dos puños
    # pueden recibir la misma lateralidad. No descartar el segundo por eso.
    if len(detections)==2:
        detections.sort(key=lambda row:float(row[2][0,0]))
        a,b=detections
        if abs(float(a[2][0,0]-b[2][0,0]))>.09:
            detections=[(i,*row[1:]) for i,row in enumerate(detections)]
        elif a[0]==b[0]:
            # Cerca del cruce de muñecas prevalece la etiqueta más segura.
            detections=[max(detections,key=lambda row:row[3])]
    for h,f,p,_ in detections:
        features[h],points[h],valid[h]=f,p,True
    return features,points,np.asarray([width,height],np.int32),valid


def pinch_ratios(points,size):
    xy=points[:,:2]*size
    palm=np.linalg.norm(xy[5]-xy[17])
    if not np.isfinite(palm) or palm<=1:
        return np.full(4,np.inf)
    return np.asarray([np.linalg.norm(xy[4]-xy[i])/palm for i in (8,12,16,20)])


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


class MouseProfile:
    def __init__(self):
        self.reset()

    def reset(self):
        self.position=None
        self.armed=False
        self.pressed=[False,False]
        self.scroll_y=None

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


class MultimediaProfile:
    def __init__(self):
        self.armed=False

    def reset(self):
        self.armed=False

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


def finger_number(points,size):
    """Número binario de cinco dedos. Geometría orientativa, no LSC numérica."""
    xy=points[:,:2]*size
    palm=max(float(np.linalg.norm(xy[5]-xy[17])),1.)
    thumb=np.linalg.norm(xy[4]-xy[5])>.55*palm
    flags=[thumb]
    for base,pip,tip in ((5,6,8),(9,10,12),(13,14,16),(17,18,20)):
        flags.append(np.linalg.norm(xy[tip]-xy[0])>np.linalg.norm(xy[pip]-xy[0])+.12*palm)
    return sum((1<<i) for i,flag in enumerate(flags) if flag)


class LSCProfile:
    def __init__(self,models,interval_ms=240):
        models=Path(models)
        self.static=Candidate(models/"static_candidate.npz","static")
        self.temporal=Candidate(models/"temporal_candidate.npz","temporal")
        self.interval=interval_ms/1000.
        self.samples=deque(maxlen=6)
        self.stable=TemporalStabilizer()
        self.due=None
        self.raw=None
        self.static_label=None

    def reset(self):
        self.samples.clear();self.stable.reset();self.due=None
        self.raw=self.static_label=None

    def update(self,sample,now):
        if self.due is not None and now-self.due>1.5*self.interval:
            self.reset()
        if not sample[3].any():
            self.stable.missing(now)
            self.static_label=None
        if self.due is None or now>=self.due:
            self.samples.append(sample)
            # Vista inmediata sin adelantar la confirmación temporal de escritura.
            if sample[3].any():
                slot=int(np.flatnonzero(sample[3])[0])
                x=sample[0][slot].copy()
                if slot==1:x[::3]*=-1
                self.static_label=self.static.predict(x).label
            self.due=now+self.interval
            if len(self.samples)==6:
                vectors=sequence_features(*(np.stack(a) for a in zip(*self.samples)))
                if vectors is not None and sample[3].any():
                    b=self.temporal.predict(vectors.temporal)
                    self.raw=b.label
                    self.stable.update(b,vectors,now)
                else:
                    self.raw=None
                    self.stable.missing(now)
        return self.stable.label


class CADProfile:
    def __init__(self):
        self.last=None
    def reset(self):
        self.last=None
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
