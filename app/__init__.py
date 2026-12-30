# Documentación original de __init__.py.
"""Interfaz de escritorio y contratos de integración de Visual Control."""

# Importa Path desde pathlib.
from pathlib import Path

# La versión del programa se reutiliza al nombrar los artefactos de Windows.
VERSION = "0.1.1"
# La marca desktop-release excluye el modo LSC de la distribución de escritorio.
LSC_ENABLED = not (Path(__file__).resolve().parent.parent / "desktop-release").is_file()
