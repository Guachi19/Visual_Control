# Carga json para usarlo en este ámbito.
import json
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

# Importa save_correction, load_corrections, labels_for, discard_latest, restore_latest, counts desde
# training.lsc70_corrections.
from training.lsc70_corrections import (save_correction, load_corrections, labels_for,
                                         # Continúa la expresión de test_lsc70_corrections.py con
                                         # «discard_latest, restore_latest, counts)».
                                         discard_latest, restore_latest, counts)
# Importa Capture desde training.capturar_lsc70.
from training.capturar_lsc70 import Capture
# Importa retrain desde training.retrain_lsc70.
from training.retrain_lsc70 import retrain
# Importa benchmark desde training.benchmark_lsc70.
from training.benchmark_lsc70 import benchmark
# Importa find_run desde training.live_lsc70.
from training.live_lsc70 import find_run


# sequence — Construye una secuencia reproducible con la duración indicada.
# Parámetro value → valor que se desea aplicar.
# Parámetro count por defecto 6 → interviene en «if i<count:».
# Llamadas directas según la ruta que se tome → np.random.default_rng, range, np.full, np.zeros, rng.normal,
# rows.append, np.array.
# Retornos explícitos → rows.
def sequence(value, count=6):
    # Llama a «np.random.default_rng» con «42». Asigna el resultado a «rng».
    rng=np.random.default_rng(42)
    # Usa «[]». Asigna el resultado a «rows».
    rows=[]
    # Recorre «range(6)» y asigna cada elemento a «i».
    for i in range(6):
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(2, 63), np.nan,
        # np.float32». Asigna el resultado a «f».
        f=np.full((2,63),np.nan,np.float32)
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(2, 21, 3), np.nan,
        # np.float32». Asigna el resultado a «p».
        p=np.full((2,21,3),np.nan,np.float32)
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «2, bool». Asigna el resultado a
        # «v».
        v=np.zeros(2,bool)
        # Entra en esta rama si se cumple «i < count».
        if i<count:
            # Combina «value» y «rng.normal(0, 0.01, 63)». Asigna el resultado a «f[0]».
            f[0]=value+rng.normal(0,.01,63)
            # Asigna «0.2» a «p[0]».
            p[0]=.2
            # Asigna «0.4» a «p[0, 5, 0]».
            p[0,5,0]=.4
            # Suma o incorpora «0.005 * i» y actualiza «p[0, :, 1]».
            p[0,:,1]+=.005*i
            # Asigna «True» a «v[0]».
            v[0]=True
        # Agrega a «rows» el valor «(f, p, np.array([640, 480], np.int32), v)». Llamadas de esta línea →
        # rows.append((f, p, np.array([640, 480], np.int32), v)).
        rows.append((f,p,np.array([640,480],np.int32),v))
    # Entrega «rows» al código que llamó a la función.
    return rows


# CorrectionTests — Agrupa los casos que comprueban lsc70 corrections.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_storage_and_route_guard,
# test_discard_and_restore_only_selected_label_and_mode, test_capture_shortcut_and_mouse,
# test_capture_switch_and_typed_label, test_retrain_preserves_baseline_and_holdout.
class CorrectionTests(unittest.TestCase):
    # CorrectionTests.test_storage_and_route_guard — Comprueba el siguiente comportamiento. Formato y ruta de
    # cada muestra.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, self.assertNotIn,
    # labels_for, self.assertIn, self.assertRaises, save_correction, sequence, self.assertTrue, file.is_file,
    # np.load, self.assertEqual, load_corrections.
    # Al terminar normalmente devuelve None.
    def test_storage_and_route_guard(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «path».
            path=Path(folder)
            # Llama a «self.assertNotIn» con «'h', labels_for('static')».
            self.assertNotIn("h",labels_for("static"))
            # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'h',
            # labels_for('temporal')».
            self.assertIn("h",labels_for("temporal"))
            # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un
            # error.
            with self.assertRaises(ValueError):
                # Llama a «save_correction» con «samples ← sequence(1), mode ← 'static', label ← 'h',
                # interval_ms ← 160, folder ← path».
                save_correction(sequence(1),"static","h",160,path)
            # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un
            # error.
            with self.assertRaises(ValueError):
                # Llama a «save_correction» con «samples ← sequence(1, 4), mode ← 'temporal', label ← 'h',
                # interval_ms ← 160, folder ← path».
                save_correction(sequence(1,4),"temporal","h",160,path)
            # Llama a «save_correction» con «samples ← sequence(1), mode ← 'temporal', label ← 'h',
            # interval_ms ← 160, folder ← path». Asigna el resultado a «file».
            file=save_correction(sequence(1),"temporal","h",160,path)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «file.is_file()».
            self.assertTrue(file.is_file())
            # Usa «np.load(file, allow_pickle=False)» durante el bloque y ejecuta su salida incluso si hay un
            # error.
            with np.load(file,allow_pickle=False) as d:
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «d['landmarks'].shape, (6, 2, 21, 3)».
                self.assertEqual(d["landmarks"].shape,(6,2,21,3))
                # Llama a «self.assertNotIn» con «'images', d».
                self.assertNotIn("images",d)
            # Llama a «save_correction» con «samples ← sequence(2), mode ← 'static', label ← 'k', interval_ms
            # ← 160, folder ← path».
            save_correction(sequence(2),"static","k",160,path)
            # Llama a «load_corrections» con «folder ← path». Asigna el resultado a «(rows, errors)».
            rows,errors=load_corrections(path)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «errors,
            # []».
            self.assertEqual(errors,[])
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «rows['temporal'][0][1], 'h'».
            self.assertEqual(rows["temporal"][0][1],"h")
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «rows['static'][0][0].shape, (63,)».
            self.assertEqual(rows["static"][0][0].shape,(63,))

    # CorrectionTests.test_discard_and_restore_only_selected_label_and_mode — Comprueba el siguiente
    # comportamiento. Descarte y restauración limitados al modo y letra elegidos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, save_correction,
    # sequence, self.assertEqual, counts, discard_latest, self.assertTrue, discarded.is_file,
    # self.assertFalse, latest.exists, first.exists, other.exists, static.exists, restore_latest,
    # self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_discard_and_restore_only_selected_label_and_mode(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root=Path(folder)
            # Llama a «save_correction» con «samples ← sequence(1), mode ← 'temporal', label ← 'h',
            # interval_ms ← 160, folder ← root». Asigna el resultado a «first».
            first=save_correction(sequence(1),"temporal","h",160,root)
            # Llama a «save_correction» con «samples ← sequence(2), mode ← 'temporal', label ← 'h',
            # interval_ms ← 160, folder ← root». Asigna el resultado a «latest».
            latest=save_correction(sequence(2),"temporal","h",160,root)
            # Llama a «save_correction» con «samples ← sequence(3), mode ← 'temporal', label ← 'k',
            # interval_ms ← 160, folder ← root». Asigna el resultado a «other».
            other=save_correction(sequence(3),"temporal","k",160,root)
            # Llama a «save_correction» con «samples ← sequence(4), mode ← 'static', label ← 'k', interval_ms
            # ← 160, folder ← root». Asigna el resultado a «static».
            static=save_correction(sequence(4),"static","k",160,root)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «counts(root)['temporal', 'h'], 2».
            self.assertEqual(counts(root)["temporal","h"],2)
            # Llama a «discard_latest» con «mode ← 'temporal', label ← 'h', folder ← root». Asigna el
            # resultado a «discarded».
            discarded=discard_latest("temporal","h",root)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «discarded.is_file()».
            self.assertTrue(discarded.is_file())
            # Exige que la condición sea falsa mediante «self.assertFalse» con «latest.exists()».
            self.assertFalse(latest.exists())
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «first.exists() and
            # other.exists() and static.…». Llamadas de esta línea → static.exists().
            self.assertTrue(first.exists() and other.exists() and static.exists())
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «counts(root)['temporal', 'h'], 1».
            self.assertEqual(counts(root)["temporal","h"],1)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «restore_latest('temporal', 'h', root), latest».
            self.assertEqual(restore_latest("temporal","h",root),latest)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «counts(root)['temporal', 'h'], 2».
            self.assertEqual(counts(root)["temporal","h"],2)
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con «restore_latest('temporal',
            # 'h', root)».
            self.assertIsNone(restore_latest("temporal","h",root))
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con «discard_latest('static',
            # 'a', root)».
            self.assertIsNone(discard_latest("static","a",root))

    # CorrectionTests.test_capture_shortcut_and_mouse — Comprueba el siguiente comportamiento. Atajos y clic
    # de captura.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, save_correction,
    # sequence, Capture, SimpleNamespace, patch, capture.mouse, self.assertEqual, capture.key, ord.
    # Al terminar normalmente devuelve None.
    def test_capture_shortcut_and_mouse(self):
        # Importa SimpleNamespace desde types.
        from types import SimpleNamespace
        # Importa patch desde unittest.mock.
        from unittest.mock import patch
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root=Path(folder)
            # Llama a «save_correction» con «samples ← sequence(1), mode ← 'temporal', label ← 'h',
            # interval_ms ← 160, folder ← root».
            save_correction(sequence(1),"temporal","h",160,root)
            # Llama a «Capture» con «cv ← SimpleNamespace(EVENT_LBUTTONDOWN=1), connections ← (), get_side ←
            # None, mode ← 'temporal', label ← 'h', interval_ms ← 160, folder ← root, guide ← None». Asigna el
            # resultado a «capture».
            capture=Capture(SimpleNamespace(EVENT_LBUTTONDOWN=1),(),None,"temporal","h",160,root,None)
            # Agrupa 2 entradas en un diccionario. Asigna el resultado a «capture.button_bounds».
            capture.button_bounds={"discard":(0,0,30,30),"restore":(40,0,70,30)}
            # Usa «patch('training.capturar_lsc70.time.monotonic', return_value=10)» durante el bloque y
            # ejecuta su salida incluso si hay un error.
            with patch("training.capturar_lsc70.time.monotonic",return_value=10):
                # Llama a «capture.mouse» con «1, 5, 5, 0, None».
                capture.mouse(1,5,5,0,None)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «capture.totals['temporal', 'h'], 0».
            self.assertEqual(capture.totals["temporal","h"],0)
            # Usa «patch('training.capturar_lsc70.time.monotonic', return_value=11)» durante el bloque y
            # ejecuta su salida incluso si hay un error.
            with patch("training.capturar_lsc70.time.monotonic",return_value=11):
                # Llama a «capture.key» con «ord('u')».
                capture.key(ord("u"))
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «capture.totals['temporal', 'h'], 1».
            self.assertEqual(capture.totals["temporal","h"],1)
            # Asigna «10» a «capture.start».
            capture.start=10
            # Usa «patch('training.capturar_lsc70.time.monotonic', return_value=12)» durante el bloque y
            # ejecuta su salida incluso si hay un error.
            with patch("training.capturar_lsc70.time.monotonic",return_value=12):
                # Llama a «capture.mouse» con «1, 5, 5, 0, None».
                capture.mouse(1,5,5,0,None)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «capture.totals['temporal', 'h'], 1».
            self.assertEqual(capture.totals["temporal","h"],1)

    # CorrectionTests.test_capture_switch_and_typed_label — Comprueba el siguiente comportamiento. Cambio de
    # modo y entrada de letra.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Capture, Path,
    # self.assertTrue, capture.key, ord, self.assertEqual, self.assertNotEqual, self.assertIsNotNone,
    # self.assertIsNone.
    # Al terminar normalmente devuelve None.
    def test_capture_switch_and_typed_label(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Capture» con «cv ← None, connections ← (), get_side ← None, mode ← 'temporal', label ←
            # 'h', interval_ms ← 160, folder ← Path(folder), guide ← None». Asigna el resultado a «capture».
            capture=Capture(None,(),None,"temporal","h",160,Path(folder),None)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «capture.key(ord('m'))».
            self.assertTrue(capture.key(ord("m")))
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «capture.mode, 'static'».
            self.assertEqual(capture.mode,"static")
            # Llama a «capture.key» con «13». Llama a «capture.key» con «ord('h')». Llama a «capture.key» con
            # «13».
            capture.key(13);capture.key(ord("h"));capture.key(13)
            # Llama a «self.assertNotEqual» con «capture.label, 'h'».
            self.assertNotEqual(capture.label,"h")
            # Llama a «capture.key» con «13». Llama a «capture.key» con «ord('k')». Llama a «capture.key» con
            # «13».
            capture.key(13);capture.key(ord("k"));capture.key(13)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «capture.label, 'k'».
            self.assertEqual(capture.label,"k")
            # Llama a «capture.key» con «ord('m')». Llama a «capture.key» con «13». Llama a «capture.key» con
            # «ord('h')». Llama a «capture.key» con «13».
            capture.key(ord("m"));capture.key(13);capture.key(ord("h"));capture.key(13)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «capture.label, 'h'».
            self.assertEqual(capture.label,"h")
            # Llama a «capture.key» con «32».
            capture.key(32)
            # Llama a «self.assertIsNotNone» con «capture.start».
            self.assertIsNotNone(capture.start)
            # Llama a «capture.key» con «27».
            capture.key(27)
            # Comprueba que el resultado sea None mediante «self.assertIsNone» con «capture.start».
            self.assertIsNone(capture.start)

    # CorrectionTests.test_retrain_preserves_baseline_and_holdout — Comprueba el siguiente comportamiento.
    # Conservación de la referencia y del conjunto reservado.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, np.tile, np.repeat,
    # sequence, range, tuple, np.stack, zip, np.savez, benchmark, (baseline / 'status.json').write_text,
    # json.dumps, (baseline / 'temporal_candidate.npz').read_bytes, save_correction, retrain,
    # self.assertEqual, find_run.
    # Al terminar normalmente devuelve None.
    def test_retrain_preserves_baseline_and_holdout(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root=Path(folder)
            # Llama a «np.tile» con «['a', 'h', 'k'], 3». Asigna el resultado a «labels».
            labels=np.tile(["a","h","k"],3)
            # Llama a «np.repeat» con «['train', 'validation', 'test'], 3». Asigna el resultado a «splits».
            splits=np.repeat(["train","validation","test"],3)
            # Recorre «range(9)» usando «i» para producir «sequence(i % 3)». Asigna el resultado a
            # «sequences».
            sequences=[sequence(i%3) for i in range(9)]
            # Recorre «sequences» usando «seq» para producir «tuple((np.stack(col) for col in zip(*seq)))».
            # Asigna el resultado a «arrays».
            arrays=[tuple(np.stack(col) for col in zip(*seq)) for seq in sequences]
            # Recorre «zip(*arrays)» usando «col» para producir «np.stack(col)». Asigna el resultado a
            # «(features, points, sizes, valid)».
            features,points,sizes,valid=(np.stack(col) for col in zip(*arrays))
            # Forma la ruta «root / 'data.npz'». Asigna el resultado a «dataset».
            dataset=root/"data.npz"
            # Llama a «np.savez» con «dataset, labels=labels, participants=np.repeat(['p1', 'p2', 'p3'], 3),
            # split=splits, features=features, landmarks=points, image_sizes=sizes, valid_mask=valid,
            # hand_slots=['Der', 'Izq']».
            np.savez(dataset,labels=labels,participants=np.repeat(["p1","p2","p3"],3),
                     # Pasa el argumento image_sizes = «sizes» a «np.savez».
                     split=splits,features=features,landmarks=points,image_sizes=sizes,
                     # Pasa el argumento hand_slots = «['Der', 'Izq']» a «np.savez».
                     valid_mask=valid,hand_slots=["Der","Izq"])
            # Forma la ruta «root / 'overnight_20260101'». Asigna el resultado a «baseline».
            baseline=root/"overnight_20260101"
            # Llama a «benchmark» con «dataset, output ← baseline».
            benchmark(dataset,baseline)
            # Guarda texto en disco mediante «(baseline / 'status.json').write_text» con
            # «json.dumps({'status': 'completed'})».
            (baseline/"status.json").write_text(json.dumps({"status":"completed"}))
            # Lee el archivo como bytes mediante «(baseline / 'temporal_candidate.npz').read_bytes». Asigna el
            # resultado a «old».
            old=(baseline/"temporal_candidate.npz").read_bytes()
            # Forma la ruta «root / 'corrections'». Asigna el resultado a «corrections».
            corrections=root/"corrections"
            # Llama a «save_correction» con «samples ← sequence(1), mode ← 'temporal', label ← 'h',
            # interval_ms ← 160, folder ← corrections».
            save_correction(sequence(1),"temporal","h",160,corrections)
            # Llama a «save_correction» con «samples ← sequence(2), mode ← 'temporal', label ← 'k',
            # interval_ms ← 160, folder ← corrections».
            save_correction(sequence(2),"temporal","k",160,corrections)
            # Forma la ruta «root / 'corrected_20260102'». Asigna el resultado a «output».
            output=root/"corrected_20260102"
            # Llama a «retrain» con «dataset, corrections, baseline, output». Asigna el resultado a «report».
            report=retrain(dataset,corrections,baseline,output)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «(baseline
            # / 'temporal_candidate.npz').read_by…, old». Llamadas de esta línea → (baseline /
            # 'temporal_candidate.npz').read_bytes().
            self.assertEqual((baseline/"temporal_candidate.npz").read_bytes(),old)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['routes']['temporal']['corrections_by_…, {'h': 1, 'k': 1}».
            self.assertEqual(report["routes"]["temporal"]["corrections_by_label"],{"h":1,"k":1})
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['routes']['static']['selection']['type…, 'baseline'».
            self.assertEqual(report["routes"]["static"]["selection"]["type"],"baseline")
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «report['routes']['temporal']['test']['samples…, 3».
            self.assertEqual(report["routes"]["temporal"]["test"]["samples"],3)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «find_run(root), output».
            self.assertEqual(find_run(root),output)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «find_run(root, include_corrected=False), baseline».
            self.assertEqual(find_run(root,include_corrected=False),baseline)


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Llama a «unittest.main» sin pasar argumentos.
    unittest.main()
