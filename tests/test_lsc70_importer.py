# Documentación original de test_lsc70_importer.py.
"""Pruebas del importador sin utilizar cámara o dataset externo."""
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa Path desde pathlib.
from pathlib import Path

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa locate_subset, scan_sequences, participant_splits, parse_frame_index, save_npz_atomic desde
# training.importers.lsc70.
from training.importers.lsc70 import (
    # Continúa la expresión de test_lsc70_importer.py con «locate_subset, scan_sequences, participant_splits,
    # parse_frame_in…».
    locate_subset, scan_sequences, participant_splits, parse_frame_index,
    # Continúa la expresión de test_lsc70_importer.py con «save_npz_atomic,».
    save_npz_atomic,
# Termina la expresión abierta en las líneas anteriores.
)


# Lsc70Tests — Agrupa los casos que comprueban lsc70 importer.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_seis_imagenes_ordenadas_y_no_duplicacion, test_nombres_de_fotogramas,
# test_participantes_no_se_mezclan, test_npz_atomico_y_sin_pickle.
class Lsc70Tests(unittest.TestCase):
    # Lsc70Tests.test_seis_imagenes_ordenadas_y_no_duplicacion — Comprueba el siguiente comportamiento. Orden
    # y unicidad de seis imágenes.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, target.mkdir, (target /
    # f'Per01{label}{index}.jpg').touch, incomplete.mkdir, (incomplete / 'Per02B1.jpg').touch, scan_sequences,
    # locate_subset, self.assertEqual, len, self.assertTrue, all.
    # Al terminar normalmente devuelve None.
    def test_seis_imagenes_ordenadas_y_no_duplicacion(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Forma la ruta «Path(folder) / 'LSC70'». Asigna el resultado a «root».
            root = Path(folder) / "LSC70"
            # Recorre «('LSC70AN', 'LSC70ANH', 'LSC70W')» y asigna cada elemento a «subset».
            for subset in ("LSC70AN", "LSC70ANH", "LSC70W"):
                # Recorre «('A', 'Ñ', '2')» y asigna cada elemento a «label».
                for label in ("A", "Ñ", "2"):
                    # Divide «root / subset / 'Per01'» por «label». Asigna el resultado a «target».
                    target = root / subset / "Per01" / label
                    # Crea el directorio que recibirá los archivos mediante «target.mkdir» con «parents=True».
                    target.mkdir(parents=True)
                    # Recorre «(6, 3, 4, 1, 5, 2)» y asigna cada elemento a «index».
                    for index in (6, 3, 4, 1, 5, 2):
                        # Llama a «(target / f'Per01{label}{index}.jpg').touch» sin pasar argumentos.
                        (target / f"Per01{label}{index}.jpg").touch()
            # Forma la ruta «root / 'LSC70AN' / 'Per02' / 'B'». Asigna el resultado a «incomplete».
            incomplete = root / "LSC70AN" / "Per02" / "B"
            # Crea el directorio que recibirá los archivos mediante «incomplete.mkdir» con «parents=True».
            incomplete.mkdir(parents=True)
            # Llama a «(incomplete / 'Per02B1.jpg').touch» sin pasar argumentos.
            (incomplete / "Per02B1.jpg").touch()
            # Llama a «scan_sequences» con «subset ← locate_subset(root)». Asigna el resultado a «(seqs,
            # report)».
            seqs, report = scan_sequences(locate_subset(root))
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «len(seqs), 3».
            self.assertEqual(len(seqs), 3)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['images_found'], 19».
            self.assertEqual(report["images_found"], 19)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['labels'], {'2': 1, 'a': 1, 'ñ': 1}».
            self.assertEqual(report["labels"], {"2": 1, "a": 1, "ñ": 1})
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «len(report['incomplete_sequences']), 1».
            self.assertEqual(len(report["incomplete_sequences"]), 1)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «all((s.indices == (1, 2, 3,
            # 4, 5, 6) for s in…».
            self.assertTrue(all(s.indices == (1, 2, 3, 4, 5, 6) for s in seqs))
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «all((s.participant ==
            # 'lsc70:per01' for s in …».
            self.assertTrue(all(s.participant == "lsc70:per01" for s in seqs))

    # Lsc70Tests.test_nombres_de_fotogramas — Comprueba el siguiente comportamiento. Nombres de fotogramas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, parse_frame_index, Path,
    # self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_nombres_de_fotogramas(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «parse_frame_index(Path('Per02_2_01.jpg'), 'Pe…, 1».
        self.assertEqual(parse_frame_index(Path("Per02_2_01.jpg"), "Per02", "2"), 1)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «parse_frame_index(Path('Per02_Ñ_06.jpg'), 'Pe…, 6».
        self.assertEqual(parse_frame_index(Path("Per02_Ñ_06.jpg"), "Per02", "Ñ"), 6)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «parse_frame_index(Path('frame_5.jpg'), 'Per02…, 5».
        self.assertEqual(parse_frame_index(Path("frame_5.jpg"), "Per02", "3"), 5)
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con
        # «parse_frame_index(Path('imagen_sin_indice.jpg…».
        self.assertIsNone(parse_frame_index(Path("imagen_sin_indice.jpg"), "Per02", "3"))

    # Lsc70Tests.test_participantes_no_se_mezclan — Comprueba el siguiente comportamiento. Separación por
    # persona.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → SimpleNamespace, range, participant_splits,
    # self.assertEqual, len, set, splits.values, self.assertFalse, sum, map, grouped.values.
    # Al terminar normalmente devuelve None.
    def test_participantes_no_se_mezclan(self):
        # Importa SimpleNamespace desde types.
        from types import SimpleNamespace
        # Recorre «range(70)» usando «i» para producir «SimpleNamespace(participant=f'per{i}')». Asigna el
        # resultado a «seq».
        seq = [SimpleNamespace(participant=f"per{i}") for i in range(70) for _ in range(3)]
        # Llama a «participant_splits» con «sequences ← seq». Asigna el resultado a «splits».
        splits = participant_splits(seq)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «len(splits),
        # 70».
        self.assertEqual(len(splits), 70)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «set(splits.values()), {'train', 'validation', 'test'}».
        self.assertEqual(set(splits.values()), {"train", "validation", "test"})
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «splits,
        # participant_splits(seq)».
        self.assertEqual(splits, participant_splits(seq))
        # Recorre «('train', 'validation', 'test')» usando «name» para producir «name → {s.participant for s
        # in seq if splits[s.participant] == na…». Asigna el resultado a «grouped».
        grouped = {name: {s.participant for s in seq if splits[s.participant] == name}
                   # Continúa la expresión de Lsc70Tests.test_participantes_no_se_mezclan con «for name in
                   # ("train", "validation", "test")}».
                   for name in ("train", "validation", "test")}
        # Exige que la condición sea falsa mediante «self.assertFalse» con «grouped['train'] &
        # grouped['validation']».
        self.assertFalse(grouped["train"] & grouped["validation"])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «grouped['train'] &
        # grouped['test']».
        self.assertFalse(grouped["train"] & grouped["test"])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «grouped['validation'] &
        # grouped['test']».
        self.assertFalse(grouped["validation"] & grouped["test"])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «sum(map(len,
        # grouped.values())), 70».
        self.assertEqual(sum(map(len, grouped.values())), 70)

    # Lsc70Tests.test_npz_atomico_y_sin_pickle — Comprueba el siguiente comportamiento. Guardado atómico sin
    # objetos serializados con pickle.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, save_npz_atomic,
    # np.asarray, np.load, self.assertEqual, self.assertTrue.
    # Al terminar normalmente devuelve None.
    def test_npz_atomico_y_sin_pickle(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Forma la ruta «Path(folder) / 'outputs' / 'test.npz'». Asigna el resultado a «path».
            path = Path(folder) / "outputs" / "test.npz"
            # Llama a «save_npz_atomic» con «path, labels=np.asarray(['ñ']), valid_mask=np.asarray([True])».
            save_npz_atomic(path, labels=np.asarray(["ñ"]), valid_mask=np.asarray([True]))
            # Usa «np.load(path, allow_pickle=False)» durante el bloque y ejecuta su salida incluso si hay un
            # error.
            with np.load(path, allow_pickle=False) as result:
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «result['labels'][0], 'ñ'».
                self.assertEqual(result["labels"][0], "ñ")
                # Exige que la condición sea verdadera mediante «self.assertTrue» con
                # «result['valid_mask'][0]».
                self.assertTrue(result["valid_mask"][0])
