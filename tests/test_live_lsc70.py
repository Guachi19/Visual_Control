import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from application.lsc.lsc70_inference import Candidate, sequence_features
from training.benchmark_lsc70 import prepare, fit, predict
from training.live_lsc70 import find_run, infer, summary, save_session, make_sample
from types import SimpleNamespace


# Agrupa los casos que comprueban live lsc70.
class LiveLSC70Tests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Rasgos idénticos a los del banco de pruebas.
    def test_feature_parity_with_actual_benchmark(self):
        rng = np.random.default_rng(7)
        features = rng.normal(size=(3,6,2,63)).astype(np.float32)
        points = rng.random((3,6,2,21,3), dtype=np.float32)
        sizes = np.broadcast_to(np.array([640,480], dtype=np.int32), (3,6,2)).copy()
        valid = np.zeros((3,6,2), dtype=bool)
        valid[0,:,0] = True
        valid[1,[0,2,4,5],1] = True
        valid[2,:,1] = True
        # Invalid values and incomplete hand slots, like an actual import.
        features[~valid] = np.nan
        points[~valid] = np.nan
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"dataset.npz"
            np.savez(path, labels=["a","b","g"], participants=["p1","p2","p3"],
                     split=["train","validation","test"], features=features, landmarks=points,
                     image_sizes=sizes, valid_mask=valid, hand_slots=["Der","Izq"])
            xs, xt, _, _, _ = prepare(path)
            for i in range(3):
                result = sequence_features(features[i], points[i], sizes[i], valid[i])
                np.testing.assert_array_equal(result.static, xs[i])
                np.testing.assert_array_equal(result.temporal, xt[i])
                self.assertEqual(result.hand, "Der" if i == 0 else "Izq")
            self.assertIsNone(sequence_features(features[0],points[0],sizes[0],np.zeros((6,2),bool)))

    # Genera parámetros de modelo de prueba en una carpeta temporal.
    def make_candidate(self, path, route, model_type="ridge"):
        rng = np.random.default_rng(21)
        n = 63 if route == "static" else 396
        c = np.array(["a","b","g"])
        x = rng.normal(size=(18,n)).astype(np.float32)
        mean = x.mean(axis=0).astype(np.float32)
        std = x.std(axis=0).astype(np.float32)
        z = ((x-mean)/std).astype(np.float32)
        params = fit(model_type, z, np.arange(18)%3, c, 3 if model_type == "knn" else 1)
        np.savez(path, schema_version=1, route=route, model_type=model_type,
                 classes=c, mean=mean, std=std, **params)
        return x,z,c,params

    # Comprueba el siguiente comportamiento. Predicciones coherentes con el banco.
    def test_prediction_parity(self):
        with tempfile.TemporaryDirectory() as folder:
            for route in ("static","temporal"):
                for model_type in ("ridge","knn","centroid"):
                    p = Path(folder)/(route + "_" + model_type + ".npz")
                    x,z,c,params = self.make_candidate(p, route, model_type)
                    candidate = Candidate(p,route)
                    expected = predict(model_type,params,z,c)
                    actual = [candidate.predict(row).label for row in x]
                    self.assertEqual(expected.tolist(), actual)

    # Comprueba el siguiente comportamiento. Selección de ejecución y métricas manuales.
    def test_find_run_and_manual_metrics(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for name,status in (("overnight_01","completed"),("overnight_02","failed")):
                p = root/name
                p.mkdir()
                (p/"status.json").write_text(json.dumps({"status":status}))
                for route in ("static","temporal"):
                    self.make_candidate(p/(route+"_candidate.npz"),route)
            run = find_run(root)
            self.assertEqual(run.name,"overnight_01")
            a,b = (Candidate(run/(r+"_candidate.npz"),r) for r in ("static","temporal"))
            trials = [{"target":"a","static":"a","temporal":"b"},{"target":"g","static":"a","temporal":None}]
            report = summary(trials, {"a","b"}, {"a","b","g"})
            self.assertEqual(report["static"]["accuracy"],1)
            self.assertEqual(report["temporal"]["accuracy"],0)
            self.assertEqual(report["temporal"]["no_prediction"],1)
            path = root/"live"/"session.json"
            save_session(path,run,160,trials,a,b)
            self.assertEqual(json.loads(path.read_text())["window_span_ms"],800)
            self.assertEqual(infer([],a,b),(None,None,None))

    # Comprueba el siguiente comportamiento. Orden de manos y normalización en cámara.
    def test_camera_samples_use_same_slots_and_normalization(self):
        hand=[SimpleNamespace(x=.1+i*.01,y=.2+i*.005,z=.01*i) for i in range(21)]
        result=SimpleNamespace(hand_landmarks=[hand],handedness=[[SimpleNamespace(category_name="Right",score=.99)]])
        f,p,s,v=make_sample(result,640,480,lambda category: "Izq")
        self.assertEqual(v.tolist(),[False,True])
        self.assertTrue(np.isnan(f[0]).all())
        self.assertEqual(f[1].shape,(63,))
        self.assertEqual(s.tolist(),[640,480])


if __name__ == "__main__":
    unittest.main()
