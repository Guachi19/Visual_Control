import tempfile
import unittest
from pathlib import Path

import numpy as np

from training.benchmark_lsc70 import benchmark, prepare
from training.overnight import run


# Define el objeto de prueba LSC70BenchmarkTest.
class LSC70BenchmarkTest(unittest.TestCase):
    # Crea datos controlados para detectar contaminación entre conjuntos.
    def dataset(self, path, leak=False):
        rng = np.random.default_rng(12)
        labels = np.tile(["a", "b", "g"], 3)
        people = np.repeat(["P1", "P2", "P3"], 3)
        if leak:
            people[3] = "P1"
        split = np.repeat(["train", "validation", "test"], 3)
        features = np.full((9, 6, 2, 63), np.nan, dtype=np.float32)
        points = np.full((9, 6, 2, 21, 3), np.nan, dtype=np.float32)
        valid = np.zeros((9, 6, 2), dtype=bool)
        for i in range(9):
            features[i, :, 0] = i % 3 + rng.normal(0, .02, (6, 63))
            points[i, :, 0] = .2
            points[i, :, 0, 5, 0] = .4
            valid[i, :, 0] = True
        np.savez(path, labels=labels, participants=people, split=split,
                 features=features, landmarks=points, valid_mask=valid,
                 image_sizes=np.full((9, 6, 2), 640),
                 hand_slots=["Der", "Izq"])

    # Comprueba el siguiente comportamiento. Artefactos de la comparación.
    def test_benchmark_and_artifacts(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dataset = root / "data.npz"
            self.dataset(dataset)
            report = benchmark(dataset, root / "results")
            self.assertEqual(report["audit"]["utiles"], 9)
            for route, count in [("static", 2), ("temporal", 3)]:
                winner = report["experiments"][route]["winner"]
                self.assertEqual(winner["test"]["samples"], count)
                self.assertTrue((root / "results" / winner["artifact"]).is_file())

    # Comprueba el siguiente comportamiento. Detección de participantes repetidos entre
    # conjuntos.
    def test_participant_leak_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            dataset = Path(folder) / "data.npz"
            self.dataset(dataset, leak=True)
            with self.assertRaisesRegex(ValueError, "Fuga"):
                prepare(dataset)

    # Comprueba el siguiente comportamiento. Reutilización de datos en el proceso nocturno.
    def test_overnight_reuses_dataset(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dataset = root / "data.npz"
            self.dataset(dataset)
            self.assertEqual(run(.05, dataset, root / "run"), 0)
            self.assertTrue((root / "run" / "benchmark.json").is_file())
            self.assertFalse((root / "run" / "import.log").exists())

    # Comprueba el siguiente comportamiento. Límite de tiempo del proceso.
    def test_budget_timeout(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            dataset = root / "data.npz"
            self.dataset(dataset)
            self.assertEqual(run(0.000001, dataset, root / "run"), 1)
            self.assertIn('"timeout"', (root / "run" / "status.json").read_text())
