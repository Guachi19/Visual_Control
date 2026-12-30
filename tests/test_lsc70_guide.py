# Importa Path desde pathlib.
from pathlib import Path
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa SimpleNamespace desde types.
from types import SimpleNamespace

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa ReferenceLibrary, GuidePanel, indexed_references, safe_paths, animation_index, hand_crop desde
# training.lsc70_guide.
from training.lsc70_guide import (ReferenceLibrary, GuidePanel, indexed_references,
                                  # Continúa la expresión de test_lsc70_guide.py con «safe_paths,
                                  # animation_index, hand_crop)».
                                  safe_paths, animation_index, hand_crop)


# FakeCV — Define el objeto de prueba FakeCV.
# Métodos definidos aquí → imdecode, flip, resize, putText.
class FakeCV:
    # Asigna «1» a «IMREAD_COLOR».
    IMREAD_COLOR = 1
    # Asigna «1» a «INTER_AREA».
    INTER_AREA = 1
    # Asigna «2» a «INTER_LINEAR».
    INTER_LINEAR = 2
    # Asigna «0» a «FONT_HERSHEY_SIMPLEX».
    FONT_HERSHEY_SIMPLEX = 0
    # Asigna «0» a «LINE_AA».
    LINE_AA = 0
    # Asigna a «error» la referencia actual de «RuntimeError».
    error = RuntimeError

    # Aplica «@staticmethod» a la declaración siguiente.
    @staticmethod
    # FakeCV.imdecode — Simula la lectura de la referencia visual desde bytes.
    # Parámetro data → datos de entrada.
    # Parámetro mode → modalidad de la seña, estática o temporal.
    # Llamadas directas según la ruta que se tome → len, np.full.
    # Retornos explícitos → np.full((64, 80, 3), data[0], dtype=np.uint8) if len(data) else None.
    def imdecode(data, mode):
        # Elige «np.full((64, 80, 3), data[0], dtype=np.uint8)» si se cumple «len(data)» y en otro caso usa
        # «None» y devuelve el resultado.
        return np.full((64,80,3),data[0],dtype=np.uint8) if len(data) else None

    # Aplica «@staticmethod» a la declaración siguiente.
    @staticmethod
    # FakeCV.flip — Simula la operación de espejo en la guía.
    # Parámetro image → imagen de entrada.
    # Parámetro direction → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → image[:, ::-1].copy.
    # Retornos explícitos → image[:, ::-1].copy().
    def flip(image, direction):
        # Obtiene una copia de los datos mediante «image[:, ::-1].copy» y devuelve el resultado.
        return image[:,::-1].copy()

    # Aplica «@staticmethod» a la declaración siguiente.
    @staticmethod
    # FakeCV.resize — Sustituye el escalado de una imagen en la prueba.
    # Parámetro image → imagen de entrada.
    # Parámetro size → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro interpolation por defecto None → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → np.full.
    # Retornos explícitos → np.full((h, w, 3), image[0, 0], dtype=np.uint8).
    def resize(image, size, interpolation=None):
        # Asigna a «(w, h)» la referencia actual de «size».
        w,h = size
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(h, w, 3), image[0, 0],
        # dtype=np.uint8» y devuelve el resultado.
        return np.full((h,w,3),image[0,0],dtype=np.uint8)

    # Aplica «@staticmethod» a la declaración siguiente.
    @staticmethod
    # FakeCV.putText — Sustituye el dibujo de texto para probar la guía sin ventana.
    # Parámetro args → se acepta para mantener la firma de la llamada.
    # Parámetro kwargs → se acepta para mantener la firma de la llamada.
    # Al terminar normalmente devuelve None.
    def putText(*args,**kwargs):
        # Deja esta rama sin acciones adicionales.
        pass


# GuideTests — Agrupa los casos que comprueban lsc70 guide.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → fixture, test_index_uses_only_train_and_order, test_animation_and_panel,
# test_missing_data_still_opens_guide.
class GuideTests(unittest.TestCase):
    # GuideTests.fixture — Construye la estructura de archivos que requiere esta prueba.
    # Parámetro root → raíz desde la que se resuelven los recursos.
    # Llamadas directas según la ruta que se tome → folder.mkdir, range, p.write_bytes, bytes, items.append,
    # str, p.relative_to, paths.append, np.array, np.full, np.linspace, np.zeros, np.savez.
    # Retornos explícitos → (subset, dataset).
    def fixture(self, root):
        # Forma la ruta «root / 'LSC70AN'». Asigna el resultado a «subset».
        subset = root / "LSC70AN"
        # Usa «[]». Asigna el resultado a «paths».
        paths = []
        # Recorre «('Per01', 'Per02')» y asigna cada elemento a «person».
        for person in ("Per01","Per02"):
            # Recorre «('a', 'g')» y asigna cada elemento a «label».
            for label in ("a","g"):
                # Usa «[]». Asigna el resultado a «items».
                items=[]
                # Divide «subset / person» por «label». Asigna el resultado a «folder».
                folder = subset/person/label
                # Crea el directorio que recibirá los archivos mediante «folder.mkdir» con «parents=True».
                folder.mkdir(parents=True)
                # Recorre «range(1, 7)» y asigna cada elemento a «i».
                for i in range(1,7):
                    # Forma la ruta «folder / f'frame_{i}.jpg'». Asigna el resultado a «p».
                    p = folder/f"frame_{i}.jpg"
                    # Guarda los bytes en disco mediante «p.write_bytes» con «bytes([i])».
                    p.write_bytes(bytes([i]))
                    # Agrega a «items» el valor «str(p.relative_to(subset))». Llamadas de esta línea →
                    # items.append(str(p.relative_to(subset))).
                    items.append(str(p.relative_to(subset)))
                # Agrega a «paths» el valor «items». Llamadas de esta línea → paths.append(items).
                paths.append(items)
        # Construye un arreglo con los datos recibidos mediante «np.array» con «['a', 'g', 'a', 'g']». Asigna
        # el resultado a «labels».
        labels = np.array(["a","g","a","g"])
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(4, 6, 2, 21, 3), np.nan,
        # dtype=np.float32». Asigna el resultado a «points».
        points = np.full((4,6,2,21,3),np.nan,dtype=np.float32)
        # Llama a «np.linspace» con «0.4, 0.6, 21». Asigna el resultado a «points[:, :, 0, :, 0]».
        points[:,:,0,:,0] = np.linspace(.4,.6,21)
        # Llama a «np.linspace» con «0.3, 0.6, 21». Asigna el resultado a «points[:, :, 0, :, 1]».
        points[:,:,0,:,1] = np.linspace(.3,.6,21)
        # Asigna «0.0» a «points[:, :, 0, :, 2]».
        points[:,:,0,:,2] = 0.
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «(4, 6, 2), bool». Asigna el
        # resultado a «valid».
        valid = np.zeros((4,6,2),bool)
        # Asigna «True» a «valid[:, :, 0]».
        valid[:,:,0] = True
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(4, 6, 2), 0.9,
        # dtype=np.float32». Asigna el resultado a «scores».
        scores = np.full((4,6,2),.9,dtype=np.float32)
        # Forma la ruta «root / 'index.npz'». Asigna el resultado a «dataset».
        dataset = root/"index.npz"
        # Llama a «np.savez» con «dataset, labels=labels, split=['train', 'train', 'test', 'test'],
        # image_paths=paths, landmarks=points, valid_mask=valid, confidence=scores».
        np.savez(dataset, labels=labels, split=["train","train","test","test"],
                 # Pasa el argumento confidence = «scores» a «np.savez».
                 image_paths=paths, landmarks=points, valid_mask=valid, confidence=scores)
        # Entrega «(subset, dataset)» al código que llamó a la función.
        return subset,dataset

    # GuideTests.test_index_uses_only_train_and_order — Comprueba el siguiente comportamiento. Referencias
    # ordenadas solo de entrenamiento.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.fixture,
    # indexed_references, self.assertEqual, set, len, self.assertIn, str, self.assertIsNotNone,
    # ReferenceLibrary, lib.load, int, list, range, self.assertRaises, safe_paths.
    # Al terminar normalmente devuelve None.
    def test_index_uses_only_train_and_order(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root=Path(folder)
            # Llama a «self.fixture» con «root». Asigna el resultado a «(subset, dataset)».
            subset,dataset=self.fixture(root)
            # Llama a «indexed_references» con «subset, dataset». Asigna el resultado a «refs».
            refs=indexed_references(subset,dataset)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «set(refs), {'a', 'g'}».
            self.assertEqual(set(refs),{"a","g"})
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «len(refs['g']), 1».
            self.assertEqual(len(refs["g"]),1)
            # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'Per01',
            # str(refs['g'][0].paths[0])».
            self.assertIn("Per01",str(refs["g"][0].paths[0]))
            # Llama a «self.assertIsNotNone» con «refs['g'][0].crop».
            self.assertIsNotNone(refs["g"][0].crop)
            # Llama a «ReferenceLibrary» con «source ← subset, dataset». Asigna el resultado a «lib».
            lib=ReferenceLibrary(subset,dataset)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «len(lib.load('a', FakeCV)), 1».
            self.assertEqual(len(lib.load("a",FakeCV)),1)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «[int(image[0, 0, 0]) for image in lib.load('g…, list(range(1, 7))».
            self.assertEqual([int(image[0,0,0]) for image in lib.load("g",FakeCV)], list(range(1,7)))
            # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un
            # error.
            with self.assertRaises(ValueError):
                # Llama a «safe_paths» con «subset, names ← ['../index.npz']».
                safe_paths(subset,["../index.npz"])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «safe_paths(subset, ['Per01\\a\\frame_1.jpg'])…, subset / 'Per01/a/frame_1.jpg'».
            self.assertEqual(safe_paths(subset,["Per01\\a\\frame_1.jpg"])[0],subset/"Per01/a/frame_1.jpg")

    # GuideTests.test_animation_and_panel — Comprueba el siguiente comportamiento. Animación y panel.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, animation_index, GuidePanel.__new__,
    # SimpleNamespace, np.zeros, guide.render, self.assertFalse, camera.any, self.assertTrue, shown[:,
    # 640:].any, storyboard[:, 640:].any.
    # Al terminar normalmente devuelve None.
    def test_animation_and_panel(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «animation_index(6, 0, 0.16), 0».
        self.assertEqual(animation_index(6,0,.16),0)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «animation_index(6, 0.81, 0.16), 5».
        self.assertEqual(animation_index(6,.81,.16),5)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «animation_index(6, 2, 0.16, active=True), 5».
        self.assertEqual(animation_index(6,2,.16,active=True),5)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «animation_index(1, 9, 0.16), 0».
        self.assertEqual(animation_index(1,9,.16),0)
        # Llama a «GuidePanel.__new__» con «GuidePanel». Asigna el resultado a «guide».
        guide=GuidePanel.__new__(GuidePanel)
        # Asigna a «guide.cv» la referencia actual de «FakeCV».
        guide.cv=FakeCV
        # Llama a «SimpleNamespace» con «load=lambda label, cv: [np.ones((50, 60, 3), dty…». Asigna el
        # resultado a «guide.library».
        guide.library=SimpleNamespace(load=lambda label,cv: [np.ones((50,60,3),dtype=np.uint8)])
        # Usa «[]». Asigna el resultado a «guide.images». Deja «guide.label» sin un valor activo (None).
        # Asigna «0.0» a «guide.started».
        guide.images=[];guide.label=None;guide.started=0.
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «(480, 640, 3), np.uint8». Asigna el
        # resultado a «camera».
        camera=np.zeros((480,640,3),np.uint8)
        # Llama a «guide.render» con «camera, 'a', 1.0, 0.16». Asigna el resultado a «shown».
        shown=guide.render(camera,"a",1.,.16)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «shown.shape,
        # (480, 952, 3)».
        self.assertEqual(shown.shape,(480,952,3))
        # Exige que la condición sea falsa mediante «self.assertFalse» con «camera.any()».
        self.assertFalse(camera.any())
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «shown[:, 640:].any()».
        self.assertTrue(shown[:,640:].any())
        # Llama a «SimpleNamespace» con «load=lambda label, cv: [np.full((64, 80, 3), i +…». Asigna el
        # resultado a «guide.library».
        guide.library=SimpleNamespace(load=lambda label,cv: [np.full((64,80,3),i+1,np.uint8) for i in range(6)])
        # Llama a «guide.render» con «camera, 'h', 2.0, 0.16, storyboard=True». Asigna el resultado a
        # «storyboard».
        storyboard=guide.render(camera,"h",2.,.16,storyboard=True)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «storyboard.shape, shown.shape».
        self.assertEqual(storyboard.shape,shown.shape)
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «storyboard[:, 640:].any()».
        self.assertTrue(storyboard[:,640:].any())

    # GuideTests.test_missing_data_still_opens_guide — Comprueba el siguiente comportamiento. Apertura sin
    # datos disponibles.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, ReferenceLibrary, Path,
    # self.assertTrue, self.assertEqual, lib.load, self.assertIsNone, hand_crop, np.full.
    # Al terminar normalmente devuelve None.
    def test_missing_data_still_opens_guide(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «ReferenceLibrary» con «source ← Path(folder) / 'missing'». Asigna el resultado a «lib».
            lib=ReferenceLibrary(Path(folder)/"missing")
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «lib.error».
            self.assertTrue(lib.error)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «lib.load('a', FakeCV), []».
            self.assertEqual(lib.load("a",FakeCV),[])
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «hand_crop(np.full((6, 21, 3),
        # np.nan))».
        self.assertIsNone(hand_crop(np.full((6,21,3),np.nan)))


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Llama a «unittest.main» sin pasar argumentos.
    unittest.main()
