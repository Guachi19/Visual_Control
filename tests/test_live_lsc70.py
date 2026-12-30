# Carga json para usarlo en este ámbito.
import json
# Importa Path desde pathlib.
from pathlib import Path
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa Candidate, sequence_features desde application.lsc.lsc70_inference.
from application.lsc.lsc70_inference import Candidate, sequence_features
# Importa prepare, fit, predict desde training.benchmark_lsc70.
from training.benchmark_lsc70 import prepare, fit, predict
# Importa find_run, infer, summary, save_session, make_sample desde training.live_lsc70.
from training.live_lsc70 import find_run, infer, summary, save_session, make_sample
# Importa SimpleNamespace desde types.
from types import SimpleNamespace


# LiveLSC70Tests — Agrupa los casos que comprueban live lsc70.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_feature_parity_with_actual_benchmark, make_candidate, test_prediction_parity,
# test_find_run_and_manual_metrics, test_camera_samples_use_same_slots_and_normalization.
class LiveLSC70Tests(unittest.TestCase):
    # LiveLSC70Tests.test_feature_parity_with_actual_benchmark — Comprueba el siguiente comportamiento. Rasgos
    # idénticos a los del banco de pruebas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → np.random.default_rng, rng.normal(size=(3, 6, 2,
    # 63)).astype, rng.normal, rng.random, np.broadcast_to(np.array([640, 480], dtype=np.int32), (3, 6,
    # 2)).copy, np.broadcast_to, np.array, np.zeros, tempfile.TemporaryDirectory, Path, np.savez, prepare,
    # range, sequence_features, np.testing.assert_array_equal, self.assertEqual, self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_feature_parity_with_actual_benchmark(self):
        # Llama a «np.random.default_rng» con «7». Asigna el resultado a «rng».
        rng = np.random.default_rng(7)
        # Convierte el tipo de los elementos del arreglo mediante «rng.normal(size=(3, 6, 2, 63)).astype» con
        # «np.float32». Asigna el resultado a «features».
        features = rng.normal(size=(3,6,2,63)).astype(np.float32)
        # Llama a «rng.random» con «(3, 6, 2, 21, 3), dtype=np.float32». Asigna el resultado a «points».
        points = rng.random((3,6,2,21,3), dtype=np.float32)
        # Obtiene una copia de los datos mediante «np.broadcast_to(np.array([640, 480], dtype=np.int32), (3,
        # 6, 2)).copy». Asigna el resultado a «sizes».
        sizes = np.broadcast_to(np.array([640,480], dtype=np.int32), (3,6,2)).copy()
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «(3, 6, 2), dtype=bool». Asigna el
        # resultado a «valid».
        valid = np.zeros((3,6,2), dtype=bool)
        # Asigna «True» a «valid[0, :, 0]».
        valid[0,:,0] = True
        # Asigna «True» a «valid[1, [0, 2, 4, 5], 1]».
        valid[1,[0,2,4,5],1] = True
        # Asigna «True» a «valid[2, :, 1]».
        valid[2,:,1] = True
        # Invalid values and incomplete hand slots, like an actual import.
        # Asigna a «features[~valid]» la referencia actual de «np.nan».
        features[~valid] = np.nan
        # Asigna a «points[~valid]» la referencia actual de «np.nan».
        points[~valid] = np.nan
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Forma la ruta «Path(folder) / 'dataset.npz'». Asigna el resultado a «path».
            path = Path(folder)/"dataset.npz"
            # Llama a «np.savez» con «path, labels=['a', 'b', 'g'], participants=['p1', 'p2', 'p3'],
            # split=['train', 'validation', 'test'], features=features, landmarks=points, image_sizes=sizes,
            # valid_mask=valid, hand_slots=['De…».
            np.savez(path, labels=["a","b","g"], participants=["p1","p2","p3"],
                     # Pasa el argumento landmarks = «points» a «np.savez».
                     split=["train","validation","test"], features=features, landmarks=points,
                     # Pasa el argumento hand_slots = «['Der', 'Izq']» a «np.savez».
                     image_sizes=sizes, valid_mask=valid, hand_slots=["Der","Izq"])
            # Llama a «prepare» con «dataset ← path». Asigna el resultado a «(xs, xt, _, _, _)».
            xs, xt, _, _, _ = prepare(path)
            # Recorre «range(3)» y asigna cada elemento a «i».
            for i in range(3):
                # Llama a «sequence_features» con «features ← features[i], points ← points[i], sizes ←
                # sizes[i], valid ← valid[i]». Asigna el resultado a «result».
                result = sequence_features(features[i], points[i], sizes[i], valid[i])
                # Llama a «np.testing.assert_array_equal» con «result.static, xs[i]».
                np.testing.assert_array_equal(result.static, xs[i])
                # Llama a «np.testing.assert_array_equal» con «result.temporal, xt[i]».
                np.testing.assert_array_equal(result.temporal, xt[i])
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «result.hand, 'Der' if i == 0 else 'Izq'».
                self.assertEqual(result.hand, "Der" if i == 0 else "Izq")
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con
            # «sequence_features(features[0], points[0], siz…». Llamadas de esta línea → np.zeros((6, 2),
            # bool).
            self.assertIsNone(sequence_features(features[0],points[0],sizes[0],np.zeros((6,2),bool)))

    # LiveLSC70Tests.make_candidate — Genera parámetros de modelo de prueba en una carpeta temporal.
    # Parámetro path → ruta en el sistema de archivos.
    # Parámetro route → variante del clasificador.
    # Parámetro model_type por defecto 'ridge' → familia del clasificador.
    # Llamadas directas según la ruta que se tome → np.random.default_rng, np.array, rng.normal(size=(18,
    # n)).astype, rng.normal, x.mean(axis=0).astype, x.mean, x.std(axis=0).astype, x.std, ((x - mean) /
    # std).astype, fit, np.arange, np.savez.
    # Retornos explícitos → (x, z, c, params).
    def make_candidate(self, path, route, model_type="ridge"):
        # Llama a «np.random.default_rng» con «21». Asigna el resultado a «rng».
        rng = np.random.default_rng(21)
        # Elige «63» si se cumple «route == 'static'» y en otro caso usa «396». Asigna el resultado a «n».
        n = 63 if route == "static" else 396
        # Construye un arreglo con los datos recibidos mediante «np.array» con «['a', 'b', 'g']». Asigna el
        # resultado a «c».
        c = np.array(["a","b","g"])
        # Convierte el tipo de los elementos del arreglo mediante «rng.normal(size=(18, n)).astype» con
        # «np.float32». Asigna el resultado a «x».
        x = rng.normal(size=(18,n)).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «x.mean(axis=0).astype» con «np.float32».
        # Asigna el resultado a «mean».
        mean = x.mean(axis=0).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «x.std(axis=0).astype» con «np.float32».
        # Asigna el resultado a «std».
        std = x.std(axis=0).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «((x - mean) / std).astype» con
        # «np.float32». Asigna el resultado a «z».
        z = ((x-mean)/std).astype(np.float32)
        # Llama a «fit» con «name ← model_type, x ← z, y ← np.arange(18) % 3, classes ← c, parameter ← 3 if
        # model_type == 'knn' else 1». Asigna el resultado a «params».
        params = fit(model_type, z, np.arange(18)%3, c, 3 if model_type == "knn" else 1)
        # Llama a «np.savez» con «path, schema_version=1, route=route, model_type=model_type, classes=c,
        # mean=mean, std=std, **params».
        np.savez(path, schema_version=1, route=route, model_type=model_type,
                 # Pasa «**params» a «np.savez».
                 classes=c, mean=mean, std=std, **params)
        # Entrega «(x, z, c, params)» al código que llamó a la función.
        return x,z,c,params

    # LiveLSC70Tests.test_prediction_parity — Comprueba el siguiente comportamiento. Predicciones coherentes
    # con el banco.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.make_candidate,
    # Candidate, predict, candidate.predict, self.assertEqual, expected.tolist.
    # Al terminar normalmente devuelve None.
    def test_prediction_parity(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Recorre «('static', 'temporal')» y asigna cada elemento a «route».
            for route in ("static","temporal"):
                # Recorre «('ridge', 'knn', 'centroid')» y asigna cada elemento a «model_type».
                for model_type in ("ridge","knn","centroid"):
                    # Forma la ruta «Path(folder) / (route + '_' + model_type + '.npz')». Asigna el resultado
                    # a «p».
                    p = Path(folder)/(route + "_" + model_type + ".npz")
                    # Llama a «self.make_candidate» con «path ← p, route, model_type». Asigna el resultado a
                    # «(x, z, c, params)».
                    x,z,c,params = self.make_candidate(p, route, model_type)
                    # Llama a «Candidate» con «path ← p, expected_route ← route». Asigna el resultado a
                    # «candidate».
                    candidate = Candidate(p,route)
                    # Llama a «predict» con «model_type, params, z, c». Asigna el resultado a «expected».
                    expected = predict(model_type,params,z,c)
                    # Recorre «x» usando «row» para producir «candidate.predict(row).label». Asigna el
                    # resultado a «actual».
                    actual = [candidate.predict(row).label for row in x]
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «expected.tolist(), actual».
                    self.assertEqual(expected.tolist(), actual)

    # LiveLSC70Tests.test_find_run_and_manual_metrics — Comprueba el siguiente comportamiento. Selección de
    # ejecución y métricas manuales.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, p.mkdir, (p /
    # 'status.json').write_text, json.dumps, self.make_candidate, find_run, self.assertEqual, Candidate,
    # summary, save_session, json.loads, path.read_text, infer.
    # Al terminar normalmente devuelve None.
    def test_find_run_and_manual_metrics(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root = Path(folder)
            # Recorre «(('overnight_01', 'completed'), ('overnight_02', 'failed'))» y asigna cada elemento a
            # «(name, status)».
            for name,status in (("overnight_01","completed"),("overnight_02","failed")):
                # Divide «root» por «name». Asigna el resultado a «p».
                p = root/name
                # Crea el directorio que recibirá los archivos mediante «p.mkdir».
                p.mkdir()
                # Guarda texto en disco mediante «(p / 'status.json').write_text» con «json.dumps({'status':
                # status})».
                (p/"status.json").write_text(json.dumps({"status":status}))
                # Recorre «('static', 'temporal')» y asigna cada elemento a «route».
                for route in ("static","temporal"):
                    # Llama a «self.make_candidate» con «path ← p / (route + '_candidate.npz'), route».
                    self.make_candidate(p/(route+"_candidate.npz"),route)
            # Llama a «find_run» con «root». Asigna el resultado a «run».
            run = find_run(root)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «run.name,
            # 'overnight_01'».
            self.assertEqual(run.name,"overnight_01")
            # Recorre «('static', 'temporal')» usando «r» para producir «Candidate(run / (r +
            # '_candidate.npz'), r)». Asigna el resultado a «(a, b)».
            a,b = (Candidate(run/(r+"_candidate.npz"),r) for r in ("static","temporal"))
            # Usa «[{'target': 'a', 'static': 'a', 'temporal': 'b'}, {'target': 'g', 'static': 'a', 'tempo…».
            # Asigna el resultado a «trials».
            trials = [{"target":"a","static":"a","temporal":"b"},{"target":"g","static":"a","temporal":None}]
            # Llama a «summary» con «trials, static_classes ← {'a', 'b'}, temporal_classes ← {'a', 'b', 'g'}».
            # Asigna el resultado a «report».
            report = summary(trials, {"a","b"}, {"a","b","g"})
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['static']['accuracy'], 1».
            self.assertEqual(report["static"]["accuracy"],1)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['temporal']['accuracy'], 0».
            self.assertEqual(report["temporal"]["accuracy"],0)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['temporal']['no_prediction'], 1».
            self.assertEqual(report["temporal"]["no_prediction"],1)
            # Forma la ruta «root / 'live' / 'session.json'». Asigna el resultado a «path».
            path = root/"live"/"session.json"
            # Llama a «save_session» con «path, run, interval ← 160, trials, static ← a, temporal ← b».
            save_session(path,run,160,trials,a,b)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «json.loads(path.read_text())['window_span_ms'], 800».
            self.assertEqual(json.loads(path.read_text())["window_span_ms"],800)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «infer([],
            # a, b), (None, None, None)».
            self.assertEqual(infer([],a,b),(None,None,None))

    # LiveLSC70Tests.test_camera_samples_use_same_slots_and_normalization — Comprueba el siguiente
    # comportamiento. Orden de manos y normalización en cámara.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → SimpleNamespace, range, make_sample, self.assertEqual,
    # v.tolist, self.assertTrue, np.isnan(f[0]).all, np.isnan, s.tolist.
    # Al terminar normalmente devuelve None.
    def test_camera_samples_use_same_slots_and_normalization(self):
        # Recorre «range(21)» usando «i» para producir «SimpleNamespace(x=0.1 + i * 0.01, y=0.2 + i * 0.005,
        # z=0.01 * i)». Asigna el resultado a «hand».
        hand=[SimpleNamespace(x=.1+i*.01,y=.2+i*.005,z=.01*i) for i in range(21)]
        # Llama a «SimpleNamespace» con «hand_landmarks=[hand],
        # handedness=[[SimpleNamespace(category_name='Right', sc…». Asigna el resultado a «result».
        result=SimpleNamespace(hand_landmarks=[hand],handedness=[[SimpleNamespace(category_name="Right",score=.99)]])
        # Llama a «make_sample» con «results ← result, width ← 640, height ← 480, get_side ← lambda category:
        # 'Izq'». Asigna el resultado a «(f, p, s, v)».
        f,p,s,v=make_sample(result,640,480,lambda category: "Izq")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «v.tolist(),
        # [False, True]».
        self.assertEqual(v.tolist(),[False,True])
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «np.isnan(f[0]).all()».
        self.assertTrue(np.isnan(f[0]).all())
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «f[1].shape,
        # (63,)».
        self.assertEqual(f[1].shape,(63,))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «s.tolist(),
        # [640, 480]».
        self.assertEqual(s.tolist(),[640,480])


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «unittest.main» sin pasar argumentos.
    unittest.main()
