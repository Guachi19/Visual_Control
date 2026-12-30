# Documentación original de lsc70.py.
"""Importa LSC70AN sin mezclar participantes, fotogramas ni versiones recortadas."""

# Carga argparse para usarlo en este ámbito.
import argparse
# Carga json para usarlo en este ámbito.
import json
# Carga os para usarlo en este ámbito.
import os
# Carga re para usarlo en este ámbito.
import re
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unicodedata para usarlo en este ámbito.
import unicodedata
# Importa Counter, defaultdict desde collections.
from collections import Counter, defaultdict
# Importa dataclass desde dataclasses.
from dataclasses import dataclass
# Importa Path desde pathlib.
from pathlib import Path

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa DATASETS_DIR, MODELS_DIR, PROJECT_ROOT desde core.paths.
from core.paths import DATASETS_DIR, MODELS_DIR, PROJECT_ROOT

# Asigna «'LSC70AN'» a «SUBSET».
SUBSET = "LSC70AN"
# Asigna «6» a «FRAME_COUNT».
FRAME_COUNT = 6
# Construye un conjunto inmutable a partir de «'ghjñsz'». Asigna el resultado a «DYNAMIC_CLASSES». Llamadas de
# esta línea → frozenset('ghjñsz').
DYNAMIC_CLASSES = frozenset("ghjñsz")
# Usa «{'.jpg', '.jpeg', '.png'}». Asigna el resultado a «IMAGE_EXTENSIONS».
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
# Usa «('Der', 'Izq')». Asigna el resultado a «HAND_SLOTS».
HAND_SLOTS = ("Der", "Izq")
# Forma la ruta «DATASETS_DIR / 'processed' / 'lsc70_an.npz'». Asigna el resultado a «DEFAULT_OUTPUT».
DEFAULT_OUTPUT = DATASETS_DIR / "processed" / "lsc70_an.npz"
# Asigna «'10.17632/9ssyn8tff5.2'» a «DATASET_DOI».
DATASET_DOI = "10.17632/9ssyn8tff5.2"


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# Sequence — Describe los fotogramas que forman una seña de un participante.
class Sequence:
    # Declara «participant» de tipo «str».
    participant: str
    # Declara «label» de tipo «str».
    label: str
    # Declara «folder» de tipo «Path».
    folder: Path
    # Declara «frames» de tipo «tuple[Path, ...]».
    frames: tuple[Path, ...]
    # Declara «indices» de tipo «tuple[int, ...]».
    indices: tuple[int, ...]


# locate_subset — Localiza la parte del dataset que se quiere importar.
# Parámetro source por defecto None → carpeta donde se buscarán las secuencias.
# Llamadas directas según la ruta que se tome → Path(source).expanduser, Path, set, root.is_dir,
# root.name.casefold, SUBSET.casefold, matches.add, root.resolve, root.rglob, path.is_dir, path.name.casefold,
# path.resolve, FileNotFoundError, len, ValueError, '\n'.join, str, sorted, matches.pop.
# Retornos explícitos → matches.pop().
def locate_subset(source=None):
    # Documentación original de locate_subset.
    """Acepta LSC70, LSC70AN o una carpeta que contenga el dataset."""
    # Elige «[Path(source).expanduser()]» si se cumple «source is not None» y en otro caso usa «[DATASETS_DIR
    # / 'raw' / 'LSC70', DATASETS_DIR / 'LSC70', PROJECT_ROOT / 'training' / 'L…». Asigna el resultado a
    # «roots».
    roots = [Path(source).expanduser()] if source is not None else [
        # Continúa la expresión de locate_subset con «DATASETS_DIR / "raw" / "LSC70",».
        DATASETS_DIR / "raw" / "LSC70",
        # Continúa la expresión de locate_subset con «DATASETS_DIR / "LSC70",».
        DATASETS_DIR / "LSC70",
        # Continúa la expresión de locate_subset con «PROJECT_ROOT / "training" / "LSC70",».
        PROJECT_ROOT / "training" / "LSC70",
        # Continúa la expresión de locate_subset con «PROJECT_ROOT / "LSC70",».
        PROJECT_ROOT / "LSC70",
        # Continúa la expresión de locate_subset con «DATASETS_DIR / "raw",».
        DATASETS_DIR / "raw",
        # Continúa la expresión de locate_subset con «DATASETS_DIR,».
        DATASETS_DIR,
    # Termina la expresión abierta en las líneas anteriores.
    ]
    # Construye un conjunto sin elementos. Asigna el resultado a «matches». Llamadas de esta línea → set().
    matches = set()
    # Recorre «roots» y asigna cada elemento a «root».
    for root in roots:
        # Entra en esta rama si se cumple «not root.is_dir()».
        if not root.is_dir():
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Entra en esta rama si se cumple «root.name.casefold() == SUBSET.casefold()».
        if root.name.casefold() == SUBSET.casefold():
            # Agrega a «matches» el valor «root.resolve()». Llamadas de esta línea →
            # matches.add(root.resolve()).
            matches.add(root.resolve())
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Recorre «root.rglob('*')» y asigna cada elemento a «path».
        for path in root.rglob("*"):
            # Entra en esta rama si se cumple «path.is_dir() and path.name.casefold() == SUBSET.casefold()».
            if path.is_dir() and path.name.casefold() == SUBSET.casefold():
                # Agrega a «matches» el valor «path.resolve()». Llamadas de esta línea →
                # matches.add(path.resolve()).
                matches.add(path.resolve())
    # Entra en esta rama si se cumple «not matches».
    if not matches:
        # Interrumpe el flujo y comunica «FileNotFoundError('No encuentro LSC70AN. Coloca LSC70 en
        # training/datasets/raw/LSC70 o …».
        raise FileNotFoundError(
            # Pasa «'No encuentro LSC70AN. Coloca LSC70 en training/datasets/raw/LSC7…» a «FileNotFoundError».
            "No encuentro LSC70AN. Coloca LSC70 en training/datasets/raw/LSC70 "
            # Continúa la expresión de locate_subset con «"o indica --source \"RUTA_A_LSC70\"."».
            "o indica --source \"RUTA_A_LSC70\"."
        # Termina la expresión abierta en las líneas anteriores.
        )
    # Entra en esta rama si se cumple «len(matches) > 1».
    if len(matches) > 1:
        # Interrumpe el flujo y comunica «ValueError('Hay varias copias de LSC70AN; usa --source para
        # elegir:\n' + '\n'.join((str…».
        raise ValueError("Hay varias copias de LSC70AN; usa --source para elegir:\n"
                         # Continúa la expresión de locate_subset con «+ "\n".join(str(path) for path in
                         # sorted(matches)))». Llamadas de esta línea → '\n'.join((str(path) for path in
                         # sorted(matches))).
                         + "\n".join(str(path) for path in sorted(matches)))
    # Llama a «matches.pop» sin pasar argumentos y devuelve el resultado.
    return matches.pop()


# normalize_label — Unifica la escritura de las etiquetas.
# Parámetro value → valor que se desea aplicar.
# Llamadas directas según la ruta que se tome → unicodedata.normalize('NFC', value.strip()).casefold,
# unicodedata.normalize, value.strip.
# Retornos explícitos → unicodedata.normalize('NFC', value.strip()).casefold().
def normalize_label(value):
    # Normaliza la escritura para comparar sin distinguir mayúsculas mediante «unicodedata.normalize('NFC',
    # value.strip()).casefold» y devuelve el resultado.
    return unicodedata.normalize("NFC", value.strip()).casefold()


# compact — Simplifica el texto para comparar identificadores.
# Parámetro value → valor que se desea aplicar.
# Llamadas directas según la ruta que se tome → ''.join, normalize_label, c.isalnum.
# Retornos explícitos → ''.join((c for c in normalize_label(value) if c.isalnum())).
def compact(value):
    # Une los fragmentos de «(c for c in normalize_label(value) if c.isaln…» con el separador «''» y devuelve
    # el resultado. Llamadas de esta línea → ''.join((c for c in normalize_label(value) if c.isaln…),
    # c.isalnum().
    return "".join(c for c in normalize_label(value) if c.isalnum())


# parse_participant — Extrae el identificador de participante de la estructura del dataset.
# Parámetro value → valor que se desea aplicar.
# Llamadas directas según la ruta que se tome → re.fullmatch, int, match.group.
# Retornos explícitos → f'lsc70:per{int(match.group(1)):02d}' if match else None.
def parse_participant(value):
    # Llama a «re.fullmatch» con «'per[\\s_-]*0*(\\d+)', value, re.IGNORECASE». Asigna el resultado a «match».
    match = re.fullmatch(r"per[\s_-]*0*(\d+)", value, re.IGNORECASE)
    # Elige «f'lsc70:per{int(match.group(1)):02d}'» si se cumple «match» y en otro caso usa «None» y devuelve
    # el resultado.
    return f"lsc70:per{int(match.group(1)):02d}" if match else None


# parse_frame_index — Obtiene la posición temporal de una imagen dentro de la seña.
# Parámetro path → imagen cuyo nombre contiene el índice del fotograma.
# Parámetro participant_folder → carpeta del participante.
# Parámetro label_folder → carpeta de la seña.
# Llamadas directas según la ruta que se tome → compact, name.startswith, len, tail.isdecimal, int,
# re.fullmatch, match.group, re.search.
# Retornos explícitos → int(tail) o int(match.group(1)) o int(match.group(1)) if match else None.
def parse_frame_index(path, participant_folder, label_folder):
    # L80 · Documentación original de parse_frame_index.
    # L82 · Parte del texto de varias líneas iniciado en la línea 80.
    # L83 · Parte del texto de varias líneas iniciado en la línea 80.
    # L84 · Parte del texto de varias líneas iniciado en la línea 80.
    """Formato documentado: Per + número + etiqueta + índice del fotograma.

    Se aceptan separadores y nombres frame_1. El prefijo se elimina antes
    de leer el índice para distinguir, por ejemplo, la seña 2 y el frame 1.
    """
    # Llama a «compact» con «value ← path.stem». Asigna el resultado a «name».
    name = compact(path.stem)
    # Combina «compact(participant_folder)» y «compact(label_folder)». Asigna el resultado a «prefix».
    prefix = compact(participant_folder) + compact(label_folder)
    # Entra en esta rama si se cumple «name.startswith(prefix)».
    if name.startswith(prefix):
        # Lee de «name» la selección «len(prefix):». Asigna el resultado a «tail».
        tail = name[len(prefix):]
        # Entra en esta rama si se cumple «tail.isdecimal()».
        if tail.isdecimal():
            # Convierte el valor a entero mediante «int» con «tail» y devuelve el resultado.
            return int(tail)
    # Llama a «re.fullmatch» con «'(?:frame|img|image|foto)?[\\s_-]*(\\d+)', path.stem, re.IGNORECASE». Asigna
    # el resultado a «match».
    match = re.fullmatch(r"(?:frame|img|image|foto)?[\s_-]*(\d+)", path.stem, re.IGNORECASE)
    # Entra en esta rama si se cumple «match».
    if match:
        # Convierte el valor a entero mediante «int» con «match.group(1)» y devuelve el resultado.
        return int(match.group(1))
    # Aceptar nombres con numeración explícita al final, no números ambiguos.
    # Llama a «re.search» con «'(?:frame|foto|img|[_-])(\\d+)$', path.stem, re.IGNORECASE». Asigna el
    # resultado a «match».
    match = re.search(r"(?:frame|foto|img|[_-])(\d+)$", path.stem, re.IGNORECASE)
    # Elige «int(match.group(1))» si se cumple «match» y en otro caso usa «None» y devuelve el resultado.
    return int(match.group(1)) if match else None


# scan_sequences — Agrupa y ordena los fotogramas antes de detectar manos.
# Parámetro subset → subconjunto del conjunto de datos.
# Llamadas directas según la ruta que se tome → defaultdict, sorted, subset.rglob, path.is_file,
# path.suffix.lower, path.relative_to, parse_participant, enumerate, len, unrecognized.append, str,
# normalize_label, parse_frame_index, groups[participant, label, path.parent].append, groups.items,
# frames.sort, tuple, range, incomplete.append, folder.relative_to, list, sequences.append, Sequence, Counter,
# dict, by_label.items.
# Retornos explícitos → (sequences, summary).
def scan_sequences(subset):
    # Documentación original de scan_sequences.
    """Conserva solo secuencias completas de 6 índices consecutivos."""
    # Llama a «defaultdict» con «list». Asigna el resultado a «groups».
    groups = defaultdict(list)
    # Usa «[]». Asigna el resultado a «unrecognized».
    unrecognized = []
    # Asigna «0» a «image_count».
    image_count = 0
    # Recorre «sorted(subset.rglob('*'))» y asigna cada elemento a «path».
    for path in sorted(subset.rglob("*")):
        # Entra en esta rama si se cumple «not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS».
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Suma o incorpora «1» y actualiza «image_count».
        image_count += 1
        # Asigna a «parts» la referencia actual de «path.relative_to(subset).parts».
        parts = path.relative_to(subset).parts
        # Recorre «enumerate(parts[:-1])» usando «(i, part)» para producir «(i, parse_participant(part))»
        # cuando se cumple «parse_participant(part) is not None». Asigna el resultado a «participants».
        participants = [(i, parse_participant(part)) for i, part in enumerate(parts[:-1])
                        # Continúa la expresión de scan_sequences con «if parse_participant(part) is not
                        # None]».
                        if parse_participant(part) is not None]
        # Entra en esta rama si se cumple «len(participants) != 1».
        if len(participants) != 1:
            # Agrega a «unrecognized» el valor «str(path.relative_to(subset))». Llamadas de esta línea →
            # unrecognized.append(str(path.relative_to(subset))).
            unrecognized.append(str(path.relative_to(subset)))
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Lee de «participants» la selección «0». Asigna el resultado a «(pos, participant)».
        pos, participant = participants[0]
        # Entra en esta rama si se cumple «pos + 2 >= len(parts)».
        if pos + 2 >= len(parts):
            # Agrega a «unrecognized» el valor «str(path.relative_to(subset))». Llamadas de esta línea →
            # unrecognized.append(str(path.relative_to(subset))).
            unrecognized.append(str(path.relative_to(subset)))
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Llama a «normalize_label» con «value ← parts[pos + 1]». Asigna el resultado a «label».
        label = normalize_label(parts[pos + 1])
        # Llama a «parse_frame_index» con «path, participant_folder ← parts[pos], label_folder ← parts[pos +
        # 1]». Asigna el resultado a «index».
        index = parse_frame_index(path, parts[pos], parts[pos + 1])
        # Entra en esta rama si se cumple «not label or index is None».
        if not label or index is None:
            # Agrega a «unrecognized» el valor «str(path.relative_to(subset))». Llamadas de esta línea →
            # unrecognized.append(str(path.relative_to(subset))).
            unrecognized.append(str(path.relative_to(subset)))
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Agrega a «groups[participant, label, path.parent]» el valor «(index, path)». Llamadas de esta línea
        # → groups[participant, label, path.parent].append((index, path)).
        groups[(participant, label, path.parent)].append((index, path))

    # Usa «[]». Asigna el resultado a «sequences».
    sequences = []
    # Usa «[]». Asigna el resultado a «incomplete».
    incomplete = []
    # Recorre «sorted(groups.items())» y asigna cada elemento a «((participant, label, folder), frames)».
    for (participant, label, folder), frames in sorted(groups.items()):
        # Llama a «frames.sort» con «key=lambda item: item[0]».
        frames.sort(key=lambda item: item[0])
        # Construye una tupla a partir de «(index for index, _ in frames)». Asigna el resultado a «indices».
        indices = tuple(index for index, _ in frames)
        # Entra en esta rama si se cumple «indices not in (tuple(range(6)), tuple(range(1, 7)))».
        if indices not in (tuple(range(6)), tuple(range(1, 7))):
            # Agrega a «incomplete» el valor «{'folder': str(folder.relative_to(subset)), '…». Llamadas de
            # esta línea → incomplete.append({'folder': str(folder.relative_to(subset)), '…).
            incomplete.append({"folder": str(folder.relative_to(subset)),
                               # Guarda en la clave «'indices'» el valor «list(indices)».
                               "indices": list(indices)})
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Agrega a «sequences» el valor «Sequence(participant, label, folder, tuple((p…». Llamadas de esta
        # línea → sequences.append(Sequence(participant, label, folder, tuple((p…).
        sequences.append(Sequence(participant, label, folder,
                                  # Pasa «indices» a «Sequence».
                                  tuple(path for _, path in frames), indices))
    # Llama a «Counter» con «(seq.label for seq in sequences)». Asigna el resultado a «by_label».
    by_label = Counter(seq.label for seq in sequences)
    # Todas las muestras del mismo participante se asignan a una sola partición.
    # Genera una secuencia ordenada mediante «sorted» con «{seq.participant for seq in sequences}». Asigna el
    # resultado a «participants».
    participants = sorted({seq.participant for seq in sequences})
    # Agrupa 7 entradas en un diccionario. Asigna el resultado a «summary».
    summary = {
        # Guarda en la clave «'subset'» el valor «str(subset)».
        "subset": str(subset),
        # Guarda en la clave «'images_found'» el valor «image_count».
        "images_found": image_count,
        # Guarda en la clave «'complete_sequences'» el valor «len(sequences)».
        "complete_sequences": len(sequences),
        # Guarda en la clave «'participants'» el valor «len(participants)».
        "participants": len(participants),
        # Guarda en la clave «'labels'» el valor «dict(sorted(by_label.items()))».
        "labels": dict(sorted(by_label.items())),
        # Guarda en la clave «'incomplete_sequences'» el valor «incomplete».
        "incomplete_sequences": incomplete,
        # Guarda en la clave «'unrecognized_images'» el valor «unrecognized».
        "unrecognized_images": unrecognized,
    # Termina la expresión abierta en las líneas anteriores.
    }
    # Entrega «(sequences, summary)» al código que llamó a la función.
    return sequences, summary


# participant_splits — Separa por persona para que la validación no reutilice al mismo participante de
# entrenamiento.
# Parámetro sequences → secuencias agrupadas por participante y seña.
# Parámetro seed por defecto 42 → semilla que hace reproducible la separación.
# Llamadas directas según la ruta que se tome → sorted, len, np.random.default_rng, rng.shuffle, max, round,
# enumerate.
# Retornos explícitos → {participant: 'unassigned' for participant in participants} o {p: 'train' if i <
# n_train else 'validation' if i < n_train + n_eval else 'test' for i,…
def participant_splits(sequences, seed=42):
    # Genera una secuencia ordenada mediante «sorted» con «{seq.participant for seq in sequences}». Asigna el
    # resultado a «participants».
    participants = sorted({seq.participant for seq in sequences})
    # Entra en esta rama si se cumple «len(participants) < 3».
    if len(participants) < 3:
        # Entrega «{participant: 'unassigned' for participant in participants}» al código que llamó a la
        # función.
        return {participant: "unassigned" for participant in participants}
    # Llama a «np.random.default_rng» con «seed». Asigna el resultado a «rng».
    rng = np.random.default_rng(seed)
    # Llama a «rng.shuffle» con «participants».
    rng.shuffle(participants)
    # Cuenta los elementos mediante «len» con «participants». Asigna el resultado a «n».
    n = len(participants)
    # Selecciona el máximo de «1, round(n * 0.15)». Asigna el resultado a «n_eval».
    n_eval = max(1, round(n * 0.15))
    # Calcula la diferencia entre «n» y «2 * n_eval». Asigna el resultado a «n_train».
    n_train = n - 2 * n_eval
    # Entrega «{p: 'train' if i < n_train else 'validation' if i < n_train + n_eval else 'test' for i,…» al
    # código que llamó a la función.
    return {
        # Continúa la expresión de participant_splits con «p: "train" if i < n_train else "validation" if i <
        # n_train + n_ev…».
        p: "train" if i < n_train else "validation" if i < n_train + n_eval else "test"
        # Continúa la expresión de participant_splits con «for i, p in enumerate(participants)».
        for i, p in enumerate(participants)
    # Termina la expresión abierta en las líneas anteriores.
    }


# save_npz_atomic — Escribe primero una copia temporal para evitar dejar una secuencia a medias.
# Parámetro path → ruta en el sistema de archivos.
# Parámetro arrays → matrices que se escriben en el archivo.
# Llamadas directas según la ruta que se tome → path.parent.mkdir, tempfile.NamedTemporaryFile, Path,
# np.savez_compressed, os.replace, temp.exists, temp.unlink.
# Al terminar normalmente devuelve None.
def save_npz_atomic(path, **arrays):
    # Documentación original de save_npz_atomic.
    """No deja un archivo parcial si la extracción se interrumpe."""
    # Crea el directorio que recibirá los archivos mediante «path.parent.mkdir» con «parents=True,
    # exist_ok=True».
    path.parent.mkdir(parents=True, exist_ok=True)
    # Deja «temp» sin un valor activo (None).
    temp = None
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Usa «tempfile.NamedTemporaryFile(dir=path.parent, suffix='.npz', delete=False)» durante el bloque y
        # ejecuta su salida incluso si hay un error.
        with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".npz", delete=False) as stream:
            # Llama a «Path» con «stream.name». Asigna el resultado a «temp».
            temp = Path(stream.name)
            # Guarda las matrices comprimidas en un archivo NPZ mediante «np.savez_compressed» con «stream,
            # **arrays».
            np.savez_compressed(stream, **arrays)
        # Llama a «os.replace» con «temp, path».
        os.replace(temp, path)
    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
    finally:
        # Entra en esta rama si se cumple «temp is not None and temp.exists()».
        if temp is not None and temp.exists():
            # Llama a «temp.unlink» sin pasar argumentos.
            temp.unlink()


# extract — Procesa las imágenes y conserva puntos, validez y dimensiones de cada secuencia.
# Parámetro subset → subconjunto del conjunto de datos.
# Parámetro sequences → secuencias agrupadas por participante y seña.
# Parámetro summary → resumen de la importación.
# Parámetro output → destino de los resultados.
# Parámetro overwrite por defecto False → permite sustituir resultados existentes.
# Llamadas directas según la ruta que se tome → ValueError, output.exists, FileExistsError, model.is_file,
# FileNotFoundError, vision.HandLandmarkerOptions, python.BaseOptions, str, len, np.full, np.full_like,
# np.zeros, participant_splits, vision.HandLandmarker.create_from_options, enumerate, p.relative_to,
# image_paths.append, cv2.imdecode, np.fromfile, failures.append, cv2.cvtColor, cv2.flip, detector.detect,
# mp.Image, zip, obtener_lado_espejado, HAND_SLOTS.index, np.asarray, normalizar_landmarks,
# np.isfinite(raw).all, np.isfinite, np.isfinite(normalized).all, getattr, np.isfinite(world).all, valid[i,
# j].any, print, int, valid[:i + 1].any(axis=2).sum, valid[:i + 1].any, valid.any, RuntimeError,
# valid.any(axis=2).all, dict, sorted, splits.items, Counter, split.tolist, valid.any(axis=2).sum, full.sum,
# labels[full].tolist, list, save_npz_atomic, seq.folder.relative_to, output.with_suffix,
# report_path.write_text, json.dumps.
# Retornos explícitos → report.
def extract(subset, sequences, summary, output, overwrite=False):
    # Scan-only no necesita OpenCV ni MediaPipe. Aquí se usa el mismo
    # detector y normalización del modo LSC de Visual Control.
    # Carga cv2 para usarlo en este ámbito.
    import cv2
    # Carga mediapipe como mp para usarlo en este ámbito.
    import mediapipe as mp
    # Importa python desde mediapipe.tasks.
    from mediapipe.tasks import python
    # Importa vision desde mediapipe.tasks.python.
    from mediapipe.tasks.python import vision
    # Importa normalizar_landmarks desde application.lsc.lsc_clasificador.
    from application.lsc.lsc_clasificador import normalizar_landmarks
    # Importa obtener_lado_espejado desde core.detector_comun.
    from core.detector_comun import obtener_lado_espejado

    # Entra en esta rama si se cumple «not sequences».
    if not sequences:
        # Interrumpe el flujo y comunica «ValueError('No hay secuencias completas para procesar. Ejecuta
        # --scan-only.')».
        raise ValueError("No hay secuencias completas para procesar. Ejecuta --scan-only.")
    # Entra en esta rama si se cumple «output.exists() and (not overwrite)».
    if output.exists() and not overwrite:
        # Interrumpe el flujo y comunica «FileExistsError(f'Ya existe {output}. Usa --overwrite para
        # reemplazarlo.')».
        raise FileExistsError(f"Ya existe {output}. Usa --overwrite para reemplazarlo.")
    # Forma la ruta «MODELS_DIR / 'hand_landmarker.task'». Asigna el resultado a «model».
    model = MODELS_DIR / "hand_landmarker.task"
    # Entra en esta rama si se cumple «not model.is_file()».
    if not model.is_file():
        # Interrumpe el flujo y comunica «FileNotFoundError(model)».
        raise FileNotFoundError(model)
    # Llama a «vision.HandLandmarkerOptions» con «base_options=python.BaseOptions(model_asset_path=str(mod…,
    # running_mode=vision.RunningMode.IMAGE, num_hands=2». Asigna el resultado a «options».
    options = vision.HandLandmarkerOptions(
        # Pasa el argumento base_options = «python.BaseOptions(model_asset_path=str(model))» a
        # «vision.HandLandmarkerOptions».
        base_options=python.BaseOptions(model_asset_path=str(model)),
        # Pasa el argumento running_mode = «vision.RunningMode.IMAGE» a «vision.HandLandmarkerOptions».
        running_mode=vision.RunningMode.IMAGE,
        # Pasa el argumento num_hands = «2» a «vision.HandLandmarkerOptions».
        num_hands=2,
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Cuenta los elementos mediante «len» con «sequences». Asigna el resultado a «n».
    n = len(sequences)
    # Usa «(n, FRAME_COUNT, len(HAND_SLOTS))». Asigna el resultado a «shape».
    shape = (n, FRAME_COUNT, len(HAND_SLOTS))
    # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «shape + (21, 3), np.nan,
    # dtype=np.float32». Asigna el resultado a «landmarks».
    landmarks = np.full(shape + (21, 3), np.nan, dtype=np.float32)
    # Llama a «np.full_like» con «landmarks, np.nan». Asigna el resultado a «world_landmarks».
    world_landmarks = np.full_like(landmarks, np.nan)
    # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «shape + (63,), np.nan,
    # dtype=np.float32». Asigna el resultado a «features».
    features = np.full(shape + (63,), np.nan, dtype=np.float32)
    # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «shape, np.nan,
    # dtype=np.float32». Asigna el resultado a «scores».
    scores = np.full(shape, np.nan, dtype=np.float32)
    # Prepara una matriz inicializada en cero mediante «np.zeros» con «shape, dtype=bool». Asigna el resultado
    # a «valid».
    valid = np.zeros(shape, dtype=bool)
    # Prepara una matriz inicializada en cero mediante «np.zeros» con «(n, FRAME_COUNT, 2), dtype=np.int32».
    # Asigna el resultado a «image_sizes».
    image_sizes = np.zeros((n, FRAME_COUNT, 2), dtype=np.int32)
    # Usa «[]». Asigna el resultado a «image_paths».
    image_paths = []
    # Usa «[]». Asigna el resultado a «failures».
    failures = []
    # Llama a «participant_splits» con «sequences». Asigna el resultado a «splits».
    splits = participant_splits(sequences)

    # Usa «vision.HandLandmarker.create_from_options(options)» durante el bloque y ejecuta su salida incluso
    # si hay un error.
    with vision.HandLandmarker.create_from_options(options) as detector:
        # Recorre «enumerate(sequences)» y asigna cada elemento a «(i, seq)».
        for i, seq in enumerate(sequences):
            # Recorre «seq.frames» usando «p» para producir «str(p.relative_to(subset))». Asigna el resultado
            # a «rel_paths».
            rel_paths = [str(p.relative_to(subset)) for p in seq.frames]
            # Agrega a «image_paths» el valor «rel_paths». Llamadas de esta línea →
            # image_paths.append(rel_paths).
            image_paths.append(rel_paths)
            # Recorre «enumerate(seq.frames)» y asigna cada elemento a «(j, path)».
            for j, path in enumerate(seq.frames):
                # imdecode + fromfile admite rutas Unicode (por ejemplo Ñ) en Windows.
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Reconstruye la imagen desde los bytes comprimidos mediante «cv2.imdecode» con
                    # «np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR». Asigna el resultado a «bgr».
                    bgr = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
                # Atiende «(OSError, cv2.error)» en esta rama.
                except (OSError, cv2.error):
                    # Deja «bgr» sin un valor activo (None).
                    bgr = None
                # Entra en esta rama si se cumple «bgr is None».
                if bgr is None:
                    # Agrega a «failures» el valor «{'image': rel_paths[j], 'reason': 'unreadable…». Llamadas
                    # de esta línea → failures.append({'image': rel_paths[j], 'reason': 'unreadable…).
                    failures.append({"image": rel_paths[j], "reason": "unreadable"})
                    # Omite el resto de esta vuelta y pasa a la siguiente.
                    continue
                # Lee de «bgr.shape» la selección «:2». Asigna el resultado a «(height, width)».
                height, width = bgr.shape[:2]
                # Usa «(width, height)». Asigna el resultado a «image_sizes[i, j]».
                image_sizes[i, j] = (width, height)
                # Coincide con el pipeline de la cámara existente.
                # Convierte los canales de color al formato de destino mediante «cv2.cvtColor» con
                # «cv2.flip(bgr, 1), cv2.COLOR_BGR2RGB». Asigna el resultado a «rgb».
                rgb = cv2.cvtColor(cv2.flip(bgr, 1), cv2.COLOR_BGR2RGB)
                # Llama a «detector.detect» con «mp.Image(image_format=mp.ImageFormat.SRGB, da…». Asigna el
                # resultado a «result».
                result = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
                # Recorre «enumerate(zip(result.hand_landmarks, result.handedness))» y asigna cada elemento a
                # «(k, (points, categories))».
                for k, (points, categories) in enumerate(zip(result.hand_landmarks,
                                                             # Pasa «result.handedness» a «zip».
                                                             result.handedness)):
                    # Entra en esta rama si se cumple «not categories or len(points) != 21».
                    if not categories or len(points) != 21:
                        # Omite el resto de esta vuelta y pasa a la siguiente.
                        continue
                    # Lee de «categories» la selección «0». Asigna el resultado a «category».
                    category = categories[0]
                    # Llama a «obtener_lado_espejado» con «nombre_categoria ← category.category_name». Asigna
                    # el resultado a «side».
                    side = obtener_lado_espejado(category.category_name)
                    # Entra en esta rama si se cumple «side not in HAND_SLOTS».
                    if side not in HAND_SLOTS:
                        # Omite el resto de esta vuelta y pasa a la siguiente.
                        continue
                    # Llama a «HAND_SLOTS.index» con «side». Asigna el resultado a «h».
                    h = HAND_SLOTS.index(side)
                    # Entra en esta rama si se cumple «valid[i, j, h] and category.score <= scores[i, j, h]».
                    if valid[i, j, h] and category.score <= scores[i, j, h]:
                        # Omite el resto de esta vuelta y pasa a la siguiente.
                        continue
                    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[(p.x, p.y,
                    # p.z) for p in points], dtype=np.float32». Asigna el resultado a «raw».
                    raw = np.asarray([(p.x, p.y, p.z) for p in points], dtype=np.float32)
                    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                    try:
                        # Llama a «normalizar_landmarks» con «puntos_mano ← points, ancho ← width, alto ←
                        # height». Asigna el resultado a «normalized».
                        normalized = normalizar_landmarks(points, width, height)
                    # Atiende «ValueError» en esta rama.
                    except ValueError:
                        # Omite el resto de esta vuelta y pasa a la siguiente.
                        continue
                    # Entra en esta rama si se cumple «not np.isfinite(raw).all() or not
                    # np.isfinite(normalized).all()».
                    if not np.isfinite(raw).all() or not np.isfinite(normalized).all():
                        # Omite el resto de esta vuelta y pasa a la siguiente.
                        continue
                    # Asigna a «landmarks[i, j, h]» la referencia actual de «raw».
                    landmarks[i, j, h] = raw
                    # Asigna a «world_landmarks[i, j, h]» la referencia actual de «np.nan».
                    world_landmarks[i, j, h] = np.nan
                    # Lee un atributo por su nombre mediante «getattr» con «result, 'hand_world_landmarks',
                    # ()». Asigna el resultado a «worlds».
                    worlds = getattr(result, "hand_world_landmarks", ())
                    # Entra en esta rama si se cumple «k < len(worlds) and len(worlds[k]) == 21».
                    if k < len(worlds) and len(worlds[k]) == 21:
                        # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[(p.x, p.y,
                        # p.z) for p in worlds[k]], dtype=np.float32». Asigna el resultado a «world».
                        world = np.asarray([(p.x, p.y, p.z) for p in worlds[k]], dtype=np.float32)
                        # Entra en esta rama si se cumple «np.isfinite(world).all()».
                        if np.isfinite(world).all():
                            # Asigna a «world_landmarks[i, j, h]» la referencia actual de «world».
                            world_landmarks[i, j, h] = world
                    # Asigna a «features[i, j, h]» la referencia actual de «normalized».
                    features[i, j, h] = normalized
                    # Asigna a «scores[i, j, h]» la referencia actual de «category.score».
                    scores[i, j, h] = category.score
                    # Asigna «True» a «valid[i, j, h]».
                    valid[i, j, h] = True
                # Entra en esta rama si se cumple «not valid[i, j].any()».
                if not valid[i, j].any():
                    # Agrega a «failures» el valor «{'image': rel_paths[j], 'reason': 'no_hand'}». Llamadas de
                    # esta línea → failures.append({'image': rel_paths[j], 'reason': 'no_hand'}).
                    failures.append({"image": rel_paths[j], "reason": "no_hand"})
            # Entra en esta rama si se cumple «(i + 1) % 25 == 0 or i + 1 == n».
            if (i + 1) % 25 == 0 or i + 1 == n:
                # Escribe en la salida «f'Procesadas {i + 1}/{n} secuencias; {int(val…, flush=True». Llamadas
                # de esta línea → print(f'Procesadas {i + 1}/{n} secuencias; {int(val…, flush=True).
                print(f"Procesadas {i+1}/{n} secuencias; "
                      # Completa la expresión con «f"{int(valid[:i+1].any(axis=2).sum())}/{(i+1)*FRAME_COUNT}
                      # imágen…». Llamadas de esta línea → valid[:i + 1].any(axis=2).sum(), valid[:i +
                      # 1].any(axis=2).
                      f"{int(valid[:i+1].any(axis=2).sum())}/{(i+1)*FRAME_COUNT} imágenes con mano.",
                      # Pasa el argumento flush = «True» a «print».
                      flush=True)

    # Entra en esta rama si se cumple «not valid.any()».
    if not valid.any():
        # Interrumpe el flujo y comunica «RuntimeError('No se detectó ninguna mano; revisa modelo y dataset
        # antes de guardar.')».
        raise RuntimeError("No se detectó ninguna mano; revisa modelo y dataset antes de guardar.")
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[seq.label for seq in
    # sequences]». Asigna el resultado a «labels».
    labels = np.asarray([seq.label for seq in sequences])
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[seq.participant for seq in
    # sequences]». Asigna el resultado a «participants».
    participants = np.asarray([seq.participant for seq in sequences])
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[splits[seq.participant] for
    # seq in sequences]». Asigna el resultado a «split».
    split = np.asarray([splits[seq.participant] for seq in sequences])
    # Llama a «valid.any(axis=2).all» con «axis=1». Asigna el resultado a «full».
    full = valid.any(axis=2).all(axis=1)
    # Agrupa 13 entradas en un diccionario. Asigna el resultado a «report».
    report = {
        # Continúa la expresión de extract con «**summary,».
        **summary,
        # Guarda en la clave «'dataset_doi'» el valor «DATASET_DOI».
        "dataset_doi": DATASET_DOI,
        # Guarda en la clave «'partition_seed'» el valor «42».
        "partition_seed": 42,
        # Guarda en la clave «'split_participants'» el valor «dict(sorted(splits.items()))».
        "split_participants": dict(sorted(splits.items())),
        # Guarda en la clave «'split_sequences'» el valor «dict(Counter(split.tolist()))».
        "split_sequences": dict(Counter(split.tolist())),
        # Guarda en la clave «'frames_with_hand'» el valor «int(valid.any(axis=2).sum())».
        "frames_with_hand": int(valid.any(axis=2).sum()),
        # Guarda en la clave «'frames_total'» el valor «n * FRAME_COUNT».
        "frames_total": n * FRAME_COUNT,
        # Guarda en la clave «'complete_detected_sequences'» el valor «int(full.sum())».
        "complete_detected_sequences": int(full.sum()),
        # Guarda en la clave «'fully_detected_by_label'» el valor «dict(Counter(labels[full].tolist()))».
        "fully_detected_by_label": dict(Counter(labels[full].tolist())),
        # Guarda en la clave «'failures'» el valor «failures».
        "failures": failures,
        # Guarda en la clave «'hands_order'» el valor «list(HAND_SLOTS)».
        "hands_order": list(HAND_SLOTS),
        # Guarda en la clave «'mirrored_images'» el valor «True».
        "mirrored_images": True,
        # Guarda en la clave «'note'» el valor «'NaN indica ausencia de un landmark. No imputar ni mezclar
        # partic…».
        "note": "NaN indica ausencia de un landmark. No imputar ni mezclar particiones sin validar.",
    # Termina la expresión abierta en las líneas anteriores.
    }
    # Llama a «save_npz_atomic» con «path ← output, labels=labels, participants=participants, split=split,
    # sequence_ids=np.asarray([str(seq.folder.relative_to(subs…, frame_indices=np.asarray([seq.indices for seq
    # in sequence…, im…».
    save_npz_atomic(
        # Pasa el argumento split = «split» a «save_npz_atomic».
        output, labels=labels, participants=participants, split=split,
        # Pasa el argumento sequence_ids = «np.asarray([str(seq.folder.relative_to(subset)) for seq in
        # sequen…» a «save_npz_atomic».
        sequence_ids=np.asarray([str(seq.folder.relative_to(subset)) for seq in sequences]),
        # Pasa el argumento frame_indices = «np.asarray([seq.indices for seq in sequences], dtype=np.int16)» a
        # «save_npz_atomic».
        frame_indices=np.asarray([seq.indices for seq in sequences], dtype=np.int16),
        # Pasa el argumento image_sizes = «image_sizes» a «save_npz_atomic». Llamadas de esta línea →
        # np.asarray(image_paths).
        image_paths=np.asarray(image_paths), image_sizes=image_sizes,
        # Pasa el argumento world_landmarks = «world_landmarks» a «save_npz_atomic».
        landmarks=landmarks, world_landmarks=world_landmarks,
        # Pasa el argumento valid_mask = «valid» a «save_npz_atomic».
        features=features, confidence=scores, valid_mask=valid,
        # Pasa el argumento hand_slots = «np.asarray(HAND_SLOTS)» a «save_npz_atomic».
        hand_slots=np.asarray(HAND_SLOTS),
        # Pasa el argumento dynamic_alphabet = «np.asarray([label in DYNAMIC_CLASSES for label in labels])» a
        # «save_npz_atomic».
        dynamic_alphabet=np.asarray([label in DYNAMIC_CLASSES for label in labels]),
        # Pasa el argumento schema_version = «np.asarray(1, dtype=np.int16)» a «save_npz_atomic».
        schema_version=np.asarray(1, dtype=np.int16),
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Llama a «output.with_suffix» con «'.json'». Asigna el resultado a «report_path».
    report_path = output.with_suffix(".json")
    # Guarda texto en disco mediante «report_path.write_text» con «json.dumps(report, ensure_ascii=False,
    # indent…, encoding='utf-8'».
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    # Escribe en la salida «f'\nGuardado: {output}\nInforme: {report_path…». Llamadas de esta línea →
    # print(f'\nGuardado: {output}\nInforme: {report_path…).
    print(f"\nGuardado: {output}\nInforme: {report_path}")
    # Escribe en la salida «f'Secuencias con mano en los 6 cuadros: {int(…». Llamadas de esta línea →
    # print(f'Secuencias con mano en los 6 cuadros: {int(…), full.sum().
    print(f"Secuencias con mano en los 6 cuadros: {int(full.sum())}/{n}.")
    # Escribe en la salida «'No se modificaron el CSV propio ni el modelo…». Llamadas de esta línea →
    # print('No se modificaron el CSV propio ni el modelo…).
    print("No se modificaron el CSV propio ni el modelo LSC original.")
    # Entrega «report» al código que llamó a la función.
    return report


# show_scan — Presenta el balance del recorrido de las carpetas.
# Parámetro summary → resumen de la importación.
# Llamadas directas según la ruta que se tome → print, len, json.dumps.
# Al terminar normalmente devuelve None.
def show_scan(summary):
    # Escribe en la salida «f"Dataset: {summary['subset']}"». Llamadas de esta línea → print(f"Dataset:
    # {summary['subset']}").
    print(f"Dataset: {summary['subset']}")
    # Escribe en la salida «f"Imágenes: {summary['images_found']}"». Llamadas de esta línea →
    # print(f"Imágenes: {summary['images_found']}").
    print(f"Imágenes: {summary['images_found']}")
    # Escribe en la salida «f"Secuencias completas: {summary['complete_se…». Llamadas de esta línea →
    # print(f"Secuencias completas: {summary['complete_se…).
    print(f"Secuencias completas: {summary['complete_sequences']}")
    # Escribe en la salida «f"Participantes: {summary['participants']}"». Llamadas de esta línea →
    # print(f"Participantes: {summary['participants']}").
    print(f"Participantes: {summary['participants']}")
    # Escribe en la salida «f"Clases: {len(summary['labels'])}"». Llamadas de esta línea → print(f"Clases:
    # {len(summary['labels'])}").
    print(f"Clases: {len(summary['labels'])}")
    # Escribe en la salida «'Muestras por etiqueta:', json.dumps(summary['labels'], ensure_ascii=Fa…».
    # Llamadas de esta línea → print('Muestras por etiqueta:', json.dumps(summary['labels'], ensure_asci…).
    print("Muestras por etiqueta:", json.dumps(summary["labels"], ensure_ascii=False))
    # Escribe en la salida «f"Secuencias incompletas: {len(summary['incom…». Llamadas de esta línea →
    # print(f"Secuencias incompletas: {len(summary['incom…).
    print(f"Secuencias incompletas: {len(summary['incomplete_sequences'])}")
    # Escribe en la salida «f"Nombres no reconocidos: {len(summary['unrec…». Llamadas de esta línea →
    # print(f"Nombres no reconocidos: {len(summary['unrec…).
    print(f"Nombres no reconocidos: {len(summary['unrecognized_images'])}")
    # Entra en esta rama si se cumple «summary['incomplete_sequences']».
    if summary["incomplete_sequences"]:
        # Escribe en la salida «'Ejemplos incompletos:', summary['incomplete_sequences'][:5]». Llamadas de
        # esta línea → print('Ejemplos incompletos:', summary['incomplete_sequences'][:5]).
        print("Ejemplos incompletos:", summary["incomplete_sequences"][:5])
    # Entra en esta rama si se cumple «summary['unrecognized_images']».
    if summary["unrecognized_images"]:
        # Escribe en la salida «'Ejemplos no reconocidos:', summary['unrecognized_images'][:10]». Llamadas de
        # esta línea → print('Ejemplos no reconocidos:', summary['unrecognized_images'][:10]).
        print("Ejemplos no reconocidos:", summary["unrecognized_images"][:10])


# main — Coordina el inventario y la extracción de las secuencias.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, locate_subset, scan_sequences, show_scan, ValueError, args.output.suffix.lower, print,
# extract.
# Retornos explícitos → 0 o 1.
def main(argv=None):
    # Llama a «argparse.ArgumentParser» con «description='Importar secuencias LSC70AN a Visual Contr…». Asigna
    # el resultado a «parser».
    parser = argparse.ArgumentParser(description="Importar secuencias LSC70AN a Visual Control")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--source', type=Path, help='Ruta a LSC70 o LSC70AN; si se omite, busca…».
    parser.add_argument("--source", type=Path, help="Ruta a LSC70 o LSC70AN; si se omite, busca en el proyecto")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--output', type=Path, default=DEFAULT_OUTPUT, help='Archivo .npz de salida'».
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Archivo .npz de salida")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--scan-only', action='store_true', help='Verificar carpetas y etiquetas sin procesa…».
    parser.add_argument("--scan-only", action="store_true", help="Verificar carpetas y etiquetas sin procesar imágenes")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--overwrite', action='store_true', help='Reemplazar una extracción anterior'».
    parser.add_argument("--overwrite", action="store_true", help="Reemplazar una extracción anterior")
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args = parser.parse_args(argv)
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Llama a «locate_subset» con «source ← args.source». Asigna el resultado a «subset».
        subset = locate_subset(args.source)
        # Llama a «scan_sequences» con «subset». Asigna el resultado a «(sequences, summary)».
        sequences, summary = scan_sequences(subset)
        # Llama a «show_scan» con «summary».
        show_scan(summary)
        # Entra en esta rama si se cumple «not sequences».
        if not sequences:
            # Interrumpe el flujo y comunica «ValueError('No se encontraron secuencias completas; verifica los
            # nombres de las carpeta…».
            raise ValueError("No se encontraron secuencias completas; verifica los nombres de las carpetas.")
        # Entra en esta rama si se cumple «args.scan_only».
        if args.scan_only:
            # Entrega «0» al código que llamó a la función.
            return 0
        # Entra en esta rama si se cumple «args.output.suffix.lower() != '.npz'».
        if args.output.suffix.lower() != ".npz":
            # Interrumpe el flujo y comunica «ValueError('--output debe terminar en .npz')».
            raise ValueError("--output debe terminar en .npz")
        # Entra en esta rama si se cumple «summary['unrecognized_images'] or summary['incomplete_sequences']».
        if summary["unrecognized_images"] or summary["incomplete_sequences"]:
            # Escribe en la salida «'Aviso: solo se procesarán secuencias complet…». Llamadas de esta línea →
            # print('Aviso: solo se procesarán secuencias complet…).
            print("Aviso: solo se procesarán secuencias completas reconocidas.")
        # Llama a «extract» con «subset, sequences, summary, output ← args.output, overwrite ←
        # args.overwrite».
        extract(subset, sequences, summary, args.output, args.overwrite)
        # Entrega «0» al código que llamó a la función.
        return 0
    # Atiende «(ValueError, OSError, RuntimeError)» en esta rama.
    except (ValueError, OSError, RuntimeError) as exc:
        # Escribe en la salida «f'Error: {exc}'». Llamadas de esta línea → print(f'Error: {exc}').
        print(f"Error: {exc}")
        # Entrega «1» al código que llamó a la función.
        return 1


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Interrumpe el flujo y comunica «SystemExit(main())».
    raise SystemExit(main())
