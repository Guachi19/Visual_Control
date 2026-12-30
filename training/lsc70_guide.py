"""Referencias visuales locales de LSC70AN; no incorpora imágenes al repositorio."""
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
import math

import numpy as np

from training.importers.lsc70 import (DEFAULT_OUTPUT, DYNAMIC_CLASSES, locate_subset,
                                     scan_sequences, participant_splits, normalize_label)


@dataclass(frozen=True)
# Describe una secuencia de referencia para el tutorial.
class Reference:
    paths: tuple
    crop: tuple | None = None
    still: int = 2


# Limita las rutas de las imágenes a la ubicación permitida.
def safe_paths(subset, names):
    """Admite rutas relativas exportadas en Windows o Linux."""
    paths = []
    root = subset.resolve()
    for name in names:
        path = root / str(name).replace("\\", "/")
        path = path.resolve()
        if not path.is_relative_to(root):
            raise ValueError("Ruta de referencia fuera del dataset.")
        paths.append(path)
    return tuple(paths)


# Encuadra la región de la mano para mostrar mejor la articulación.
def hand_crop(points):
    """Encuadre común de todos los cuadros, en coordenadas de imagen espejada."""
    points = np.asarray(points)
    xy = points[..., :2].reshape(-1, 2)
    xy = xy[np.isfinite(xy).all(axis=1)]
    if not len(xy):
        return None
    lo, hi = xy.min(axis=0), xy.max(axis=0)
    center = (lo + hi) / 2
    extent = np.maximum((hi - lo) * 1.9, .26)
    low = np.maximum(0, center - extent / 2)
    high = np.minimum(1, center + extent / 2)
    if (high <= low).any():
        return None
    return tuple(float(x) for x in (*low, *high))


# Relaciona las etiquetas con referencias del índice.
def indexed_references(subset, dataset=DEFAULT_OUTPUT):
    """Prioriza ejemplos de entrenamiento bien detectados, sin usar el test."""
    refs = defaultdict(list)
    if not Path(dataset).is_file():
        return refs
    with np.load(dataset, allow_pickle=False) as d:
        paths, labels, splits = d["image_paths"], d["labels"], d["split"]
        points, valid, score = d["landmarks"], d["valid_mask"], d["confidence"]
    if (points.shape != (len(labels),6,2,21,3) or valid.shape != (len(labels),6,2)
            or paths.shape != (len(labels),6) or score.shape != valid.shape):
        raise ValueError("El índice de referencias LSC70 tiene un esquema incompatible.")
    for i in np.flatnonzero(splits == "train"):
        label = normalize_label(str(labels[i]))
        counts = valid[i].sum(axis=0)
        h = int(np.argmax(counts))
        mask = valid[i,:,h]
        n = int(mask.sum())
        if n < 4:
            continue
        indices = np.flatnonzero(mask)
        crop = hand_crop(points[i,mask,h])
        if crop is None:
            continue
        # El fotograma estático más cercano al centro de la secuencia.
        still = int(min(indices, key=lambda j: abs(j-2.5)))
        confidence = float(np.nanmean(score[i,mask,h]))
        if not math.isfinite(confidence):
            confidence = 0.
        frames = safe_paths(subset, paths[i])
        refs[label].append(((n, confidence), Reference(frames, crop, still)))
    return {label: [ref for _,ref in sorted(items,key=lambda row:row[0],reverse=True)[:5]]
            for label,items in refs.items()}


# Gestiona las referencias que puede mostrar la guía.
class ReferenceLibrary:
    # Prepara el índice y la ubicación de las secuencias.
    def __init__(self, source=None, dataset=DEFAULT_OUTPUT):
        self.root = None
        self.refs = {}
        self.raw = None
        self.error = ""
        try:
            self.root = locate_subset(source)
        except (OSError, ValueError) as exc:
            self.error = str(exc)
            return
        try:
            self.refs = indexed_references(self.root, dataset)
        except (OSError, ValueError, KeyError) as exc:
            print("Referencia: no se pudo usar el índice procesado:", exc, flush=True)

    # Busca ejemplos para la letra indicada.
    def candidates(self, label):
        label = normalize_label(label)
        yield from self.refs.get(label, ())
        if self.root is None:
            return
        # Respaldo si el NPZ falta, no contiene la clase o alguna imagen se movió.
        if self.raw is None:
            self.raw = defaultdict(list)
            sequences, _ = scan_sequences(self.root)
            splits = participant_splits(sequences)
            for seq in sequences:
                if splits.get(seq.participant) == "train":
                    self.raw[seq.label].append(Reference(seq.frames))
        yield from self.raw.get(label, ())[:8]

    # Lee las imágenes de la secuencia elegida.
    def load(self, label, cv):
        for ref in self.candidates(label):
            images = []
            # Estáticas: una sola imagen. Dinámicas: los seis cuadros ordenados.
            paths = ref.paths if label in DYNAMIC_CLASSES else (ref.paths[ref.still],)
            for path in paths:
                try:
                    image = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_COLOR)
                except (OSError, cv.error):
                    image = None
                if image is None:
                    break
                image = cv.flip(image, 1)  # misma orientación que la webcam
                if ref.crop:
                    x0,y0,x1,y1 = ref.crop
                    h,w = image.shape[:2]
                    image = image[int(y0*h):math.ceil(y1*h),int(x0*w):math.ceil(x1*w)]
                if not image.size:
                    break
                # No retener las fotos originales en RAM.
                h,w = image.shape[:2]
                factor = min(1., 480/max(h,w))
                if factor < 1:
                    image = cv.resize(image,(max(1,round(w*factor)),max(1,round(h*factor))),
                                      interpolation=cv.INTER_AREA)
                images.append(image)
            if len(images) == len(paths):
                return images
        return []


# Decide qué fotograma mostrar según el tiempo transcurrido.
def animation_index(length, elapsed, interval, pause=.55, active=False):
    if length <= 1:
        return 0
    elapsed = max(0., elapsed)
    if not active:
        elapsed %= length * interval + pause
    return min(length-1, int(elapsed / interval))


# Presenta el ejemplo junto al ejercicio de cámara.
class GuidePanel:
    """Un panel adyacente; no altera el frame que recibe el detector."""
    # Prepara el panel y sus referencias.
    def __init__(self, cv, source=None):
        self.cv = cv
        self.library = ReferenceLibrary(source)
        self.label = None
        self.images = []
        self.started = 0.
        if self.library.error:
            print("Guía visual no disponible:", self.library.error, flush=True)

    # Compone la vista con el fotograma correspondiente.
    def render(self, camera, label, now, interval, trial_start=None, storyboard=False):
        cv = self.cv
        if label != self.label:
            self.label = label
            self.images = self.library.load(label, cv)
            self.started = now
        height = camera.shape[0]
        width = max(200,min(360,int(height*.65)))
        panel = np.full((height,width,3),(82,65,65),dtype=np.uint8)
        scale = max(.4,min(.72,height/650))
        yellow = (55,221,253)
        light = (238,238,238)
        # Coloca una etiqueta en la guía.
        def put(text,y,color=light,custom_scale=None):
            cv.putText(panel,text,(12,y),cv.FONT_HERSHEY_SIMPLEX,
                       custom_scale or scale,color,1,cv.LINE_AA)
        display = label.upper().replace("Ñ","N~")
        put("REFERENCIA LSC70",24,yellow)
        put(f"LETRA: {display}",58,yellow,scale*1.3)
        dynamic = label in DYNAMIC_CLASSES
        put("Movimiento" if dynamic else "Postura estatica",82)
        # Reserva espacio para instrucciones arriba y abajo.
        y0,y1 = 96,height-58
        if self.images and y1 > y0:
            elapsed = now-(trial_start if trial_start is not None else self.started)
            index = animation_index(len(self.images),elapsed,interval,active=trial_start is not None)
            # En el capturador se muestran también los seis pasos numerados.
            strip = storyboard and dynamic and len(self.images) == 6 and height >= 330
            strip_top = y1 - min(128, (y1-y0)//2) if strip else y1
            image = self.images[index]
            h,w = image.shape[:2]
            factor = min((width-24)/w,(strip_top-y0)/h)
            rw,rh = max(1,round(w*factor)),max(1,round(h*factor))
            resized=cv.resize(image,(rw,rh),interpolation=cv.INTER_AREA if factor<1 else cv.INTER_LINEAR)
            x=(width-rw)//2; y=y0+(strip_top-y0-rh)//2
            panel[y:y+rh,x:x+rw]=resized
            if strip:
                cell_w = (width-24)//3
                cell_h = (y1-strip_top)//2
                for j, still in enumerate(self.images):
                    sh,sw = still.shape[:2]
                    f = min((cell_w-8)/sw, (cell_h-14)/sh)
                    tw,th = max(1,round(sw*f)),max(1,round(sh*f))
                    thumb = cv.resize(still,(tw,th),interpolation=cv.INTER_AREA if f<1 else cv.INTER_LINEAR)
                    tx = 12+(j%3)*cell_w+(cell_w-tw)//2
                    ty = strip_top+(j//3)*cell_h
                    panel[ty:ty+th,tx:tx+tw] = thumb
                    cv.putText(panel,str(j+1),(tx,ty+th+11),cv.FONT_HERSHEY_SIMPLEX,.35,
                               yellow if j==index else light,1,cv.LINE_AA)
            if dynamic:
                put(f"Paso {index+1}/{len(self.images)}",height-35,yellow)
            else:
                put("Imita la postura",height-35,yellow)
        else:
            put("Sin imagen local",min(height-20,126),yellow)
            if height > 170:
                put("Revisa tu carpeta LSC70",151)
        if height > 115:
            put("A/D: cambiar letra",height-12)
        return np.concatenate((camera,panel),axis=1)
