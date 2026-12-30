from pathlib import Path
import tempfile
import unittest
import numpy as np

from application.lsc.lsc70_inference import Candidate, SequenceFeatures, Prediction
from application.lsc.temporal_features import (motion_features, temporal_warp, rff_design,
                                               TemporalStabilizer, motion_evidence)
from training.benchmark_lsc70 import fit, predict, benchmark
from training.optimize_temporal import optimize, expanded_training
from training.live_lsc70 import find_run
from tests.test_lsc70_corrections import sequence


# Construye la trayectoria sintética con la que se prueba el estabilizador.
def gesture(moving=True):
    rows=np.zeros((6,65),np.float32)
    if moving:
        rows[:,63]=np.arange(6)*.2
    return np.concatenate((rows.ravel(),np.ones(6,np.float32)))


# Prepara los rasgos de una pose quieta o de un movimiento.
def features(moving):
    return SequenceFeatures(np.zeros(63),gesture(moving),"Der",6)


# Crea una predicción controlada para aislar las decisiones del estabilizador.
def pred(label):
    return Prediction(label,(),.5)


# Agrupa los casos que comprueban temporal optimization.
class TemporalTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Retención y rearme de una letra dinámica.
    def test_stabilizer_holds_dynamic_and_rearms(self):
        s=TemporalStabilizer()
        self.assertIsNone(s.update(pred("h"),features(True),0.))
        self.assertEqual(s.update(pred("h"),features(True),.24),"h")
        for t in (.48,.72,.96,1.2):
            self.assertEqual(s.update(pred("k"),features(False),t),"h")
        self.assertTrue(s.latched)
        self.assertIsNone(s.update(pred("g"),features(True),1.44))
        self.assertEqual(s.update(pred("g"),features(True),1.68),"g")
        self.assertEqual(s.missing(1.9),"g")
        self.assertIsNone(s.missing(2.5))
        self.assertIsNone(s.update(pred("h"),features(False),2.8))
        self.assertIsNone(s.update(pred("h"),features(False),3.1))

    # Comprueba el siguiente comportamiento. Rasgos y variaciones temporales.
    def test_features_and_warp(self):
        x=gesture()
        energy,step=motion_evidence(x)
        self.assertGreater(energy,.9)
        self.assertGreater(step,.1)
        self.assertEqual(motion_evidence(gesture(False)),(0.,0.))
        warped=temporal_warp(x,[0,.65,1.55,2.9,4.1,5])
        self.assertEqual(warped.shape,(396,))
        np.testing.assert_array_equal(warped[:65],x[:65])
        np.testing.assert_array_equal(warped[325:390],x[325:390])
        self.assertFalse(np.array_equal(warped,x))
        self.assertGreater(len(motion_features(x)),396)
        tx,ty=expanded_training(np.stack([x,gesture(False)]),np.array(["h","k"]),[],True,2)
        self.assertEqual(sum(ty=="k"),1)
        self.assertEqual(sum(ty=="h"),6)
        self.assertEqual(len(tx),7)

    # Comprueba el siguiente comportamiento. Equivalencia de la predicción por lotes con RFF.
    def test_schema_two_rff_matches_batch_prediction(self):
        rng=np.random.default_rng(19)
        x=rng.normal(size=(12,396)).astype(np.float32)
        tr=motion_features(x)
        mean=tr.mean(axis=0);std=tr.std(axis=0);std[std<1e-6]=1
        z=((tr-mean)/std).astype(np.float32)
        projection=rng.normal(0,.03,(z.shape[1],16)).astype(np.float32)
        phase=rng.uniform(0,2*np.pi,16).astype(np.float32)
        design=rff_design(z,projection,phase)
        classes=np.array(["h","k"])
        model=fit("ridge",design,np.arange(12)%2,classes,1)
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"model.npz"
            np.savez(path,route="temporal",schema_version=2,model_type="rff_ridge",
                     transform="motion",classes=classes,mean=mean,std=std,projection=projection,phase=phase,**model)
            candidate=Candidate(path,"temporal")
            self.assertEqual([candidate.predict(row).label for row in x],
                             predict("ridge",model,design,classes).tolist())

    # Comprueba el siguiente comportamiento. Optimización aislada sin alterar la ruta estática.
    def test_optimization_isolated_and_preserves_static(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            labels=np.tile(["a","h","k"],3)
            splits=np.repeat(["train","validation","test"],3)
            rows=[tuple(np.stack(col) for col in zip(*sequence(i%3))) for i in range(9)]
            f,p,s,v=(np.stack(col) for col in zip(*rows))
            ds=root/"data.npz"
            np.savez(ds,labels=labels,participants=np.repeat(["p1","p2","p3"],3),
                     split=splits,features=f,landmarks=p,image_sizes=s,valid_mask=v,hand_slots=["Der","Izq"])
            baseline=root/"overnight_20260101"
            benchmark(ds,baseline)
            (baseline/"status.json").write_text('{"status":"completed"}')
            old=(baseline/"temporal_candidate.npz").read_bytes()
            out=root/"temporal_20260102"
            report=optimize(ds,root/"corrections",baseline,out)
            self.assertEqual(len(report["candidates"]),27)
            self.assertEqual(report["test"]["samples"],3)
            self.assertEqual((baseline/"temporal_candidate.npz").read_bytes(),old)
            self.assertEqual((baseline/"static_candidate.npz").read_bytes(),(out/"static_candidate.npz").read_bytes())
            self.assertEqual(find_run(root),out)
            self.assertEqual(find_run(root,include_corrected=False),baseline)


if __name__=="__main__":
    unittest.main()
