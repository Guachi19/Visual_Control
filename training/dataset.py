# Documentación original de dataset.py.
"""Esquema compartido de datos LSC, sin dependencias de cámara."""

# Importa DATASETS_DIR desde core.paths.
from core.paths import DATASETS_DIR

# Forma la ruta «DATASETS_DIR / 'datos_lsc.csv'». Asigna el resultado a «RUTA_DATOS».
RUTA_DATOS = DATASETS_DIR / "datos_lsc.csv"
# El esquema guarda primero la clase y confianza, después XYZ para cada uno de los 21 puntos.
COLUMNAS = ["etiqueta", "confianza"] + [
    # Continúa la expresión de dataset.py con «f"{eje}{indice}"».
    f"{eje}{indice}"
    # Continúa la expresión de dataset.py con «for indice in range(21)».
    for indice in range(21)
    # Continúa la expresión de dataset.py con «for eje in ("x", "y", "z")».
    for eje in ("x", "y", "z")
# Termina la expresión abierta en las líneas anteriores.
]
