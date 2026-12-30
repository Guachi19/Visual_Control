# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa Path desde pathlib.
from pathlib import Path

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa benchmark, prepare desde training.benchmark_lsc70.
from training.benchmark_lsc70 import benchmark, prepare
# Importa run desde training.overnight.
from training.overnight import run


# LSC70BenchmarkTest — Define el objeto de prueba LSC70BenchmarkTest.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → dataset, test_benchmark_and_artifacts, test_participant_leak_rejected,
# test_overnight_reuses_dataset, test_budget_timeout.
class LSC70BenchmarkTest(unittest.TestCase):
    # LSC70BenchmarkTest.dataset — Crea datos controlados para detectar contaminación entre conjuntos.
    # Parámetro path → ruta en el sistema de archivos.
    # Parámetro leak por defecto False → interviene en «if leak:».
    # Llamadas directas según la ruta que se tome → np.random.default_rng, np.tile, np.repeat, np.full,
    # np.zeros, range, rng.normal, np.savez.
    # Al terminar normalmente devuelve None.
    def dataset(self, path, leak=False):
        # Llama a «np.random.default_rng» con «12». Asigna el resultado a «rng».
        rng = np.random.default_rng(12)
        # Llama a «np.tile» con «['a', 'b', 'g'], 3». Asigna el resultado a «labels».
        labels = np.tile(["a", "b", "g"], 3)
        # Llama a «np.repeat» con «['P1', 'P2', 'P3'], 3». Asigna el resultado a «people».
        people = np.repeat(["P1", "P2", "P3"], 3)
        # Entra en esta rama si se cumple «leak».
        if leak:
            # Asigna «'P1'» a «people[3]».
            people[3] = "P1"
        # Llama a «np.repeat» con «['train', 'validation', 'test'], 3». Asigna el resultado a «split».
        split = np.repeat(["train", "validation", "test"], 3)
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(9, 6, 2, 63), np.nan,
        # dtype=np.float32». Asigna el resultado a «features».
        features = np.full((9, 6, 2, 63), np.nan, dtype=np.float32)
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(9, 6, 2, 21, 3), np.nan,
        # dtype=np.float32». Asigna el resultado a «points».
        points = np.full((9, 6, 2, 21, 3), np.nan, dtype=np.float32)
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «(9, 6, 2), dtype=bool». Asigna el
        # resultado a «valid».
        valid = np.zeros((9, 6, 2), dtype=bool)
        # Recorre «range(9)» y asigna cada elemento a «i».
        for i in range(9):
            # Combina «i % 3» y «rng.normal(0, 0.02, (6, 63))». Asigna el resultado a «features[i, :, 0]».
            features[i, :, 0] = i % 3 + rng.normal(0, .02, (6, 63))
            # Asigna «0.2» a «points[i, :, 0]».
            points[i, :, 0] = .2
            # Asigna «0.4» a «points[i, :, 0, 5, 0]».
            points[i, :, 0, 5, 0] = .4
            # Asigna «True» a «valid[i, :, 0]».
            valid[i, :, 0] = True
        # Llama a «np.savez» con «path, labels=labels, participants=people, split=split, features=features,
        # landmarks=points, valid_mask=valid, image_sizes=np.full((9, 6, 2), 640), hand_slots=['Der', 'Izq']».
        np.savez(path, labels=labels, participants=people, split=split,
                 # Pasa el argumento valid_mask = «valid» a «np.savez».
                 features=features, landmarks=points, valid_mask=valid,
                 # Pasa el argumento image_sizes = «np.full((9, 6, 2), 640)» a «np.savez».
                 image_sizes=np.full((9, 6, 2), 640),
                 # Pasa el argumento hand_slots = «['Der', 'Izq']» a «np.savez».
                 hand_slots=["Der", "Izq"])

    # LSC70BenchmarkTest.test_benchmark_and_artifacts — Comprueba el siguiente comportamiento. Artefactos de
    # la comparación.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.dataset,
    # benchmark, self.assertEqual, self.assertTrue, (root / 'results' / winner['artifact']).is_file.
    # Al terminar normalmente devuelve None.
    def test_benchmark_and_artifacts(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root = Path(folder)
            # Forma la ruta «root / 'data.npz'». Asigna el resultado a «dataset».
            dataset = root / "data.npz"
            # Llama a «self.dataset» con «path ← dataset».
            self.dataset(dataset)
            # Llama a «benchmark» con «dataset, output ← root / 'results'». Asigna el resultado a «report».
            report = benchmark(dataset, root / "results")
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['audit']['utiles'], 9».
            self.assertEqual(report["audit"]["utiles"], 9)
            # Recorre «[('static', 2), ('temporal', 3)]» y asigna cada elemento a «(route, count)».
            for route, count in [("static", 2), ("temporal", 3)]:
                # Lee de «report['experiments'][route]» la selección «'winner'». Asigna el resultado a
                # «winner».
                winner = report["experiments"][route]["winner"]
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «winner['test']['samples'], count».
                self.assertEqual(winner["test"]["samples"], count)
                # Exige que la condición sea verdadera mediante «self.assertTrue» con «(root / 'results' /
                # winner['artifact']).is_fi…». Llamadas de esta línea → (root / 'results' /
                # winner['artifact']).is_file().
                self.assertTrue((root / "results" / winner["artifact"]).is_file())

    # LSC70BenchmarkTest.test_participant_leak_rejected — Comprueba el siguiente comportamiento. Detección de
    # participantes repetidos entre conjuntos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.dataset,
    # self.assertRaisesRegex, prepare.
    # Al terminar normalmente devuelve None.
    def test_participant_leak_rejected(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Forma la ruta «Path(folder) / 'data.npz'». Asigna el resultado a «dataset».
            dataset = Path(folder) / "data.npz"
            # Llama a «self.dataset» con «path ← dataset, leak=True».
            self.dataset(dataset, leak=True)
            # Usa «self.assertRaisesRegex(ValueError, 'Fuga')» durante el bloque y ejecuta su salida incluso
            # si hay un error.
            with self.assertRaisesRegex(ValueError, "Fuga"):
                # Llama a «prepare» con «dataset».
                prepare(dataset)

    # LSC70BenchmarkTest.test_overnight_reuses_dataset — Comprueba el siguiente comportamiento. Reutilización
    # de datos en el proceso nocturno.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.dataset,
    # self.assertEqual, run, self.assertTrue, (root / 'run' / 'benchmark.json').is_file, self.assertFalse,
    # (root / 'run' / 'import.log').exists.
    # Al terminar normalmente devuelve None.
    def test_overnight_reuses_dataset(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root = Path(folder)
            # Forma la ruta «root / 'data.npz'». Asigna el resultado a «dataset».
            dataset = root / "data.npz"
            # Llama a «self.dataset» con «path ← dataset».
            self.dataset(dataset)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «run(0.05,
            # dataset, root / 'run'), 0».
            self.assertEqual(run(.05, dataset, root / "run"), 0)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «(root / 'run' /
            # 'benchmark.json').is_file()».
            self.assertTrue((root / "run" / "benchmark.json").is_file())
            # Exige que la condición sea falsa mediante «self.assertFalse» con «(root / 'run' /
            # 'import.log').exists()».
            self.assertFalse((root / "run" / "import.log").exists())

    # LSC70BenchmarkTest.test_budget_timeout — Comprueba el siguiente comportamiento. Límite de tiempo del
    # proceso.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.dataset,
    # self.assertEqual, run, self.assertIn, (root / 'run' / 'status.json').read_text.
    # Al terminar normalmente devuelve None.
    def test_budget_timeout(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root = Path(folder)
            # Forma la ruta «root / 'data.npz'». Asigna el resultado a «dataset».
            dataset = root / "data.npz"
            # Llama a «self.dataset» con «path ← dataset».
            self.dataset(dataset)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «run(1e-06, dataset, root / 'run'), 1».
            self.assertEqual(run(0.000001, dataset, root / "run"), 1)
            # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'"timeout"', (root /
            # 'run' / 'status.json').read_text()».
            self.assertIn('"timeout"', (root / "run" / "status.json").read_text())
