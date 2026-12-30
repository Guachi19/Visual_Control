# Documentación original de live_gestures.py.
"""Perfiles gestuales sin dependencias de GUI ni eventos del sistema."""
# Importa deque desde collections.
from collections import deque
# Importa Path desde pathlib.
from pathlib import Path
# Carga json para usarlo en este ámbito.
import json
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa calcular_area_mouse desde application.desktop.mouse_mapping.
from application.desktop.mouse_mapping import calcular_area_mouse
# Importa Candidate, sequence_features, HAND_SLOTS desde application.lsc.lsc70_inference.
from application.lsc.lsc70_inference import Candidate, sequence_features, HAND_SLOTS
# Importa normalizar_landmarks desde application.lsc.lsc_clasificador.
from application.lsc.lsc_clasificador import normalizar_landmarks
# Importa DYNAMIC, TemporalStabilizer, motion_steps desde application.lsc.temporal_features.
from application.lsc.temporal_features import DYNAMIC, TemporalStabilizer, motion_steps


# hand_slots — Asigna los dos canales de la muestra a manos físicas según la inversión configurada.
# Parámetro swap por defecto False → indica si se intercambia la asignación izquierda/derecha.
# Llamadas directas según la ruta que se tome → HAND_SLOTS.index.
# Retornos explícitos → (right, left) if swap else (left, right).
def hand_slots(swap=False):
    # Documentación original de hand_slots.
    """Índices físicos (izquierda, derecha) sin reordenar los vectores de LSC70."""
    # El arreglo de entrenamiento conserva derecha en 0 e izquierda en 1. Intercambiar la interpretación del
    # usuario no debe modificar los pesos.
    left,right=HAND_SLOTS.index('Izq'),HAND_SLOTS.index('Der')
    # Elige «(right, left)» si se cumple «swap» y en otro caso usa «(left, right)» y devuelve el resultado.
    return (right,left) if swap else (left,right)


# frame_samples — Ordena detecciones en dos canales y conserva puntos, rasgos normalizados, tamaño y máscara
# de validez.
# Parámetro results → salida de MediaPipe con articulaciones y lateralidad.
# Parámetro width → ancho en píxeles.
# Parámetro height → alto en píxeles.
# Parámetro swap por defecto False → indica si se intercambia la asignación izquierda/derecha.
# Llamadas directas según la ruta que se tome → np.full, np.zeros, zip, len, {'Left': 'Der', 'Right':
# 'Izq'}.get, HAND_SLOTS.index, normalizar_landmarks, np.asarray, np.isfinite(f).all, np.isfinite,
# np.isfinite(p).all, detections.append, detections.sort, abs, float, hand_slots, max.
# Retornos explícitos → (features, points, np.asarray([width, height], np.int32), valid).
def frame_samples(results,width,height,swap=False):
    # Documentación original de frame_samples.
    """Mismo espejo, slots y 63 características que LSC70."""
    # Reserva dos filas de 63 rasgos. Cada mano aporta 21 articulaciones con tres componentes y NaN marca
    # huecos.
    features=np.full((2,63),np.nan,np.float32)
    # Conserva también los puntos originales indexados por mano, articulación y coordenada.
    points=np.full((2,21,3),np.nan,np.float32)
    # Empieza suponiendo que ninguna mano es válida. Una detección completa habilitará su posición.
    valid=np.zeros(2,bool)
    # Usa «[]». Asigna el resultado a «detections».
    detections=[]
    # Recorre «zip(results.hand_landmarks, results.handedness)» y asigna cada elemento a «(hand, categories)».
    for hand,categories in zip(results.hand_landmarks,results.handedness):
        # Entra en esta rama si se cumple «not categories or len(hand) != 21».
        if not categories or len(hand)!=21:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # La cámara ya se reflejó. Esta tabla traduce las categorías del detector a la convención del
        # entrenamiento.
        category=categories[0]
        # Convierte las categorías de MediaPipe al orden de las manos de LSC70 para la imagen en espejo.
        side={"Left":"Der","Right":"Izq"}.get(category.category_name)
        # Entra en esta rama si se cumple «side is None».
        if side is None:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Llama a «HAND_SLOTS.index» con «side». Asigna el resultado a «h».
        h=HAND_SLOTS.index(side)
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # El clasificador compara puntos normalizados. El puntero usará aparte las posiciones originales
            # en la pantalla.
            f=normalizar_landmarks(hand,width,height)
        # Atiende «ValueError» en esta rama.
        except ValueError:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[(q.x, q.y, q.z) for q in
        # hand], np.float32». Asigna el resultado a «p».
        p=np.asarray([(q.x,q.y,q.z) for q in hand],np.float32)
        # Entra en esta rama si se cumple «np.isfinite(f).all() and np.isfinite(p).all()».
        if np.isfinite(f).all() and np.isfinite(p).all():
            # Agrega a «detections» el valor «(h, f, p, category.score)». Llamadas de esta línea →
            # detections.append((h, f, p, category.score)).
            detections.append((h,f,p,category.score))
    # Una mano puede recorrer todo el rectángulo y cruzar el centro. Respetar
    # la lateralidad del módulo de entrenamiento salvo si hay duplicados.
    # Si dos detecciones reclaman el mismo lado hace falta decidir si son dos manos o una lectura duplicada.
    if len(detections)==2 and detections[0][0]==detections[1][0]:
        # Llama a «detections.sort» con «key=lambda row: float(row[2][0, 0])».
        detections.sort(key=lambda row:float(row[2][0,0]))
        # Asigna a «(a, b)» la referencia actual de «detections».
        a,b=detections
        # Exige una diferencia horizontal de más del 9 % del encuadre entre muñecas antes de repartirlas entre
        # ambos lados.
        if abs(float(a[2][0,0]-b[2][0,0]))>.09:
            # Recorre «zip(hand_slots(swap), detections)» usando «(i, row)» para producir «(i, *row[1:])».
            # Asigna el resultado a «detections».
            detections=[(i,*row[1:]) for i,row in zip(hand_slots(swap),detections)]
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Si las muñecas están muy cerca conserva solo la detección con más confianza.
            detections=[max(detections,key=lambda row:row[3])]
    # Recorre «detections» y asigna cada elemento a «(h, f, p, _)».
    for h,f,p,_ in detections:
        # Usa «(f, p, True)». Asigna el resultado a «(features[h], points[h], valid[h])».
        features[h],points[h],valid[h]=f,p,True
    # Entrega rasgos, puntos originales, tamaño en píxeles y máscara de validez en el orden que espera
    # Engine.step.
    return features,points,np.asarray([width,height],np.int32),valid


# pinch_ratios — Expresa las distancias de las yemas al pulgar en unidades relativas a la mano.
# Parámetro points → coordenadas que se procesan.
# Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
# Llamadas directas según la ruta que se tome → np.linalg.norm, np.isfinite, np.full, np.asarray.
# Retornos explícitos → np.full(4, np.inf) o np.asarray([np.linalg.norm(xy[4] - xy[i]) / palm for i in (8, 12,
# 16, 20)]).
def pinch_ratios(points,size):
    # Multiplica «points[:, :2]» y «size». Asigna el resultado a «xy».
    xy=points[:,:2]*size
    # Calcula la norma de «xy[5] - xy[17]». Asigna el resultado a «palm». Llamadas de esta línea →
    # np.linalg.norm(xy[5] - xy[17]).
    palm=np.linalg.norm(xy[5]-xy[17])
    # Entra en esta rama si se cumple «not np.isfinite(palm) or palm <= 1».
    if not np.isfinite(palm) or palm<=1:
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «4, np.inf» y devuelve el
        # resultado.
        return np.full(4,np.inf)
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[np.linalg.norm(xy[4] - xy[i])
    # / palm for i i…» y devuelve el resultado.
    return np.asarray([np.linalg.norm(xy[4]-xy[i])/palm for i in (8,12,16,20)])


# command_gesture — Interpreta la postura de mando de la ruta de gestos clásica.
# Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
# Llamadas directas según la ruta que se tome → valid.all, pinch_ratios, range, min.
# Retornos explícitos → None o 'control_bimanual' o 'siguiente_modo'.
def command_gesture(sample):
    # Asigna a «(_, p, size, valid)» la referencia actual de «sample».
    _,p,size,valid=sample
    # Entra en esta rama si se cumple «not valid.all()».
    if not valid.all():
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Recorre «range(2)» usando «i» para producir «pinch_ratios(p[i], size)». Asigna el resultado a «(a, b)».
    a,b=(pinch_ratios(p[i],size) for i in range(2))
    # Entra en esta rama si se cumple «a[3] < 0.28 and b[3] < 0.28 and (min(a[:3]) > 0.35) and (min(b[:3]) >
    # 0.35)».
    if a[3]<.28 and b[3]<.28 and min(a[:3])>.35 and min(b[:3])>.35:
        # Entrega «'control_bimanual'» al código que llamó a la función.
        return "control_bimanual"
    # Entra en esta rama si se cumple «a[0] < 0.23 and b[0] < 0.23 and (min(a[1:3]) > 0.35) and (min(b[1:3]) >
    # 0.35)».
    if a[0]<.23 and b[0]<.23 and min(a[1:3])>.35 and min(b[1:3])>.35:
        # Entrega «'siguiente_modo'» al código que llamó a la función.
        return "siguiente_modo"
    # Termina esta llamada sin entregar un valor distinto de None.
    return None


# MouseProfile — Perfil anterior de ratón basado en la geometría de los dedos.
# Métodos definidos aquí → __init__, reset, update.
class MouseProfile:
    # MouseProfile.__init__ — Inicializa su seguimiento de pinzas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.reset.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Llama a «self.reset» sin pasar argumentos.
        self.reset()

    # MouseProfile.reset — Elimina referencias del movimiento previo.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.position, self.armed, self.pressed, self.scroll_y.
    # Al terminar normalmente devuelve None.
    def reset(self):
        # Deja «self.position» sin un valor activo (None).
        self.position=None
        # Asigna «False» a «self.armed».
        self.armed=False
        # Usa «[False, False]». Asigna el resultado a «self.pressed».
        self.pressed=[False,False]
        # Deja «self.scroll_y» sin un valor activo (None).
        self.scroll_y=None

    # MouseProfile.update — Calcula movimiento y pinzas con límites que evitan repetir el clic.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro settings → ajustes de la aplicación.
    # Parámetro screen → resolución del monitor en píxeles (ancho, alto).
    # Puede modificar self.scroll_y, self.position, self.armed.
    # Llamadas directas según la ruta que se tome → self.reset, pinch_ratios, min, float, abs, map,
    # settings.get, np.clip, calcular_area_mouse, np.asarray, area.mapear, int, round, range, sum,
    # closed.index, events.append.
    # Retornos explícitos → [] o [('scroll', -1 if delta > 0 else 1)] o events.
    def update(self,sample,settings,screen):
        # Asigna a «(_, p, size, valid)» la referencia actual de «sample».
        _,p,size,valid=sample
        # Entra en esta rama si se cumple «not valid[1]».
        if not valid[1]:
            # Llama a «self.reset» sin pasar argumentos. Entrega «[]» al código que llamó a la función.
            self.reset();return []
        # Llama a «pinch_ratios» con «points ← p[1], size». Asigna el resultado a «ratios».
        ratios=pinch_ratios(p[1],size)
        # Entra en esta rama si se cumple «ratios[3] < 0.3».
        if ratios[3]<.30:
            # Llama a «self.reset» sin pasar argumentos. Entrega «[]» al código que llamó a la función.
            self.reset();return []
        # Entra en esta rama si se cumple «ratios[0] < 0.25 and min(ratios[1:3]) > 0.35».
        if ratios[0]<.25 and min(ratios[1:3])>.35:
            # Interpreta el valor como número de punto flotante mediante «float» con «p[1, 8, 1]». Asigna el
            # resultado a «y».
            y=float(p[1,8,1])
            # Entra en esta rama si se cumple «self.scroll_y is None». Asigna a «self.scroll_y» la referencia
            # actual de «y».
            if self.scroll_y is None:self.scroll_y=y
            # Calcula la diferencia entre «y» y «self.scroll_y». Asigna el resultado a «delta».
            delta=y-self.scroll_y
            # Entra en esta rama si se cumple «abs(delta) > 0.035».
            if abs(delta)>.035:
                # Asigna a «self.scroll_y» la referencia actual de «y».
                self.scroll_y=y
                # Entrega «[('scroll', -1 if delta > 0 else 1)]» al código que llamó a la función.
                return [("scroll",-1 if delta>0 else 1)]
            # Entrega «[]» al código que llamó a la función.
            return []
        # Deja «self.scroll_y» sin un valor activo (None).
        self.scroll_y=None
        # Llama a «map» con «int, size». Asigna el resultado a «(w, h)». Asigna a «(sw, sh)» la referencia
        # actual de «screen».
        w,h=map(int,size);sw,sh=screen
        # Interpreta el valor como número de punto flotante mediante «float» con
        # «settings.get('mouse_sensitivity', 1)». Asigna el resultado a «sensitivity».
        sensitivity=float(settings.get("mouse_sensitivity",1))
        # Interpreta el valor como número de punto flotante mediante «float» con
        # «np.clip(settings.get('mouse_area', 0.6) / sen…». Asigna el resultado a «fraction».
        fraction=float(np.clip(settings.get("mouse_area",.6)/sensitivity,.25,1.0))
        # Llama a «calcular_area_mouse» con «ancho_frame ← w, alto_frame ← h, ancho_pantalla ← sw,
        # alto_pantalla ← sh, fraccion ← fraction». Asigna el resultado a «area».
        area=calcular_area_mouse(w,h,sw,sh,fraction)
        # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «area.mapear(float(p[1, 8,
        # 0]) * w, float(p[1,…, dtype=float». Asigna el resultado a «xy».
        xy=np.asarray(area.mapear(float(p[1,8,0])*w,float(p[1,8,1])*h,sw,sh),dtype=float)
        # Interpreta el valor como número de punto flotante mediante «float» con
        # «np.clip(settings.get('mouse_smoothing', 0.65)…». Asigna el resultado a «smoothing».
        smoothing=float(np.clip(settings.get("mouse_smoothing",.65),0,.95))
        # Elige «xy» si se cumple «self.position is None» y en otro caso usa «smoothing * self.position + (1 -
        # smoothing) * xy». Asigna el resultado a «self.position».
        self.position=xy if self.position is None else smoothing*self.position+(1-smoothing)*xy
        # Usa «[('move', int(round(self.position[0])), int(round(self.position[1])))]». Asigna el resultado a
        # «events».
        events=[("move",int(round(self.position[0])),int(round(self.position[1])))]
        # Entra en esta rama si se cumple «not self.armed».
        if not self.armed:
            # Entra en esta rama si se cumple «min(ratios[1:3]) > 0.4».
            if min(ratios[1:3])>.4:
                # Asigna «True» a «self.armed».
                self.armed=True
            # Entrega «events» al código que llamó a la función.
            return events
        # Mantener una pinza no repite. No emitir dos clics simultáneos.
        # Usa «[ratios[1] <= 0.3, ratios[2] <= 0.3]». Asigna el resultado a «closed».
        closed=[ratios[1]<=.30,ratios[2]<=.30]
        # Recorre «range(2)» y asigna cada elemento a «i».
        for i in range(2):
            # Entra en esta rama si se cumple «ratios[i + 1] > 0.4».
            if ratios[i+1]>.40:
                # Asigna «False» a «self.pressed[i]».
                self.pressed[i]=False
        # Entra en esta rama si se cumple «sum(closed) == 1».
        if sum(closed)==1:
            # Llama a «closed.index» con «True». Asigna el resultado a «i».
            i=closed.index(True)
            # Entra en esta rama si se cumple «not self.pressed[i]».
            if not self.pressed[i]:
                # Asigna «True» a «self.pressed[i]».
                self.pressed[i]=True
                # Agrega a «events» el valor «('click', 'left' if i == 0 else 'right')». Llamadas de esta
                # línea → events.append(('click', 'left' if i == 0 else 'right')).
                events.append(("click","left" if i==0 else "right"))
        # Entrega «events» al código que llamó a la función.
        return events


# MultimediaProfile — Perfil anterior de multimedia basado en apertura.
# Métodos definidos aquí → __init__, reset, update.
class MultimediaProfile:
    # MultimediaProfile.__init__ — Prepara la referencia de apertura.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.armed.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Asigna «False» a «self.armed».
        self.armed=False

    # MultimediaProfile.reset — Olvida la apertura anterior.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.armed.
    # Al terminar normalmente devuelve None.
    def reset(self):
        # Asigna «False» a «self.armed».
        self.armed=False

    # MultimediaProfile.update — Transforma el cambio de apertura en una orden multimedia.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro settings → ajustes de la aplicación.
    # Puede modificar self.armed.
    # Llamadas directas según la ruta que se tome → self.reset, pinch_ratios, min, enumerate, len, int,
    # settings.get.
    # Retornos explícitos → [] o [('media', ('volume_up', 'volume_down', 'play_pause')[closed[0]],
    # int(settings.get('vol…
    def update(self,sample,settings):
        # Asigna a «(_, p, size, valid)» la referencia actual de «sample».
        _,p,size,valid=sample
        # Entra en esta rama si se cumple «not valid[1]».
        if not valid[1]:
            # Llama a «self.reset» sin pasar argumentos. Entrega «[]» al código que llamó a la función.
            self.reset();return []
        # Llama a «pinch_ratios» con «points ← p[1], size». Asigna el resultado a «ratios».
        ratios=pinch_ratios(p[1],size)
        # Entra en esta rama si se cumple «min(ratios) > 0.4».
        if min(ratios)>.40:
            # Asigna «True» a «self.armed».
            self.armed=True
            # Entrega «[]» al código que llamó a la función.
            return []
        # Recorre «enumerate(ratios[:3])» usando «(i, r)» para producir «i» cuando se cumple «r < 0.26».
        # Asigna el resultado a «closed».
        closed=[i for i,r in enumerate(ratios[:3]) if r<.26]
        # Entra en esta rama si se cumple «not self.armed or len(closed) != 1 or ratios[3] < 0.3».
        if not self.armed or len(closed)!=1 or ratios[3]<.3:
            # Entrega «[]» al código que llamó a la función.
            return []
        # Asigna «False» a «self.armed».
        self.armed=False
        # Entrega «[('media', ('volume_up', 'volume_down', 'play_pause')[closed[0]], int(settings.get('vol…»
        # al código que llamó a la función.
        return [("media",("volume_up","volume_down","play_pause")[closed[0]],
                 # Continúa la expresión de MultimediaProfile.update con
                 # «int(settings.get("volume_step",5)))]».
                 int(settings.get("volume_step",5)))]


# finger_number — Cuenta dedos a partir de las articulaciones visibles.
# Parámetro points → coordenadas que se procesan.
# Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
# Llamadas directas según la ruta que se tome → max, float, np.linalg.norm, flags.append, sum, enumerate.
# Retornos explícitos → sum((1 << i for i, flag in enumerate(flags) if flag)).
def finger_number(points,size):
    # Documentación original de finger_number.
    """Número binario de cinco dedos. Geometría orientativa, no LSC numérica."""
    # Multiplica «points[:, :2]» y «size». Asigna el resultado a «xy».
    xy=points[:,:2]*size
    # Selecciona el máximo de «float(np.linalg.norm(xy[5] - xy[17])), 1.0». Asigna el resultado a «palm».
    palm=max(float(np.linalg.norm(xy[5]-xy[17])),1.)
    # Evalúa la comparación «np.linalg.norm(xy[4] - xy[5]) > 0.55 * palm». Asigna el resultado a «thumb».
    thumb=np.linalg.norm(xy[4]-xy[5])>.55*palm
    # Usa «[thumb]». Asigna el resultado a «flags».
    flags=[thumb]
    # Recorre «((5, 6, 8), (9, 10, 12), (13, 14, 16), (17, 18, 20))» y asigna cada elemento a «(base, pip,
    # tip)».
    for base,pip,tip in ((5,6,8),(9,10,12),(13,14,16),(17,18,20)):
        # Agrega a «flags» el valor «np.linalg.norm(xy[tip] - xy[0]) > np.linalg.n…». Llamadas de esta línea →
        # flags.append(np.linalg.norm(xy[tip] - xy[0]) > np.linalg.n…).
        flags.append(np.linalg.norm(xy[tip]-xy[0])>np.linalg.norm(xy[pip]-xy[0])+.12*palm)
    # Suma los elementos mediante «sum» con «(1 << i for i, flag in enumerate(flags) if fl…» y devuelve el
    # resultado.
    return sum((1<<i) for i,flag in enumerate(flags) if flag)


# LSCProfile — Integra las posturas y la trayectoria temporal de la mano que deletrea.
# Métodos definidos aquí → __init__, reset, update.
class LSCProfile:
    # LSCProfile.__init__ — Carga ambos candidatos y fija la separación temporal de las muestras.
    # Parámetro models → directorio de modelos para inferencia.
    # Parámetro interval_ms por defecto 240 → intervalo entre actualizaciones en milisegundos.
    # Puede modificar self.static, self.temporal, self.source, self.interval, self.samples, self.stable.
    # Llamadas directas según la ruta que se tome → Path, Candidate, json.loads, (models /
    # 'manifest.json').read_text, isinstance, manifest.get, deque, TemporalStabilizer, self.reset.
    # Al terminar normalmente devuelve None.
    def __init__(self,models,interval_ms=240):
        # Llama a «Path» con «models». Asigna el resultado a «models».
        models=Path(models)
        # Llama a «Candidate» con «path ← models / 'static_candidate.npz', expected_route ← 'static'». Asigna
        # el resultado a «self.static».
        self.static=Candidate(models/"static_candidate.npz","static")
        # Llama a «Candidate» con «path ← models / 'temporal_candidate.npz', expected_route ← 'temporal'».
        # Asigna el resultado a «self.temporal».
        self.temporal=Candidate(models/"temporal_candidate.npz","temporal")
        # Deja «self.source» sin un valor activo (None).
        self.source=None
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Interpreta el texto JSON mediante «json.loads» con «(models /
            # 'manifest.json').read_text(encoding…». Asigna el resultado a «manifest».
            manifest=json.loads((models/'manifest.json').read_text(encoding='utf-8'))
            # Entra en esta rama si se cumple «isinstance(manifest, dict) and
            # isinstance(manifest.get('source_run'), str)».
            if isinstance(manifest,dict) and isinstance(manifest.get('source_run'),str):
                # Lee de «manifest['source_run']» la selección «:80». Asigna el resultado a «self.source».
                self.source=manifest['source_run'][:80]
        # Atiende «(ValueError, OSError)» en esta rama.
        except (ValueError,OSError):
            # Deja esta rama sin acciones adicionales.
            pass  # La atribución es opcional para ejecutar pares de pesos locales.
        # Divide «interval_ms» por «1000.0». Asigna el resultado a «self.interval».
        self.interval=interval_ms/1000.
        # Llama a «deque» con «maxlen=6». Asigna el resultado a «self.samples».
        self.samples=deque(maxlen=6)
        # Llama a «TemporalStabilizer» sin pasar argumentos. Asigna el resultado a «self.stable».
        self.stable=TemporalStabilizer()
        # Llama a «self.reset» sin pasar argumentos.
        self.reset()

    # LSCProfile.reset — Vacía la secuencia y la predicción para empezar una seña nueva.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.due, self.raw, self.static_label, self.route, self.lost.
    # Llamadas directas según la ruta que se tome → self.samples.clear, self.stable.reset.
    # Al terminar normalmente devuelve None.
    def reset(self):
        # Llama a «self.samples.clear» sin pasar argumentos.
        self.samples.clear()
        # Llama a «self.stable.reset» sin pasar argumentos.
        self.stable.reset()
        # Deja «self.due» y «self.raw» y «self.static_label» y «self.route» sin un valor activo (None).
        self.due=self.raw=self.static_label=self.route=None
        # Deja «self.lost» sin un valor activo (None).
        self.lost=None

    # LSCProfile.update — Reúne seis muestras, obtiene las dos predicciones y exige movimiento sostenido para
    # elegir la dinámica.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.lost, self.static_label, self.due, self.raw, self.route.
    # Llamadas directas según la ruta que se tome → self.reset, sample[3].any, self.stable.missing,
    # self.samples.append, len, sequence_features, np.stack, zip, int, np.flatnonzero, sample[0][slot].copy,
    # self.static.predict, self.temporal.predict, motion_steps, steps.sum, np.count_nonzero,
    # self.stable.update.
    # Retornos explícitos → None o self.stable.label o self.stable.missing(now) o self.stable.update(temporal
    # if temporal_route else static, vectors, now).
    def update(self,sample,now):
        # Entra en esta rama si se cumple «self.due is not None and now - self.due > 1.5 * self.interval».
        if self.due is not None and now-self.due>1.5*self.interval:
            # Llama a «self.reset» sin pasar argumentos.
            self.reset()
        # Llama a «sample[3].any» sin pasar argumentos. Asigna el resultado a «seen».
        seen=sample[3].any()
        # Entra en esta rama si se cumple «not seen».
        if not seen:
            # Entra en esta rama si se cumple «self.lost is None». Asigna a «self.lost» la referencia actual
            # de «now».
            if self.lost is None:self.lost=now
            # Entra en esta rama si se cumple «now - self.lost >= self.stable.lost_seconds».
            if now-self.lost>=self.stable.lost_seconds:
                # Llama a «self.reset» sin pasar argumentos.
                self.reset()
                # Termina esta llamada sin entregar un valor distinto de None.
                return None
            # Deja «self.static_label» sin un valor activo (None).
            self.static_label=None
            # Llama a «self.stable.missing» con «now».
            self.stable.missing(now)
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Deja «self.lost» sin un valor activo (None).
            self.lost=None
        # Entra en esta rama si se cumple «self.due is not None and now < self.due».
        if self.due is not None and now<self.due:
            # Entrega «self.stable.label» al código que llamó a la función.
            return self.stable.label
        # Combina «now» y «self.interval». Asigna el resultado a «self.due».
        self.due=now+self.interval
        # Agrega a «self.samples» el valor «sample». Llamadas de esta línea → self.samples.append(sample).
        self.samples.append(sample)
        # Deja «vectors» sin un valor activo (None).
        vectors=None
        # Entra en esta rama si se cumple «len(self.samples) == 6 and seen».
        if len(self.samples)==6 and seen:
            # Llama a «sequence_features» con «*(np.stack(a) for a in zip(*self.samples))». Asigna el
            # resultado a «vectors».
            vectors=sequence_features(*(np.stack(a) for a in zip(*self.samples)))
        # Entra en esta rama si se cumple «vectors is None».
        if vectors is None:
            # Entra en esta rama si se cumple «seen».
            if seen:
                # Convierte el valor a entero mediante «int» con «np.flatnonzero(sample[3])[0]». Asigna el
                # resultado a «slot».
                slot=int(np.flatnonzero(sample[3])[0])
                # Obtiene una copia de los datos mediante «sample[0][slot].copy». Asigna el resultado a «x».
                x=sample[0][slot].copy()
                # Entra en esta rama si se cumple «slot == 1». Multiplica por «-1» y actualiza «x[::3]».
                if slot==1:x[::3]*=-1
                # Asigna a «self.static_label» la referencia actual de «self.static.predict(x).label».
                self.static_label=self.static.predict(x).label
            # Deja «self.raw» y «self.route» sin un valor activo (None).
            self.raw=self.route=None
            # Llama a «self.stable.missing» con «now» y devuelve el resultado.
            return self.stable.missing(now)
        # Ambos modelos reciben exactamente los vectores del módulo 16.
        # Llama a «self.static.predict» con «vectors.static». Asigna el resultado a «static».
        static=self.static.predict(vectors.static)
        # Llama a «self.temporal.predict» con «vectors.temporal». Asigna el resultado a «temporal».
        temporal=self.temporal.predict(vectors.temporal)
        # Asigna a «self.static_label» la referencia actual de «static.label».
        self.static_label=static.label
        # Asigna a «self.raw» la referencia actual de «temporal.label».
        self.raw=temporal.label
        # Llama a «motion_steps» con «vector ← vectors.temporal». Asigna el resultado a «steps».
        steps=motion_steps(vectors.temporal)
        # Un único salto al cambiar de letra no es una trayectoria. Exigir
        # movimiento en dos intervalos antes de fijar una seña dinámica.
        # Evalúa de izquierda a derecha «steps.sum() >= self.stable.motion_threshold and np.count_nonzero(…»
        # hasta el primer valor falso. Asigna el resultado a «trajectory».
        trajectory=(steps.sum()>=self.stable.motion_threshold and
                    # Completa la expresión con «np.count_nonzero(steps>=.8*self.stable.step_threshold)>=2)».
                    np.count_nonzero(steps>=.8*self.stable.step_threshold)>=2)
        # Evalúa de izquierda a derecha «temporal.label in DYNAMIC and trajectory or self.stable.latched»
        # hasta el primer valor verdadero. Asigna el resultado a «temporal_route».
        temporal_route=(temporal.label in DYNAMIC and trajectory) or self.stable.latched
        # Elige «'temporal'» si se cumple «temporal_route» y en otro caso usa «'static'». Asigna el resultado
        # a «self.route».
        self.route='temporal' if temporal_route else 'static'
        # Llama a «self.stable.update» con «temporal if temporal_route else static, vectors, now» y devuelve
        # el resultado.
        return self.stable.update(temporal if temporal_route else static,vectors,now)


# CADProfile — Interpreta una pinza como giro del visor.
# Métodos definidos aquí → __init__, reset, update.
class CADProfile:
    # CADProfile.__init__ — Prepara la referencia de giro.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.last.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Deja «self.last» sin un valor activo (None).
        self.last=None
    # CADProfile.reset — Descarta el punto de giro previo.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.last.
    # Al terminar normalmente devuelve None.
    def reset(self):
        # Deja «self.last» sin un valor activo (None).
        self.last=None
    # CADProfile.update — Devuelve el desplazamiento que se puede aplicar a la malla.
    # Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
    # Puede modificar self.last.
    # Llamadas directas según la ruta que se tome → pinch_ratios, self.reset, p[1, 8, :2].copy, max, abs,
    # float.
    # Retornos explícitos → [] o [('cad_rotate', float(dx) * 5, float(dy) * 5)].
    def update(self,sample):
        # Asigna a «(_, p, size, valid)» la referencia actual de «sample».
        _,p,size,valid=sample
        # Entra en esta rama si se cumple «not valid[1] or pinch_ratios(p[1], size)[0] > 0.3».
        if not valid[1] or pinch_ratios(p[1],size)[0]>.30:
            # Llama a «self.reset» sin pasar argumentos. Entrega «[]» al código que llamó a la función.
            self.reset();return []
        # Obtiene una copia de los datos mediante «p[1, 8, :2].copy». Asigna el resultado a «point».
        point=p[1,8,:2].copy()
        # Entra en esta rama si se cumple «self.last is None».
        if self.last is None:
            # Asigna a «self.last» la referencia actual de «point». Entrega «[]» al código que llamó a la
            # función.
            self.last=point;return []
        # Calcula la diferencia entre «point» y «self.last». Asigna el resultado a «(dx, dy)».
        dx,dy=point-self.last
        # Asigna a «self.last» la referencia actual de «point».
        self.last=point
        # Entra en esta rama si se cumple «max(abs(dx), abs(dy)) > 0.18».
        if max(abs(dx),abs(dy))>.18:
            # Entrega «[]» al código que llamó a la función.
            return []
        # Entrega «[('cad_rotate', float(dx) * 5, float(dy) * 5)]» al código que llamó a la función.
        return [("cad_rotate",float(dx)*5,float(dy)*5)]
