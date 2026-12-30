"""Auditoría reproducible de datos LSC y holdout ordinal (sin cámara)."""

import argparse
import csv
import json
from collections import Counter, defaultdict

import numpy as np

from training.dataset import COLUMNAS, RUTA_DATOS


# Revisa esquema, etiquetas, confianza, números inválidos y ejemplos repetidos o
# contradictorios.
def auditar(ruta=RUTA_DATOS, evaluar=False):
    conteos = Counter()
    vectores_vistos = {}
    grupos = defaultdict(list)
    confianza = []
    invalidas = []
    duplicadas = conflictos = 0

    with ruta.open(newline="", encoding="utf-8") as f:
        lector = csv.reader(f)
        if next(lector, []) != COLUMNAS:
            raise ValueError("Encabezado incompatible con el esquema LSC.")
        for fila in lector:
            try:
                if len(fila) != len(COLUMNAS):
                    raise ValueError()
                etiqueta = fila[0].strip().lower()
                score, *vector = map(float, fila[1:])
                if not etiqueta or not 0 <= score <= 1 or not np.isfinite(vector).all():
                    raise ValueError()
            except (ValueError, TypeError):
                invalidas.append(lector.line_num)
                continue
            conteos[etiqueta] += 1
            confianza.append(score)
            clave = tuple(vector)
            if clave in vectores_vistos:
                duplicadas += 1
                if vectores_vistos[clave] != etiqueta:
                    conflictos += 1
            else:
                vectores_vistos[clave] = etiqueta
            if evaluar:
                grupos[etiqueta].append(vector)

    if not confianza:
        raise ValueError("No hay filas válidas.")
    resultado = {
        "filas": len(confianza) + len(invalidas),
        "filas_validas": len(confianza),
        "lineas_invalidas": invalidas,
        "clases": len(conteos),
        "muestras_por_clase": dict(sorted(conteos.items())),
        "vectores_exactos_duplicados": duplicadas,
        "vectores_con_etiquetas_conflictivas": conflictos,
        "confianza_lateralidad_menor_a_0_8": sum(c < 0.8 for c in confianza),
        "confianza_lateralidad_promedio": sum(confianza) / len(confianza),
        "aviso": "Confianza de lateralidad no es precisión de reconocimiento. "
                 "El CSV no incluye identidad ni sesión; no permite evaluar generalización por persona.",
    }
    if evaluar:
        resultado["holdout_ordinal"] = evaluar_holdout(grupos)
    return resultado


# Reserva ejemplos por orden para comprobar cuánto generaliza el clasificador.
def evaluar_holdout(grupos):
    """Reserva el último ~20% de cada clase según el orden del CSV.

    No es una separación por persona ni por sesión: no hay esos identificadores.
    Los vecinos se comparan en precisión float64 tras cargar los datos float32,
    como una referencia 1-NN reproducible, sin cambiar el modelo publicado.
    """
    x_train, y_train, x_test, y_test = [], [], [], []
    for clase, filas in grupos.items():
        n = len(filas)
        cantidad = max(1, round(n * 0.2)) if n > 1 else 0
        corte = n - cantidad
        x_train.extend(filas[:corte])
        y_train.extend([clase] * corte)
        x_test.extend(filas[corte:])
        y_test.extend([clase] * cantidad)
    if not x_test or not x_train:
        raise ValueError("Se requieren datos de entrenamiento y prueba.")
    train = np.asarray(x_train, dtype=np.float32).astype(np.float64)
    prueba = np.asarray(x_test, dtype=np.float32).astype(np.float64)
    etiquetas = np.asarray(y_train)
    por_clase = defaultdict(lambda: {"aciertos": 0, "total": 0})
    confusiones = Counter()
    aciertos = 0
    # Trabajar en lotes pequeños sin generar una matriz global NxN.
    normas = np.einsum("ij,ij->i", train, train)
    for inicio in range(0, len(prueba), 64):
        lote = prueba[inicio:inicio + 64]
        d = (
            normas[None, :] + np.einsum("ij,ij->i", lote, lote)[:, None]
            - 2.0 * (lote @ train.T)
        )
        predicciones = etiquetas[np.argmin(d, axis=1)]
        for real, prediccion in zip(y_test[inicio:inicio + len(lote)], predicciones):
            por_clase[real]["total"] += 1
            if real == prediccion:
                por_clase[real]["aciertos"] += 1
                aciertos += 1
            else:
                confusiones[f"{real}→{prediccion}"] += 1
    return {
        "entrenamiento": len(train),
        "prueba": len(prueba),
        "aciertos": aciertos,
        "exactitud": aciertos / len(prueba),
        "por_clase": dict(sorted(por_clase.items())),
        "confusiones_principales": dict(confusiones.most_common(10)),
    }


# Lee las opciones de auditoría y presenta el informe.
def main():
    parser = argparse.ArgumentParser(description="Auditoría de dataset LSC.")
    parser.add_argument("--holdout", action="store_true", help="Medir holdout ordinal 1-NN.")
    args = parser.parse_args()
    print(json.dumps(auditar(evaluar=args.holdout), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
