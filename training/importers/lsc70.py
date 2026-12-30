"""Importa LSC70AN sin mezclar participantes, fotogramas ni versiones recortadas."""

import argparse
import json
import os
import re
import tempfile
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from core.paths import DATASETS_DIR, MODELS_DIR, PROJECT_ROOT

SUBSET = "LSC70AN"
FRAME_COUNT = 6
DYNAMIC_CLASSES = frozenset("ghjñsz")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
HAND_SLOTS = ("Der", "Izq")
DEFAULT_OUTPUT = DATASETS_DIR / "processed" / "lsc70_an.npz"
DATASET_DOI = "10.17632/9ssyn8tff5.2"


@dataclass(frozen=True)
# Describe los fotogramas que forman una seña de un participante.
class Sequence:
    participant: str
    label: str
    folder: Path
    frames: tuple[Path, ...]
    indices: tuple[int, ...]


# Localiza la parte del dataset que se quiere importar.
def locate_subset(source=None):
    """Acepta LSC70, LSC70AN o una carpeta que contenga el dataset."""
    roots = [Path(source).expanduser()] if source is not None else [
        DATASETS_DIR / "raw" / "LSC70",
        DATASETS_DIR / "LSC70",
        PROJECT_ROOT / "training" / "LSC70",
        PROJECT_ROOT / "LSC70",
        DATASETS_DIR / "raw",
        DATASETS_DIR,
    ]
    matches = set()
    for root in roots:
        if not root.is_dir():
            continue
        if root.name.casefold() == SUBSET.casefold():
            matches.add(root.resolve())
            continue
        for path in root.rglob("*"):
            if path.is_dir() and path.name.casefold() == SUBSET.casefold():
                matches.add(path.resolve())
    if not matches:
        raise FileNotFoundError(
            "No encuentro LSC70AN. Coloca LSC70 en training/datasets/raw/LSC70 "
            "o indica --source \"RUTA_A_LSC70\"."
        )
    if len(matches) > 1:
        raise ValueError("Hay varias copias de LSC70AN; usa --source para elegir:\n"
                         + "\n".join(str(path) for path in sorted(matches)))
    return matches.pop()


# Unifica la escritura de las etiquetas.
def normalize_label(value):
    return unicodedata.normalize("NFC", value.strip()).casefold()


# Simplifica el texto para comparar identificadores.
def compact(value):
    return "".join(c for c in normalize_label(value) if c.isalnum())


# Extrae el identificador de participante de la estructura del dataset.
def parse_participant(value):
    match = re.fullmatch(r"per[\s_-]*0*(\d+)", value, re.IGNORECASE)
    return f"lsc70:per{int(match.group(1)):02d}" if match else None


# Obtiene la posición temporal de una imagen dentro de la seña.
def parse_frame_index(path, participant_folder, label_folder):
    """Formato documentado: Per + número + etiqueta + índice del fotograma.

    Se aceptan separadores y nombres frame_1. El prefijo se elimina antes
    de leer el índice para distinguir, por ejemplo, la seña 2 y el frame 1.
    """
    name = compact(path.stem)
    prefix = compact(participant_folder) + compact(label_folder)
    if name.startswith(prefix):
        tail = name[len(prefix):]
        if tail.isdecimal():
            return int(tail)
    match = re.fullmatch(r"(?:frame|img|image|foto)?[\s_-]*(\d+)", path.stem, re.IGNORECASE)
    if match:
        return int(match.group(1))
    # Aceptar nombres con numeración explícita al final, no números ambiguos.
    match = re.search(r"(?:frame|foto|img|[_-])(\d+)$", path.stem, re.IGNORECASE)
    return int(match.group(1)) if match else None


# Agrupa y ordena los fotogramas antes de detectar manos.
def scan_sequences(subset):
    """Conserva solo secuencias completas de 6 índices consecutivos."""
    groups = defaultdict(list)
    unrecognized = []
    image_count = 0
    for path in sorted(subset.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue
        image_count += 1
        parts = path.relative_to(subset).parts
        participants = [(i, parse_participant(part)) for i, part in enumerate(parts[:-1])
                        if parse_participant(part) is not None]
        if len(participants) != 1:
            unrecognized.append(str(path.relative_to(subset)))
            continue
        pos, participant = participants[0]
        if pos + 2 >= len(parts):
            unrecognized.append(str(path.relative_to(subset)))
            continue
        label = normalize_label(parts[pos + 1])
        index = parse_frame_index(path, parts[pos], parts[pos + 1])
        if not label or index is None:
            unrecognized.append(str(path.relative_to(subset)))
            continue
        groups[(participant, label, path.parent)].append((index, path))

    sequences = []
    incomplete = []
    for (participant, label, folder), frames in sorted(groups.items()):
        frames.sort(key=lambda item: item[0])
        indices = tuple(index for index, _ in frames)
        if indices not in (tuple(range(6)), tuple(range(1, 7))):
            incomplete.append({"folder": str(folder.relative_to(subset)),
                               "indices": list(indices)})
            continue
        sequences.append(Sequence(participant, label, folder,
                                  tuple(path for _, path in frames), indices))
    by_label = Counter(seq.label for seq in sequences)
    # Todas las muestras del mismo participante se asignan a una sola partición.
    participants = sorted({seq.participant for seq in sequences})
    summary = {
        "subset": str(subset),
        "images_found": image_count,
        "complete_sequences": len(sequences),
        "participants": len(participants),
        "labels": dict(sorted(by_label.items())),
        "incomplete_sequences": incomplete,
        "unrecognized_images": unrecognized,
    }
    return sequences, summary


# Separa por persona para que la validación no reutilice al mismo participante de entrenamiento.
def participant_splits(sequences, seed=42):
    participants = sorted({seq.participant for seq in sequences})
    if len(participants) < 3:
        return {participant: "unassigned" for participant in participants}
    rng = np.random.default_rng(seed)
    rng.shuffle(participants)
    n = len(participants)
    n_eval = max(1, round(n * 0.15))
    n_train = n - 2 * n_eval
    return {
        p: "train" if i < n_train else "validation" if i < n_train + n_eval else "test"
        for i, p in enumerate(participants)
    }


# Escribe primero una copia temporal para evitar dejar una secuencia a medias.
def save_npz_atomic(path, **arrays):
    """No deja un archivo parcial si la extracción se interrumpe."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".npz", delete=False) as stream:
            temp = Path(stream.name)
            np.savez_compressed(stream, **arrays)
        os.replace(temp, path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()


# Procesa las imágenes y conserva puntos, validez y dimensiones de cada secuencia.
def extract(subset, sequences, summary, output, overwrite=False):
    # Scan-only no necesita OpenCV ni MediaPipe. Aquí se usa el mismo
    # detector y normalización del modo LSC de Visual Control.
    import cv2
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    from application.lsc.lsc_clasificador import normalizar_landmarks
    from core.detector_comun import obtener_lado_espejado

    if not sequences:
        raise ValueError("No hay secuencias completas para procesar. Ejecuta --scan-only.")
    if output.exists() and not overwrite:
        raise FileExistsError(f"Ya existe {output}. Usa --overwrite para reemplazarlo.")
    model = MODELS_DIR / "hand_landmarker.task"
    if not model.is_file():
        raise FileNotFoundError(model)
    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(model)),
        running_mode=vision.RunningMode.IMAGE,
        num_hands=2,
    )
    n = len(sequences)
    shape = (n, FRAME_COUNT, len(HAND_SLOTS))
    landmarks = np.full(shape + (21, 3), np.nan, dtype=np.float32)
    world_landmarks = np.full_like(landmarks, np.nan)
    features = np.full(shape + (63,), np.nan, dtype=np.float32)
    scores = np.full(shape, np.nan, dtype=np.float32)
    valid = np.zeros(shape, dtype=bool)
    image_sizes = np.zeros((n, FRAME_COUNT, 2), dtype=np.int32)
    image_paths = []
    failures = []
    splits = participant_splits(sequences)

    with vision.HandLandmarker.create_from_options(options) as detector:
        for i, seq in enumerate(sequences):
            rel_paths = [str(p.relative_to(subset)) for p in seq.frames]
            image_paths.append(rel_paths)
            for j, path in enumerate(seq.frames):
                # imdecode + fromfile admite rutas Unicode (por ejemplo Ñ) en Windows.
                try:
                    bgr = cv2.imdecode(np.fromfile(path, dtype=np.uint8), cv2.IMREAD_COLOR)
                except (OSError, cv2.error):
                    bgr = None
                if bgr is None:
                    failures.append({"image": rel_paths[j], "reason": "unreadable"})
                    continue
                height, width = bgr.shape[:2]
                image_sizes[i, j] = (width, height)
                # Coincide con el pipeline de la cámara existente.
                rgb = cv2.cvtColor(cv2.flip(bgr, 1), cv2.COLOR_BGR2RGB)
                result = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
                for k, (points, categories) in enumerate(zip(result.hand_landmarks,
                                                             result.handedness)):
                    if not categories or len(points) != 21:
                        continue
                    category = categories[0]
                    side = obtener_lado_espejado(category.category_name)
                    if side not in HAND_SLOTS:
                        continue
                    h = HAND_SLOTS.index(side)
                    if valid[i, j, h] and category.score <= scores[i, j, h]:
                        continue
                    raw = np.asarray([(p.x, p.y, p.z) for p in points], dtype=np.float32)
                    try:
                        normalized = normalizar_landmarks(points, width, height)
                    except ValueError:
                        continue
                    if not np.isfinite(raw).all() or not np.isfinite(normalized).all():
                        continue
                    landmarks[i, j, h] = raw
                    world_landmarks[i, j, h] = np.nan
                    worlds = getattr(result, "hand_world_landmarks", ())
                    if k < len(worlds) and len(worlds[k]) == 21:
                        world = np.asarray([(p.x, p.y, p.z) for p in worlds[k]], dtype=np.float32)
                        if np.isfinite(world).all():
                            world_landmarks[i, j, h] = world
                    features[i, j, h] = normalized
                    scores[i, j, h] = category.score
                    valid[i, j, h] = True
                if not valid[i, j].any():
                    failures.append({"image": rel_paths[j], "reason": "no_hand"})
            if (i + 1) % 25 == 0 or i + 1 == n:
                print(f"Procesadas {i+1}/{n} secuencias; "
                      f"{int(valid[:i+1].any(axis=2).sum())}/{(i+1)*FRAME_COUNT} imágenes con mano.",
                      flush=True)

    if not valid.any():
        raise RuntimeError("No se detectó ninguna mano; revisa modelo y dataset antes de guardar.")
    labels = np.asarray([seq.label for seq in sequences])
    participants = np.asarray([seq.participant for seq in sequences])
    split = np.asarray([splits[seq.participant] for seq in sequences])
    full = valid.any(axis=2).all(axis=1)
    report = {
        **summary,
        "dataset_doi": DATASET_DOI,
        "partition_seed": 42,
        "split_participants": dict(sorted(splits.items())),
        "split_sequences": dict(Counter(split.tolist())),
        "frames_with_hand": int(valid.any(axis=2).sum()),
        "frames_total": n * FRAME_COUNT,
        "complete_detected_sequences": int(full.sum()),
        "fully_detected_by_label": dict(Counter(labels[full].tolist())),
        "failures": failures,
        "hands_order": list(HAND_SLOTS),
        "mirrored_images": True,
        "note": "NaN indica ausencia de un landmark. No imputar ni mezclar particiones sin validar.",
    }
    save_npz_atomic(
        output, labels=labels, participants=participants, split=split,
        sequence_ids=np.asarray([str(seq.folder.relative_to(subset)) for seq in sequences]),
        frame_indices=np.asarray([seq.indices for seq in sequences], dtype=np.int16),
        image_paths=np.asarray(image_paths), image_sizes=image_sizes,
        landmarks=landmarks, world_landmarks=world_landmarks,
        features=features, confidence=scores, valid_mask=valid,
        hand_slots=np.asarray(HAND_SLOTS),
        dynamic_alphabet=np.asarray([label in DYNAMIC_CLASSES for label in labels]),
        schema_version=np.asarray(1, dtype=np.int16),
    )
    report_path = output.with_suffix(".json")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nGuardado: {output}\nInforme: {report_path}")
    print(f"Secuencias con mano en los 6 cuadros: {int(full.sum())}/{n}.")
    print("No se modificaron el CSV propio ni el modelo LSC original.")
    return report


# Presenta el balance del recorrido de las carpetas.
def show_scan(summary):
    print(f"Dataset: {summary['subset']}")
    print(f"Imágenes: {summary['images_found']}")
    print(f"Secuencias completas: {summary['complete_sequences']}")
    print(f"Participantes: {summary['participants']}")
    print(f"Clases: {len(summary['labels'])}")
    print("Muestras por etiqueta:", json.dumps(summary["labels"], ensure_ascii=False))
    print(f"Secuencias incompletas: {len(summary['incomplete_sequences'])}")
    print(f"Nombres no reconocidos: {len(summary['unrecognized_images'])}")
    if summary["incomplete_sequences"]:
        print("Ejemplos incompletos:", summary["incomplete_sequences"][:5])
    if summary["unrecognized_images"]:
        print("Ejemplos no reconocidos:", summary["unrecognized_images"][:10])


# Coordina el inventario y la extracción de las secuencias.
def main(argv=None):
    parser = argparse.ArgumentParser(description="Importar secuencias LSC70AN a Visual Control")
    parser.add_argument("--source", type=Path, help="Ruta a LSC70 o LSC70AN; si se omite, busca en el proyecto")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Archivo .npz de salida")
    parser.add_argument("--scan-only", action="store_true", help="Verificar carpetas y etiquetas sin procesar imágenes")
    parser.add_argument("--overwrite", action="store_true", help="Reemplazar una extracción anterior")
    args = parser.parse_args(argv)
    try:
        subset = locate_subset(args.source)
        sequences, summary = scan_sequences(subset)
        show_scan(summary)
        if not sequences:
            raise ValueError("No se encontraron secuencias completas; verifica los nombres de las carpetas.")
        if args.scan_only:
            return 0
        if args.output.suffix.lower() != ".npz":
            raise ValueError("--output debe terminar en .npz")
        if summary["unrecognized_images"] or summary["incomplete_sequences"]:
            print("Aviso: solo se procesarán secuencias completas reconocidas.")
        extract(subset, sequences, summary, args.output, args.overwrite)
        return 0
    except (ValueError, OSError, RuntimeError) as exc:
        print(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
