"""Datos correctivos privados de seis cuadros, separados por ruta de entrenamiento."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import uuid
import numpy as np

from core.paths import DATASETS_DIR
from application.lsc.lsc70_inference import sequence_features, N_FRAMES
from training.importers.lsc70 import DYNAMIC_CLASSES, normalize_label, save_npz_atomic

CORRECTIONS = DATASETS_DIR / "processed" / "lsc70_corrections"
ALPHABET = tuple("abcdefghijklmnñopqrstuvwxyz")
ROUTES = ("static", "temporal")


# Filtra las etiquetas válidas para una ruta.
def labels_for(mode):
    if mode not in ROUTES:
        raise ValueError("Modo no válido.")
    return tuple(l for l in ALPHABET if mode == "temporal" or l not in DYNAMIC_CLASSES)


# Comprueba que la seña sea admisible en el modo elegido.
def validate_label(mode, label):
    label = normalize_label(label)
    if label not in labels_for(mode):
        raise ValueError("Letra no válida para este modo. H y otras dinámicas requieren temporal.")
    return label


# Guarda una corrección con su etiqueta, intervalo e identificador de sesión.
def save_correction(samples, mode, label, interval_ms, folder=CORRECTIONS, session="local"):
    """No guarda imágenes. Exige al menos cinco de seis cuadros de una mano."""
    label = validate_label(mode, label)
    if len(samples) != N_FRAMES or not 80 <= interval_ms <= 500:
        raise ValueError("Se requieren seis muestras y un intervalo válido.")
    features, points, sizes, valid = (np.stack(column) for column in zip(*samples))
    vectors = sequence_features(features, points, sizes, valid)
    if vectors is None or vectors.valid_frames < 5:
        raise ValueError("Captura incompleta: al menos 5 de 6 detecciones de la misma mano.")
    folder = Path(folder)
    path = folder / f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{uuid.uuid4().hex[:8]}.npz"
    save_npz_atomic(path, schema_version=np.asarray(1), label=np.asarray(label), route=np.asarray(mode),
                    session=np.asarray(session), interval_ms=np.asarray(interval_ms),
                    features=features, landmarks=points, image_sizes=sizes, valid_mask=valid)
    return path


# Valida y recupera los datos de una corrección.
def read_correction(path):
    """Valida un archivo de captura antes de contarlo o usarlo."""
    with np.load(path, allow_pickle=False) as d:
        if int(d["schema_version"]) != 1:
            raise ValueError("Versión no soportada.")
        mode = str(d["route"])
        label = validate_label(mode, str(d["label"]))
        vec = sequence_features(d["features"], d["landmarks"], d["image_sizes"], d["valid_mask"])
        if vec is None or vec.valid_frames < 5:
            raise ValueError("Detecciones insuficientes.")
    return mode, label, getattr(vec, mode)


# Reúne las correcciones disponibles para entrenar.
def load_corrections(folder=CORRECTIONS):
    """Solo lee archivos activos, nunca los que se han descartado."""
    rows = {mode: [] for mode in ROUTES}
    rejected = []
    for path in sorted(Path(folder).glob("*.npz")):
        try:
            mode, label, vec = read_correction(path)
            rows[mode].append((vec, label))
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            rejected.append({"file": path.name, "reason": str(exc)})
    return rows, rejected


# Agrupa el número de ejemplos por categoría.
def counts(folder=CORRECTIONS):
    rows, _ = load_corrections(folder)
    return Counter((mode, label) for mode, samples in rows.items() for _, label in samples)


# Localiza la corrección más reciente que coincide con modo y letra.
def latest_matching(folder, mode, label):
    """Busca la captura válida más reciente de esa letra y ruta, nunca las demás."""
    label = validate_label(mode, label)
    for path in sorted(Path(folder).glob("*.npz"), reverse=True):
        if not path.is_file() or path.is_symlink():
            continue
        try:
            route, captured_label, _ = read_correction(path)
            if route == mode and captured_label == label:
                return path
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            continue
    return None


# Retira la última muestra del conjunto activo sin perder la opción de recuperarla.
def discard_latest(mode, label, folder=CORRECTIONS):
    """Retira de entrenamiento sin borrar el archivo del disco."""
    folder = Path(folder)
    source = latest_matching(folder, mode, label)
    if source is None:
        return None
    trash = folder / "discarded"
    trash.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + "_" + uuid.uuid4().hex[:8]
    destination = trash / (stamp + "__" + source.name)
    if destination.exists():
        raise FileExistsError(destination)
    source.rename(destination)
    return destination


# Devuelve al conjunto activo una corrección descartada.
def restore_latest(mode, label, folder=CORRECTIONS):
    """Recupera la última muestra retirada de la letra/modo seleccionados."""
    folder = Path(folder)
    source = latest_matching(folder / "discarded", mode, label)
    if source is None:
        return None
    prefix, sep, filename = source.name.partition("__")
    if not sep or not filename or Path(filename).name != filename:
        raise ValueError("Nombre de muestra descartada no válido.")
    destination = folder / filename
    if destination.exists():
        raise FileExistsError(destination)
    source.rename(destination)
    return destination
