# Documentación original de lsc70_guide.py.
"""Referencias visuales locales de LSC70AN; no incorpora imágenes al repositorio."""
# Importa defaultdict desde collections.
from collections import defaultdict
# Importa dataclass desde dataclasses.
from dataclasses import dataclass
# Importa Path desde pathlib.
from pathlib import Path
# Carga math para usarlo en este ámbito.
import math

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa DEFAULT_OUTPUT, DYNAMIC_CLASSES, locate_subset, scan_sequences, participant_splits, normalize_label
# desde training.importers.lsc70.
from training.importers.lsc70 import (DEFAULT_OUTPUT, DYNAMIC_CLASSES, locate_subset,
                                     # Continúa la expresión de lsc70_guide.py con «scan_sequences,
                                     # participant_splits, normalize_label)».
                                     scan_sequences, participant_splits, normalize_label)


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# Reference — Describe una secuencia de referencia para el tutorial.
class Reference:
    # Declara «paths» de tipo «tuple».
    paths: tuple
    # Declara «crop» de tipo «tuple | None» con valor inicial «None».
    crop: tuple | None = None
    # Declara «still» de tipo «int» con valor inicial «2».
    still: int = 2


# safe_paths — Limita las rutas de las imágenes a la ubicación permitida.
# Parámetro subset → subconjunto del conjunto de datos.
# Parámetro names → entradas de la carpeta.
# Llamadas directas según la ruta que se tome → subset.resolve, str(name).replace, str, path.resolve,
# path.is_relative_to, ValueError, paths.append, tuple.
# Retornos explícitos → tuple(paths).
def safe_paths(subset, names):
    # Documentación original de safe_paths.
    """Admite rutas relativas exportadas en Windows o Linux."""
    # Usa «[]». Asigna el resultado a «paths».
    paths = []
    # Llama a «subset.resolve» sin pasar argumentos. Asigna el resultado a «root».
    root = subset.resolve()
    # Recorre «names» y asigna cada elemento a «name».
    for name in names:
        # Divide «root» por «str(name).replace('\\', '/')». Asigna el resultado a «path».
        path = root / str(name).replace("\\", "/")
        # Llama a «path.resolve» sin pasar argumentos. Asigna el resultado a «path».
        path = path.resolve()
        # Entra en esta rama si se cumple «not path.is_relative_to(root)».
        if not path.is_relative_to(root):
            # Interrumpe el flujo y comunica «ValueError('Ruta de referencia fuera del dataset.')».
            raise ValueError("Ruta de referencia fuera del dataset.")
        # Agrega a «paths» el valor «path». Llamadas de esta línea → paths.append(path).
        paths.append(path)
    # Construye una tupla a partir de «paths» y devuelve el resultado.
    return tuple(paths)


# hand_crop — Encuadra la región de la mano para mostrar mejor la articulación.
# Parámetro points → coordenadas que se procesan.
# Llamadas directas según la ruta que se tome → np.asarray, points[..., :2].reshape, np.isfinite(xy).all,
# np.isfinite, len, xy.min, xy.max, np.maximum, np.minimum, (high <= low).any, tuple, float.
# Retornos explícitos → None o tuple((float(x) for x in (*low, *high))).
def hand_crop(points):
    # Documentación original de hand_crop.
    """Encuadre común de todos los cuadros, en coordenadas de imagen espejada."""
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «points». Asigna el resultado a
    # «points».
    points = np.asarray(points)
    # Reorganiza las dimensiones sin cambiar el orden de las muestras mediante «points[..., :2].reshape» con
    # «-1, 2». Asigna el resultado a «xy».
    xy = points[..., :2].reshape(-1, 2)
    # Lee de «xy» la selección «np.isfinite(xy).all(axis=1)». Asigna el resultado a «xy».
    xy = xy[np.isfinite(xy).all(axis=1)]
    # Entra en esta rama si se cumple «not len(xy)».
    if not len(xy):
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Usa «(xy.min(axis=0), xy.max(axis=0))». Asigna el resultado a «(lo, hi)».
    lo, hi = xy.min(axis=0), xy.max(axis=0)
    # Divide «lo + hi» por «2». Asigna el resultado a «center».
    center = (lo + hi) / 2
    # Llama a «np.maximum» con «(hi - lo) * 1.9, 0.26». Asigna el resultado a «extent».
    extent = np.maximum((hi - lo) * 1.9, .26)
    # Llama a «np.maximum» con «0, center - extent / 2». Asigna el resultado a «low».
    low = np.maximum(0, center - extent / 2)
    # Llama a «np.minimum» con «1, center + extent / 2». Asigna el resultado a «high».
    high = np.minimum(1, center + extent / 2)
    # Entra en esta rama si se cumple «(high <= low).any()».
    if (high <= low).any():
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Construye una tupla a partir de «(float(x) for x in (*low, *high))» y devuelve el resultado.
    return tuple(float(x) for x in (*low, *high))


# indexed_references — Relaciona las etiquetas con referencias del índice.
# Parámetro subset → subconjunto del conjunto de datos.
# Parámetro dataset por defecto DEFAULT_OUTPUT → conjunto de muestras de entrenamiento o evaluación.
# Llamadas directas según la ruta que se tome → defaultdict, Path(dataset).is_file, Path, np.load, len,
# ValueError, np.flatnonzero, normalize_label, str, valid[i].sum, int, np.argmax, mask.sum, hand_crop, min,
# float, np.nanmean, math.isfinite, safe_paths, refs[label].append, Reference, sorted, refs.items.
# Retornos explícitos → refs o {label: [ref for _, ref in sorted(items, key=lambda row: row[0],
# reverse=True)[:5]] for…
def indexed_references(subset, dataset=DEFAULT_OUTPUT):
    # Documentación original de indexed_references.
    """Prioriza ejemplos de entrenamiento bien detectados, sin usar el test."""
    # Llama a «defaultdict» con «list». Asigna el resultado a «refs».
    refs = defaultdict(list)
    # Entra en esta rama si se cumple «not Path(dataset).is_file()».
    if not Path(dataset).is_file():
        # Entrega «refs» al código que llamó a la función.
        return refs
    # Usa «np.load(dataset, allow_pickle=False)» durante el bloque y ejecuta su salida incluso si hay un
    # error.
    with np.load(dataset, allow_pickle=False) as d:
        # Usa «(d['image_paths'], d['labels'], d['split'])». Asigna el resultado a «(paths, labels, splits)».
        paths, labels, splits = d["image_paths"], d["labels"], d["split"]
        # Usa «(d['landmarks'], d['valid_mask'], d['confidence'])». Asigna el resultado a «(points, valid,
        # score)».
        points, valid, score = d["landmarks"], d["valid_mask"], d["confidence"]
    # Entra en esta rama si se cumple «points.shape != (len(labels), 6, 2, 21, 3) or valid.shape !=
    # (len(labels), 6, 2) or pat…».
    if (points.shape != (len(labels),6,2,21,3) or valid.shape != (len(labels),6,2)
            # Completa la expresión con «or paths.shape != (len(labels),6) or score.shape != valid.shape):».
            or paths.shape != (len(labels),6) or score.shape != valid.shape):
        # Interrumpe el flujo y comunica «ValueError('El índice de referencias LSC70 tiene un esquema
        # incompatible.')».
        raise ValueError("El índice de referencias LSC70 tiene un esquema incompatible.")
    # Recorre «np.flatnonzero(splits == 'train')» y asigna cada elemento a «i».
    for i in np.flatnonzero(splits == "train"):
        # Llama a «normalize_label» con «value ← str(labels[i])». Asigna el resultado a «label».
        label = normalize_label(str(labels[i]))
        # Suma los elementos mediante «valid[i].sum» con «axis=0». Asigna el resultado a «counts».
        counts = valid[i].sum(axis=0)
        # Convierte el valor a entero mediante «int» con «np.argmax(counts)». Asigna el resultado a «h».
        h = int(np.argmax(counts))
        # Lee de «valid» la selección «(i, :, h)». Asigna el resultado a «mask».
        mask = valid[i,:,h]
        # Convierte el valor a entero mediante «int» con «mask.sum()». Asigna el resultado a «n».
        n = int(mask.sum())
        # Entra en esta rama si se cumple «n < 4».
        if n < 4:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Llama a «np.flatnonzero» con «mask». Asigna el resultado a «indices».
        indices = np.flatnonzero(mask)
        # Llama a «hand_crop» con «points ← points[i, mask, h]». Asigna el resultado a «crop».
        crop = hand_crop(points[i,mask,h])
        # Entra en esta rama si se cumple «crop is None».
        if crop is None:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # El fotograma estático más cercano al centro de la secuencia.
        # Convierte el valor a entero mediante «int» con «min(indices, key=lambda j: abs(j - 2.5))». Asigna el
        # resultado a «still».
        still = int(min(indices, key=lambda j: abs(j-2.5)))
        # Interpreta el valor como número de punto flotante mediante «float» con «np.nanmean(score[i, mask,
        # h])». Asigna el resultado a «confidence».
        confidence = float(np.nanmean(score[i,mask,h]))
        # Entra en esta rama si se cumple «not math.isfinite(confidence)».
        if not math.isfinite(confidence):
            # Asigna «0.0» a «confidence».
            confidence = 0.
        # Llama a «safe_paths» con «subset, names ← paths[i]». Asigna el resultado a «frames».
        frames = safe_paths(subset, paths[i])
        # Agrega a «refs[label]» el valor «((n, confidence), Reference(frames, crop, sti…». Llamadas de esta
        # línea → refs[label].append(((n, confidence), Reference(frames, crop, sti…).
        refs[label].append(((n, confidence), Reference(frames, crop, still)))
    # Entrega «{label: [ref for _, ref in sorted(items, key=lambda row: row[0], reverse=True)[:5]] for…» al
    # código que llamó a la función.
    return {label: [ref for _,ref in sorted(items,key=lambda row:row[0],reverse=True)[:5]]
            # Continúa la expresión de indexed_references con «for label,items in refs.items()}».
            for label,items in refs.items()}


# ReferenceLibrary — Gestiona las referencias que puede mostrar la guía.
# Métodos definidos aquí → __init__, candidates, load.
class ReferenceLibrary:
    # ReferenceLibrary.__init__ — Prepara el índice y la ubicación de las secuencias.
    # Parámetro source por defecto None → carpeta donde se buscarán las secuencias.
    # Parámetro dataset por defecto DEFAULT_OUTPUT → conjunto de muestras de entrenamiento o evaluación.
    # Puede modificar self.root, self.refs, self.raw, self.error.
    # Llamadas directas según la ruta que se tome → locate_subset, str, indexed_references, print.
    # Retornos explícitos → None.
    def __init__(self, source=None, dataset=DEFAULT_OUTPUT):
        # Deja «self.root» sin un valor activo (None).
        self.root = None
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.refs».
        self.refs = {}
        # Deja «self.raw» sin un valor activo (None).
        self.raw = None
        # Asigna «''» a «self.error».
        self.error = ""
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «locate_subset» con «source». Asigna el resultado a «self.root».
            self.root = locate_subset(source)
        # Atiende «(OSError, ValueError)» en esta rama.
        except (OSError, ValueError) as exc:
            # Obtiene la representación en texto mediante «str» con «exc». Asigna el resultado a «self.error».
            self.error = str(exc)
            # Termina la función en este punto y devuelve None.
            return
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «indexed_references» con «subset ← self.root, dataset». Asigna el resultado a
            # «self.refs».
            self.refs = indexed_references(self.root, dataset)
        # Atiende «(OSError, ValueError, KeyError)» en esta rama.
        except (OSError, ValueError, KeyError) as exc:
            # Escribe en la salida «'Referencia: no se pudo usar el índice proces…, exc, flush=True». Llamadas
            # de esta línea → print('Referencia: no se pudo usar el índice proces…, exc, flush=True).
            print("Referencia: no se pudo usar el índice procesado:", exc, flush=True)

    # ReferenceLibrary.candidates — Busca ejemplos para la letra indicada.
    # Parámetro label → etiqueta asociada al elemento.
    # Puede modificar self.raw.
    # Llamadas directas según la ruta que se tome → normalize_label, self.refs.get, defaultdict,
    # scan_sequences, participant_splits, splits.get, self.raw[seq.label].append, Reference, self.raw.get.
    # Produce valores al iterar → self.refs.get(label, ()) o self.raw.get(label, ())[:8].
    def candidates(self, label):
        # Llama a «normalize_label» con «value ← label». Asigna el resultado a «label».
        label = normalize_label(label)
        # Usa «(yield from self.refs.get(label, ()))».
        yield from self.refs.get(label, ())
        # Entra en esta rama si se cumple «self.root is None».
        if self.root is None:
            # Termina la función en este punto y devuelve None.
            return
        # Respaldo si el NPZ falta, no contiene la clase o alguna imagen se movió.
        # Entra en esta rama si se cumple «self.raw is None».
        if self.raw is None:
            # Llama a «defaultdict» con «list». Asigna el resultado a «self.raw».
            self.raw = defaultdict(list)
            # Llama a «scan_sequences» con «subset ← self.root». Asigna el resultado a «(sequences, _)».
            sequences, _ = scan_sequences(self.root)
            # Llama a «participant_splits» con «sequences». Asigna el resultado a «splits».
            splits = participant_splits(sequences)
            # Recorre «sequences» y asigna cada elemento a «seq».
            for seq in sequences:
                # Entra en esta rama si se cumple «splits.get(seq.participant) == 'train'».
                if splits.get(seq.participant) == "train":
                    # Agrega a «self.raw[seq.label]» el valor «Reference(seq.frames)». Llamadas de esta línea
                    # → self.raw[seq.label].append(Reference(seq.frames)).
                    self.raw[seq.label].append(Reference(seq.frames))
        # Usa «(yield from self.raw.get(label, ())[:8])».
        yield from self.raw.get(label, ())[:8]

    # ReferenceLibrary.load — Lee las imágenes de la secuencia elegida.
    # Parámetro label → etiqueta asociada al elemento.
    # Parámetro cv → módulo de visión usado por la rutina.
    # Llamadas directas según la ruta que se tome → self.candidates, cv.imdecode, np.fromfile, cv.flip, int,
    # math.ceil, min, max, cv.resize, round, images.append, len.
    # Retornos explícitos → images o [].
    def load(self, label, cv):
        # Recorre «self.candidates(label)» y asigna cada elemento a «ref».
        for ref in self.candidates(label):
            # Usa «[]». Asigna el resultado a «images».
            images = []
            # Estáticas: una sola imagen. Dinámicas: los seis cuadros ordenados.
            # Elige «ref.paths» si se cumple «label in DYNAMIC_CLASSES» y en otro caso usa
            # «(ref.paths[ref.still],)». Asigna el resultado a «paths».
            paths = ref.paths if label in DYNAMIC_CLASSES else (ref.paths[ref.still],)
            # Recorre «paths» y asigna cada elemento a «path».
            for path in paths:
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Reconstruye la imagen desde los bytes comprimidos mediante «cv.imdecode» con
                    # «np.fromfile(path, dtype=np.uint8), cv.IMREAD_COLOR». Asigna el resultado a «image».
                    image = cv.imdecode(np.fromfile(path, dtype=np.uint8), cv.IMREAD_COLOR)
                # Atiende «(OSError, cv.error)» en esta rama.
                except (OSError, cv.error):
                    # Deja «image» sin un valor activo (None).
                    image = None
                # Entra en esta rama si se cumple «image is None».
                if image is None:
                    # Abandona el bucle más cercano.
                    break
                # Refleja la imagen de la cámara mediante «cv.flip» con «image, 1». Asigna el resultado a
                # «image».
                image = cv.flip(image, 1)  # misma orientación que la webcam
                # Entra en esta rama si se cumple «ref.crop».
                if ref.crop:
                    # Asigna a «(x0, y0, x1, y1)» la referencia actual de «ref.crop».
                    x0,y0,x1,y1 = ref.crop
                    # Lee de «image.shape» la selección «:2». Asigna el resultado a «(h, w)».
                    h,w = image.shape[:2]
                    # Lee de «image» la selección «(int(y0 * h):math.ceil(y1 * h), int(x0 * w):math.ceil(x1 *
                    # w))». Asigna el resultado a «image».
                    image = image[int(y0*h):math.ceil(y1*h),int(x0*w):math.ceil(x1*w)]
                # Entra en esta rama si se cumple «not image.size».
                if not image.size:
                    # Abandona el bucle más cercano.
                    break
                # No retener las fotos originales en RAM.
                # Lee de «image.shape» la selección «:2». Asigna el resultado a «(h, w)».
                h,w = image.shape[:2]
                # Selecciona el mínimo de «1.0, 480 / max(h, w)». Asigna el resultado a «factor».
                factor = min(1., 480/max(h,w))
                # Entra en esta rama si se cumple «factor < 1».
                if factor < 1:
                    # Cambia el tamaño de la imagen o matriz mediante «cv.resize» con «image, (max(1, round(w
                    # * factor)), max(1, round(h * …, interpolation=cv.INTER_AREA». Asigna el resultado a
                    # «image».
                    image = cv.resize(image,(max(1,round(w*factor)),max(1,round(h*factor))),
                                      # Pasa el argumento interpolation = «cv.INTER_AREA» a «cv.resize».
                                      interpolation=cv.INTER_AREA)
                # Agrega a «images» el valor «image». Llamadas de esta línea → images.append(image).
                images.append(image)
            # Entra en esta rama si se cumple «len(images) == len(paths)».
            if len(images) == len(paths):
                # Entrega «images» al código que llamó a la función.
                return images
        # Entrega «[]» al código que llamó a la función.
        return []


# animation_index — Decide qué fotograma mostrar según el tiempo transcurrido.
# Parámetro length → cantidad de elementos esperados.
# Parámetro elapsed → tiempo transcurrido.
# Parámetro interval → tiempo entre lecturas o imágenes de referencia.
# Parámetro pause por defecto 0.55 → duración de la pausa.
# Parámetro active por defecto False → estado de activación.
# Llamadas directas según la ruta que se tome → max, min, int.
# Retornos explícitos → 0 o min(length - 1, int(elapsed / interval)).
def animation_index(length, elapsed, interval, pause=.55, active=False):
    # Entra en esta rama si se cumple «length <= 1».
    if length <= 1:
        # Entrega «0» al código que llamó a la función.
        return 0
    # Selecciona el máximo de «0.0, elapsed». Asigna el resultado a «elapsed».
    elapsed = max(0., elapsed)
    # Entra en esta rama si se cumple «not active».
    if not active:
        # Aplica Mod con «length * interval + pause» y actualiza «elapsed».
        elapsed %= length * interval + pause
    # Selecciona el mínimo de «length - 1, int(elapsed / interval)» y devuelve el resultado.
    return min(length-1, int(elapsed / interval))


# GuidePanel — Presenta el ejemplo junto al ejercicio de cámara.
# Métodos definidos aquí → __init__, render.
class GuidePanel:
    # Documentación original de GuidePanel.
    """Un panel adyacente; no altera el frame que recibe el detector."""
    # GuidePanel.__init__ — Prepara el panel y sus referencias.
    # Parámetro cv → módulo de visión usado por la rutina.
    # Parámetro source por defecto None → carpeta donde se buscarán las secuencias.
    # Puede modificar self.cv, self.library, self.label, self.images, self.started.
    # Llamadas directas según la ruta que se tome → ReferenceLibrary, print.
    # Al terminar normalmente devuelve None.
    def __init__(self, cv, source=None):
        # Asigna a «self.cv» la referencia actual de «cv».
        self.cv = cv
        # Llama a «ReferenceLibrary» con «source». Asigna el resultado a «self.library».
        self.library = ReferenceLibrary(source)
        # Deja «self.label» sin un valor activo (None).
        self.label = None
        # Usa «[]». Asigna el resultado a «self.images».
        self.images = []
        # Asigna «0.0» a «self.started».
        self.started = 0.
        # Entra en esta rama si se cumple «self.library.error».
        if self.library.error:
            # Escribe en la salida «'Guía visual no disponible:', self.library.error, flush=True». Llamadas de
            # esta línea → print('Guía visual no disponible:', self.library.error, flush=True).
            print("Guía visual no disponible:", self.library.error, flush=True)

    # GuidePanel.render — Compone la vista con el fotograma correspondiente.
    # Parámetro camera → estado o fuente de la cámara.
    # Parámetro label → etiqueta asociada al elemento.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Parámetro interval → tiempo entre lecturas o imágenes de referencia.
    # Parámetro trial_start por defecto None → inicio del intento.
    # Parámetro storyboard por defecto False → imágenes de referencia para explicar la seña.
    # Puede modificar self.label, self.images, self.started.
    # Llamadas directas según la ruta que se tome → self.library.load, max, min, int, np.full,
    # label.upper().replace, label.upper, put, animation_index, len, round, cv.resize, enumerate, cv.putText,
    # str, np.concatenate.
    # Retornos explícitos → np.concatenate((camera, panel), axis=1).
    def render(self, camera, label, now, interval, trial_start=None, storyboard=False):
        # Asigna a «cv» la referencia actual de «self.cv».
        cv = self.cv
        # Entra en esta rama si se cumple «label != self.label».
        if label != self.label:
            # Asigna a «self.label» la referencia actual de «label».
            self.label = label
            # Llama a «self.library.load» con «label, cv». Asigna el resultado a «self.images».
            self.images = self.library.load(label, cv)
            # Asigna a «self.started» la referencia actual de «now».
            self.started = now
        # Lee de «camera.shape» la selección «0». Asigna el resultado a «height».
        height = camera.shape[0]
        # Selecciona el máximo de «200, min(360, int(height * 0.65))». Asigna el resultado a «width».
        width = max(200,min(360,int(height*.65)))
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(height, width, 3), (82,
        # 65, 65), dtype=np.uint8». Asigna el resultado a «panel».
        panel = np.full((height,width,3),(82,65,65),dtype=np.uint8)
        # Selecciona el máximo de «0.4, min(0.72, height / 650)». Asigna el resultado a «scale».
        scale = max(.4,min(.72,height/650))
        # Usa «(55, 221, 253)». Asigna el resultado a «yellow».
        yellow = (55,221,253)
        # Usa «(238, 238, 238)». Asigna el resultado a «light».
        light = (238,238,238)
        # GuidePanel.render.put — Coloca una etiqueta en la guía.
        # Parámetro text → texto que se muestra o procesa.
        # Parámetro y → coordenada vertical.
        # Parámetro color por defecto light → color que se aplica al elemento.
        # Parámetro custom_scale por defecto None → escala opcional del texto.
        # Llamadas directas según la ruta que se tome → cv.putText.
        # Al terminar normalmente devuelve None.
        def put(text,y,color=light,custom_scale=None):
            # Dibuja la etiqueta sobre el fotograma mediante «cv.putText» con «panel, text, (12, y),
            # cv.FONT_HERSHEY_SIMPLEX, custom_scale or scale, color, 1, cv.LINE_AA».
            cv.putText(panel,text,(12,y),cv.FONT_HERSHEY_SIMPLEX,
                       # Pasa «cv.LINE_AA» a «cv.putText».
                       custom_scale or scale,color,1,cv.LINE_AA)
        # Llama a «label.upper().replace» con «'Ñ', 'N~'». Asigna el resultado a «display».
        display = label.upper().replace("Ñ","N~")
        # Encola el mensaje para el consumidor mediante «put» con «'REFERENCIA LSC70', 24, yellow».
        put("REFERENCIA LSC70",24,yellow)
        # Encola el mensaje para el consumidor mediante «put» con «f'LETRA: {display}', 58, yellow, scale *
        # 1.3».
        put(f"LETRA: {display}",58,yellow,scale*1.3)
        # Evalúa la comparación «label in DYNAMIC_CLASSES». Asigna el resultado a «dynamic».
        dynamic = label in DYNAMIC_CLASSES
        # Encola el mensaje para el consumidor mediante «put» con «'Movimiento' if dynamic else 'Postura
        # estatic…, 82».
        put("Movimiento" if dynamic else "Postura estatica",82)
        # Reserva espacio para instrucciones arriba y abajo.
        # Usa «(96, height - 58)». Asigna el resultado a «(y0, y1)».
        y0,y1 = 96,height-58
        # Entra en esta rama si se cumple «self.images and y1 > y0».
        if self.images and y1 > y0:
            # Calcula la diferencia entre «now» y «trial_start if trial_start is not None else self.started».
            # Asigna el resultado a «elapsed».
            elapsed = now-(trial_start if trial_start is not None else self.started)
            # Llama a «animation_index» con «length ← len(self.images), elapsed, interval, active=trial_start
            # is not None». Asigna el resultado a «index».
            index = animation_index(len(self.images),elapsed,interval,active=trial_start is not None)
            # En el capturador se muestran también los seis pasos numerados.
            # Evalúa de izquierda a derecha «storyboard and dynamic and (len(self.images) == 6) and (height
            # >=…» hasta el primer valor falso. Asigna el resultado a «strip».
            strip = storyboard and dynamic and len(self.images) == 6 and height >= 330
            # Elige «y1 - min(128, (y1 - y0) // 2)» si se cumple «strip» y en otro caso usa «y1». Asigna el
            # resultado a «strip_top».
            strip_top = y1 - min(128, (y1-y0)//2) if strip else y1
            # Lee de «self.images» la selección «index». Asigna el resultado a «image».
            image = self.images[index]
            # Lee de «image.shape» la selección «:2». Asigna el resultado a «(h, w)».
            h,w = image.shape[:2]
            # Selecciona el mínimo de «(width - 24) / w, (strip_top - y0) / h». Asigna el resultado a
            # «factor».
            factor = min((width-24)/w,(strip_top-y0)/h)
            # Usa «(max(1, round(w * factor)), max(1, round(h * factor)))». Asigna el resultado a «(rw, rh)».
            rw,rh = max(1,round(w*factor)),max(1,round(h*factor))
            # Cambia el tamaño de la imagen o matriz mediante «cv.resize» con «image, (rw, rh),
            # interpolation=cv.INTER_AREA if factor < 1 else cv.INTER_L…». Asigna el resultado a «resized».
            resized=cv.resize(image,(rw,rh),interpolation=cv.INTER_AREA if factor<1 else cv.INTER_LINEAR)
            # Aplica división entera a «width - rw» y «2». Asigna el resultado a «x». Combina «y0» y
            # «(strip_top - y0 - rh) // 2». Asigna el resultado a «y».
            x=(width-rw)//2; y=y0+(strip_top-y0-rh)//2
            # Asigna a «panel[y:y + rh, x:x + rw]» la referencia actual de «resized».
            panel[y:y+rh,x:x+rw]=resized
            # Entra en esta rama si se cumple «strip».
            if strip:
                # Aplica división entera a «width - 24» y «3». Asigna el resultado a «cell_w».
                cell_w = (width-24)//3
                # Aplica división entera a «y1 - strip_top» y «2». Asigna el resultado a «cell_h».
                cell_h = (y1-strip_top)//2
                # Recorre «enumerate(self.images)» y asigna cada elemento a «(j, still)».
                for j, still in enumerate(self.images):
                    # Lee de «still.shape» la selección «:2». Asigna el resultado a «(sh, sw)».
                    sh,sw = still.shape[:2]
                    # Selecciona el mínimo de «(cell_w - 8) / sw, (cell_h - 14) / sh». Asigna el resultado a
                    # «f».
                    f = min((cell_w-8)/sw, (cell_h-14)/sh)
                    # Usa «(max(1, round(sw * f)), max(1, round(sh * f)))». Asigna el resultado a «(tw, th)».
                    tw,th = max(1,round(sw*f)),max(1,round(sh*f))
                    # Cambia el tamaño de la imagen o matriz mediante «cv.resize» con «still, (tw, th),
                    # interpolation=cv.INTER_AREA if f < 1 else cv.INTER_LINEAR». Asigna el resultado a
                    # «thumb».
                    thumb = cv.resize(still,(tw,th),interpolation=cv.INTER_AREA if f<1 else cv.INTER_LINEAR)
                    # Combina «12 + j % 3 * cell_w» y «(cell_w - tw) // 2». Asigna el resultado a «tx».
                    tx = 12+(j%3)*cell_w+(cell_w-tw)//2
                    # Combina «strip_top» y «j // 3 * cell_h». Asigna el resultado a «ty».
                    ty = strip_top+(j//3)*cell_h
                    # Asigna a «panel[ty:ty + th, tx:tx + tw]» la referencia actual de «thumb».
                    panel[ty:ty+th,tx:tx+tw] = thumb
                    # Dibuja la etiqueta sobre el fotograma mediante «cv.putText» con «panel, str(j + 1), (tx,
                    # ty + th + 11), cv.FONT_HERSHEY_SIMPLEX, 0.35, yellow if j == index else light, 1,
                    # cv.LINE_AA».
                    cv.putText(panel,str(j+1),(tx,ty+th+11),cv.FONT_HERSHEY_SIMPLEX,.35,
                               # Pasa «cv.LINE_AA» a «cv.putText».
                               yellow if j==index else light,1,cv.LINE_AA)
            # Entra en esta rama si se cumple «dynamic».
            if dynamic:
                # Encola el mensaje para el consumidor mediante «put» con «f'Paso {index +
                # 1}/{len(self.images)}', height - 35, yellow».
                put(f"Paso {index+1}/{len(self.images)}",height-35,yellow)
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Encola el mensaje para el consumidor mediante «put» con «'Imita la postura', height - 35,
                # yellow».
                put("Imita la postura",height-35,yellow)
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Encola el mensaje para el consumidor mediante «put» con «'Sin imagen local', min(height - 20,
            # 126), yellow».
            put("Sin imagen local",min(height-20,126),yellow)
            # Entra en esta rama si se cumple «height > 170».
            if height > 170:
                # Encola el mensaje para el consumidor mediante «put» con «'Revisa tu carpeta LSC70', 151».
                put("Revisa tu carpeta LSC70",151)
        # Entra en esta rama si se cumple «height > 115».
        if height > 115:
            # Encola el mensaje para el consumidor mediante «put» con «'A/D: cambiar letra', height - 12».
            put("A/D: cambiar letra",height-12)
        # Llama a «np.concatenate» con «(camera, panel), axis=1» y devuelve el resultado.
        return np.concatenate((camera,panel),axis=1)
