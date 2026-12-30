"""Interfaz de escritorio y contratos de integración de Visual Control."""

from pathlib import Path

VERSION = "0.1.1"
LSC_ENABLED = not (Path(__file__).resolve().parent.parent / "desktop-release").is_file()
