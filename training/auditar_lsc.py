# Documentación original de auditar_lsc.py.
"""Auditoría reproducible de datos LSC y holdout ordinal (sin cámara)."""

# Carga argparse para usarlo en este ámbito.
import argparse
# Carga csv para usarlo en este ámbito.
import csv
# Carga json para usarlo en este ámbito.
import json
# Importa Counter, defaultdict desde collections.
from collections import Counter, defaultdict

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa COLUMNAS, RUTA_DATOS desde training.dataset.
from training.dataset import COLUMNAS, RUTA_DATOS


# auditar — Revisa esquema, etiquetas, confianza, números inválidos y ejemplos repetidos o contradictorios.
# Parámetro ruta por defecto RUTA_DATOS → ubicación del archivo de entrada.
# Parámetro evaluar por defecto False → solicita medir el rendimiento.
# Llamadas directas según la ruta que se tome → Counter, defaultdict, ruta.open, csv.reader, next, ValueError,
# len, fila[0].strip().lower, fila[0].strip, map, np.isfinite(vector).all, np.isfinite, invalidas.append,
# confianza.append, tuple, grupos[etiqueta].append, dict, sorted, conteos.items, sum, evaluar_holdout.
# Retornos explícitos → resultado.
def auditar(ruta=RUTA_DATOS, evaluar=False):
    # Llama a «Counter» sin pasar argumentos. Asigna el resultado a «conteos».
    conteos = Counter()
    # Agrupa 0 entradas en un diccionario. Asigna el resultado a «vectores_vistos».
    vectores_vistos = {}
    # Llama a «defaultdict» con «list». Asigna el resultado a «grupos».
    grupos = defaultdict(list)
    # Usa «[]». Asigna el resultado a «confianza».
    confianza = []
    # Usa «[]». Asigna el resultado a «invalidas».
    invalidas = []
    # Asigna «0» a «duplicadas» y «conflictos».
    duplicadas = conflictos = 0

    # Usa «ruta.open(newline='', encoding='utf-8')» durante el bloque y ejecuta su salida incluso si hay un
    # error.
    with ruta.open(newline="", encoding="utf-8") as f:
        # Llama a «csv.reader» con «f». Asigna el resultado a «lector».
        lector = csv.reader(f)
        # Entra en esta rama si se cumple «next(lector, []) != COLUMNAS».
        if next(lector, []) != COLUMNAS:
            # Interrumpe el flujo y comunica «ValueError('Encabezado incompatible con el esquema LSC.')».
            raise ValueError("Encabezado incompatible con el esquema LSC.")
        # Recorre «lector» y asigna cada elemento a «fila».
        for fila in lector:
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Entra en esta rama si se cumple «len(fila) != len(COLUMNAS)».
                if len(fila) != len(COLUMNAS):
                    # Interrumpe el flujo y comunica «ValueError()».
                    raise ValueError()
                # Llama a «fila[0].strip().lower» sin pasar argumentos. Asigna el resultado a «etiqueta».
                etiqueta = fila[0].strip().lower()
                # Llama a «map» con «float, fila[1:]». Asigna el resultado a «(score, *vector)».
                score, *vector = map(float, fila[1:])
                # Entra en esta rama si se cumple «not etiqueta or not 0 <= score <= 1 or (not
                # np.isfinite(vector).all())».
                if not etiqueta or not 0 <= score <= 1 or not np.isfinite(vector).all():
                    # Interrumpe el flujo y comunica «ValueError()».
                    raise ValueError()
            # Atiende «(ValueError, TypeError)» en esta rama.
            except (ValueError, TypeError):
                # Agrega a «invalidas» el valor «lector.line_num». Llamadas de esta línea →
                # invalidas.append(lector.line_num).
                invalidas.append(lector.line_num)
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
            # Suma o incorpora «1» y actualiza «conteos[etiqueta]».
            conteos[etiqueta] += 1
            # Agrega a «confianza» el valor «score». Llamadas de esta línea → confianza.append(score).
            confianza.append(score)
            # Construye una tupla a partir de «vector». Asigna el resultado a «clave».
            clave = tuple(vector)
            # Entra en esta rama si se cumple «clave in vectores_vistos».
            if clave in vectores_vistos:
                # Suma o incorpora «1» y actualiza «duplicadas».
                duplicadas += 1
                # Entra en esta rama si se cumple «vectores_vistos[clave] != etiqueta».
                if vectores_vistos[clave] != etiqueta:
                    # Suma o incorpora «1» y actualiza «conflictos».
                    conflictos += 1
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Asigna a «vectores_vistos[clave]» la referencia actual de «etiqueta».
                vectores_vistos[clave] = etiqueta
            # Entra en esta rama si se cumple «evaluar».
            if evaluar:
                # Agrega a «grupos[etiqueta]» el valor «vector». Llamadas de esta línea →
                # grupos[etiqueta].append(vector).
                grupos[etiqueta].append(vector)

    # Entra en esta rama si se cumple «not confianza».
    if not confianza:
        # Interrumpe el flujo y comunica «ValueError('No hay filas válidas.')».
        raise ValueError("No hay filas válidas.")
    # Agrupa 10 entradas en un diccionario. Asigna el resultado a «resultado».
    resultado = {
        # Guarda en la clave «'filas'» el valor «len(confianza) + len(invalidas)».
        "filas": len(confianza) + len(invalidas),
        # Guarda en la clave «'filas_validas'» el valor «len(confianza)».
        "filas_validas": len(confianza),
        # Guarda en la clave «'lineas_invalidas'» el valor «invalidas».
        "lineas_invalidas": invalidas,
        # Guarda en la clave «'clases'» el valor «len(conteos)».
        "clases": len(conteos),
        # Guarda en la clave «'muestras_por_clase'» el valor «dict(sorted(conteos.items()))».
        "muestras_por_clase": dict(sorted(conteos.items())),
        # Guarda en la clave «'vectores_exactos_duplicados'» el valor «duplicadas».
        "vectores_exactos_duplicados": duplicadas,
        # Guarda en la clave «'vectores_con_etiquetas_conflictivas'» el valor «conflictos».
        "vectores_con_etiquetas_conflictivas": conflictos,
        # Guarda en la clave «'confianza_lateralidad_menor_a_0_8'» el valor «sum((c < 0.8 for c in
        # confianza))».
        "confianza_lateralidad_menor_a_0_8": sum(c < 0.8 for c in confianza),
        # Guarda en la clave «'confianza_lateralidad_promedio'» el valor «sum(confianza) / len(confianza)».
        "confianza_lateralidad_promedio": sum(confianza) / len(confianza),
        # Guarda en la clave «'aviso'» el valor «'Confianza de lateralidad no es precisión de reconocimiento.
        # El C…».
        "aviso": "Confianza de lateralidad no es precisión de reconocimiento. "
                 # Continúa la expresión de auditar con «"El CSV no incluye identidad ni sesión; no permite
                 # evaluar genera…».
                 "El CSV no incluye identidad ni sesión; no permite evaluar generalización por persona.",
    # Termina la expresión abierta en las líneas anteriores.
    }
    # Entra en esta rama si se cumple «evaluar».
    if evaluar:
        # Llama a «evaluar_holdout» con «grupos». Asigna el resultado a «resultado['holdout_ordinal']».
        resultado["holdout_ordinal"] = evaluar_holdout(grupos)
    # Entrega «resultado» al código que llamó a la función.
    return resultado


# evaluar_holdout — Reserva ejemplos por orden para comprobar cuánto generaliza el clasificador.
# Parámetro grupos → muestras agrupadas por clase.
# Llamadas directas según la ruta que se tome → grupos.items, len, max, round, x_train.extend, y_train.extend,
# x_test.extend, y_test.extend, ValueError, np.asarray(x_train, dtype=np.float32).astype, np.asarray,
# np.asarray(x_test, dtype=np.float32).astype, defaultdict, Counter, np.einsum, range, np.argmin, zip, dict,
# sorted, por_clase.items, confusiones.most_common.
# Retornos explícitos → {'entrenamiento': len(train), 'prueba': len(prueba), 'aciertos': aciertos,
# 'exactitud':…
def evaluar_holdout(grupos):
    # L69 · Documentación original de evaluar_holdout.
    # L71 · Parte del texto de varias líneas iniciado en la línea 69.
    # L72 · Parte del texto de varias líneas iniciado en la línea 69.
    # L73 · Parte del texto de varias líneas iniciado en la línea 69.
    # L74 · Parte del texto de varias líneas iniciado en la línea 69.
    """Reserva el último ~20% de cada clase según el orden del CSV.

    No es una separación por persona ni por sesión: no hay esos identificadores.
    Los vecinos se comparan en precisión float64 tras cargar los datos float32,
    como una referencia 1-NN reproducible, sin cambiar el modelo publicado.
    """
    # Usa «([], [], [], [])». Asigna el resultado a «(x_train, y_train, x_test, y_test)».
    x_train, y_train, x_test, y_test = [], [], [], []
    # Recorre «grupos.items()» y asigna cada elemento a «(clase, filas)».
    for clase, filas in grupos.items():
        # Cuenta los elementos mediante «len» con «filas». Asigna el resultado a «n».
        n = len(filas)
        # Elige «max(1, round(n * 0.2))» si se cumple «n > 1» y en otro caso usa «0». Asigna el resultado a
        # «cantidad».
        cantidad = max(1, round(n * 0.2)) if n > 1 else 0
        # Calcula la diferencia entre «n» y «cantidad». Asigna el resultado a «corte».
        corte = n - cantidad
        # Agrega a «x_train» los elementos de «filas[:corte]». Llamadas de esta línea →
        # x_train.extend(filas[:corte]).
        x_train.extend(filas[:corte])
        # Agrega a «y_train» los elementos de «[clase] * corte». Llamadas de esta línea →
        # y_train.extend([clase] * corte).
        y_train.extend([clase] * corte)
        # Agrega a «x_test» los elementos de «filas[corte:]». Llamadas de esta línea →
        # x_test.extend(filas[corte:]).
        x_test.extend(filas[corte:])
        # Agrega a «y_test» los elementos de «[clase] * cantidad». Llamadas de esta línea →
        # y_test.extend([clase] * cantidad).
        y_test.extend([clase] * cantidad)
    # Entra en esta rama si se cumple «not x_test or not x_train».
    if not x_test or not x_train:
        # Interrumpe el flujo y comunica «ValueError('Se requieren datos de entrenamiento y prueba.')».
        raise ValueError("Se requieren datos de entrenamiento y prueba.")
    # Convierte el tipo de los elementos del arreglo mediante «np.asarray(x_train, dtype=np.float32).astype»
    # con «np.float64». Asigna el resultado a «train».
    train = np.asarray(x_train, dtype=np.float32).astype(np.float64)
    # Convierte el tipo de los elementos del arreglo mediante «np.asarray(x_test, dtype=np.float32).astype»
    # con «np.float64». Asigna el resultado a «prueba».
    prueba = np.asarray(x_test, dtype=np.float32).astype(np.float64)
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «y_train». Asigna el resultado a
    # «etiquetas».
    etiquetas = np.asarray(y_train)
    # Llama a «defaultdict» con «lambda: {'aciertos': 0, 'total': 0}». Asigna el resultado a «por_clase».
    por_clase = defaultdict(lambda: {"aciertos": 0, "total": 0})
    # Llama a «Counter» sin pasar argumentos. Asigna el resultado a «confusiones».
    confusiones = Counter()
    # Asigna «0» a «aciertos».
    aciertos = 0
    # Trabajar en lotes pequeños sin generar una matriz global NxN.
    # Llama a «np.einsum» con «'ij,ij->i', train, train». Asigna el resultado a «normas».
    normas = np.einsum("ij,ij->i", train, train)
    # Recorre «range(0, len(prueba), 64)» y asigna cada elemento a «inicio».
    for inicio in range(0, len(prueba), 64):
        # Lee de «prueba» la selección «inicio:inicio + 64». Asigna el resultado a «lote».
        lote = prueba[inicio:inicio + 64]
        # Calcula la diferencia entre «normas[None, :] + np.einsum('ij,ij->i', lote, lote)[:, None]» y «2.0 *
        # (lote @ train.T)». Asigna el resultado a «d».
        d = (
            # Continúa la expresión de evaluar_holdout con «normas[None, :] + np.einsum("ij,ij->i", lote,
            # lote)[:, None]».
            normas[None, :] + np.einsum("ij,ij->i", lote, lote)[:, None]
            # Continúa la expresión de evaluar_holdout con «- 2.0 * (lote @ train.T)».
            - 2.0 * (lote @ train.T)
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Lee de «etiquetas» la selección «np.argmin(d, axis=1)». Asigna el resultado a «predicciones».
        predicciones = etiquetas[np.argmin(d, axis=1)]
        # Recorre «zip(y_test[inicio:inicio + len(lote)], predicciones)» y asigna cada elemento a «(real,
        # prediccion)».
        for real, prediccion in zip(y_test[inicio:inicio + len(lote)], predicciones):
            # Suma o incorpora «1» y actualiza «por_clase[real]['total']».
            por_clase[real]["total"] += 1
            # Entra en esta rama si se cumple «real == prediccion».
            if real == prediccion:
                # Suma o incorpora «1» y actualiza «por_clase[real]['aciertos']».
                por_clase[real]["aciertos"] += 1
                # Suma o incorpora «1» y actualiza «aciertos».
                aciertos += 1
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Suma o incorpora «1» y actualiza «confusiones[f'{real}→{prediccion}']».
                confusiones[f"{real}→{prediccion}"] += 1
    # Entrega «{'entrenamiento': len(train), 'prueba': len(prueba), 'aciertos': aciertos, 'exactitud':…» al
    # código que llamó a la función.
    return {
        # Guarda en la clave «'entrenamiento'» el valor «len(train)».
        "entrenamiento": len(train),
        # Guarda en la clave «'prueba'» el valor «len(prueba)».
        "prueba": len(prueba),
        # Guarda en la clave «'aciertos'» el valor «aciertos».
        "aciertos": aciertos,
        # Guarda en la clave «'exactitud'» el valor «aciertos / len(prueba)».
        "exactitud": aciertos / len(prueba),
        # Guarda en la clave «'por_clase'» el valor «dict(sorted(por_clase.items()))».
        "por_clase": dict(sorted(por_clase.items())),
        # Guarda en la clave «'confusiones_principales'» el valor «dict(confusiones.most_common(10))».
        "confusiones_principales": dict(confusiones.most_common(10)),
    # Termina la expresión abierta en las líneas anteriores.
    }


# main — Lee las opciones de auditoría y presenta el informe.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, print, json.dumps, auditar.
# Al terminar normalmente devuelve None.
def main():
    # Llama a «argparse.ArgumentParser» con «description='Auditoría de dataset LSC.'». Asigna el resultado a
    # «parser».
    parser = argparse.ArgumentParser(description="Auditoría de dataset LSC.")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--holdout', action='store_true', help='Medir holdout ordinal 1-NN.'».
    parser.add_argument("--holdout", action="store_true", help="Medir holdout ordinal 1-NN.")
    # Lee y valida las opciones de consola mediante «parser.parse_args». Asigna el resultado a «args».
    args = parser.parse_args()
    # Escribe en la salida «json.dumps(auditar(evaluar=args.holdout), ind…». Llamadas de esta línea →
    # print(json.dumps(auditar(evaluar=args.holdout), ind…).
    print(json.dumps(auditar(evaluar=args.holdout), indent=2, ensure_ascii=False))


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «main» sin pasar argumentos.
    main()
