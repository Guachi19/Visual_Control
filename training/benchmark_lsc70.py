"""Experimentos reproducibles de LSC70AN, sin modificar el modelo de la aplicación."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from training.importers.lsc70 import DEFAULT_OUTPUT, DYNAMIC_CLASSES, save_npz_atomic

ALPHABET = set("abcdefghijklmnñopqrstuvwxyz")
SPLITS = ("train", "validation", "test")


# Guarda un informe legible de la ejecución.
def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(path)


# Prepara los rasgos de las secuencias que admiten inferencia.
def prepare(dataset):
    """Un vector estático y uno temporal por secuencia con >=4 cuadros útiles."""
    with np.load(dataset, allow_pickle=False) as d:
        labels, people, splits = (d[k].astype(str) for k in ("labels", "participants", "split"))
        features, points, sizes = (d[k] for k in ("features", "landmarks", "image_sizes"))
        valid = d["valid_mask"].astype(bool)
        hands = d["hand_slots"].astype(str).tolist()
    n = len(labels)
    if (labels.shape != (n,) or people.shape != (n,) or splits.shape != (n,)
            or features.shape != (n, 6, 2, 63) or points.shape != (n, 6, 2, 21, 3)
            or sizes.shape != (n, 6, 2) or valid.shape != (n, 6, 2)
            or hands != ["Der", "Izq"]):
        raise ValueError("Esquema LSC70 incompatible.")
    if set(splits) != set(SPLITS):
        raise ValueError("Falta alguna partición train/validation/test.")
    for person in np.unique(people):
        if len(set(splits[people == person])) != 1:
            raise ValueError(f"Fuga de participantes entre particiones: {person}")
    valid &= np.isfinite(features).all(axis=-1) & np.isfinite(points).all(axis=(-1, -2))
    xy = points[..., :2] * sizes[:, :, None, None, :]
    palms = np.linalg.norm(xy[..., 5, :] - xy[..., 17, :], axis=-1)
    valid &= np.isfinite(palms) & (palms > 0)
    static, temporal, accepted = [], [], []
    skipped = Counter()
    for i in range(n):
        if labels[i] not in ALPHABET:
            skipped["etiqueta_no_alfabeto"] += 1
            continue
        # Mano predominante: más detecciones; desempate por tamaño aparente.
        h = max(range(2), key=lambda h: (valid[i, :, h].sum(),
                np.median(palms[i, valid[i, :, h], h]) if valid[i, :, h].any() else 0))
        mask = valid[i, :, h]
        if mask.sum() < 4:
            skipped["menos_de_4_cuadros"] += 1
            continue
        f = features[i, mask, h].copy()
        wrist = xy[i, mask, h, 0, :].copy()
        if h == 1:
            f[:, 0::3] *= -1
            wrist[:, 0] *= -1
        motion = (wrist - wrist[0]) / np.median(palms[i, mask, h])
        frames = np.flatnonzero(mask)
        combined = np.column_stack((f, motion))
        interp = np.column_stack([np.interp(np.arange(6), frames, col) for col in combined.T])
        static.append(f.mean(axis=0))
        temporal.append(np.concatenate((interp.ravel(), mask.astype(float))))
        accepted.append(i)
    sel = np.asarray(accepted, dtype=int)
    coverage = {s: {"secuencias": int((splits == s).sum()),
                    "participantes": sorted(set(people[splits == s])),
                    "utiles": int((splits[sel] == s).sum()),
                    "clases_utiles": dict(Counter(labels[sel][splits[sel] == s]))}
                for s in SPLITS}
    audit = {"secuencias": n, "cuadros_con_mano": int(valid.any(axis=2).sum()),
             "cuadros_totales": n * 6, "utiles": len(sel), "descartes": dict(skipped),
             "por_particion": coverage,
             "por_letra": {l: {"total": int((labels == l).sum()),
                              "utiles": int((labels[sel] == l).sum())}
                           for l in sorted(set(labels))}}
    return np.asarray(static), np.asarray(temporal), labels[sel], splits[sel], audit


# Compara etiquetas reales y predichas para medir aciertos y errores por clase.
def metrics(truth, predictions, labels):
    names = sorted(set(labels) | set(truth) | set(predictions))
    idx = {name: i for i, name in enumerate(names)}
    cm = np.zeros((len(names), len(names)), dtype=int)
    for a, b in zip(truth, predictions):
        cm[idx[a], idx[b]] += 1
    tp = cm.diagonal()
    denom = cm.sum(axis=0) + cm.sum(axis=1)
    f1 = np.divide(2 * tp, denom, out=np.zeros(len(names)), where=denom > 0)
    support = cm.sum(axis=1)
    recall = np.divide(tp, support, out=np.zeros(len(names)), where=support > 0)
    return {"accuracy": float(tp.sum() / max(1, cm.sum())),
            "macro_f1": float(f1[support > 0].mean()) if support.any() else 0.0,
            "samples": int(cm.sum()), "labels": names, "confusion": cm.tolist(),
            "per_class": {l: {"support": int(support[i]), "recall": float(recall[i]),
                              "f1": float(f1[i])} for i, l in enumerate(names)}}


# Ajusta los parámetros del candidato usando los ejemplos de entrenamiento.
def fit(name, x, y, classes, parameter):
    if name == "centroid":
        return {"centroids": np.stack([x[y == i].mean(axis=0) for i in range(len(classes))])}
    if name == "knn":
        return {"x_train": x, "y_train": y, "k": np.asarray(min(int(parameter), len(y)))}
    if name == "ridge":
        # Regularizar pesos, no el término independiente.
        x1 = np.column_stack((x, np.ones(len(x), dtype=np.float32)))
        reg = np.eye(x1.shape[1], dtype=np.float32) * parameter
        reg[-1, -1] = 0
        targets = np.eye(len(classes), dtype=np.float32)[y]
        return {"weights": np.linalg.solve(x1.T @ x1 + reg, x1.T @ targets)}
    raise ValueError(name)


# Clasifica ejemplos con los parámetros ya ajustados.
def predict(name, model, x, classes):
    if name == "ridge":
        return classes[np.argmax(np.column_stack((x, np.ones(len(x)))) @ model["weights"], axis=1)]
    ref = model["centroids"] if name == "centroid" else model["x_train"]
    pred = []
    # Lotes pequenos: no reservar una matriz distancias del dataset completo.
    ref_sq = (ref * ref).sum(axis=1)
    for start in range(0, len(x), 128):
        batch = x[start:start + 128]
        distances = (batch * batch).sum(axis=1)[:, None] + ref_sq[None, :] - 2 * batch @ ref.T
        if name == "centroid":
            pred.extend(distances.argmin(axis=1))
        else:
            k = int(model["k"])
            nearest = np.argpartition(distances, k - 1, axis=1)[:, :k]
            for row in model["y_train"][nearest]:
                pred.append(np.bincount(row, minlength=len(classes)).argmax())
    return classes[np.asarray(pred, dtype=int)]


# Compara alternativas en validación y mide al ganador sobre el conjunto reservado.
def benchmark(dataset, output):
    output.mkdir(parents=True, exist_ok=True)
    xs, xt, y, split, audit = prepare(dataset)
    report = {"dataset": str(dataset), "audit": audit, "experiments": {},
              "selection": "macro F1 de validación; desempate por accuracy; test solo al ganador",
              "note": "Prototipos por secuencia; no son aún modelos de inferencia en vivo."}
    path = output / "benchmark.json"
    write_json(path, report)
    print(f"Auditoría: {audit['utiles']}/{audit['secuencias']} secuencias útiles.", flush=True)
    for route, x, mask in (
            ("static", xs, ~np.isin(y, list(DYNAMIC_CLASSES))),
            ("temporal", xt, np.ones(len(y), dtype=bool))):
        result = {"candidates": []}
        report["experiments"][route] = result
        train, val, test = (mask & (split == s) for s in SPLITS)
        classes = np.unique(y[train])
        if len(classes) < 2 or not val.any() or not test.any():
            result["skipped"] = "No hay suficientes clases o secuencias en una partición."
            write_json(path, report)
            continue
        # Ajustes exclusivamente con train.
        mean = x[train].mean(axis=0).astype(np.float32)
        std = x[train].std(axis=0).astype(np.float32)
        std[std < 1e-6] = 1
        z = ((x - mean) / std).astype(np.float32)
        yi = np.searchsorted(classes, y[train])
        best_score, best = (-1, -1), None
        for name, parameter in [("centroid", 0), ("knn", 1), ("knn", 3), ("knn", 5),
                                ("ridge", .1), ("ridge", 1), ("ridge", 10), ("ridge", 100)]:
            model = fit(name, z[train], yi, classes, parameter)
            m = metrics(y[val], predict(name, model, z[val], classes), classes)
            candidate = {"model": name, "parameter": parameter, "validation": m}
            result["candidates"].append(candidate)
            score = (m["macro_f1"], m["accuracy"])
            if score > best_score:
                best_score, best = score, (name, parameter, model, candidate)
            write_json(path, report)
            print(f"{route}: {name} {parameter}: val F1={score[0]:.3f}, accuracy={score[1]:.3f}", flush=True)
        name, parameter, model, candidate = best
        result["winner"] = {"model": name, "parameter": parameter,
                            "validation": candidate["validation"],
                            "test": metrics(y[test], predict(name, model, z[test], classes), classes)}
        artifact = output / f"{route}_candidate.npz"
        save_npz_atomic(artifact, model_type=np.asarray(name), classes=classes,
                        mean=mean, std=std, route=np.asarray(route),
                        schema_version=np.asarray(1), **model)
        result["winner"]["artifact"] = artifact.name
        write_json(path, report)
        print(f"Ganador {route}: {name} {parameter}; test accuracy={result['winner']['test']['accuracy']:.3f}", flush=True)
    return report


# Resuelve las rutas y opciones de la comparación.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    benchmark(args.dataset, args.output)


if __name__ == "__main__":
    main()
