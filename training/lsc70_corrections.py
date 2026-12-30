# Documentación original de lsc70_corrections.py.
"""Datos correctivos privados de seis cuadros, separados por ruta de entrenamiento."""
# Importa Counter desde collections.
from collections import Counter
# Importa datetime desde datetime.
from datetime import datetime
# Importa Path desde pathlib.
from pathlib import Path
# Carga uuid para usarlo en este ámbito.
import uuid
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa DATASETS_DIR desde core.paths.
from core.paths import DATASETS_DIR
# Importa sequence_features, N_FRAMES desde application.lsc.lsc70_inference.
from application.lsc.lsc70_inference import sequence_features, N_FRAMES
# Importa DYNAMIC_CLASSES, normalize_label, save_npz_atomic desde training.importers.lsc70.
from training.importers.lsc70 import DYNAMIC_CLASSES, normalize_label, save_npz_atomic

# Forma la ruta «DATASETS_DIR / 'processed' / 'lsc70_corrections'». Asigna el resultado a «CORRECTIONS».
CORRECTIONS = DATASETS_DIR / "processed" / "lsc70_corrections"
# Construye una tupla a partir de «'abcdefghijklmnñopqrstuvwxyz'». Asigna el resultado a «ALPHABET».
ALPHABET = tuple("abcdefghijklmnñopqrstuvwxyz")
# Usa «('static', 'temporal')». Asigna el resultado a «ROUTES».
ROUTES = ("static", "temporal")


# labels_for — Filtra las etiquetas válidas para una ruta.
# Parámetro mode → modalidad de la seña, estática o temporal.
# Llamadas directas según la ruta que se tome → ValueError, tuple.
# Retornos explícitos → tuple((l for l in ALPHABET if mode == 'temporal' or l not in DYNAMIC_CLASSES)).
def labels_for(mode):
    # Entra en esta rama si se cumple «mode not in ROUTES».
    if mode not in ROUTES:
        # Interrumpe el flujo y comunica «ValueError('Modo no válido.')».
        raise ValueError("Modo no válido.")
    # Construye una tupla a partir de «(l for l in ALPHABET if mode == 'temporal' or…» y devuelve el
    # resultado.
    return tuple(l for l in ALPHABET if mode == "temporal" or l not in DYNAMIC_CLASSES)


# validate_label — Comprueba que la seña sea admisible en el modo elegido.
# Parámetro mode → modalidad de la seña, estática o temporal.
# Parámetro label → etiqueta asociada al elemento.
# Llamadas directas según la ruta que se tome → normalize_label, labels_for, ValueError.
# Retornos explícitos → label.
def validate_label(mode, label):
    # Llama a «normalize_label» con «value ← label». Asigna el resultado a «label».
    label = normalize_label(label)
    # Entra en esta rama si se cumple «label not in labels_for(mode)».
    if label not in labels_for(mode):
        # Interrumpe el flujo y comunica «ValueError('Letra no válida para este modo. H y otras dinámicas
        # requieren temporal.')».
        raise ValueError("Letra no válida para este modo. H y otras dinámicas requieren temporal.")
    # Entrega «label» al código que llamó a la función.
    return label


# save_correction — Guarda una corrección con su etiqueta, intervalo e identificador de sesión.
# Parámetro samples → muestras reunidas para el análisis.
# Parámetro mode → modalidad de la seña, estática o temporal.
# Parámetro label → etiqueta asociada al elemento.
# Parámetro interval_ms → intervalo entre actualizaciones en milisegundos.
# Parámetro folder por defecto CORRECTIONS → carpeta de trabajo.
# Parámetro session por defecto 'local' → sesión en curso.
# Llamadas directas según la ruta que se tome → validate_label, len, ValueError, np.stack, zip,
# sequence_features, Path, datetime.now().strftime, datetime.now, uuid.uuid4, save_npz_atomic, np.asarray.
# Retornos explícitos → path.
def save_correction(samples, mode, label, interval_ms, folder=CORRECTIONS, session="local"):
    # Documentación original de save_correction.
    """No guarda imágenes. Exige al menos cinco de seis cuadros de una mano."""
    # Llama a «validate_label» con «mode, label». Asigna el resultado a «label».
    label = validate_label(mode, label)
    # Entra en esta rama si se cumple «len(samples) != N_FRAMES or not 80 <= interval_ms <= 500».
    if len(samples) != N_FRAMES or not 80 <= interval_ms <= 500:
        # Interrumpe el flujo y comunica «ValueError('Se requieren seis muestras y un intervalo válido.')».
        raise ValueError("Se requieren seis muestras y un intervalo válido.")
    # Recorre «zip(*samples)» usando «column» para producir «np.stack(column)». Asigna el resultado a
    # «(features, points, sizes, valid)».
    features, points, sizes, valid = (np.stack(column) for column in zip(*samples))
    # Llama a «sequence_features» con «features, points, sizes, valid». Asigna el resultado a «vectors».
    vectors = sequence_features(features, points, sizes, valid)
    # Entra en esta rama si se cumple «vectors is None or vectors.valid_frames < 5».
    if vectors is None or vectors.valid_frames < 5:
        # Interrumpe el flujo y comunica «ValueError('Captura incompleta: al menos 5 de 6 detecciones de la
        # misma mano.')».
        raise ValueError("Captura incompleta: al menos 5 de 6 detecciones de la misma mano.")
    # Llama a «Path» con «folder». Asigna el resultado a «folder».
    folder = Path(folder)
    # Forma la ruta «folder / f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{uuid.uu…». Asigna el resultado
    # a «path». Llamadas de esta línea → uuid.uuid4().
    path = folder / f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}_{uuid.uuid4().hex[:8]}.npz"
    # Llama a «save_npz_atomic» con «path, schema_version=np.asarray(1), label=np.asarray(label),
    # route=np.asarray(mode), session=np.asarray(session), interval_ms=np.asarray(interval_ms),
    # features=features, landmarks=points, ima…».
    save_npz_atomic(path, schema_version=np.asarray(1), label=np.asarray(label), route=np.asarray(mode),
                    # Pasa el argumento interval_ms = «np.asarray(interval_ms)» a «save_npz_atomic».
                    session=np.asarray(session), interval_ms=np.asarray(interval_ms),
                    # Pasa el argumento valid_mask = «valid» a «save_npz_atomic».
                    features=features, landmarks=points, image_sizes=sizes, valid_mask=valid)
    # Entrega «path» al código que llamó a la función.
    return path


# read_correction — Valida y recupera los datos de una corrección.
# Parámetro path → ruta en el sistema de archivos.
# Llamadas directas según la ruta que se tome → np.load, int, ValueError, str, validate_label,
# sequence_features, getattr.
# Retornos explícitos → (mode, label, getattr(vec, mode)).
def read_correction(path):
    # Documentación original de read_correction.
    """Valida un archivo de captura antes de contarlo o usarlo."""
    # Usa «np.load(path, allow_pickle=False)» durante el bloque y ejecuta su salida incluso si hay un error.
    with np.load(path, allow_pickle=False) as d:
        # Entra en esta rama si se cumple «int(d['schema_version']) != 1».
        if int(d["schema_version"]) != 1:
            # Interrumpe el flujo y comunica «ValueError('Versión no soportada.')».
            raise ValueError("Versión no soportada.")
        # Obtiene la representación en texto mediante «str» con «d['route']». Asigna el resultado a «mode».
        mode = str(d["route"])
        # Llama a «validate_label» con «mode, label ← str(d['label'])». Asigna el resultado a «label».
        label = validate_label(mode, str(d["label"]))
        # Llama a «sequence_features» con «features ← d['features'], points ← d['landmarks'], sizes ←
        # d['image_sizes'], valid ← d['valid_mask']». Asigna el resultado a «vec».
        vec = sequence_features(d["features"], d["landmarks"], d["image_sizes"], d["valid_mask"])
        # Entra en esta rama si se cumple «vec is None or vec.valid_frames < 5».
        if vec is None or vec.valid_frames < 5:
            # Interrumpe el flujo y comunica «ValueError('Detecciones insuficientes.')».
            raise ValueError("Detecciones insuficientes.")
    # Entrega «(mode, label, getattr(vec, mode))» al código que llamó a la función.
    return mode, label, getattr(vec, mode)


# load_corrections — Reúne las correcciones disponibles para entrenar.
# Parámetro folder por defecto CORRECTIONS → carpeta de trabajo.
# Llamadas directas según la ruta que se tome → sorted, Path(folder).glob, Path, read_correction,
# rows[mode].append, rejected.append, str.
# Retornos explícitos → (rows, rejected).
def load_corrections(folder=CORRECTIONS):
    # Documentación original de load_corrections.
    """Solo lee archivos activos, nunca los que se han descartado."""
    # Recorre «ROUTES» usando «mode» para producir «mode → []». Asigna el resultado a «rows».
    rows = {mode: [] for mode in ROUTES}
    # Usa «[]». Asigna el resultado a «rejected».
    rejected = []
    # Recorre «sorted(Path(folder).glob('*.npz'))» y asigna cada elemento a «path».
    for path in sorted(Path(folder).glob("*.npz")):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «read_correction» con «path». Asigna el resultado a «(mode, label, vec)».
            mode, label, vec = read_correction(path)
            # Agrega a «rows[mode]» el valor «(vec, label)». Llamadas de esta línea → rows[mode].append((vec,
            # label)).
            rows[mode].append((vec, label))
        # Atiende «(OSError, ValueError, KeyError, TypeError, IndexError)» en esta rama.
        except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
            # Agrega a «rejected» el valor «{'file': path.name, 'reason': str(exc)}». Llamadas de esta línea →
            # rejected.append({'file': path.name, 'reason': str(exc)}).
            rejected.append({"file": path.name, "reason": str(exc)})
    # Entrega «(rows, rejected)» al código que llamó a la función.
    return rows, rejected


# counts — Agrupa el número de ejemplos por categoría.
# Parámetro folder por defecto CORRECTIONS → carpeta de trabajo.
# Llamadas directas según la ruta que se tome → load_corrections, Counter, rows.items.
# Retornos explícitos → Counter(((mode, label) for mode, samples in rows.items() for _, label in samples)).
def counts(folder=CORRECTIONS):
    # Llama a «load_corrections» con «folder». Asigna el resultado a «(rows, _)».
    rows, _ = load_corrections(folder)
    # Llama a «Counter» con «((mode, label) for mode, samples in rows.item…» y devuelve el resultado. Llamadas
    # de esta línea → rows.items().
    return Counter((mode, label) for mode, samples in rows.items() for _, label in samples)


# latest_matching — Localiza la corrección más reciente que coincide con modo y letra.
# Parámetro folder → carpeta de trabajo.
# Parámetro mode → modalidad de la seña, estática o temporal.
# Parámetro label → etiqueta asociada al elemento.
# Llamadas directas según la ruta que se tome → validate_label, sorted, Path(folder).glob, Path, path.is_file,
# path.is_symlink, read_correction.
# Retornos explícitos → path o None.
def latest_matching(folder, mode, label):
    # Documentación original de latest_matching.
    """Busca la captura válida más reciente de esa letra y ruta, nunca las demás."""
    # Llama a «validate_label» con «mode, label». Asigna el resultado a «label».
    label = validate_label(mode, label)
    # Recorre «sorted(Path(folder).glob('*.npz'), reverse=True)» y asigna cada elemento a «path».
    for path in sorted(Path(folder).glob("*.npz"), reverse=True):
        # Entra en esta rama si se cumple «not path.is_file() or path.is_symlink()».
        if not path.is_file() or path.is_symlink():
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «read_correction» con «path». Asigna el resultado a «(route, captured_label, _)».
            route, captured_label, _ = read_correction(path)
            # Entra en esta rama si se cumple «route == mode and captured_label == label».
            if route == mode and captured_label == label:
                # Entrega «path» al código que llamó a la función.
                return path
        # Atiende «(OSError, ValueError, KeyError, TypeError, IndexError)» en esta rama.
        except (OSError, ValueError, KeyError, TypeError, IndexError):
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
    # Termina esta llamada sin entregar un valor distinto de None.
    return None


# discard_latest — Retira la última muestra del conjunto activo sin perder la opción de recuperarla.
# Parámetro mode → modalidad de la seña, estática o temporal.
# Parámetro label → etiqueta asociada al elemento.
# Parámetro folder por defecto CORRECTIONS → carpeta de trabajo.
# Llamadas directas según la ruta que se tome → Path, latest_matching, trash.mkdir, datetime.now().strftime,
# datetime.now, uuid.uuid4, destination.exists, FileExistsError, source.rename.
# Retornos explícitos → None o destination.
def discard_latest(mode, label, folder=CORRECTIONS):
    # Documentación original de discard_latest.
    """Retira de entrenamiento sin borrar el archivo del disco."""
    # Llama a «Path» con «folder». Asigna el resultado a «folder».
    folder = Path(folder)
    # Llama a «latest_matching» con «folder, mode, label». Asigna el resultado a «source».
    source = latest_matching(folder, mode, label)
    # Entra en esta rama si se cumple «source is None».
    if source is None:
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Forma la ruta «folder / 'discarded'». Asigna el resultado a «trash».
    trash = folder / "discarded"
    # Crea el directorio que recibirá los archivos mediante «trash.mkdir» con «exist_ok=True».
    trash.mkdir(exist_ok=True)
    # Combina «datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '_'» y «uuid.uuid4().hex[:8]». Asigna el
    # resultado a «stamp».
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + "_" + uuid.uuid4().hex[:8]
    # Divide «trash» por «stamp + '__' + source.name». Asigna el resultado a «destination».
    destination = trash / (stamp + "__" + source.name)
    # Entra en esta rama si se cumple «destination.exists()».
    if destination.exists():
        # Interrumpe el flujo y comunica «FileExistsError(destination)».
        raise FileExistsError(destination)
    # Llama a «source.rename» con «destination».
    source.rename(destination)
    # Entrega «destination» al código que llamó a la función.
    return destination


# restore_latest — Devuelve al conjunto activo una corrección descartada.
# Parámetro mode → modalidad de la seña, estática o temporal.
# Parámetro label → etiqueta asociada al elemento.
# Parámetro folder por defecto CORRECTIONS → carpeta de trabajo.
# Llamadas directas según la ruta que se tome → Path, latest_matching, source.name.partition, ValueError,
# destination.exists, FileExistsError, source.rename.
# Retornos explícitos → None o destination.
def restore_latest(mode, label, folder=CORRECTIONS):
    # Documentación original de restore_latest.
    """Recupera la última muestra retirada de la letra/modo seleccionados."""
    # Llama a «Path» con «folder». Asigna el resultado a «folder».
    folder = Path(folder)
    # Llama a «latest_matching» con «folder ← folder / 'discarded', mode, label». Asigna el resultado a
    # «source».
    source = latest_matching(folder / "discarded", mode, label)
    # Entra en esta rama si se cumple «source is None».
    if source is None:
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Llama a «source.name.partition» con «'__'». Asigna el resultado a «(prefix, sep, filename)».
    prefix, sep, filename = source.name.partition("__")
    # Entra en esta rama si se cumple «not sep or not filename or Path(filename).name != filename».
    if not sep or not filename or Path(filename).name != filename:
        # Interrumpe el flujo y comunica «ValueError('Nombre de muestra descartada no válido.')».
        raise ValueError("Nombre de muestra descartada no válido.")
    # Forma la ruta «folder / filename». Asigna el resultado a «destination».
    destination = folder / filename
    # Entra en esta rama si se cumple «destination.exists()».
    if destination.exists():
        # Interrumpe el flujo y comunica «FileExistsError(destination)».
        raise FileExistsError(destination)
    # Llama a «source.rename» con «destination».
    source.rename(destination)
    # Entrega «destination» al código que llamó a la función.
    return destination
