import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace

import numpy as np

from training.lsc70_corrections import (save_correction, load_corrections, labels_for,
                                         discard_latest, restore_latest, counts)
from training.capturar_lsc70 import Capture
from training.retrain_lsc70 import retrain
from training.benchmark_lsc70 import benchmark
from training.live_lsc70 import find_run


# Construye una secuencia reproducible con la duración indicada.
def sequence(value, count=6):
    rng=np.random.default_rng(42)
    rows=[]
    for i in range(6):
        f=np.full((2,63),np.nan,np.float32)
        p=np.full((2,21,3),np.nan,np.float32)
        v=np.zeros(2,bool)
        if i<count:
            f[0]=value+rng.normal(0,.01,63)
            p[0]=.2
            p[0,5,0]=.4
            p[0,:,1]+=.005*i
            v[0]=True
        rows.append((f,p,np.array([640,480],np.int32),v))
    return rows


# Agrupa los casos que comprueban lsc70 corrections.
class CorrectionTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Formato y ruta de cada muestra.
    def test_storage_and_route_guard(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)
            self.assertNotIn("h",labels_for("static"))
            self.assertIn("h",labels_for("temporal"))
            with self.assertRaises(ValueError):
                save_correction(sequence(1),"static","h",160,path)
            with self.assertRaises(ValueError):
                save_correction(sequence(1,4),"temporal","h",160,path)
            file=save_correction(sequence(1),"temporal","h",160,path)
            self.assertTrue(file.is_file())
            with np.load(file,allow_pickle=False) as d:
                self.assertEqual(d["landmarks"].shape,(6,2,21,3))
                self.assertNotIn("images",d)
            save_correction(sequence(2),"static","k",160,path)
            rows,errors=load_corrections(path)
            self.assertEqual(errors,[])
            self.assertEqual(rows["temporal"][0][1],"h")
            self.assertEqual(rows["static"][0][0].shape,(63,))

    # Comprueba el siguiente comportamiento. Descarte y restauración limitados al modo y letra
    # elegidos.
    def test_discard_and_restore_only_selected_label_and_mode(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            first=save_correction(sequence(1),"temporal","h",160,root)
            latest=save_correction(sequence(2),"temporal","h",160,root)
            other=save_correction(sequence(3),"temporal","k",160,root)
            static=save_correction(sequence(4),"static","k",160,root)
            self.assertEqual(counts(root)["temporal","h"],2)
            discarded=discard_latest("temporal","h",root)
            self.assertTrue(discarded.is_file())
            self.assertFalse(latest.exists())
            self.assertTrue(first.exists() and other.exists() and static.exists())
            self.assertEqual(counts(root)["temporal","h"],1)
            self.assertEqual(restore_latest("temporal","h",root),latest)
            self.assertEqual(counts(root)["temporal","h"],2)
            self.assertIsNone(restore_latest("temporal","h",root))
            self.assertIsNone(discard_latest("static","a",root))

    # Comprueba el siguiente comportamiento. Atajos y clic de captura.
    def test_capture_shortcut_and_mouse(self):
        from types import SimpleNamespace
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            save_correction(sequence(1),"temporal","h",160,root)
            capture=Capture(SimpleNamespace(EVENT_LBUTTONDOWN=1),(),None,"temporal","h",160,root,None)
            capture.button_bounds={"discard":(0,0,30,30),"restore":(40,0,70,30)}
            with patch("training.capturar_lsc70.time.monotonic",return_value=10):
                capture.mouse(1,5,5,0,None)
            self.assertEqual(capture.totals["temporal","h"],0)
            with patch("training.capturar_lsc70.time.monotonic",return_value=11):
                capture.key(ord("u"))
            self.assertEqual(capture.totals["temporal","h"],1)
            capture.start=10
            with patch("training.capturar_lsc70.time.monotonic",return_value=12):
                capture.mouse(1,5,5,0,None)
            self.assertEqual(capture.totals["temporal","h"],1)

    # Comprueba el siguiente comportamiento. Cambio de modo y entrada de letra.
    def test_capture_switch_and_typed_label(self):
        with tempfile.TemporaryDirectory() as folder:
            capture=Capture(None,(),None,"temporal","h",160,Path(folder),None)
            self.assertTrue(capture.key(ord("m")))
            self.assertEqual(capture.mode,"static")
            capture.key(13);capture.key(ord("h"));capture.key(13)
            self.assertNotEqual(capture.label,"h")
            capture.key(13);capture.key(ord("k"));capture.key(13)
            self.assertEqual(capture.label,"k")
            capture.key(ord("m"));capture.key(13);capture.key(ord("h"));capture.key(13)
            self.assertEqual(capture.label,"h")
            capture.key(32)
            self.assertIsNotNone(capture.start)
            capture.key(27)
            self.assertIsNone(capture.start)

    # Comprueba el siguiente comportamiento. Conservación de la referencia y del conjunto
    # reservado.
    def test_retrain_preserves_baseline_and_holdout(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            labels=np.tile(["a","h","k"],3)
            splits=np.repeat(["train","validation","test"],3)
            sequences=[sequence(i%3) for i in range(9)]
            arrays=[tuple(np.stack(col) for col in zip(*seq)) for seq in sequences]
            features,points,sizes,valid=(np.stack(col) for col in zip(*arrays))
            dataset=root/"data.npz"
            np.savez(dataset,labels=labels,participants=np.repeat(["p1","p2","p3"],3),
                     split=splits,features=features,landmarks=points,image_sizes=sizes,
                     valid_mask=valid,hand_slots=["Der","Izq"])
            baseline=root/"overnight_20260101"
            benchmark(dataset,baseline)
            (baseline/"status.json").write_text(json.dumps({"status":"completed"}))
            old=(baseline/"temporal_candidate.npz").read_bytes()
            corrections=root/"corrections"
            save_correction(sequence(1),"temporal","h",160,corrections)
            save_correction(sequence(2),"temporal","k",160,corrections)
            output=root/"corrected_20260102"
            report=retrain(dataset,corrections,baseline,output)
            self.assertEqual((baseline/"temporal_candidate.npz").read_bytes(),old)
            self.assertEqual(report["routes"]["temporal"]["corrections_by_label"],{"h":1,"k":1})
            self.assertEqual(report["routes"]["static"]["selection"]["type"],"baseline")
            self.assertEqual(report["routes"]["temporal"]["test"]["samples"],3)
            self.assertEqual(find_run(root),output)
            self.assertEqual(find_run(root,include_corrected=False),baseline)


if __name__=="__main__":
    unittest.main()
