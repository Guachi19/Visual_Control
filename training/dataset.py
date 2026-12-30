"""Esquema compartido de datos LSC, sin dependencias de cámara."""

from core.paths import DATASETS_DIR

RUTA_DATOS = DATASETS_DIR / "datos_lsc.csv"
# El esquema guarda primero la clase y confianza, después XYZ para cada uno de los 21 puntos.
COLUMNAS = ["etiqueta", "confianza"] + [
    f"{eje}{indice}"
    for indice in range(21)
    for eje in ("x", "y", "z")
]
