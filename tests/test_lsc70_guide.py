from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

import numpy as np

from training.lsc70_guide import (ReferenceLibrary, GuidePanel, indexed_references,
                                  safe_paths, animation_index, hand_crop)


# Define el objeto de prueba FakeCV.
class FakeCV:
    IMREAD_COLOR = 1
    INTER_AREA = 1
    INTER_LINEAR = 2
    FONT_HERSHEY_SIMPLEX = 0
    LINE_AA = 0
    error = RuntimeError

    @staticmethod
    # Simula la lectura de la referencia visual desde bytes.
    def imdecode(data, mode):
        return np.full((64,80,3),data[0],dtype=np.uint8) if len(data) else None

    @staticmethod
    # Simula la operación de espejo en la guía.
    def flip(image, direction):
        return image[:,::-1].copy()

    @staticmethod
    # Sustituye el escalado de una imagen en la prueba.
    def resize(image, size, interpolation=None):
        w,h = size
        return np.full((h,w,3),image[0,0],dtype=np.uint8)

    @staticmethod
    # Sustituye el dibujo de texto para probar la guía sin ventana.
    def putText(*args,**kwargs):
        pass


# Agrupa los casos que comprueban lsc70 guide.
class GuideTests(unittest.TestCase):
    # Construye la estructura de archivos que requiere esta prueba.
    def fixture(self, root):
        subset = root / "LSC70AN"
        paths = []
        for person in ("Per01","Per02"):
            for label in ("a","g"):
                items=[]
                folder = subset/person/label
                folder.mkdir(parents=True)
                for i in range(1,7):
                    p = folder/f"frame_{i}.jpg"
                    p.write_bytes(bytes([i]))
                    items.append(str(p.relative_to(subset)))
                paths.append(items)
        labels = np.array(["a","g","a","g"])
        points = np.full((4,6,2,21,3),np.nan,dtype=np.float32)
        points[:,:,0,:,0] = np.linspace(.4,.6,21)
        points[:,:,0,:,1] = np.linspace(.3,.6,21)
        points[:,:,0,:,2] = 0.
        valid = np.zeros((4,6,2),bool)
        valid[:,:,0] = True
        scores = np.full((4,6,2),.9,dtype=np.float32)
        dataset = root/"index.npz"
        np.savez(dataset, labels=labels, split=["train","train","test","test"],
                 image_paths=paths, landmarks=points, valid_mask=valid, confidence=scores)
        return subset,dataset

    # Comprueba el siguiente comportamiento. Referencias ordenadas solo de entrenamiento.
    def test_index_uses_only_train_and_order(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            subset,dataset=self.fixture(root)
            refs=indexed_references(subset,dataset)
            self.assertEqual(set(refs),{"a","g"})
            self.assertEqual(len(refs["g"]),1)
            self.assertIn("Per01",str(refs["g"][0].paths[0]))
            self.assertIsNotNone(refs["g"][0].crop)
            lib=ReferenceLibrary(subset,dataset)
            self.assertEqual(len(lib.load("a",FakeCV)),1)
            self.assertEqual([int(image[0,0,0]) for image in lib.load("g",FakeCV)], list(range(1,7)))
            with self.assertRaises(ValueError):
                safe_paths(subset,["../index.npz"])
            self.assertEqual(safe_paths(subset,["Per01\\a\\frame_1.jpg"])[0],subset/"Per01/a/frame_1.jpg")

    # Comprueba el siguiente comportamiento. Animación y panel.
    def test_animation_and_panel(self):
        self.assertEqual(animation_index(6,0,.16),0)
        self.assertEqual(animation_index(6,.81,.16),5)
        self.assertEqual(animation_index(6,2,.16,active=True),5)
        self.assertEqual(animation_index(1,9,.16),0)
        guide=GuidePanel.__new__(GuidePanel)
        guide.cv=FakeCV
        guide.library=SimpleNamespace(load=lambda label,cv: [np.ones((50,60,3),dtype=np.uint8)])
        guide.images=[];guide.label=None;guide.started=0.
        camera=np.zeros((480,640,3),np.uint8)
        shown=guide.render(camera,"a",1.,.16)
        self.assertEqual(shown.shape,(480,952,3))
        self.assertFalse(camera.any())
        self.assertTrue(shown[:,640:].any())
        guide.library=SimpleNamespace(load=lambda label,cv: [np.full((64,80,3),i+1,np.uint8) for i in range(6)])
        storyboard=guide.render(camera,"h",2.,.16,storyboard=True)
        self.assertEqual(storyboard.shape,shown.shape)
        self.assertTrue(storyboard[:,640:].any())

    # Comprueba el siguiente comportamiento. Apertura sin datos disponibles.
    def test_missing_data_still_opens_guide(self):
        with tempfile.TemporaryDirectory() as folder:
            lib=ReferenceLibrary(Path(folder)/"missing")
            self.assertTrue(lib.error)
            self.assertEqual(lib.load("a",FakeCV),[])
        self.assertIsNone(hand_crop(np.full((6,21,3),np.nan)))


if __name__=="__main__":
    unittest.main()
