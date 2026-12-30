"""Inferencia de los candidatos LSC70 v1, sin dataset ni MediaPipe importado."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from application.lsc.temporal_features import transform_temporal, rff_design

HAND_SLOTS = ("Der", "Izq")
N_FRAMES = 6
STATIC_SIZE = 63
TEMPORAL_SIZE = 6 * (63 + 2) + 6


@dataclass(frozen=True)
# Reúne ambas descripciones de una seña y registra la mano y muestras utilizables.
class SequenceFeatures:
    static: np.ndarray
    temporal: np.ndarray
    hand: str
    valid_frames: int


# Valida seis imágenes y dos canales. Elige la mano con más muestras útiles y genera los
# vectores de 63 y 396 componentes.
def sequence_features(features, points, sizes, valid):
    """Replica el preprocesamiento del benchmark que produjo los NPZ actuales."""
    f = np.asarray(features, dtype=np.float32)
    p = np.asarray(points, dtype=np.float32)
    s = np.asarray(sizes, dtype=np.int32)
    v = np.asarray(valid, dtype=bool).copy()
    # Las cuatro matrices deben representar las mismas seis imágenes y dos manos. Un cambio en
    # el orden de sus ejes alteraría la interpretación del modelo.
    if (f.shape != (6, 2, 63) or p.shape != (6, 2, 21, 3)
            or s.shape != (6, 2) or v.shape != (6, 2)):
        raise ValueError("Se esperan seis fotogramas y dos slots de manos.")
    # Coordenadas no finitas dejan el canal fuera del cálculo antes de medir distancias.
    v &= np.isfinite(f).all(axis=-1) & np.isfinite(p).all(axis=(-1, -2))
    xy = p[..., :2] * s[:, None, None, :]
    palms = np.linalg.norm(xy[..., 5, :] - xy[..., 17, :], axis=-1)
    v &= np.isfinite(palms) & (palms > 0)
    # Se prioriza la mano presente más veces. Si empatan, el ancho mediano de palma decide cuál
    # usar.
    h = max(range(2), key=lambda h: (v[:, h].sum(), np.median(palms[v[:, h], h]) if v[:, h].any() else 0))
    mask = v[:, h]
    if mask.sum() < 4:
        return None
    values = f[mask, h].copy()
    wrist = xy[mask, h, 0, :].copy()
    if h == 1:
        values[:, 0::3] *= -1
        wrist[:, 0] *= -1
    motion = (wrist - wrist[0]) / np.median(palms[mask, h])
    frames = np.flatnonzero(mask)
    combined = np.column_stack((values, motion))
    interp = np.column_stack([np.interp(np.arange(6), frames, col) for col in combined.T])
    return SequenceFeatures(values.mean(axis=0), np.concatenate((interp.ravel(), mask.astype(float))),
                            HAND_SLOTS[h], int(mask.sum()))


@dataclass(frozen=True)
# Representa el resultado de clasificar un vector.
class Prediction:
    label: str
    alternatives: tuple
    margin: float


# Encapsula los parámetros de una ruta entrenada para predecir sin abrir el dataset.
class Candidate:
    """Carga candidatos compactos del benchmark y conserva su normalización."""
    # Lee los pesos y comprueba si corresponden a la ruta solicitada.
    def __init__(self, path, expected_route):
        self.path = Path(path)
        if expected_route not in ("static", "temporal"):
            raise ValueError("Ruta desconocida.")
        with np.load(self.path, allow_pickle=False) as d:
            schema = int(d["schema_version"])
            if schema not in (1,2) or (schema==2 and expected_route!="temporal") or str(d["route"]) != expected_route:
                raise ValueError(f"Modelo incompatible: {self.path}")
            self.schema = schema
            self.route = str(d["route"])
            self.model_type = str(d["model_type"])
            self.classes = d["classes"].astype(str)
            self.mean = d["mean"].astype(np.float32)
            self.std = d["std"].astype(np.float32)
            self.transform = str(d["transform"]) if schema==2 else "raw"
            self.params = {k: d[k] for k in ("weights", "centroids", "x_train", "y_train", "k", "projection", "phase") if k in d}
        self.input_size = STATIC_SIZE if expected_route == "static" else TEMPORAL_SIZE
        length = self.input_size if expected_route=="static" else len(transform_temporal(np.zeros(TEMPORAL_SIZE),self.transform))
        if (self.classes.ndim != 1 or len(self.classes) < 2 or len(set(self.classes)) != len(self.classes)
                or self.mean.shape != (length,) or self.std.shape != (length,)
                or not np.isfinite(self.mean).all() or not np.isfinite(self.std).all()
                or not (self.std > 0).all()):
            raise ValueError(f"Normalización o clases inválidas: {self.path}")
        n = len(self.classes)
        if self.model_type == "ridge":
            w = self.params["weights"]
            correct = w.shape == (length + 1, n) and np.isfinite(w).all()
        elif self.model_type == "rff_ridge":
            w,proj,phase=(self.params[key] for key in ("weights","projection","phase"))
            correct = (schema==2 and proj.ndim==2 and proj.shape[0]==length and phase.shape==(proj.shape[1],)
                       and w.shape==(length+proj.shape[1]+1,n) and np.isfinite(w).all()
                       and np.isfinite(proj).all() and np.isfinite(phase).all())
        elif self.model_type == "centroid":
            c = self.params["centroids"]
            correct = c.shape == (n, length) and np.isfinite(c).all()
        elif self.model_type == "knn":
            x, y, k = (self.params[key] for key in ("x_train", "y_train", "k"))
            correct = (x.ndim == 2 and x.shape[1] == length and y.shape == (len(x),)
                       and np.issubdtype(y.dtype, np.integer) and np.isfinite(x).all()
                       and (y >= 0).all() and (y < n).all() and 1 <= int(k) <= len(x))
        else:
            correct = False
        if not correct:
            raise ValueError(f"Parámetros de clasificador inválidos: {self.path}")

    # Aplica la transformación que usó el entrenamiento, calcula las puntuaciones del modelo y
    # selecciona la etiqueta.
    def predict(self, vector):
        x = np.asarray(vector)
        if x.shape != (self.input_size,) or not np.isfinite(x).all():
            raise ValueError("Vector inválido para el modelo.")
        if self.schema==2:
            x=transform_temporal(x,self.transform)
        z = ((x - self.mean) / self.std).astype(np.float32)
        if self.model_type in ("ridge","rff_ridge"):
            if self.model_type=="rff_ridge":
                z=rff_design(z,self.params["projection"],self.params["phase"])
            scores = np.append(z, 1.0) @ self.params["weights"]
        elif self.model_type == "centroid":
            c = self.params["centroids"]
            scores = -((c * c).sum(axis=1) + (z*z).sum() - 2 * c @ z)
        else:
            ref = self.params["x_train"]
            dist = (ref*ref).sum(axis=1) + (z*z).sum() - 2 * ref @ z
            k = int(self.params["k"])
            ix = np.argpartition(dist, k-1)[:k]
            scores = np.bincount(self.params["y_train"][ix], minlength=len(self.classes)).astype(float)
        order = np.argsort(-scores, kind="stable")
        return Prediction(str(self.classes[order[0]]), tuple(str(c) for c in self.classes[order[1:3]]),
                          float(scores[order[0]] - scores[order[1]]))
