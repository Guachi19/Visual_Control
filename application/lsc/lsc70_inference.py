# Documentación original de lsc70_inference.py.
"""Inferencia de los candidatos LSC70 v1, sin dataset ni MediaPipe importado."""
# Importa dataclass desde dataclasses.
from dataclasses import dataclass
# Importa Path desde pathlib.
from pathlib import Path
# Carga numpy como np para usarlo en este ámbito.
import numpy as np
# Importa transform_temporal, rff_design desde application.lsc.temporal_features.
from application.lsc.temporal_features import transform_temporal, rff_design

# Usa «('Der', 'Izq')». Asigna el resultado a «HAND_SLOTS».
HAND_SLOTS = ("Der", "Izq")
# Asigna «6» a «N_FRAMES».
N_FRAMES = 6
# Asigna «63» a «STATIC_SIZE».
STATIC_SIZE = 63
# Combina «6 * (63 + 2)» y «6». Asigna el resultado a «TEMPORAL_SIZE».
TEMPORAL_SIZE = 6 * (63 + 2) + 6


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# SequenceFeatures — Reúne ambas descripciones de una seña y registra la mano y muestras utilizables.
class SequenceFeatures:
    # Declara «static» de tipo «np.ndarray».
    static: np.ndarray
    # Declara «temporal» de tipo «np.ndarray».
    temporal: np.ndarray
    # Declara «hand» de tipo «str».
    hand: str
    # Declara «valid_frames» de tipo «int».
    valid_frames: int


# sequence_features — Valida seis imágenes y dos canales. Elige la mano con más muestras útiles y genera los
# vectores de 63 y 396 componentes.
# Parámetro features → rasgos extraídos de los fotogramas.
# Parámetro points → coordenadas que se procesan.
# Parámetro sizes → dimensiones de los fotogramas.
# Parámetro valid → máscara que distingue las manos detectadas.
# Llamadas directas según la ruta que se tome → np.asarray, np.asarray(valid, dtype=bool).copy, ValueError,
# np.isfinite(f).all, np.isfinite, np.isfinite(p).all, np.linalg.norm, max, range, mask.sum, f[mask, h].copy,
# xy[mask, h, 0, :].copy, np.median, np.flatnonzero, np.column_stack, np.interp, np.arange, SequenceFeatures,
# values.mean, np.concatenate, interp.ravel, mask.astype, int.
# Retornos explícitos → None o SequenceFeatures(values.mean(axis=0), np.concatenate((interp.ravel(),
# mask.astype(float…
def sequence_features(features, points, sizes, valid):
    # Documentación original de sequence_features.
    """Replica el preprocesamiento del benchmark que produjo los NPZ actuales."""
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «features, dtype=np.float32».
    # Asigna el resultado a «f».
    f = np.asarray(features, dtype=np.float32)
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «points, dtype=np.float32».
    # Asigna el resultado a «p».
    p = np.asarray(points, dtype=np.float32)
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «sizes, dtype=np.int32». Asigna
    # el resultado a «s».
    s = np.asarray(sizes, dtype=np.int32)
    # Obtiene una copia de los datos mediante «np.asarray(valid, dtype=bool).copy». Asigna el resultado a «v».
    v = np.asarray(valid, dtype=bool).copy()
    # Las cuatro matrices deben representar las mismas seis imágenes y dos manos. Un cambio en el orden de sus
    # ejes alteraría la interpretación del modelo.
    if (f.shape != (6, 2, 63) or p.shape != (6, 2, 21, 3)
            # Completa la expresión con «or s.shape != (6, 2) or v.shape != (6, 2)):».
            or s.shape != (6, 2) or v.shape != (6, 2)):
        # Interrumpe el flujo y comunica «ValueError('Se esperan seis fotogramas y dos slots de manos.')».
        raise ValueError("Se esperan seis fotogramas y dos slots de manos.")
    # Coordenadas no finitas dejan el canal fuera del cálculo antes de medir distancias.
    v &= np.isfinite(f).all(axis=-1) & np.isfinite(p).all(axis=(-1, -2))
    # Multiplica «p[..., :2]» y «s[:, None, None, :]». Asigna el resultado a «xy».
    xy = p[..., :2] * s[:, None, None, :]
    # Calcula la norma de «xy[..., 5, :] - xy[..., 17, :], axis=-1». Asigna el resultado a «palms». Llamadas
    # de esta línea → np.linalg.norm(xy[..., 5, :] - xy[..., 17, :], axis=-1).
    palms = np.linalg.norm(xy[..., 5, :] - xy[..., 17, :], axis=-1)
    # Aplica BitAnd con «np.isfinite(palms) & (palms > 0)» y actualiza «v».
    v &= np.isfinite(palms) & (palms > 0)
    # Se prioriza la mano presente más veces. Si empatan, el ancho mediano de palma decide cuál usar.
    h = max(range(2), key=lambda h: (v[:, h].sum(), np.median(palms[v[:, h], h]) if v[:, h].any() else 0))
    # Lee de «v» la selección «(:, h)». Asigna el resultado a «mask».
    mask = v[:, h]
    # Entra en esta rama si se cumple «mask.sum() < 4».
    if mask.sum() < 4:
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Obtiene una copia de los datos mediante «f[mask, h].copy». Asigna el resultado a «values».
    values = f[mask, h].copy()
    # Obtiene una copia de los datos mediante «xy[mask, h, 0, :].copy». Asigna el resultado a «wrist».
    wrist = xy[mask, h, 0, :].copy()
    # Entra en esta rama si se cumple «h == 1».
    if h == 1:
        # Multiplica por «-1» y actualiza «values[:, 0::3]».
        values[:, 0::3] *= -1
        # Multiplica por «-1» y actualiza «wrist[:, 0]».
        wrist[:, 0] *= -1
    # Divide «wrist - wrist[0]» por «np.median(palms[mask, h])». Asigna el resultado a «motion».
    motion = (wrist - wrist[0]) / np.median(palms[mask, h])
    # Llama a «np.flatnonzero» con «mask». Asigna el resultado a «frames».
    frames = np.flatnonzero(mask)
    # Llama a «np.column_stack» con «(values, motion)». Asigna el resultado a «combined».
    combined = np.column_stack((values, motion))
    # Llama a «np.column_stack» con «[np.interp(np.arange(6), frames, col) for col…». Asigna el resultado a
    # «interp».
    interp = np.column_stack([np.interp(np.arange(6), frames, col) for col in combined.T])
    # Llama a «SequenceFeatures» con «values.mean(axis=0), np.concatenate((interp.ravel(), mask.astype(f…,
    # HAND_SLOTS[h], int(mask.sum())» y devuelve el resultado.
    return SequenceFeatures(values.mean(axis=0), np.concatenate((interp.ravel(), mask.astype(float))),
                            # Pasa «int(mask.sum())» a «SequenceFeatures».
                            HAND_SLOTS[h], int(mask.sum()))


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# Prediction — Representa el resultado de clasificar un vector.
class Prediction:
    # Declara «label» de tipo «str».
    label: str
    # Declara «alternatives» de tipo «tuple».
    alternatives: tuple
    # Declara «margin» de tipo «float».
    margin: float


# Candidate — Encapsula los parámetros de una ruta entrenada para predecir sin abrir el dataset.
# Métodos definidos aquí → __init__, predict.
class Candidate:
    # Documentación original de Candidate.
    """Carga candidatos compactos del benchmark y conserva su normalización."""
    # Candidate.__init__ — Lee los pesos y comprueba si corresponden a la ruta solicitada.
    # Parámetro path → ruta en el sistema de archivos.
    # Parámetro expected_route → variante que debe indicar el modelo cargado.
    # Puede modificar self.path, self.schema, self.route, self.model_type, self.classes, self.mean, self.std,
    # self.transform, self.params, self.input_size.
    # Llamadas directas según la ruta que se tome → Path, ValueError, np.load, int, str, d['classes'].astype,
    # d['mean'].astype, d['std'].astype, len, transform_temporal, np.zeros, set, np.isfinite(self.mean).all,
    # np.isfinite, np.isfinite(self.std).all, (self.std > 0).all, np.isfinite(w).all, np.isfinite(proj).all,
    # np.isfinite(phase).all, np.isfinite(c).all, np.issubdtype, np.isfinite(x).all, (y >= 0).all, (y <
    # n).all.
    # Al terminar normalmente devuelve None.
    def __init__(self, path, expected_route):
        # Llama a «Path» con «path». Asigna el resultado a «self.path».
        self.path = Path(path)
        # Entra en esta rama si se cumple «expected_route not in ('static', 'temporal')».
        if expected_route not in ("static", "temporal"):
            # Interrumpe el flujo y comunica «ValueError('Ruta desconocida.')».
            raise ValueError("Ruta desconocida.")
        # Usa «np.load(self.path, allow_pickle=False)» durante el bloque y ejecuta su salida incluso si hay un
        # error.
        with np.load(self.path, allow_pickle=False) as d:
            # Convierte el valor a entero mediante «int» con «d['schema_version']». Asigna el resultado a
            # «schema».
            schema = int(d["schema_version"])
            # Entra en esta rama si se cumple «schema not in (1, 2) or (schema == 2 and expected_route !=
            # 'temporal') or str(d['route'…».
            if schema not in (1,2) or (schema==2 and expected_route!="temporal") or str(d["route"]) != expected_route:
                # Interrumpe el flujo y comunica «ValueError(f'Modelo incompatible: {self.path}')».
                raise ValueError(f"Modelo incompatible: {self.path}")
            # Asigna a «self.schema» la referencia actual de «schema».
            self.schema = schema
            # Obtiene la representación en texto mediante «str» con «d['route']». Asigna el resultado a
            # «self.route».
            self.route = str(d["route"])
            # Obtiene la representación en texto mediante «str» con «d['model_type']». Asigna el resultado a
            # «self.model_type».
            self.model_type = str(d["model_type"])
            # Convierte el tipo de los elementos del arreglo mediante «d['classes'].astype» con «str». Asigna
            # el resultado a «self.classes».
            self.classes = d["classes"].astype(str)
            # Convierte el tipo de los elementos del arreglo mediante «d['mean'].astype» con «np.float32».
            # Asigna el resultado a «self.mean».
            self.mean = d["mean"].astype(np.float32)
            # Convierte el tipo de los elementos del arreglo mediante «d['std'].astype» con «np.float32».
            # Asigna el resultado a «self.std».
            self.std = d["std"].astype(np.float32)
            # Elige «str(d['transform'])» si se cumple «schema == 2» y en otro caso usa «'raw'». Asigna el
            # resultado a «self.transform».
            self.transform = str(d["transform"]) if schema==2 else "raw"
            # Recorre «('weights', 'centroids', 'x_train', 'y_train', 'k', 'projection',…» usando «k» para
            # producir «k → d[k]» cuando se cumple «k in d». Asigna el resultado a «self.params».
            self.params = {k: d[k] for k in ("weights", "centroids", "x_train", "y_train", "k", "projection", "phase") if k in d}
        # Elige «STATIC_SIZE» si se cumple «expected_route == 'static'» y en otro caso usa «TEMPORAL_SIZE».
        # Asigna el resultado a «self.input_size».
        self.input_size = STATIC_SIZE if expected_route == "static" else TEMPORAL_SIZE
        # Elige «self.input_size» si se cumple «expected_route == 'static'» y en otro caso usa
        # «len(transform_temporal(np.zeros(TEMPORAL_SIZE), self.transform))». Asigna el resultado a «length».
        length = self.input_size if expected_route=="static" else len(transform_temporal(np.zeros(TEMPORAL_SIZE),self.transform))
        # Entra en esta rama si se cumple «self.classes.ndim != 1 or len(self.classes) < 2 or
        # len(set(self.classes)) != len(self.c…».
        if (self.classes.ndim != 1 or len(self.classes) < 2 or len(set(self.classes)) != len(self.classes)
                # Completa la expresión con «or self.mean.shape != (length,) or self.std.shape != (length,)».
                or self.mean.shape != (length,) or self.std.shape != (length,)
                # Continúa la expresión de Candidate.__init__ con «or not np.isfinite(self.mean).all() or not
                # np.isfinite(self.std).…». Llamadas de esta línea → np.isfinite(self.std).all().
                or not np.isfinite(self.mean).all() or not np.isfinite(self.std).all()
                # Continúa la expresión de Candidate.__init__ con «or not (self.std > 0).all()):».
                or not (self.std > 0).all()):
            # Interrumpe el flujo y comunica «ValueError(f'Normalización o clases inválidas: {self.path}')».
            raise ValueError(f"Normalización o clases inválidas: {self.path}")
        # Cuenta los elementos mediante «len» con «self.classes». Asigna el resultado a «n».
        n = len(self.classes)
        # Entra en esta rama si se cumple «self.model_type == 'ridge'».
        if self.model_type == "ridge":
            # Lee de «self.params» la selección «'weights'». Asigna el resultado a «w».
            w = self.params["weights"]
            # Evalúa de izquierda a derecha «w.shape == (length + 1, n) and np.isfinite(w).all()» hasta el
            # primer valor falso. Asigna el resultado a «correct».
            correct = w.shape == (length + 1, n) and np.isfinite(w).all()
        # Si las ramas anteriores fallaron, comprueba «self.model_type == 'rff_ridge'».
        elif self.model_type == "rff_ridge":
            # Recorre «('weights', 'projection', 'phase')» usando «key» para producir «self.params[key]».
            # Asigna el resultado a «(w, proj, phase)».
            w,proj,phase=(self.params[key] for key in ("weights","projection","phase"))
            # Evalúa de izquierda a derecha «schema == 2 and proj.ndim == 2 and (proj.shape[0] == length) and
            # …» hasta el primer valor falso. Asigna el resultado a «correct».
            correct = (schema==2 and proj.ndim==2 and proj.shape[0]==length and phase.shape==(proj.shape[1],)
                       # Completa la expresión con «and w.shape==(length+proj.shape[1]+1,n) and
                       # np.isfinite(w).all()».
                       and w.shape==(length+proj.shape[1]+1,n) and np.isfinite(w).all()
                       # Continúa la expresión de Candidate.__init__ con «and np.isfinite(proj).all() and
                       # np.isfinite(phase).all())».
                       and np.isfinite(proj).all() and np.isfinite(phase).all())
        # Si las ramas anteriores fallaron, comprueba «self.model_type == 'centroid'».
        elif self.model_type == "centroid":
            # Lee de «self.params» la selección «'centroids'». Asigna el resultado a «c».
            c = self.params["centroids"]
            # Evalúa de izquierda a derecha «c.shape == (n, length) and np.isfinite(c).all()» hasta el primer
            # valor falso. Asigna el resultado a «correct».
            correct = c.shape == (n, length) and np.isfinite(c).all()
        # Si las ramas anteriores fallaron, comprueba «self.model_type == 'knn'».
        elif self.model_type == "knn":
            # Recorre «('x_train', 'y_train', 'k')» usando «key» para producir «self.params[key]». Asigna el
            # resultado a «(x, y, k)».
            x, y, k = (self.params[key] for key in ("x_train", "y_train", "k"))
            # Evalúa de izquierda a derecha «x.ndim == 2 and x.shape[1] == length and (y.shape == (len(x),))
            # a…» hasta el primer valor falso. Asigna el resultado a «correct».
            correct = (x.ndim == 2 and x.shape[1] == length and y.shape == (len(x),)
                       # Continúa la expresión de Candidate.__init__ con «and np.issubdtype(y.dtype,
                       # np.integer) and np.isfinite(x).all()».
                       and np.issubdtype(y.dtype, np.integer) and np.isfinite(x).all()
                       # Completa la expresión con «and (y >= 0).all() and (y < n).all() and 1 <= int(k) <=
                       # len(x))».
                       and (y >= 0).all() and (y < n).all() and 1 <= int(k) <= len(x))
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna «False» a «correct».
            correct = False
        # Entra en esta rama si se cumple «not correct».
        if not correct:
            # Interrumpe el flujo y comunica «ValueError(f'Parámetros de clasificador inválidos:
            # {self.path}')».
            raise ValueError(f"Parámetros de clasificador inválidos: {self.path}")

    # Candidate.predict — Aplica la transformación que usó el entrenamiento, calcula las puntuaciones del
    # modelo y selecciona la etiqueta.
    # Parámetro vector → rasgos de una observación.
    # Llamadas directas según la ruta que se tome → np.asarray, np.isfinite(x).all, np.isfinite, ValueError,
    # transform_temporal, ((x - self.mean) / self.std).astype, rff_design, np.append, (c * c).sum, (z *
    # z).sum, (ref * ref).sum, int, np.argpartition, np.bincount(self.params['y_train'][ix],
    # minlength=len(self.classes)).astype, np.bincount, len, np.argsort, Prediction, str, tuple, float.
    # Retornos explícitos → Prediction(str(self.classes[order[0]]), tuple((str(c) for c in
    # self.classes[order[1:3]]…
    def predict(self, vector):
        # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «vector». Asigna el
        # resultado a «x».
        x = np.asarray(vector)
        # Entra en esta rama si se cumple «x.shape != (self.input_size,) or not np.isfinite(x).all()».
        if x.shape != (self.input_size,) or not np.isfinite(x).all():
            # Interrumpe el flujo y comunica «ValueError('Vector inválido para el modelo.')».
            raise ValueError("Vector inválido para el modelo.")
        # Entra en esta rama si se cumple «self.schema == 2».
        if self.schema==2:
            # Llama a «transform_temporal» con «x, kind ← self.transform». Asigna el resultado a «x».
            x=transform_temporal(x,self.transform)
        # Convierte el tipo de los elementos del arreglo mediante «((x - self.mean) / self.std).astype» con
        # «np.float32». Asigna el resultado a «z».
        z = ((x - self.mean) / self.std).astype(np.float32)
        # Entra en esta rama si se cumple «self.model_type in ('ridge', 'rff_ridge')».
        if self.model_type in ("ridge","rff_ridge"):
            # Entra en esta rama si se cumple «self.model_type == 'rff_ridge'».
            if self.model_type=="rff_ridge":
                # Llama a «rff_design» con «z, projection ← self.params['projection'], phase ←
                # self.params['phase']». Asigna el resultado a «z».
                z=rff_design(z,self.params["projection"],self.params["phase"])
            # Calcula el producto matricial de «np.append(z, 1.0)» por «self.params['weights']». Asigna el
            # resultado a «scores».
            scores = np.append(z, 1.0) @ self.params["weights"]
        # Si las ramas anteriores fallaron, comprueba «self.model_type == 'centroid'».
        elif self.model_type == "centroid":
            # Lee de «self.params» la selección «'centroids'». Asigna el resultado a «c».
            c = self.params["centroids"]
            # Usa «-((c * c).sum(axis=1) + (z * z).sum() - 2 * c @ z)». Asigna el resultado a «scores».
            scores = -((c * c).sum(axis=1) + (z*z).sum() - 2 * c @ z)
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Lee de «self.params» la selección «'x_train'». Asigna el resultado a «ref».
            ref = self.params["x_train"]
            # Calcula la diferencia entre «(ref * ref).sum(axis=1) + (z * z).sum()» y «2 * ref @ z». Asigna el
            # resultado a «dist».
            dist = (ref*ref).sum(axis=1) + (z*z).sum() - 2 * ref @ z
            # Convierte el valor a entero mediante «int» con «self.params['k']». Asigna el resultado a «k».
            k = int(self.params["k"])
            # Lee de «np.argpartition(dist, k - 1)» la selección «:k». Asigna el resultado a «ix».
            ix = np.argpartition(dist, k-1)[:k]
            # Convierte el tipo de los elementos del arreglo mediante «np.bincount(self.params['y_train'][ix],
            # minlength=len(self.classes)).astype» con «float». Asigna el resultado a «scores».
            scores = np.bincount(self.params["y_train"][ix], minlength=len(self.classes)).astype(float)
        # Llama a «np.argsort» con «-scores, kind='stable'». Asigna el resultado a «order».
        order = np.argsort(-scores, kind="stable")
        # Llama a «Prediction» con «str(self.classes[order[0]]), tuple((str(c) for c in
        # self.classes[order[1:3…, float(scores[order[0]] - scores[order[1]])» y devuelve el resultado.
        return Prediction(str(self.classes[order[0]]), tuple(str(c) for c in self.classes[order[1:3]]),
                          # Pasa «float(scores[order[0]] - scores[order[1]])» a «Prediction».
                          float(scores[order[0]] - scores[order[1]]))
