# Documentación original de paths.py.
"""Rutas del proyecto, independientes del directorio de trabajo actual."""

# Importa Path desde pathlib.
from pathlib import Path

# Identifica la raíz de Training desde la ubicación de este módulo para encontrar los modelos y las muestras.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
# Forma la ruta «PROJECT_ROOT / 'models'». Asigna el resultado a «MODELS_DIR».
MODELS_DIR = PROJECT_ROOT / "models"
# Forma la ruta «PROJECT_ROOT / 'training' / 'datasets'». Asigna el resultado a «DATASETS_DIR».
DATASETS_DIR = PROJECT_ROOT / "training" / "datasets"
