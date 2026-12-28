"""Rutas del proyecto, independientes del directorio de trabajo actual."""

from pathlib import Path
import sys

PROJECT_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
MODELS_DIR = PROJECT_ROOT / "models"
DATASETS_DIR = PROJECT_ROOT / "training" / "datasets"
