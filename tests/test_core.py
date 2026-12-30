# Documentación original de test_core.py.
"""Pruebas offline de rutas, normalización y clasificación (sin cámara)."""

# Carga importlib.util para usarlo en este ámbito.
import importlib.util
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa Path desde pathlib.
from pathlib import Path
# Importa SimpleNamespace desde types.
from types import SimpleNamespace
# Importa patch desde unittest.mock.
from unittest.mock import patch

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa ClasificadorLSC, normalizar_landmarks desde application.lsc.lsc_clasificador.
from application.lsc.lsc_clasificador import ClasificadorLSC, normalizar_landmarks
# Importa PROJECT_ROOT, MODELS_DIR, DATASETS_DIR desde core.paths.
from core.paths import PROJECT_ROOT, MODELS_DIR, DATASETS_DIR
# Importa dataset, entrenar_lsc, auditar_lsc desde training.
from training import dataset, entrenar_lsc, auditar_lsc
# Importa MODOS desde main.
from main import MODOS


# CoreTests — Agrupa los casos que comprueban core.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_rutas, test_modulos_del_lanzador, test_normalizar, test_1nn_y_modelo,
# test_entrenamiento_offline.
class CoreTests(unittest.TestCase):
    # CoreTests.test_rutas — Comprueba el siguiente comportamiento. Rutas del proyecto.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, Path(__file__).resolve, Path, len.
    # Al terminar normalmente devuelve None.
    def test_rutas(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «PROJECT_ROOT,
        # Path(__file__).resolve().parent.parent».
        self.assertEqual(PROJECT_ROOT, Path(__file__).resolve().parent.parent)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «MODELS_DIR,
        # PROJECT_ROOT / 'models'».
        self.assertEqual(MODELS_DIR, PROJECT_ROOT / "models")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «dataset.RUTA_DATOS, DATASETS_DIR / 'datos_lsc.csv'».
        self.assertEqual(dataset.RUTA_DATOS, DATASETS_DIR / "datos_lsc.csv")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «len(dataset.COLUMNAS), 65».
        self.assertEqual(len(dataset.COLUMNAS), 65)

    # CoreTests.test_modulos_del_lanzador — Comprueba el siguiente comportamiento. Módulos registrados.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → MODOS.items, self.assertIsNotNone,
    # importlib.util.find_spec.
    # Al terminar normalmente devuelve None.
    def test_modulos_del_lanzador(self):
        # Recorre «MODOS.items()» y asigna cada elemento a «(nombre, (modulo, _))».
        for nombre, (modulo, _) in MODOS.items():
            # Llama a «self.assertIsNotNone» con «importlib.util.find_spec(modulo), nombre».
            self.assertIsNotNone(importlib.util.find_spec(modulo), nombre)

    # CoreTests.test_normalizar — Comprueba el siguiente comportamiento. Normalización de puntos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → SimpleNamespace, range, normalizar_landmarks,
    # self.assertEqual, np.testing.assert_allclose, self.assertTrue, np.isfinite(vector).all, np.isfinite.
    # Al terminar normalmente devuelve None.
    def test_normalizar(self):
        # Recorre «range(21)» usando «i» para producir «SimpleNamespace(x=i / 30, y=i / 50, z=0.0)». Asigna el
        # resultado a «puntos».
        puntos = [SimpleNamespace(x=i / 30, y=i / 50, z=0.0) for i in range(21)]
        # Llama a «normalizar_landmarks» con «puntos_mano ← puntos, ancho ← 640, alto ← 480». Asigna el
        # resultado a «vector».
        vector = normalizar_landmarks(puntos, 640, 480)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «vector.shape,
        # (63,)».
        self.assertEqual(vector.shape, (63,))
        # Compara arreglos con tolerancia al redondeo mediante «np.testing.assert_allclose» con «vector[:3],
        # 0.0».
        np.testing.assert_allclose(vector[:3], 0.0)
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «np.isfinite(vector).all()».
        self.assertTrue(np.isfinite(vector).all())

    # CoreTests.test_1nn_y_modelo — Comprueba el siguiente comportamiento. Vecino más cercano y carga de
    # modelo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → np.zeros, np.ones, np.array, ClasificadorLSC,
    # self.assertEqual, clasificador.predecir, tempfile.TemporaryDirectory, Path, np.savez_compressed,
    # ClasificadorLSC.cargar(ruta).predecir, ClasificadorLSC.cargar.
    # Al terminar normalmente devuelve None.
    def test_1nn_y_modelo(self):
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «63, dtype=np.float32». Asigna el
        # resultado a «a».
        a = np.zeros(63, dtype=np.float32)
        # Llama a «np.ones» con «63, dtype=np.float32». Asigna el resultado a «b».
        b = np.ones(63, dtype=np.float32)
        # Construye un arreglo con los datos recibidos mediante «np.array» con «['a', 'b']». Asigna el
        # resultado a «etiquetas».
        etiquetas = np.array(["a", "b"])
        # Construye un arreglo con los datos recibidos mediante «np.array» con «[a, b]». Asigna el resultado a
        # «x».
        x = np.array([a, b])
        # Llama a «ClasificadorLSC» con «caracteristicas ← x, etiquetas». Asigna el resultado a
        # «clasificador».
        clasificador = ClasificadorLSC(x, etiquetas)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «clasificador.predecir(a), 'a'».
        self.assertEqual(clasificador.predecir(a), "a")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «clasificador.predecir(b), 'b'».
        self.assertEqual(clasificador.predecir(b), "b")
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as carpeta:
            # Forma la ruta «Path(carpeta) / 'modelo.npz'». Asigna el resultado a «ruta».
            ruta = Path(carpeta) / "modelo.npz"
            # Guarda las matrices comprimidas en un archivo NPZ mediante «np.savez_compressed» con «ruta,
            # caracteristicas=x, etiquetas=etiquetas».
            np.savez_compressed(ruta, caracteristicas=x, etiquetas=etiquetas)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «ClasificadorLSC.cargar(ruta).predecir(b), 'b'».
            self.assertEqual(ClasificadorLSC.cargar(ruta).predecir(b), "b")

    # CoreTests.test_entrenamiento_offline — Comprueba el siguiente comportamiento. Entrenamiento sin cámara.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, ruta_csv.open,
    # csv.writer, writer.writerow, range, auditar_lsc.auditar, self.assertEqual, patch.object,
    # entrenar_lsc.entrenar, self.assertTrue, ruta_modelo.is_file,
    # ClasificadorLSC.cargar(ruta_modelo).predecir, ClasificadorLSC.cargar, np.ones.
    # Al terminar normalmente devuelve None.
    def test_entrenamiento_offline(self):
        # Carga csv para usarlo en este ámbito.
        import csv
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as carpeta:
            # Llama a «Path» con «carpeta». Asigna el resultado a «carpeta».
            carpeta = Path(carpeta)
            # Forma la ruta «carpeta / 'ejemplo.csv'». Asigna el resultado a «ruta_csv».
            ruta_csv = carpeta / "ejemplo.csv"
            # Forma la ruta «carpeta / 'modelo.npz'». Asigna el resultado a «ruta_modelo».
            ruta_modelo = carpeta / "modelo.npz"
            # Usa «ruta_csv.open('w', encoding='utf-8', newline='')» durante el bloque y ejecuta su salida
            # incluso si hay un error.
            with ruta_csv.open("w", encoding="utf-8", newline="") as salida:
                # Llama a «csv.writer» con «salida». Asigna el resultado a «writer».
                writer = csv.writer(salida)
                # Llama a «writer.writerow» con «dataset.COLUMNAS».
                writer.writerow(dataset.COLUMNAS)
                # Recorre «(('a', 0.0), ('b', 1.0))» y asigna cada elemento a «(etiqueta, valor)».
                for etiqueta, valor in (("a", 0.0), ("b", 1.0)):
                    # Recorre «range(5)» y asigna cada elemento a «_».
                    for _ in range(5):
                        # Llama a «writer.writerow» con «[etiqueta, 0.9] + [valor] * 63».
                        writer.writerow([etiqueta, 0.9] + [valor] * 63)
            # Llama a «auditar_lsc.auditar» con «ruta_csv, evaluar=True». Asigna el resultado a «auditoria».
            auditoria = auditar_lsc.auditar(ruta_csv, evaluar=True)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «auditoria['filas_validas'], 10».
            self.assertEqual(auditoria['filas_validas'], 10)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «auditoria['holdout_ordinal']['aciertos'], 2».
            self.assertEqual(auditoria['holdout_ordinal']['aciertos'], 2)
            # Usa «patch.object(entrenar_lsc, 'RUTA_DATOS', ruta_csv)» durante el bloque y ejecuta su salida
            # incluso si hay un error.
            with patch.object(entrenar_lsc, "RUTA_DATOS", ruta_csv), patch.object(
                # Pasa «ruta_modelo» a «patch.object».
                entrenar_lsc, "RUTA_MODELO", ruta_modelo
            # Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
            ):
                # Llama a «entrenar_lsc.entrenar» sin pasar argumentos.
                entrenar_lsc.entrenar()
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «ruta_modelo.is_file()».
            self.assertTrue(ruta_modelo.is_file())
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «ClasificadorLSC.cargar(ruta_modelo).predecir(…, 'b'». Llamadas de esta línea → np.ones(63).
            self.assertEqual(ClasificadorLSC.cargar(ruta_modelo).predecir(np.ones(63)), "b")
