# Documentación original de benchmark_lsc70.py.
"""Experimentos reproducibles de LSC70AN, sin modificar el modelo de la aplicación."""
# Carga argparse para usarlo en este ámbito.
import argparse
# Importa Counter desde collections.
from collections import Counter
# Carga json para usarlo en este ámbito.
import json
# Importa Path desde pathlib.
from pathlib import Path

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa DEFAULT_OUTPUT, DYNAMIC_CLASSES, save_npz_atomic desde training.importers.lsc70.
from training.importers.lsc70 import DEFAULT_OUTPUT, DYNAMIC_CLASSES, save_npz_atomic

# Construye un conjunto a partir de «'abcdefghijklmnñopqrstuvwxyz'». Asigna el resultado a «ALPHABET».
# Llamadas de esta línea → set('abcdefghijklmnñopqrstuvwxyz').
ALPHABET = set("abcdefghijklmnñopqrstuvwxyz")
# Usa «('train', 'validation', 'test')». Asigna el resultado a «SPLITS».
SPLITS = ("train", "validation", "test")


# write_json — Guarda un informe legible de la ejecución.
# Parámetro path → ruta en el sistema de archivos.
# Parámetro data → datos de entrada.
# Llamadas directas según la ruta que se tome → path.with_suffix, temporary.write_text, json.dumps,
# temporary.replace.
# Al terminar normalmente devuelve None.
def write_json(path, data):
    # Llama a «path.with_suffix» con «'.tmp'». Asigna el resultado a «temporary».
    temporary = path.with_suffix(".tmp")
    # Guarda texto en disco mediante «temporary.write_text» con «json.dumps(data, ensure_ascii=False,
    # indent=2), encoding='utf-8'».
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    # Llama a «temporary.replace» con «path».
    temporary.replace(path)


# prepare — Prepara los rasgos de las secuencias que admiten inferencia.
# Parámetro dataset → conjunto de muestras de entrenamiento o evaluación.
# Llamadas directas según la ruta que se tome → np.load, d[k].astype, d['valid_mask'].astype,
# d['hand_slots'].astype(str).tolist, d['hand_slots'].astype, len, ValueError, set, np.unique,
# np.isfinite(features).all, np.isfinite, np.isfinite(points).all, np.linalg.norm, Counter, range, max,
# mask.sum, features[i, mask, h].copy, xy[i, mask, h, 0, :].copy, np.median, np.flatnonzero, np.column_stack,
# np.interp, np.arange, static.append, f.mean, temporal.append, np.concatenate, interp.ravel, mask.astype,
# accepted.append, np.asarray, int, (splits == s).sum, sorted, (splits[sel] == s).sum, dict,
# valid.any(axis=2).sum, valid.any, (labels == l).sum, (labels[sel] == l).sum.
# Retornos explícitos → (np.asarray(static), np.asarray(temporal), labels[sel], splits[sel], audit).
def prepare(dataset):
    # Documentación original de prepare.
    """Un vector estático y uno temporal por secuencia con >=4 cuadros útiles."""
    # Usa «np.load(dataset, allow_pickle=False)» durante el bloque y ejecuta su salida incluso si hay un
    # error.
    with np.load(dataset, allow_pickle=False) as d:
        # Recorre «('labels', 'participants', 'split')» usando «k» para producir «d[k].astype(str)». Asigna el
        # resultado a «(labels, people, splits)».
        labels, people, splits = (d[k].astype(str) for k in ("labels", "participants", "split"))
        # Recorre «('features', 'landmarks', 'image_sizes')» usando «k» para producir «d[k]». Asigna el
        # resultado a «(features, points, sizes)».
        features, points, sizes = (d[k] for k in ("features", "landmarks", "image_sizes"))
        # Convierte el tipo de los elementos del arreglo mediante «d['valid_mask'].astype» con «bool». Asigna
        # el resultado a «valid».
        valid = d["valid_mask"].astype(bool)
        # Convierte el arreglo a estructuras nativas de Python mediante «d['hand_slots'].astype(str).tolist».
        # Asigna el resultado a «hands».
        hands = d["hand_slots"].astype(str).tolist()
    # Cuenta los elementos mediante «len» con «labels». Asigna el resultado a «n».
    n = len(labels)
    # Entra en esta rama si se cumple «labels.shape != (n,) or people.shape != (n,) or splits.shape != (n,) or
    # (features.shape…».
    if (labels.shape != (n,) or people.shape != (n,) or splits.shape != (n,)
            # Completa la expresión con «or features.shape != (n, 6, 2, 63) or points.shape != (n, 6, 2, 2…».
            or features.shape != (n, 6, 2, 63) or points.shape != (n, 6, 2, 21, 3)
            # Completa la expresión con «or sizes.shape != (n, 6, 2) or valid.shape != (n, 6, 2)».
            or sizes.shape != (n, 6, 2) or valid.shape != (n, 6, 2)
            # Completa la expresión con «or hands != ["Der", "Izq"]):».
            or hands != ["Der", "Izq"]):
        # Interrumpe el flujo y comunica «ValueError('Esquema LSC70 incompatible.')».
        raise ValueError("Esquema LSC70 incompatible.")
    # Entra en esta rama si se cumple «set(splits) != set(SPLITS)».
    if set(splits) != set(SPLITS):
        # Interrumpe el flujo y comunica «ValueError('Falta alguna partición train/validation/test.')».
        raise ValueError("Falta alguna partición train/validation/test.")
    # Recorre «np.unique(people)» y asigna cada elemento a «person».
    for person in np.unique(people):
        # Entra en esta rama si se cumple «len(set(splits[people == person])) != 1».
        if len(set(splits[people == person])) != 1:
            # Interrumpe el flujo y comunica «ValueError(f'Fuga de participantes entre particiones:
            # {person}')».
            raise ValueError(f"Fuga de participantes entre particiones: {person}")
    # Aplica BitAnd con «np.isfinite(features).all(axis=-1) & np.isfinite(points).all(axis…» y actualiza
    # «valid».
    valid &= np.isfinite(features).all(axis=-1) & np.isfinite(points).all(axis=(-1, -2))
    # Multiplica «points[..., :2]» y «sizes[:, :, None, None, :]». Asigna el resultado a «xy».
    xy = points[..., :2] * sizes[:, :, None, None, :]
    # Calcula la norma de «xy[..., 5, :] - xy[..., 17, :], axis=-1». Asigna el resultado a «palms». Llamadas
    # de esta línea → np.linalg.norm(xy[..., 5, :] - xy[..., 17, :], axis=-1).
    palms = np.linalg.norm(xy[..., 5, :] - xy[..., 17, :], axis=-1)
    # Aplica BitAnd con «np.isfinite(palms) & (palms > 0)» y actualiza «valid».
    valid &= np.isfinite(palms) & (palms > 0)
    # Usa «([], [], [])». Asigna el resultado a «(static, temporal, accepted)».
    static, temporal, accepted = [], [], []
    # Llama a «Counter» sin pasar argumentos. Asigna el resultado a «skipped».
    skipped = Counter()
    # Recorre «range(n)» y asigna cada elemento a «i».
    for i in range(n):
        # Entra en esta rama si se cumple «labels[i] not in ALPHABET».
        if labels[i] not in ALPHABET:
            # Suma o incorpora «1» y actualiza «skipped['etiqueta_no_alfabeto']».
            skipped["etiqueta_no_alfabeto"] += 1
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Mano predominante: más detecciones; desempate por tamaño aparente.
        # Selecciona el máximo de «range(2), key=lambda h: (valid[i, :, h].sum(), np.median(…». Asigna el
        # resultado a «h».
        h = max(range(2), key=lambda h: (valid[i, :, h].sum(),
                # Continúa la expresión de prepare con «np.median(palms[i, valid[i, :, h], h]) if valid[i, :,
                # h].any() el…».
                np.median(palms[i, valid[i, :, h], h]) if valid[i, :, h].any() else 0))
        # Lee de «valid» la selección «(i, :, h)». Asigna el resultado a «mask».
        mask = valid[i, :, h]
        # Entra en esta rama si se cumple «mask.sum() < 4».
        if mask.sum() < 4:
            # Suma o incorpora «1» y actualiza «skipped['menos_de_4_cuadros']».
            skipped["menos_de_4_cuadros"] += 1
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Obtiene una copia de los datos mediante «features[i, mask, h].copy». Asigna el resultado a «f».
        f = features[i, mask, h].copy()
        # Obtiene una copia de los datos mediante «xy[i, mask, h, 0, :].copy». Asigna el resultado a «wrist».
        wrist = xy[i, mask, h, 0, :].copy()
        # Entra en esta rama si se cumple «h == 1».
        if h == 1:
            # Multiplica por «-1» y actualiza «f[:, 0::3]».
            f[:, 0::3] *= -1
            # Multiplica por «-1» y actualiza «wrist[:, 0]».
            wrist[:, 0] *= -1
        # Divide «wrist - wrist[0]» por «np.median(palms[i, mask, h])». Asigna el resultado a «motion».
        motion = (wrist - wrist[0]) / np.median(palms[i, mask, h])
        # Llama a «np.flatnonzero» con «mask». Asigna el resultado a «frames».
        frames = np.flatnonzero(mask)
        # Llama a «np.column_stack» con «(f, motion)». Asigna el resultado a «combined».
        combined = np.column_stack((f, motion))
        # Llama a «np.column_stack» con «[np.interp(np.arange(6), frames, col) for col…». Asigna el resultado
        # a «interp».
        interp = np.column_stack([np.interp(np.arange(6), frames, col) for col in combined.T])
        # Agrega a «static» el valor «f.mean(axis=0)». Llamadas de esta línea → static.append(f.mean(axis=0)).
        static.append(f.mean(axis=0))
        # Agrega a «temporal» el valor «np.concatenate((interp.ravel(), mask.astype(f…». Llamadas de esta
        # línea → temporal.append(np.concatenate((interp.ravel(), mask.astype(f…).
        temporal.append(np.concatenate((interp.ravel(), mask.astype(float))))
        # Agrega a «accepted» el valor «i». Llamadas de esta línea → accepted.append(i).
        accepted.append(i)
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «accepted, dtype=int». Asigna el
    # resultado a «sel».
    sel = np.asarray(accepted, dtype=int)
    # Recorre «SPLITS» usando «s» para producir «s → {'secuencias': int((splits == s).sum()), 'participantes':
    # sor…». Asigna el resultado a «coverage».
    coverage = {s: {"secuencias": int((splits == s).sum()),
                    # Guarda en la clave «'participantes'» el valor «sorted(set(people[splits == s]))».
                    "participantes": sorted(set(people[splits == s])),
                    # Guarda en la clave «'utiles'» el valor «int((splits[sel] == s).sum())».
                    "utiles": int((splits[sel] == s).sum()),
                    # Guarda en la clave «'clases_utiles'» el valor «dict(Counter(labels[sel][splits[sel] ==
                    # s]))».
                    "clases_utiles": dict(Counter(labels[sel][splits[sel] == s]))}
                # Continúa la expresión de prepare con «for s in SPLITS}».
                for s in SPLITS}
    # Agrupa 7 entradas en un diccionario. Asigna el resultado a «audit». Llamadas de esta línea →
    # valid.any(axis=2).sum(), valid.any(axis=2).
    audit = {"secuencias": n, "cuadros_con_mano": int(valid.any(axis=2).sum()),
             # Guarda en la clave «'descartes'» el valor «dict(skipped)».
             "cuadros_totales": n * 6, "utiles": len(sel), "descartes": dict(skipped),
             # Guarda en la clave «'por_particion'» el valor «coverage».
             "por_particion": coverage,
             # Guarda en la clave «'por_letra'» el valor «{l: {'total': int((labels == l).sum()), 'utiles':
             # int((labels[sel…».
             "por_letra": {l: {"total": int((labels == l).sum()),
                              # Guarda en la clave «'utiles'» el valor «int((labels[sel] == l).sum())».
                              "utiles": int((labels[sel] == l).sum())}
                           # Continúa la expresión de prepare con «for l in sorted(set(labels))}}».
                           for l in sorted(set(labels))}}
    # Entrega «(np.asarray(static), np.asarray(temporal), labels[sel], splits[sel], audit)» al código que
    # llamó a la función.
    return np.asarray(static), np.asarray(temporal), labels[sel], splits[sel], audit


# metrics — Compara etiquetas reales y predichas para medir aciertos y errores por clase.
# Parámetro truth → etiquetas reales de comparación.
# Parámetro predictions → etiquetas estimadas por el modelo.
# Parámetro labels → etiquetas asociadas a los datos.
# Llamadas directas según la ruta que se tome → sorted, set, enumerate, np.zeros, len, zip, cm.diagonal,
# cm.sum, np.divide, float, tp.sum, max, support.any, f1[support > 0].mean, int, cm.tolist.
# Retornos explícitos → {'accuracy': float(tp.sum() / max(1, cm.sum())), 'macro_f1': float(f1[support >
# 0].mean…
def metrics(truth, predictions, labels):
    # Genera una secuencia ordenada mediante «sorted» con «set(labels) | set(truth) | set(predictions)».
    # Asigna el resultado a «names».
    names = sorted(set(labels) | set(truth) | set(predictions))
    # Recorre «enumerate(names)» usando «(i, name)» para producir «name → i». Asigna el resultado a «idx».
    idx = {name: i for i, name in enumerate(names)}
    # Prepara una matriz inicializada en cero mediante «np.zeros» con «(len(names), len(names)), dtype=int».
    # Asigna el resultado a «cm».
    cm = np.zeros((len(names), len(names)), dtype=int)
    # Recorre «zip(truth, predictions)» y asigna cada elemento a «(a, b)».
    for a, b in zip(truth, predictions):
        # Suma o incorpora «1» y actualiza «cm[idx[a], idx[b]]».
        cm[idx[a], idx[b]] += 1
    # Llama a «cm.diagonal» sin pasar argumentos. Asigna el resultado a «tp».
    tp = cm.diagonal()
    # Combina «cm.sum(axis=0)» y «cm.sum(axis=1)». Asigna el resultado a «denom».
    denom = cm.sum(axis=0) + cm.sum(axis=1)
    # Llama a «np.divide» con «2 * tp, denom, out=np.zeros(len(names)), where=denom > 0». Asigna el resultado
    # a «f1».
    f1 = np.divide(2 * tp, denom, out=np.zeros(len(names)), where=denom > 0)
    # Suma los elementos mediante «cm.sum» con «axis=1». Asigna el resultado a «support».
    support = cm.sum(axis=1)
    # Llama a «np.divide» con «tp, support, out=np.zeros(len(names)), where=support > 0». Asigna el resultado
    # a «recall».
    recall = np.divide(tp, support, out=np.zeros(len(names)), where=support > 0)
    # Entrega «{'accuracy': float(tp.sum() / max(1, cm.sum())), 'macro_f1': float(f1[support > 0].mean…» al
    # código que llamó a la función.
    return {"accuracy": float(tp.sum() / max(1, cm.sum())),
            # Guarda en la clave «'macro_f1'» el valor «float(f1[support > 0].mean()) if support.any() else
            # 0.0».
            "macro_f1": float(f1[support > 0].mean()) if support.any() else 0.0,
            # Guarda en la clave «'confusion'» el valor «cm.tolist()». Llamadas de esta línea → cm.sum().
            "samples": int(cm.sum()), "labels": names, "confusion": cm.tolist(),
            # Guarda en la clave «'per_class'» el valor «{l: {'support': int(support[i]), 'recall':
            # float(recall[i]), 'f1'…».
            "per_class": {l: {"support": int(support[i]), "recall": float(recall[i]),
                              # Guarda en la clave «'f1'» el valor «float(f1[i])».
                              "f1": float(f1[i])} for i, l in enumerate(names)}}


# fit — Ajusta los parámetros del candidato usando los ejemplos de entrenamiento.
# Parámetro name → nombre que identifica el elemento.
# Parámetro x → matriz de rasgos de entrada.
# Parámetro y → etiquetas de las muestras.
# Parámetro classes → clases del modelo en su orden de referencia.
# Parámetro parameter → hiperparámetro del método evaluado.
# Llamadas directas según la ruta que se tome → np.stack, x[y == i].mean, range, len, np.asarray, min, int,
# np.column_stack, np.ones, np.eye, np.linalg.solve, ValueError.
# Retornos explícitos → {'centroids': np.stack([x[y == i].mean(axis=0) for i in range(len(classes))])} o
# {'x_train': x, 'y_train': y, 'k': np.asarray(min(int(parameter), len(y)))} o {'weights':
# np.linalg.solve(x1.T @ x1 + reg, x1.T @ targets)}.
def fit(name, x, y, classes, parameter):
    # Entra en esta rama si se cumple «name == 'centroid'».
    if name == "centroid":
        # Entrega «{'centroids': np.stack([x[y == i].mean(axis=0) for i in range(len(classes))])}» al código
        # que llamó a la función.
        return {"centroids": np.stack([x[y == i].mean(axis=0) for i in range(len(classes))])}
    # Entra en esta rama si se cumple «name == 'knn'».
    if name == "knn":
        # Entrega «{'x_train': x, 'y_train': y, 'k': np.asarray(min(int(parameter), len(y)))}» al código que
        # llamó a la función.
        return {"x_train": x, "y_train": y, "k": np.asarray(min(int(parameter), len(y)))}
    # Entra en esta rama si se cumple «name == 'ridge'».
    if name == "ridge":
        # Regularizar pesos, no el término independiente.
        # Llama a «np.column_stack» con «(x, np.ones(len(x), dtype=np.float32))». Asigna el resultado a «x1».
        x1 = np.column_stack((x, np.ones(len(x), dtype=np.float32)))
        # Multiplica «np.eye(x1.shape[1], dtype=np.float32)» y «parameter». Asigna el resultado a «reg».
        reg = np.eye(x1.shape[1], dtype=np.float32) * parameter
        # Asigna «0» a «reg[-1, -1]».
        reg[-1, -1] = 0
        # Lee de «np.eye(len(classes), dtype=np.float32)» la selección «y». Asigna el resultado a «targets».
        targets = np.eye(len(classes), dtype=np.float32)[y]
        # Entrega «{'weights': np.linalg.solve(x1.T @ x1 + reg, x1.T @ targets)}» al código que llamó a la
        # función.
        return {"weights": np.linalg.solve(x1.T @ x1 + reg, x1.T @ targets)}
    # Interrumpe el flujo y comunica «ValueError(name)».
    raise ValueError(name)


# predict — Clasifica ejemplos con los parámetros ya ajustados.
# Parámetro name → nombre que identifica el elemento.
# Parámetro model → modelo ajustado para la predicción.
# Parámetro x → matriz de rasgos de entrada.
# Parámetro classes → clases del modelo en su orden de referencia.
# Llamadas directas según la ruta que se tome → np.argmax, np.column_stack, np.ones, len, (ref * ref).sum,
# range, (batch * batch).sum, pred.extend, distances.argmin, int, np.argpartition, pred.append,
# np.bincount(row, minlength=len(classes)).argmax, np.bincount, np.asarray.
# Retornos explícitos → classes[np.argmax(np.column_stack((x, np.ones(len(x)))) @ model['weights'], axis=1)] o
# classes[np.asarray(pred, dtype=int)].
def predict(name, model, x, classes):
    # Entra en esta rama si se cumple «name == 'ridge'».
    if name == "ridge":
        # Entrega «classes[np.argmax(np.column_stack((x, np.ones(len(x)))) @ model['weights'], axis=1)]» al
        # código que llamó a la función.
        return classes[np.argmax(np.column_stack((x, np.ones(len(x)))) @ model["weights"], axis=1)]
    # Elige «model['centroids']» si se cumple «name == 'centroid'» y en otro caso usa «model['x_train']».
    # Asigna el resultado a «ref».
    ref = model["centroids"] if name == "centroid" else model["x_train"]
    # Usa «[]». Asigna el resultado a «pred».
    pred = []
    # Lotes pequenos: no reservar una matriz distancias del dataset completo.
    # Suma los elementos mediante «(ref * ref).sum» con «axis=1». Asigna el resultado a «ref_sq».
    ref_sq = (ref * ref).sum(axis=1)
    # Recorre «range(0, len(x), 128)» y asigna cada elemento a «start».
    for start in range(0, len(x), 128):
        # Lee de «x» la selección «start:start + 128». Asigna el resultado a «batch».
        batch = x[start:start + 128]
        # Calcula la diferencia entre «(batch * batch).sum(axis=1)[:, None] + ref_sq[None, :]» y «2 * batch @
        # ref.T». Asigna el resultado a «distances».
        distances = (batch * batch).sum(axis=1)[:, None] + ref_sq[None, :] - 2 * batch @ ref.T
        # Entra en esta rama si se cumple «name == 'centroid'».
        if name == "centroid":
            # Agrega a «pred» los elementos de «distances.argmin(axis=1)». Llamadas de esta línea →
            # pred.extend(distances.argmin(axis=1)).
            pred.extend(distances.argmin(axis=1))
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Convierte el valor a entero mediante «int» con «model['k']». Asigna el resultado a «k».
            k = int(model["k"])
            # Lee de «np.argpartition(distances, k - 1, axis=1)» la selección «(:, :k)». Asigna el resultado a
            # «nearest».
            nearest = np.argpartition(distances, k - 1, axis=1)[:, :k]
            # Recorre «model['y_train'][nearest]» y asigna cada elemento a «row».
            for row in model["y_train"][nearest]:
                # Agrega a «pred» el valor «np.bincount(row, minlength=len(classes)).argm…». Llamadas de esta
                # línea → pred.append(np.bincount(row, minlength=len(classes)).argm…), np.bincount(row,
                # minlength=len(classes)).argmax().
                pred.append(np.bincount(row, minlength=len(classes)).argmax())
    # Entrega «classes[np.asarray(pred, dtype=int)]» al código que llamó a la función.
    return classes[np.asarray(pred, dtype=int)]


# benchmark — Compara alternativas en validación y mide al ganador sobre el conjunto reservado.
# Parámetro dataset → conjunto de muestras de entrenamiento o evaluación.
# Parámetro output → destino de los resultados.
# Llamadas directas según la ruta que se tome → output.mkdir, prepare, str, write_json, print, np.isin, list,
# np.ones, len, np.unique, val.any, test.any, x[train].mean(axis=0).astype, x[train].mean,
# x[train].std(axis=0).astype, x[train].std, ((x - mean) / std).astype, np.searchsorted, fit, metrics,
# predict, result['candidates'].append, save_npz_atomic, np.asarray.
# Retornos explícitos → report.
def benchmark(dataset, output):
    # Crea el directorio que recibirá los archivos mediante «output.mkdir» con «parents=True, exist_ok=True».
    output.mkdir(parents=True, exist_ok=True)
    # Llama a «prepare» con «dataset». Asigna el resultado a «(xs, xt, y, split, audit)».
    xs, xt, y, split, audit = prepare(dataset)
    # Agrupa 5 entradas en un diccionario. Asigna el resultado a «report».
    report = {"dataset": str(dataset), "audit": audit, "experiments": {},
              # Guarda en la clave «'selection'» el valor «'macro F1 de validación; desempate por accuracy;
              # test solo al gan…».
              "selection": "macro F1 de validación; desempate por accuracy; test solo al ganador",
              # Guarda en la clave «'note'» el valor «'Prototipos por secuencia; no son aún modelos de
              # inferencia en vi…».
              "note": "Prototipos por secuencia; no son aún modelos de inferencia en vivo."}
    # Forma la ruta «output / 'benchmark.json'». Asigna el resultado a «path».
    path = output / "benchmark.json"
    # Llama a «write_json» con «path, data ← report».
    write_json(path, report)
    # Escribe en la salida «f"Auditoría: {audit['utiles']}/{audit['secuen…, flush=True». Llamadas de esta
    # línea → print(f"Auditoría: {audit['utiles']}/{audit['secuen…, flush=True).
    print(f"Auditoría: {audit['utiles']}/{audit['secuencias']} secuencias útiles.", flush=True)
    # Recorre «(('static', xs, ~np.isin(y, list(DYNAMIC_CLASSES))), ('temporal', xt, np.ones(len(y), d…» y
    # asigna cada elemento a «(route, x, mask)».
    for route, x, mask in (
            # Continúa la expresión de benchmark con «("static", xs, ~np.isin(y, list(DYNAMIC_CLASSES))),».
            ("static", xs, ~np.isin(y, list(DYNAMIC_CLASSES))),
            # Completa la expresión con «("temporal", xt, np.ones(len(y), dtype=bool))):».
            ("temporal", xt, np.ones(len(y), dtype=bool))):
        # Agrupa 1 entradas en un diccionario. Asigna el resultado a «result».
        result = {"candidates": []}
        # Asigna a «report['experiments'][route]» la referencia actual de «result».
        report["experiments"][route] = result
        # Recorre «SPLITS» usando «s» para producir «mask & (split == s)». Asigna el resultado a «(train, val,
        # test)».
        train, val, test = (mask & (split == s) for s in SPLITS)
        # Llama a «np.unique» con «y[train]». Asigna el resultado a «classes».
        classes = np.unique(y[train])
        # Entra en esta rama si se cumple «len(classes) < 2 or not val.any() or (not test.any())».
        if len(classes) < 2 or not val.any() or not test.any():
            # Asigna «'No hay suficientes clases o secuencias en una partición.'» a «result['skipped']».
            result["skipped"] = "No hay suficientes clases o secuencias en una partición."
            # Llama a «write_json» con «path, data ← report».
            write_json(path, report)
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Ajustes exclusivamente con train.
        # Convierte el tipo de los elementos del arreglo mediante «x[train].mean(axis=0).astype» con
        # «np.float32». Asigna el resultado a «mean».
        mean = x[train].mean(axis=0).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «x[train].std(axis=0).astype» con
        # «np.float32». Asigna el resultado a «std».
        std = x[train].std(axis=0).astype(np.float32)
        # Asigna «1» a «std[std < 1e-06]».
        std[std < 1e-6] = 1
        # Convierte el tipo de los elementos del arreglo mediante «((x - mean) / std).astype» con
        # «np.float32». Asigna el resultado a «z».
        z = ((x - mean) / std).astype(np.float32)
        # Llama a «np.searchsorted» con «classes, y[train]». Asigna el resultado a «yi».
        yi = np.searchsorted(classes, y[train])
        # Usa «((-1, -1), None)». Asigna el resultado a «(best_score, best)».
        best_score, best = (-1, -1), None
        # Recorre «[('centroid', 0), ('knn', 1), ('knn', 3), ('knn', 5), ('ridge', 0.1), ('ridge', 1), ('r…» y
        # asigna cada elemento a «(name, parameter)».
        for name, parameter in [("centroid", 0), ("knn", 1), ("knn", 3), ("knn", 5),
                                # Continúa la expresión de benchmark con «("ridge", .1), ("ridge", 1),
                                # ("ridge", 10), ("ridge", 100)]:».
                                ("ridge", .1), ("ridge", 1), ("ridge", 10), ("ridge", 100)]:
            # Llama a «fit» con «name, x ← z[train], y ← yi, classes, parameter». Asigna el resultado a
            # «model».
            model = fit(name, z[train], yi, classes, parameter)
            # Llama a «metrics» con «truth ← y[val], predictions ← predict(name, model, z[val], classes),
            # labels ← classes». Asigna el resultado a «m».
            m = metrics(y[val], predict(name, model, z[val], classes), classes)
            # Agrupa 3 entradas en un diccionario. Asigna el resultado a «candidate».
            candidate = {"model": name, "parameter": parameter, "validation": m}
            # Agrega a «result['candidates']» el valor «candidate». Llamadas de esta línea →
            # result['candidates'].append(candidate).
            result["candidates"].append(candidate)
            # Usa «(m['macro_f1'], m['accuracy'])». Asigna el resultado a «score».
            score = (m["macro_f1"], m["accuracy"])
            # Entra en esta rama si se cumple «score > best_score».
            if score > best_score:
                # Usa «(score, (name, parameter, model, candidate))». Asigna el resultado a «(best_score,
                # best)».
                best_score, best = score, (name, parameter, model, candidate)
            # Llama a «write_json» con «path, data ← report».
            write_json(path, report)
            # Escribe en la salida «f'{route}: {name} {parameter}: val F1={score[…, flush=True». Llamadas de
            # esta línea → print(f'{route}: {name} {parameter}: val F1={score[…, flush=True).
            print(f"{route}: {name} {parameter}: val F1={score[0]:.3f}, accuracy={score[1]:.3f}", flush=True)
        # Asigna a «(name, parameter, model, candidate)» la referencia actual de «best».
        name, parameter, model, candidate = best
        # Agrupa 4 entradas en un diccionario. Asigna el resultado a «result['winner']».
        result["winner"] = {"model": name, "parameter": parameter,
                            # Guarda en la clave «'validation'» el valor «candidate['validation']».
                            "validation": candidate["validation"],
                            # Guarda en la clave «'test'» el valor «metrics(y[test], predict(name, model,
                            # z[test], classes), classes)».
                            "test": metrics(y[test], predict(name, model, z[test], classes), classes)}
        # Forma la ruta «output / f'{route}_candidate.npz'». Asigna el resultado a «artifact».
        artifact = output / f"{route}_candidate.npz"
        # Llama a «save_npz_atomic» con «path ← artifact, model_type=np.asarray(name), classes=classes,
        # mean=mean, std=std, route=np.asarray(route), schema_version=np.asarray(1), **model».
        save_npz_atomic(artifact, model_type=np.asarray(name), classes=classes,
                        # Pasa el argumento route = «np.asarray(route)» a «save_npz_atomic».
                        mean=mean, std=std, route=np.asarray(route),
                        # Pasa «**model» a «save_npz_atomic». Llamadas de esta línea → np.asarray(1).
                        schema_version=np.asarray(1), **model)
        # Asigna a «result['winner']['artifact']» la referencia actual de «artifact.name».
        result["winner"]["artifact"] = artifact.name
        # Llama a «write_json» con «path, data ← report».
        write_json(path, report)
        # Escribe en la salida «f"Ganador {route}: {name} {parameter}; test a…, flush=True». Llamadas de esta
        # línea → print(f"Ganador {route}: {name} {parameter}; test a…, flush=True).
        print(f"Ganador {route}: {name} {parameter}; test accuracy={result['winner']['test']['accuracy']:.3f}", flush=True)
    # Entrega «report» al código que llamó a la función.
    return report


# main — Resuelve las rutas y opciones de la comparación.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, benchmark.
# Al terminar normalmente devuelve None.
def main():
    # Llama a «argparse.ArgumentParser» con «description=__doc__». Asigna el resultado a «parser».
    parser = argparse.ArgumentParser(description=__doc__)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--dataset', type=Path, default=DEFAULT_OUTPUT».
    parser.add_argument("--dataset", type=Path, default=DEFAULT_OUTPUT)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--output', type=Path, required=True».
    parser.add_argument("--output", type=Path, required=True)
    # Lee y valida las opciones de consola mediante «parser.parse_args». Asigna el resultado a «args».
    args = parser.parse_args()
    # Llama a «benchmark» con «dataset ← args.dataset, output ← args.output».
    benchmark(args.dataset, args.output)


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «main» sin pasar argumentos.
    main()
