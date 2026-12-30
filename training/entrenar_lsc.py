# Documentación original de entrenar_lsc.py.
"""Entrena y evalúa el clasificador LSC a partir del CSV de landmarks."""

# Carga csv para usarlo en este ámbito.
import csv
# Importa Counter desde collections.
from collections import Counter

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa COLUMNAS, RUTA_DATOS desde training.dataset.
from training.dataset import COLUMNAS, RUTA_DATOS
# Importa NUM_CARACTERISTICAS, RUTA_MODELO, ClasificadorLSC desde application.lsc.lsc_clasificador.
from application.lsc.lsc_clasificador import NUM_CARACTERISTICAS, RUTA_MODELO, ClasificadorLSC

# Asigna «42» a «RNG_SEMILLA».
RNG_SEMILLA = 42
# Asigna «0.2» a «FRACCION_PRUEBA».
FRACCION_PRUEBA = 0.2


# cargar_datos — Lee el CSV y separa las etiquetas de las coordenadas numéricas.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → RUTA_DATOS.is_file, FileNotFoundError, RUTA_DATOS.open,
# csv.DictReader, ValueError, enumerate, fila['etiqueta'].strip().lower, fila['etiqueta'].strip, float, range,
# np.isfinite(valores).all, np.isfinite, caracteristicas.append, etiquetas.append, len, np.asarray.
# Retornos explícitos → (np.asarray(caracteristicas, dtype=np.float32), np.asarray(etiquetas, dtype=str)).
def cargar_datos():
    # L16 · Documentación original de cargar_datos.
    # L18 · Parte del texto de varias líneas iniciado en la línea 16.
    # L19 · Parte del texto de varias líneas iniciado en la línea 16.
    # L21 · Parte del texto de varias líneas iniciado en la línea 16.
    # L22 · Parte del texto de varias líneas iniciado en la línea 16.
    # L23 · Parte del texto de varias líneas iniciado en la línea 16.
    # L24 · Parte del texto de varias líneas iniciado en la línea 16.
    """Lee el CSV y valida etiquetas, dimensiones y valores numéricos.

    Returns:
        Tupla ``(caracteristicas, etiquetas)`` en arreglos NumPy.

    Raises:
        FileNotFoundError: Si no existe ``datos_lsc.csv``.
        ValueError: Si el encabezado o alguna fila contiene datos inválidos.
    """
    # Entra en esta rama si se cumple «not RUTA_DATOS.is_file()».
    if not RUTA_DATOS.is_file():
        # Interrumpe el flujo y comunica «FileNotFoundError(f'No se encontro el archivo de datos:
        # {RUTA_DATOS}')».
        raise FileNotFoundError(f"No se encontro el archivo de datos: {RUTA_DATOS}")

    # Usa «[]». Asigna el resultado a «caracteristicas».
    caracteristicas = []
    # Usa «[]». Asigna el resultado a «etiquetas».
    etiquetas = []
    # Usa «RUTA_DATOS.open('r', newline='', encoding='utf-8')» durante el bloque y ejecuta su salida incluso
    # si hay un error.
    with RUTA_DATOS.open("r", newline="", encoding="utf-8") as archivo:
        # Llama a «csv.DictReader» con «archivo». Asigna el resultado a «lector».
        lector = csv.DictReader(archivo)
        # Entra en esta rama si se cumple «lector.fieldnames != COLUMNAS».
        if lector.fieldnames != COLUMNAS:
            # Interrumpe el flujo y comunica «ValueError('El encabezado de datos_lsc.csv no es valido')».
            raise ValueError("El encabezado de datos_lsc.csv no es valido")

        # Recorre «enumerate(lector, start=2)» y asigna cada elemento a «(numero_fila, fila)».
        for numero_fila, fila in enumerate(lector, start=2):
            # Llama a «fila['etiqueta'].strip().lower» sin pasar argumentos. Asigna el resultado a «etiqueta».
            etiqueta = fila["etiqueta"].strip().lower()
            # Entra en esta rama si se cumple «not etiqueta».
            if not etiqueta:
                # Interrumpe el flujo y comunica «ValueError(f'Etiqueta vacia en la fila {numero_fila}')».
                raise ValueError(f"Etiqueta vacia en la fila {numero_fila}")
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Recorre «range(21)» usando «indice» para producir «float(fila[f'{eje}{indice}'])». Asigna el
                # resultado a «valores».
                valores = [
                    # Continúa la expresión de cargar_datos con «float(fila[f"{eje}{indice}"])».
                    float(fila[f"{eje}{indice}"])
                    # Continúa la expresión de cargar_datos con «for indice in range(21)».
                    for indice in range(21)
                    # Continúa la expresión de cargar_datos con «for eje in ("x", "y", "z")».
                    for eje in ("x", "y", "z")
                # Termina la expresión abierta en las líneas anteriores.
                ]
            # Atiende «(KeyError, TypeError, ValueError)» en esta rama.
            except (KeyError, TypeError, ValueError) as error:
                # Interrumpe el flujo y comunica «ValueError(f'Landmarks invalidos en la fila
                # {numero_fila}')».
                raise ValueError(
                    # Pasa «f'Landmarks invalidos en la fila {numero_fila}'» a «ValueError».
                    f"Landmarks invalidos en la fila {numero_fila}"
                # Termina la expresión abierta en las líneas anteriores.
                ) from error
            # Entra en esta rama si se cumple «not np.isfinite(valores).all()».
            if not np.isfinite(valores).all():
                # Interrumpe el flujo y comunica «ValueError(f'Valor no finito en la fila {numero_fila}')».
                raise ValueError(f"Valor no finito en la fila {numero_fila}")
            # Agrega a «caracteristicas» el valor «valores». Llamadas de esta línea →
            # caracteristicas.append(valores).
            caracteristicas.append(valores)
            # Agrega a «etiquetas» el valor «etiqueta». Llamadas de esta línea → etiquetas.append(etiqueta).
            etiquetas.append(etiqueta)

    # Entra en esta rama si se cumple «len(caracteristicas) == 0».
    if len(caracteristicas) == 0:
        # Interrumpe el flujo y comunica «ValueError('No hay ejemplos en datos_lsc.csv')».
        raise ValueError("No hay ejemplos en datos_lsc.csv")
    # Entrega «(np.asarray(caracteristicas, dtype=np.float32), np.asarray(etiquetas, dtype=str))» al código
    # que llamó a la función.
    return (
        # Completa la expresión con «np.asarray(caracteristicas, dtype=np.float32)».
        np.asarray(caracteristicas, dtype=np.float32),
        # Completa la expresión con «np.asarray(etiquetas, dtype=str)».
        np.asarray(etiquetas, dtype=str),
    # Termina la expresión abierta en las líneas anteriores.
    )


# evaluar — Compara predicciones con etiquetas de prueba independientes de los vecinos usados.
# Parámetro caracteristicas → valores numéricos que describen las señas.
# Parámetro etiquetas → clases correspondientes a las muestras.
# Llamadas directas según la ruta que se tome → np.random.default_rng, sorted, set, np.flatnonzero,
# rng.shuffle, len, indices_entrenamiento.extend, max, round, indices_prueba.extend, ValueError,
# ClasificadorLSC, sum, clasificador.predecir.
# Retornos explícitos → (aciertos / len(indices_prueba), len(indices_prueba)).
def evaluar(caracteristicas, etiquetas):
    # L63 · Documentación original de evaluar.
    # L65 · Parte del texto de varias líneas iniciado en la línea 63.
    # L66 · Parte del texto de varias líneas iniciado en la línea 63.
    # L67 · Parte del texto de varias líneas iniciado en la línea 63.
    # L69 · Parte del texto de varias líneas iniciado en la línea 63.
    # L70 · Parte del texto de varias líneas iniciado en la línea 63.
    # L71 · Parte del texto de varias líneas iniciado en la línea 63.
    """Mide exactitud con una división aleatoria estratificada por etiqueta.

    Args:
        caracteristicas: Matriz de ejemplos, con 63 valores por fila.
        etiquetas: Etiquetas alineadas fila por fila con la matriz.

    Returns:
        Tupla con la proporción de aciertos y la cantidad de ejemplos de prueba.
    """
    # Llama a «np.random.default_rng» con «RNG_SEMILLA». Asigna el resultado a «rng».
    rng = np.random.default_rng(RNG_SEMILLA)
    # Usa «[]». Asigna el resultado a «indices_entrenamiento».
    indices_entrenamiento = []
    # Usa «[]». Asigna el resultado a «indices_prueba».
    indices_prueba = []
    # Recorre «sorted(set(etiquetas))» y asigna cada elemento a «etiqueta».
    for etiqueta in sorted(set(etiquetas)):
        # Llama a «np.flatnonzero» con «etiquetas == etiqueta». Asigna el resultado a «indices».
        indices = np.flatnonzero(etiquetas == etiqueta)
        # Llama a «rng.shuffle» con «indices».
        rng.shuffle(indices)
        # Entra en esta rama si se cumple «len(indices) < 2».
        if len(indices) < 2:
            # Agrega a «indices_entrenamiento» los elementos de «indices». Llamadas de esta línea →
            # indices_entrenamiento.extend(indices).
            indices_entrenamiento.extend(indices)
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Selecciona el máximo de «1, round(len(indices) * FRACCION_PRUEBA)». Asigna el resultado a
        # «cantidad_prueba».
        cantidad_prueba = max(1, round(len(indices) * FRACCION_PRUEBA))
        # Agrega a «indices_prueba» los elementos de «indices[:cantidad_prueba]». Llamadas de esta línea →
        # indices_prueba.extend(indices[:cantidad_prueba]).
        indices_prueba.extend(indices[:cantidad_prueba])
        # Agrega a «indices_entrenamiento» los elementos de «indices[cantidad_prueba:]». Llamadas de esta
        # línea → indices_entrenamiento.extend(indices[cantidad_prueba:]).
        indices_entrenamiento.extend(indices[cantidad_prueba:])

    # Entra en esta rama si se cumple «not indices_prueba».
    if not indices_prueba:
        # Interrumpe el flujo y comunica «ValueError('Se necesitan al menos dos ejemplos para evaluar')».
        raise ValueError("Se necesitan al menos dos ejemplos para evaluar")
    # Entra en esta rama si se cumple «not indices_entrenamiento».
    if not indices_entrenamiento:
        # Interrumpe el flujo y comunica «ValueError('No hay ejemplos disponibles para entrenamiento')».
        raise ValueError("No hay ejemplos disponibles para entrenamiento")

    # Llama a «ClasificadorLSC» con «caracteristicas ← caracteristicas[indices_entrenamiento], etiquetas ←
    # etiquetas[indices_entrenamiento]». Asigna el resultado a «clasificador».
    clasificador = ClasificadorLSC(
        # Pasa «caracteristicas[indices_entrenamiento]» a «ClasificadorLSC».
        caracteristicas[indices_entrenamiento],
        # Pasa «etiquetas[indices_entrenamiento]» a «ClasificadorLSC».
        etiquetas[indices_entrenamiento],
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Suma los elementos mediante «sum» con «(clasificador.predecir(caracteristicas[indice…». Asigna el
    # resultado a «aciertos».
    aciertos = sum(
        # Completa la expresión con «clasificador.predecir(caracteristicas[indice]) == etiquetas[indic…».
        clasificador.predecir(caracteristicas[indice]) == etiquetas[indice]
        # Continúa la expresión de evaluar con «for indice in indices_prueba».
        for indice in indices_prueba
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Entrega «(aciertos / len(indices_prueba), len(indices_prueba))» al código que llamó a la función.
    return aciertos / len(indices_prueba), len(indices_prueba)


# entrenar — Prepara las muestras y guarda el clasificador de vecinos para la aplicación.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → cargar_datos, ValueError, evaluar, Counter,
# RUTA_MODELO.parent.mkdir, np.savez_compressed, print, len, sorted, conteos.items.
# Al terminar normalmente devuelve None.
def entrenar():
    # Documentación original de entrenar.
    """Evalúa todos los datos y guarda el modelo final en formato NPZ."""
    # Llama a «cargar_datos» sin pasar argumentos. Asigna el resultado a «(caracteristicas, etiquetas)».
    caracteristicas, etiquetas = cargar_datos()
    # Entra en esta rama si se cumple «caracteristicas.shape[1] != NUM_CARACTERISTICAS».
    if caracteristicas.shape[1] != NUM_CARACTERISTICAS:
        # Interrumpe el flujo y comunica «ValueError('Cada ejemplo debe contener 63 landmarks normalizados')».
        raise ValueError("Cada ejemplo debe contener 63 landmarks normalizados")

    # Llama a «evaluar» con «caracteristicas, etiquetas». Asigna el resultado a «(precision,
    # cantidad_prueba)».
    precision, cantidad_prueba = evaluar(caracteristicas, etiquetas)
    # Llama a «Counter» con «etiquetas». Asigna el resultado a «conteos».
    conteos = Counter(etiquetas)
    # Crea el directorio que recibirá los archivos mediante «RUTA_MODELO.parent.mkdir» con «parents=True,
    # exist_ok=True».
    RUTA_MODELO.parent.mkdir(parents=True, exist_ok=True)
    # Guarda las matrices comprimidas en un archivo NPZ mediante «np.savez_compressed» con «RUTA_MODELO,
    # caracteristicas=caracteristicas, etiquetas=etiquetas».
    np.savez_compressed(
        # Pasa «RUTA_MODELO» a «np.savez_compressed».
        RUTA_MODELO,
        # Pasa el argumento caracteristicas = «caracteristicas» a «np.savez_compressed».
        caracteristicas=caracteristicas,
        # Pasa el argumento etiquetas = «etiquetas» a «np.savez_compressed».
        etiquetas=etiquetas,
    # Termina la expresión abierta en las líneas anteriores.
    )

    # Escribe en la salida «f'Modelo guardado en: {RUTA_MODELO}'». Llamadas de esta línea → print(f'Modelo
    # guardado en: {RUTA_MODELO}').
    print(f"Modelo guardado en: {RUTA_MODELO}")
    # Escribe en la salida «f'Ejemplos para el modelo: {len(etiquetas)}'». Llamadas de esta línea →
    # print(f'Ejemplos para el modelo: {len(etiquetas)}').
    print(f"Ejemplos para el modelo: {len(etiquetas)}")
    # Escribe en la salida «f'Etiquetas: {len(conteos)}'». Llamadas de esta línea → print(f'Etiquetas:
    # {len(conteos)}').
    print(f"Etiquetas: {len(conteos)}")
    # Escribe en la salida «f'Ejemplos de prueba: {cantidad_prueba}'». Llamadas de esta línea →
    # print(f'Ejemplos de prueba: {cantidad_prueba}').
    print(f"Ejemplos de prueba: {cantidad_prueba}")
    # Escribe en la salida «f'Precision de prueba aleatoria: {precision:.…». Llamadas de esta línea →
    # print(f'Precision de prueba aleatoria: {precision:.…).
    print(f"Precision de prueba aleatoria: {precision:.1%}")
    # Escribe en la salida «'Ejemplos por etiqueta:'». Llamadas de esta línea → print('Ejemplos por
    # etiqueta:').
    print("Ejemplos por etiqueta:")
    # Recorre «sorted(conteos.items())» y asigna cada elemento a «(etiqueta, cantidad)».
    for etiqueta, cantidad in sorted(conteos.items()):
        # Escribe en la salida «f' {etiqueta}: {cantidad}'». Llamadas de esta línea → print(f' {etiqueta}:
        # {cantidad}').
        print(f"  {etiqueta}: {cantidad}")
    # Escribe en la salida «'Nota: la precision puede ser optimista si la…». Llamadas de esta línea →
    # print('Nota: la precision puede ser optimista si la…).
    print(
        # Pasa «'Nota: la precision puede ser optimista si las muestras de prueba…» a «print».
        "Nota: la precision puede ser optimista si las muestras de prueba "
        # Continúa la expresión de entrenar con «"se parecen a ejemplos capturados consecutivamente."».
        "se parecen a ejemplos capturados consecutivamente."
    # Termina la expresión abierta en las líneas anteriores.
    )


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «entrenar» sin pasar argumentos.
    entrenar()
