# Importa Path desde pathlib.
from pathlib import Path
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa Candidate, SequenceFeatures, Prediction desde application.lsc.lsc70_inference.
from application.lsc.lsc70_inference import Candidate, SequenceFeatures, Prediction
# Importa motion_features, temporal_warp, rff_design, TemporalStabilizer, motion_evidence desde
# application.lsc.temporal_features.
from application.lsc.temporal_features import (motion_features, temporal_warp, rff_design,
                                               # Continúa la expresión de test_temporal_optimization.py con
                                               # «TemporalStabilizer, motion_evidence)».
                                               TemporalStabilizer, motion_evidence)
# Importa fit, predict, benchmark desde training.benchmark_lsc70.
from training.benchmark_lsc70 import fit, predict, benchmark
# Importa optimize, expanded_training desde training.optimize_temporal.
from training.optimize_temporal import optimize, expanded_training
# Importa find_run desde training.live_lsc70.
from training.live_lsc70 import find_run
# Importa sequence desde tests.test_lsc70_corrections.
from tests.test_lsc70_corrections import sequence


# gesture — Construye la trayectoria sintética con la que se prueba el estabilizador.
# Parámetro moving por defecto True → interviene en «if moving:».
# Llamadas directas según la ruta que se tome → np.zeros, np.arange, np.concatenate, rows.ravel, np.ones.
# Retornos explícitos → np.concatenate((rows.ravel(), np.ones(6, np.float32))).
def gesture(moving=True):
    # Prepara una matriz inicializada en cero mediante «np.zeros» con «(6, 65), np.float32». Asigna el
    # resultado a «rows».
    rows=np.zeros((6,65),np.float32)
    # Entra en esta rama si se cumple «moving».
    if moving:
        # Multiplica «np.arange(6)» y «0.2». Asigna el resultado a «rows[:, 63]».
        rows[:,63]=np.arange(6)*.2
    # Llama a «np.concatenate» con «(rows.ravel(), np.ones(6, np.float32))» y devuelve el resultado.
    return np.concatenate((rows.ravel(),np.ones(6,np.float32)))


# features — Prepara los rasgos de una pose quieta o de un movimiento.
# Parámetro moving → interviene en «return SequenceFeatures(np.zeros(63),gesture(moving),"Der",6)».
# Llamadas directas según la ruta que se tome → SequenceFeatures, np.zeros, gesture.
# Retornos explícitos → SequenceFeatures(np.zeros(63), gesture(moving), 'Der', 6).
def features(moving):
    # Llama a «SequenceFeatures» con «np.zeros(63), gesture(moving), 'Der', 6» y devuelve el resultado.
    return SequenceFeatures(np.zeros(63),gesture(moving),"Der",6)


# pred — Crea una predicción controlada para aislar las decisiones del estabilizador.
# Parámetro label → etiqueta asociada al elemento.
# Llamadas directas según la ruta que se tome → Prediction.
# Retornos explícitos → Prediction(label, (), 0.5).
def pred(label):
    # Llama a «Prediction» con «label, (), 0.5» y devuelve el resultado.
    return Prediction(label,(),.5)


# TemporalTests — Agrupa los casos que comprueban temporal optimization.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_stabilizer_holds_dynamic_and_rearms, test_features_and_warp,
# test_schema_two_rff_matches_batch_prediction, test_optimization_isolated_and_preserves_static.
class TemporalTests(unittest.TestCase):
    # TemporalTests.test_stabilizer_holds_dynamic_and_rearms — Comprueba el siguiente comportamiento.
    # Retención y rearme de una letra dinámica.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → TemporalStabilizer, self.assertIsNone, s.update, pred,
    # features, self.assertEqual, self.assertTrue, s.missing.
    # Al terminar normalmente devuelve None.
    def test_stabilizer_holds_dynamic_and_rearms(self):
        # Llama a «TemporalStabilizer» sin pasar argumentos. Asigna el resultado a «s».
        s=TemporalStabilizer()
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.update(pred('h'),
        # features(True), 0.0)».
        self.assertIsNone(s.update(pred("h"),features(True),0.))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.update(pred('h'), features(True), 0.24), 'h'».
        self.assertEqual(s.update(pred("h"),features(True),.24),"h")
        # Recorre «(0.48, 0.72, 0.96, 1.2)» y asigna cada elemento a «t».
        for t in (.48,.72,.96,1.2):
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «s.update(pred('k'), features(False), t), 'h'».
            self.assertEqual(s.update(pred("k"),features(False),t),"h")
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «s.latched».
        self.assertTrue(s.latched)
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.update(pred('g'),
        # features(True), 1.44)».
        self.assertIsNone(s.update(pred("g"),features(True),1.44))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.update(pred('g'), features(True), 1.68), 'g'».
        self.assertEqual(s.update(pred("g"),features(True),1.68),"g")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «s.missing(1.9), 'g'».
        self.assertEqual(s.missing(1.9),"g")
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.missing(2.5)».
        self.assertIsNone(s.missing(2.5))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.update(pred('h'),
        # features(False), 2.8)».
        self.assertIsNone(s.update(pred("h"),features(False),2.8))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «s.update(pred('h'),
        # features(False), 3.1)».
        self.assertIsNone(s.update(pred("h"),features(False),3.1))

    # TemporalTests.test_features_and_warp — Comprueba el siguiente comportamiento. Rasgos y variaciones
    # temporales.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → gesture, motion_evidence, self.assertGreater,
    # self.assertEqual, temporal_warp, np.testing.assert_array_equal, self.assertFalse, np.array_equal, len,
    # motion_features, expanded_training, np.stack, np.array, sum.
    # Al terminar normalmente devuelve None.
    def test_features_and_warp(self):
        # Llama a «gesture» sin pasar argumentos. Asigna el resultado a «x».
        x=gesture()
        # Llama a «motion_evidence» con «vector ← x». Asigna el resultado a «(energy, step)».
        energy,step=motion_evidence(x)
        # Llama a «self.assertGreater» con «energy, 0.9».
        self.assertGreater(energy,.9)
        # Llama a «self.assertGreater» con «step, 0.1».
        self.assertGreater(step,.1)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «motion_evidence(gesture(False)), (0.0, 0.0)».
        self.assertEqual(motion_evidence(gesture(False)),(0.,0.))
        # Llama a «temporal_warp» con «x, positions ← [0, 0.65, 1.55, 2.9, 4.1, 5]». Asigna el resultado a
        # «warped».
        warped=temporal_warp(x,[0,.65,1.55,2.9,4.1,5])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «warped.shape,
        # (396,)».
        self.assertEqual(warped.shape,(396,))
        # Llama a «np.testing.assert_array_equal» con «warped[:65], x[:65]».
        np.testing.assert_array_equal(warped[:65],x[:65])
        # Llama a «np.testing.assert_array_equal» con «warped[325:390], x[325:390]».
        np.testing.assert_array_equal(warped[325:390],x[325:390])
        # Exige que la condición sea falsa mediante «self.assertFalse» con «np.array_equal(warped, x)».
        self.assertFalse(np.array_equal(warped,x))
        # Llama a «self.assertGreater» con «len(motion_features(x)), 396».
        self.assertGreater(len(motion_features(x)),396)
        # Llama a «expanded_training» con «x ← np.stack([x, gesture(False)]), y ← np.array(['h', 'k']), local
        # ← [], augment ← True, dynamic_weight ← 2». Asigna el resultado a «(tx, ty)».
        tx,ty=expanded_training(np.stack([x,gesture(False)]),np.array(["h","k"]),[],True,2)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «sum(ty ==
        # 'k'), 1».
        self.assertEqual(sum(ty=="k"),1)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «sum(ty ==
        # 'h'), 6».
        self.assertEqual(sum(ty=="h"),6)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «len(tx), 7».
        self.assertEqual(len(tx),7)

    # TemporalTests.test_schema_two_rff_matches_batch_prediction — Comprueba el siguiente comportamiento.
    # Equivalencia de la predicción por lotes con RFF.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → np.random.default_rng, rng.normal(size=(12, 396)).astype,
    # rng.normal, motion_features, tr.mean, tr.std, ((tr - mean) / std).astype, rng.normal(0, 0.03,
    # (z.shape[1], 16)).astype, rng.uniform(0, 2 * np.pi, 16).astype, rng.uniform, rff_design, np.array, fit,
    # np.arange, tempfile.TemporaryDirectory, Path, np.savez, Candidate, self.assertEqual, candidate.predict,
    # predict('ridge', model, design, classes).tolist, predict.
    # Al terminar normalmente devuelve None.
    def test_schema_two_rff_matches_batch_prediction(self):
        # Llama a «np.random.default_rng» con «19». Asigna el resultado a «rng».
        rng=np.random.default_rng(19)
        # Convierte el tipo de los elementos del arreglo mediante «rng.normal(size=(12, 396)).astype» con
        # «np.float32». Asigna el resultado a «x».
        x=rng.normal(size=(12,396)).astype(np.float32)
        # Llama a «motion_features» con «x». Asigna el resultado a «tr».
        tr=motion_features(x)
        # Calcula la media sobre el eje indicado mediante «tr.mean» con «axis=0». Asigna el resultado a
        # «mean». Llama a «tr.std» con «axis=0». Asigna el resultado a «std». Asigna «1» a «std[std < 1e-06]».
        mean=tr.mean(axis=0);std=tr.std(axis=0);std[std<1e-6]=1
        # Convierte el tipo de los elementos del arreglo mediante «((tr - mean) / std).astype» con
        # «np.float32». Asigna el resultado a «z».
        z=((tr-mean)/std).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «rng.normal(0, 0.03, (z.shape[1],
        # 16)).astype» con «np.float32». Asigna el resultado a «projection».
        projection=rng.normal(0,.03,(z.shape[1],16)).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «rng.uniform(0, 2 * np.pi, 16).astype» con
        # «np.float32». Asigna el resultado a «phase».
        phase=rng.uniform(0,2*np.pi,16).astype(np.float32)
        # Llama a «rff_design» con «z, projection, phase». Asigna el resultado a «design».
        design=rff_design(z,projection,phase)
        # Construye un arreglo con los datos recibidos mediante «np.array» con «['h', 'k']». Asigna el
        # resultado a «classes».
        classes=np.array(["h","k"])
        # Llama a «fit» con «name ← 'ridge', x ← design, y ← np.arange(12) % 2, classes, parameter ← 1».
        # Asigna el resultado a «model».
        model=fit("ridge",design,np.arange(12)%2,classes,1)
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Forma la ruta «Path(folder) / 'model.npz'». Asigna el resultado a «path».
            path=Path(folder)/"model.npz"
            # Llama a «np.savez» con «path, route='temporal', schema_version=2, model_type='rff_ridge',
            # transform='motion', classes=classes, mean=mean, std=std, projection=projection, phase=phase,
            # **model».
            np.savez(path,route="temporal",schema_version=2,model_type="rff_ridge",
                     # Pasa «**model» a «np.savez».
                     transform="motion",classes=classes,mean=mean,std=std,projection=projection,phase=phase,**model)
            # Llama a «Candidate» con «path, expected_route ← 'temporal'». Asigna el resultado a «candidate».
            candidate=Candidate(path,"temporal")
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «[candidate.predict(row).label for row in x], predict('ridge', model, design, classes).toli…».
            self.assertEqual([candidate.predict(row).label for row in x],
                             # Pasa «predict('ridge', model, design, classes).tolist()» a «self.assertEqual».
                             predict("ridge",model,design,classes).tolist())

    # TemporalTests.test_optimization_isolated_and_preserves_static — Comprueba el siguiente comportamiento.
    # Optimización aislada sin alterar la ruta estática.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, np.tile, np.repeat,
    # tuple, np.stack, zip, sequence, range, np.savez, benchmark, (baseline / 'status.json').write_text,
    # (baseline / 'temporal_candidate.npz').read_bytes, optimize, self.assertEqual, len, (baseline /
    # 'static_candidate.npz').read_bytes, (out / 'static_candidate.npz').read_bytes, find_run.
    # Al terminar normalmente devuelve None.
    def test_optimization_isolated_and_preserves_static(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root=Path(folder)
            # Llama a «np.tile» con «['a', 'h', 'k'], 3». Asigna el resultado a «labels».
            labels=np.tile(["a","h","k"],3)
            # Llama a «np.repeat» con «['train', 'validation', 'test'], 3». Asigna el resultado a «splits».
            splits=np.repeat(["train","validation","test"],3)
            # Recorre «range(9)» usando «i» para producir «tuple((np.stack(col) for col in zip(*sequence(i %
            # 3))))». Asigna el resultado a «rows».
            rows=[tuple(np.stack(col) for col in zip(*sequence(i%3))) for i in range(9)]
            # Recorre «zip(*rows)» usando «col» para producir «np.stack(col)». Asigna el resultado a «(f, p,
            # s, v)».
            f,p,s,v=(np.stack(col) for col in zip(*rows))
            # Forma la ruta «root / 'data.npz'». Asigna el resultado a «ds».
            ds=root/"data.npz"
            # Llama a «np.savez» con «ds, labels=labels, participants=np.repeat(['p1', 'p2', 'p3'], 3),
            # split=splits, features=f, landmarks=p, image_sizes=s, valid_mask=v, hand_slots=['Der', 'Izq']».
            np.savez(ds,labels=labels,participants=np.repeat(["p1","p2","p3"],3),
                     # Pasa el argumento hand_slots = «['Der', 'Izq']» a «np.savez».
                     split=splits,features=f,landmarks=p,image_sizes=s,valid_mask=v,hand_slots=["Der","Izq"])
            # Forma la ruta «root / 'overnight_20260101'». Asigna el resultado a «baseline».
            baseline=root/"overnight_20260101"
            # Llama a «benchmark» con «dataset ← ds, output ← baseline».
            benchmark(ds,baseline)
            # Guarda texto en disco mediante «(baseline / 'status.json').write_text» con
            # «'{"status":"completed"}'».
            (baseline/"status.json").write_text('{"status":"completed"}')
            # Lee el archivo como bytes mediante «(baseline / 'temporal_candidate.npz').read_bytes». Asigna el
            # resultado a «old».
            old=(baseline/"temporal_candidate.npz").read_bytes()
            # Forma la ruta «root / 'temporal_20260102'». Asigna el resultado a «out».
            out=root/"temporal_20260102"
            # Llama a «optimize» con «dataset ← ds, corrections ← root / 'corrections', baseline, output ←
            # out». Asigna el resultado a «report».
            report=optimize(ds,root/"corrections",baseline,out)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «len(report['candidates']), 27».
            self.assertEqual(len(report["candidates"]),27)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['test']['samples'], 3».
            self.assertEqual(report["test"]["samples"],3)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «(baseline
            # / 'temporal_candidate.npz').read_by…, old». Llamadas de esta línea → (baseline /
            # 'temporal_candidate.npz').read_bytes().
            self.assertEqual((baseline/"temporal_candidate.npz").read_bytes(),old)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «(baseline
            # / 'static_candidate.npz').read_byte…, (out / 'static_candidate.npz').read_bytes()». Llamadas de
            # esta línea → (baseline / 'static_candidate.npz').read_bytes().
            self.assertEqual((baseline/"static_candidate.npz").read_bytes(),(out/"static_candidate.npz").read_bytes())
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «find_run(root), out».
            self.assertEqual(find_run(root),out)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «find_run(root, include_corrected=False), baseline».
            self.assertEqual(find_run(root,include_corrected=False),baseline)


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Llama a «unittest.main» sin pasar argumentos.
    unittest.main()
