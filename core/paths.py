"""Rutas del proyecto, independientes del directorio de trabajo actual."""

from pathlib import Path

# Identifica la raíz de Training desde la ubicación de este módulo para encontrar los modelos y
# las muestras.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
DATASETS_DIR = PROJECT_ROOT / "training" / "datasets"
