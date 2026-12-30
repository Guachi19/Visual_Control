"""Pruebas del importador sin utilizar cámara o dataset externo."""
import tempfile
import unittest
from pathlib import Path

import numpy as np

from training.importers.lsc70 import (
    locate_subset, scan_sequences, participant_splits, parse_frame_index,
    save_npz_atomic,
)


# Agrupa los casos que comprueban lsc70 importer.
class Lsc70Tests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Orden y unicidad de seis imágenes.
    def test_seis_imagenes_ordenadas_y_no_duplicacion(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "LSC70"
            for subset in ("LSC70AN", "LSC70ANH", "LSC70W"):
                for label in ("A", "Ñ", "2"):
                    target = root / subset / "Per01" / label
                    target.mkdir(parents=True)
                    for index in (6, 3, 4, 1, 5, 2):
                        (target / f"Per01{label}{index}.jpg").touch()
            incomplete = root / "LSC70AN" / "Per02" / "B"
            incomplete.mkdir(parents=True)
            (incomplete / "Per02B1.jpg").touch()
            seqs, report = scan_sequences(locate_subset(root))
            self.assertEqual(len(seqs), 3)
            self.assertEqual(report["images_found"], 19)
            self.assertEqual(report["labels"], {"2": 1, "a": 1, "ñ": 1})
            self.assertEqual(len(report["incomplete_sequences"]), 1)
            self.assertTrue(all(s.indices == (1, 2, 3, 4, 5, 6) for s in seqs))
            self.assertTrue(all(s.participant == "lsc70:per01" for s in seqs))

    # Comprueba el siguiente comportamiento. Nombres de fotogramas.
    def test_nombres_de_fotogramas(self):
        self.assertEqual(parse_frame_index(Path("Per02_2_01.jpg"), "Per02", "2"), 1)
        self.assertEqual(parse_frame_index(Path("Per02_Ñ_06.jpg"), "Per02", "Ñ"), 6)
        self.assertEqual(parse_frame_index(Path("frame_5.jpg"), "Per02", "3"), 5)
        self.assertIsNone(parse_frame_index(Path("imagen_sin_indice.jpg"), "Per02", "3"))

    # Comprueba el siguiente comportamiento. Separación por persona.
    def test_participantes_no_se_mezclan(self):
        from types import SimpleNamespace
        seq = [SimpleNamespace(participant=f"per{i}") for i in range(70) for _ in range(3)]
        splits = participant_splits(seq)
        self.assertEqual(len(splits), 70)
        self.assertEqual(set(splits.values()), {"train", "validation", "test"})
        self.assertEqual(splits, participant_splits(seq))
        grouped = {name: {s.participant for s in seq if splits[s.participant] == name}
                   for name in ("train", "validation", "test")}
        self.assertFalse(grouped["train"] & grouped["validation"])
        self.assertFalse(grouped["train"] & grouped["test"])
        self.assertFalse(grouped["validation"] & grouped["test"])
        self.assertEqual(sum(map(len, grouped.values())), 70)

    # Comprueba el siguiente comportamiento. Guardado atómico sin objetos serializados con
    # pickle.
    def test_npz_atomico_y_sin_pickle(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "outputs" / "test.npz"
            save_npz_atomic(path, labels=np.asarray(["ñ"]), valid_mask=np.asarray([True]))
            with np.load(path, allow_pickle=False) as result:
                self.assertEqual(result["labels"][0], "ñ")
                self.assertTrue(result["valid_mask"][0])
