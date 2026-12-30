"""Pruebas offline de rutas, normalización y clasificación (sin cámara)."""

import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from application.lsc.lsc_clasificador import ClasificadorLSC, normalizar_landmarks
from core.paths import PROJECT_ROOT, MODELS_DIR, DATASETS_DIR
from training import dataset, entrenar_lsc, auditar_lsc
from main import MODOS


# Agrupa los casos que comprueban core.
class CoreTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Rutas del proyecto.
    def test_rutas(self):
        self.assertEqual(PROJECT_ROOT, Path(__file__).resolve().parent.parent)
        self.assertEqual(MODELS_DIR, PROJECT_ROOT / "models")
        self.assertEqual(dataset.RUTA_DATOS, DATASETS_DIR / "datos_lsc.csv")
        self.assertEqual(len(dataset.COLUMNAS), 65)

    # Comprueba el siguiente comportamiento. Módulos registrados.
    def test_modulos_del_lanzador(self):
        for nombre, (modulo, _) in MODOS.items():
            self.assertIsNotNone(importlib.util.find_spec(modulo), nombre)

    # Comprueba el siguiente comportamiento. Normalización de puntos.
    def test_normalizar(self):
        puntos = [SimpleNamespace(x=i / 30, y=i / 50, z=0.0) for i in range(21)]
        vector = normalizar_landmarks(puntos, 640, 480)
        self.assertEqual(vector.shape, (63,))
        np.testing.assert_allclose(vector[:3], 0.0)
        self.assertTrue(np.isfinite(vector).all())

    # Comprueba el siguiente comportamiento. Vecino más cercano y carga de modelo.
    def test_1nn_y_modelo(self):
        a = np.zeros(63, dtype=np.float32)
        b = np.ones(63, dtype=np.float32)
        etiquetas = np.array(["a", "b"])
        x = np.array([a, b])
        clasificador = ClasificadorLSC(x, etiquetas)
        self.assertEqual(clasificador.predecir(a), "a")
        self.assertEqual(clasificador.predecir(b), "b")
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "modelo.npz"
            np.savez_compressed(ruta, caracteristicas=x, etiquetas=etiquetas)
            self.assertEqual(ClasificadorLSC.cargar(ruta).predecir(b), "b")

    # Comprueba el siguiente comportamiento. Entrenamiento sin cámara.
    def test_entrenamiento_offline(self):
        import csv
        with tempfile.TemporaryDirectory() as carpeta:
            carpeta = Path(carpeta)
            ruta_csv = carpeta / "ejemplo.csv"
            ruta_modelo = carpeta / "modelo.npz"
            with ruta_csv.open("w", encoding="utf-8", newline="") as salida:
                writer = csv.writer(salida)
                writer.writerow(dataset.COLUMNAS)
                for etiqueta, valor in (("a", 0.0), ("b", 1.0)):
                    for _ in range(5):
                        writer.writerow([etiqueta, 0.9] + [valor] * 63)
            auditoria = auditar_lsc.auditar(ruta_csv, evaluar=True)
            self.assertEqual(auditoria['filas_validas'], 10)
            self.assertEqual(auditoria['holdout_ordinal']['aciertos'], 2)
            with patch.object(entrenar_lsc, "RUTA_DATOS", ruta_csv), patch.object(
                entrenar_lsc, "RUTA_MODELO", ruta_modelo
            ):
                entrenar_lsc.entrenar()
            self.assertTrue(ruta_modelo.is_file())
            self.assertEqual(ClasificadorLSC.cargar(ruta_modelo).predecir(np.ones(63)), "b")
