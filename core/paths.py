# Documentación original de paths.py.
"""Rutas del proyecto, independientes del directorio de trabajo actual."""

# Importa Path desde pathlib.
from pathlib import Path
# Carga sys para usarlo en este ámbito.
import sys

# El paquete congelado puede indicar su raíz en _MEIPASS. En desarrollo se parte de la ubicación de este
# archivo.
PROJECT_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
# Forma la ruta «PROJECT_ROOT / 'models'». Asigna el resultado a «MODELS_DIR».
MODELS_DIR = PROJECT_ROOT / "models"
# Forma la ruta «PROJECT_ROOT / 'training' / 'datasets'». Asigna el resultado a «DATASETS_DIR».
DATASETS_DIR = PROJECT_ROOT / "training" / "datasets"
