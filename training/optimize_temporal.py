# Documentación original de optimize_temporal.py.
"""Compara modelos de movimiento compactos, aumento temporal y correcciones locales."""
# Carga argparse para usarlo en este ámbito.
import argparse
# Carga os para usarlo en este ámbito.
import os
# Evitar que la búsqueda acapare todos los hilos BLAS.
# Recorre «('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS')» y asigna cada elemento a «key».
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    # Asigna «'2'» a «os.environ[key]».
    os.environ[key]="2"
# Importa Counter desde collections.
from collections import Counter
# Importa datetime desde datetime.
from datetime import datetime
# Importa Path desde pathlib.
from pathlib import Path
# Carga shutil para usarlo en este ámbito.
import shutil
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa Candidate desde application.lsc.lsc70_inference.
from application.lsc.lsc70_inference import Candidate
# Importa DYNAMIC, temporal_warp, transform_temporal, rff_design desde application.lsc.temporal_features.
from application.lsc.temporal_features import DYNAMIC, temporal_warp, transform_temporal, rff_design
# Importa prepare, fit, predict, metrics, write_json desde training.benchmark_lsc70.
from training.benchmark_lsc70 import prepare, fit, predict, metrics, write_json
# Importa DEFAULT_OUTPUT, save_npz_atomic desde training.importers.lsc70.
from training.importers.lsc70 import DEFAULT_OUTPUT, save_npz_atomic
# Importa RUNS, find_run desde training.live_lsc70.
from training.live_lsc70 import RUNS, find_run
# Importa CORRECTIONS, load_corrections desde training.lsc70_corrections.
from training.lsc70_corrections import CORRECTIONS, load_corrections
# Importa scored desde training.retrain_lsc70.
from training.retrain_lsc70 import scored

# Usa «([0, 0.65, 1.55, 2.9, 4.1, 5], [0, 1.6, 2.75, 3.65, 4.35, 5])». Asigna el resultado a «WARP_GRIDS».
WARP_GRIDS = ([0,.65,1.55,2.9,4.1,5], [0,1.6,2.75,3.65,4.35,5])


# dynamic_metric — Resume el resultado de las clases dinámicas.
# Parámetro report → informe que se procesa.
# Parámetro key → identificador de la tecla o del campo.
# Llamadas directas según la ruta que se tome → float, np.mean.
# Retornos explícitos → float(np.mean(values)) if values else 0.0.
def dynamic_metric(report,key):
    # Recorre «DYNAMIC» usando «l» para producir «report['per_class'][l][key]» cuando se cumple «l in
    # report['per_class'] and report['per_class'][l]['support']». Asigna el resultado a «values».
    values=[report["per_class"][l][key] for l in DYNAMIC if l in report["per_class"]
            # Continúa la expresión de dynamic_metric con «and report["per_class"][l]["support"]]».
            and report["per_class"][l]["support"]]
    # Elige «float(np.mean(values))» si se cumple «values» y en otro caso usa «0.0» y devuelve el resultado.
    return float(np.mean(values)) if values else 0.


# expanded_training — Amplía solo los ejemplos de entrenamiento y pondera los gestos dinámicos.
# Parámetro x → matriz de rasgos de entrada.
# Parámetro y → etiquetas de las muestras.
# Parámetro local → muestras recogidas por el usuario.
# Parámetro augment por defecto False → habilita variantes sintéticas de las muestras.
# Parámetro dynamic_weight por defecto 1 → peso asignado a las señas dinámicas.
# Llamadas directas según la ruta que se tome → list, data.extend, labels.extend, zip, temporal_warp,
# data.append, labels.append, np.asarray.
# Retornos explícitos → (np.asarray(data, dtype=np.float32), np.asarray(labels)).
def expanded_training(x,y,local,augment=False,dynamic_weight=1):
    # Documentación original de expanded_training.
    """Muestras nuevas SOLO en train; no altera los participantes de val/test."""
    # Recorre «x» usando «v» para producir «v». Asigna el resultado a «data».
    data=[v for v in x]
    # Construye una lista a partir de «y». Asigna el resultado a «labels».
    labels=list(y)
    # Recorre «local» y asigna cada elemento a «(v, label)».
    for v,label in local:
        # Agrega a «data» los elementos de «(v, v)». Llamadas de esta línea → data.extend((v, v)).
        data.extend((v,v))
        # Agrega a «labels» los elementos de «(label, label)». Llamadas de esta línea → labels.extend((label,
        # label)).
        labels.extend((label,label))
    # Entra en esta rama si se cumple «augment».
    if augment:
        # Recorre «list(zip(data, labels))» y asigna cada elemento a «(v, label)».
        for v,label in list(zip(data,labels)):
            # Entra en esta rama si se cumple «label not in DYNAMIC».
            if label not in DYNAMIC:
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
            # Recorre «WARP_GRIDS» y asigna cada elemento a «grid».
            for grid in WARP_GRIDS:
                # Llama a «temporal_warp» con «x ← v, positions ← grid». Asigna el resultado a «warped».
                warped=temporal_warp(v,grid)
                # Entra en esta rama si se cumple «warped is not None».
                if warped is not None:
                    # Agrega a «data» el valor «warped». Llamadas de esta línea → data.append(warped).
                    data.append(warped)
                    # Agrega a «labels» el valor «label». Llamadas de esta línea → labels.append(label).
                    labels.append(label)
    # Entra en esta rama si se cumple «dynamic_weight > 1».
    if dynamic_weight>1:
        # Recorre «list(zip(data, labels))» y asigna cada elemento a «(v, label)».
        for v,label in list(zip(data,labels)):
            # Entra en esta rama si se cumple «label in DYNAMIC».
            if label in DYNAMIC:
                # Agrega a «data» los elementos de «[v] * (dynamic_weight - 1)». Llamadas de esta línea →
                # data.extend([v] * (dynamic_weight - 1)).
                data.extend([v]*(dynamic_weight-1))
                # Agrega a «labels» los elementos de «[label] * (dynamic_weight - 1)». Llamadas de esta línea
                # → labels.extend([label] * (dynamic_weight - 1)).
                labels.extend([label]*(dynamic_weight-1))
    # Entrega «(np.asarray(data, dtype=np.float32), np.asarray(labels))» al código que llamó a la función.
    return np.asarray(data,dtype=np.float32),np.asarray(labels)


# write_candidate — Guarda los parámetros y clases del candidato temporal.
# Parámetro path → ruta en el sistema de archivos.
# Parámetro params → parámetros del candidato.
# Parámetro classes → clases del modelo en su orden de referencia.
# Llamadas directas según la ruta que se tome → save_npz_atomic, np.asarray.
# Al terminar normalmente devuelve None.
def write_candidate(path, params, classes):
    # Llama a «save_npz_atomic» con «path, schema_version=np.asarray(2), route=np.asarray('temporal'),
    # classes=classes, **params».
    save_npz_atomic(path, schema_version=np.asarray(2),route=np.asarray("temporal"),
                    # Pasa «**params» a «save_npz_atomic».
                    classes=classes,**params)


# optimize — Compara transformaciones, regularización y proyecciones mediante validación antes de abrir el
# conjunto de prueba.
# Parámetro dataset → conjunto de muestras de entrenamiento o evaluación.
# Parámetro corrections → muestras de corrección aportadas localmente.
# Parámetro baseline → modelo de referencia para comparar resultados.
# Parámetro output → destino de los resultados.
# Llamadas directas según la ruta que se tome → Path, prepare, train.any, val.any, test.any, ValueError,
# np.unique, Candidate, np.array_equal, load_corrections, scored, dynamic_metric, str, dict, Counter,
# output.mkdir, write_json, expanded_training, transform_temporal, tx.mean(axis=0).astype, tx.mean,
# tx.std(axis=0).astype, tx.std, ((tx - mean) / std).astype, ((vx - mean) / std).astype, np.asarray,
# np.random.default_rng, rng.normal(0, 1.0 / np.sqrt(z.shape[1]), (z.shape[1], hidden)).astype, rng.normal,
# np.sqrt, rng.uniform(0, 2 * np.pi, hidden).astype, rng.uniform, params.update, rff_design, np.searchsorted,
# fit, metrics, predict, len, report['candidates'].append, print, write_candidate, shutil.copyfile,
# report['base_test']['per_class'].get, report['test']['per_class'].get, sorted,
# report['dynamic_letters'].items, l.upper.
# Retornos explícitos → report.
def optimize(dataset,corrections,baseline,output):
    # Usa «(Path(dataset), Path(baseline), Path(output))». Asigna el resultado a «(dataset, baseline,
    # output)».
    dataset,baseline,output=Path(dataset),Path(baseline),Path(output)
    # Llama a «prepare» con «dataset». Asigna el resultado a «(_, x, y, split, audit)».
    _,x,y,split,audit=prepare(dataset)
    # Recorre «('train', 'validation', 'test')» usando «s» para producir «split == s». Asigna el resultado a
    # «(train, val, test)».
    train,val,test=(split==s for s in ("train","validation","test"))
    # Entra en esta rama si se cumple «not train.any() or not val.any() or (not test.any())».
    if not train.any() or not val.any() or not test.any():
        # Interrumpe el flujo y comunica «ValueError('Se esperan las tres particiones LSC70 originales.')».
        raise ValueError("Se esperan las tres particiones LSC70 originales.")
    # Llama a «np.unique» con «y[train]». Asigna el resultado a «classes».
    classes=np.unique(y[train])
    # Llama a «Candidate» con «path ← baseline / 'temporal_candidate.npz', expected_route ← 'temporal'».
    # Asigna el resultado a «base».
    base=Candidate(baseline/"temporal_candidate.npz","temporal")
    # Entra en esta rama si se cumple «not np.array_equal(base.classes, classes)».
    if not np.array_equal(base.classes,classes):
        # Interrumpe el flujo y comunica «ValueError('El modelo base no corresponde a este dataset.')».
        raise ValueError("El modelo base no corresponde a este dataset.")
    # Llama a «load_corrections» con «folder ← corrections». Asigna el resultado a «(local, rejected)».
    local,rejected=load_corrections(corrections)
    # Recorre «local['temporal']» usando «(v, l)» para producir «(v, l)» cuando se cumple «l in classes».
    # Asigna el resultado a «corrections_used».
    corrections_used=[(v,l) for v,l in local["temporal"] if l in classes]
    # Llama a «scored» con «candidate ← base, x ← x[val], y ← y[val]». Asigna el resultado a «baseline_val».
    baseline_val=scored(base,x[val],y[val])
    # Usa «(dynamic_metric(baseline_val, 'f1'), baseline_val['macro_f1'], baseline_val['accuracy'])». Asigna
    # el resultado a «base_score».
    base_score=(dynamic_metric(baseline_val,"f1"),baseline_val["macro_f1"],baseline_val["accuracy"])
    # Agrupa 9 entradas en un diccionario. Asigna el resultado a «report». Llamadas de esta línea → Counter((l
    # for _, l in corrections_used)).
    report={"dataset":str(dataset),"baseline":str(baseline),"corrections":dict(Counter(l for _,l in corrections_used)),
            # Guarda en la clave «'base_dynamic_f1'» el valor «base_score[0]».
            "rejected_corrections":rejected,"base_validation":baseline_val,"base_dynamic_f1":base_score[0],
            # Guarda en la clave «'selection_rule'» el valor «'Max F1 macro de letras dinámicas, sin perder
            # más de 2 puntos de …».
            "candidates":[],"selection_rule":"Max F1 macro de letras dinámicas, sin perder más de 2 puntos de F1 global; el test solo se consulta al final.",
            # Guarda en la clave «'note'» el valor «'El aumento por deformación temporal conserva orden y
            # extremos; n…».
            "note":"El aumento por deformación temporal conserva orden y extremos; no simula tiempos reales de las imágenes originales."}
    # Crea el directorio que recibirá los archivos mediante «output.mkdir» con «parents=True, exist_ok=False».
    output.mkdir(parents=True,exist_ok=False)
    # Forma la ruta «output / 'temporal_report.json'». Asigna el resultado a «path».
    path=output/"temporal_report.json"
    # Llama a «write_json» con «path, data ← report».
    write_json(path,report)
    # Deja «best» sin un valor activo (None). Asigna a «best_score» la referencia actual de «base_score».
    best=None;best_score=base_score
    # Deja «experimental» sin un valor activo (None). Usa «(-1.0, -1.0, -1.0)». Asigna el resultado a
    # «experimental_score».
    experimental=None;experimental_score=(-1.,-1.,-1.)
    # Variantes lineales y no lineales. El tamaño de RFF es acotado;
    # los candidatos guardan pesos, no todos los ejemplos.
    # Usa «[('raw', False, 1, 0), ('raw', True, 1, 0), ('raw', True, 2, 0), ('motion', False, 1, 0…». Asigna
    # el resultado a «configs».
    configs=[
        # Continúa la expresión de optimize con «("raw",False,1,0),("raw",True,1,0),("raw",True,2,0),».
        ("raw",False,1,0),("raw",True,1,0),("raw",True,2,0),
        # Continúa la expresión de optimize con
        # «("motion",False,1,0),("motion",True,1,0),("motion",True,2,0),».
        ("motion",False,1,0),("motion",True,1,0),("motion",True,2,0),
        # Continúa la expresión de optimize con
        # «("raw",True,1,192),("motion",True,1,192),("motion",True,2,256),».
        ("raw",True,1,192),("motion",True,1,192),("motion",True,2,256),
    # Termina la expresión abierta en las líneas anteriores.
    ]
    # Recorre «configs» y asigna cada elemento a «(transform, augment, weight, hidden)».
    for transform,augment,weight,hidden in configs:
        # Llama a «expanded_training» con «x ← x[train], y ← y[train], local ← corrections_used, augment,
        # dynamic_weight ← weight». Asigna el resultado a «(tx, ty)».
        tx,ty=expanded_training(x[train],y[train],corrections_used,augment,weight)
        # Llama a «transform_temporal» con «x ← tx, kind ← transform». Asigna el resultado a «tx».
        tx=transform_temporal(tx,transform)
        # Llama a «transform_temporal» con «x ← x[val], kind ← transform». Asigna el resultado a «vx».
        vx=transform_temporal(x[val],transform)
        # Convierte el tipo de los elementos del arreglo mediante «tx.mean(axis=0).astype» con «np.float32».
        # Asigna el resultado a «mean».
        mean=tx.mean(axis=0).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «tx.std(axis=0).astype» con «np.float32».
        # Asigna el resultado a «std».
        std=tx.std(axis=0).astype(np.float32)
        # Asigna «1.0» a «std[std < 1e-06]».
        std[std<1e-6]=1.
        # Convierte el tipo de los elementos del arreglo mediante «((tx - mean) / std).astype» con
        # «np.float32». Asigna el resultado a «z».
        z=((tx-mean)/std).astype(np.float32)
        # Convierte el tipo de los elementos del arreglo mediante «((vx - mean) / std).astype» con
        # «np.float32». Asigna el resultado a «zv».
        zv=((vx-mean)/std).astype(np.float32)
        # Agrupa 4 entradas en un diccionario. Asigna el resultado a «params». Llamadas de esta línea →
        # np.asarray(transform).
        params={"transform":np.asarray(transform),"mean":mean,"std":std,
                # Guarda en la clave «'model_type'» el valor «np.asarray('rff_ridge' if hidden else 'ridge')».
                "model_type":np.asarray("rff_ridge" if hidden else "ridge")}
        # Entra en esta rama si se cumple «hidden».
        if hidden:
            # Llama a «np.random.default_rng» con «42 + hidden». Asigna el resultado a «rng».
            rng=np.random.default_rng(42+hidden)
            # Convierte el tipo de los elementos del arreglo mediante «rng.normal(0, 1.0 /
            # np.sqrt(z.shape[1]), (z.shape[1], hidden)).astype» con «np.float32». Asigna el resultado a
            # «projection».
            projection=rng.normal(0,1./np.sqrt(z.shape[1]),(z.shape[1],hidden)).astype(np.float32)
            # Convierte el tipo de los elementos del arreglo mediante «rng.uniform(0, 2 * np.pi,
            # hidden).astype» con «np.float32». Asigna el resultado a «phase».
            phase=rng.uniform(0,2*np.pi,hidden).astype(np.float32)
            # Actualiza los campos de «params» con «projection=projection, phase=phase». Llamadas de esta
            # línea → params.update(projection=projection, phase=phase).
            params.update(projection=projection,phase=phase)
            # Llama a «rff_design» con «z, projection, phase». Asigna el resultado a «z».
            z=rff_design(z,projection,phase)
            # Llama a «rff_design» con «z ← zv, projection, phase». Asigna el resultado a «zv».
            zv=rff_design(zv,projection,phase)
        # Llama a «np.searchsorted» con «classes, ty». Asigna el resultado a «yi».
        yi=np.searchsorted(classes,ty)
        # Varios grados de regularización, evitando una búsqueda demasiado pesada.
        # Recorre «(1.0, 10.0, 40.0)» y asigna cada elemento a «alpha».
        for alpha in (1.,10.,40.):
            # Llama a «fit» con «name ← 'ridge', x ← z, y ← yi, classes, parameter ← alpha». Asigna el
            # resultado a «model».
            model=fit("ridge",z,yi,classes,alpha)
            # Llama a «metrics» con «truth ← y[val], predictions ← predict('ridge', model, zv, classes),
            # labels ← classes». Asigna el resultado a «m».
            m=metrics(y[val],predict("ridge",model,zv,classes),classes)
            # Usa «(dynamic_metric(m, 'f1'), m['macro_f1'], m['accuracy'])». Asigna el resultado a «score».
            score=(dynamic_metric(m,"f1"),m["macro_f1"],m["accuracy"])
            # Agrupa 11 entradas en un diccionario. Asigna el resultado a «config».
            config={"transform":transform,"warp":augment,"dynamic_weight":weight,
                    # Guarda en la clave «'training_rows'» el valor «len(ty)».
                    "nonlinear_features":hidden,"alpha":alpha,"training_rows":len(ty),
                    # Guarda en la clave «'dynamic_recall'» el valor «dynamic_metric(m, 'recall')».
                    "dynamic_f1":score[0],"dynamic_recall":dynamic_metric(m,"recall"),
                    # Guarda en la clave «'accuracy'» el valor «score[2]».
                    "macro_f1":score[1],"accuracy":score[2],
                    # Guarda en la clave «'eligible'» el valor «score[1] >= base_score[1] - 0.02 and score[0]
                    # >= base_score[0]».
                    "eligible":score[1]>=base_score[1]-.02 and score[0]>=base_score[0]}
            # Agrega a «report['candidates']» el valor «config». Llamadas de esta línea →
            # report['candidates'].append(config).
            report["candidates"].append(config)
            # Usa «({**params, **model}, config, m)». Asigna el resultado a «item».
            item=({**params,**model},config,m)
            # Entra en esta rama si se cumple «score > experimental_score».
            if score>experimental_score:
                # Asigna a «experimental_score» la referencia actual de «score». Asigna a «experimental» la
                # referencia actual de «item».
                experimental_score=score;experimental=item
            # Entra en esta rama si se cumple «config['eligible'] and score > best_score».
            if config["eligible"] and score>best_score:
                # Asigna a «best_score» la referencia actual de «score». Asigna a «best» la referencia actual
                # de «item».
                best_score=score;best=item
            # Escribe en la salida «f'{transform} warp={augment} peso={weight} rf…, flush=True». Llamadas de
            # esta línea → print(f'{transform} warp={augment} peso={weight} rf…, flush=True).
            print(f"{transform} warp={augment} peso={weight} rff={hidden} alpha={alpha:g} "
                  # Pasa el argumento flush = «True» a «print».
                  f"| val F1 dinamicas={score[0]:.3f}, global={score[1]:.3f}",flush=True)
            # Llama a «write_json» con «path, data ← report».
            write_json(path,report)
    # Forma la ruta «output / 'temporal_candidate.npz'». Asigna el resultado a «dest».
    dest=output/"temporal_candidate.npz"
    # Entra en esta rama si se cumple «best is not None».
    if best is not None:
        # Asigna a «(p, c, m)» la referencia actual de «best».
        p,c,m=best
        # Llama a «write_candidate» con «path ← dest, params ← p, classes».
        write_candidate(dest,p,classes)
        # Agrupa 2 entradas en un diccionario. Asigna el resultado a «report['selected']».
        report["selected"]={"type":"optimized",**c}
        # Asigna a «report['validation']» la referencia actual de «m».
        report["validation"]=m
    # Sigue esta alternativa si no se tomó la rama anterior.
    else:
        # Copia el archivo al destino indicado mediante «shutil.copyfile» con «baseline /
        # 'temporal_candidate.npz', dest».
        shutil.copyfile(baseline/"temporal_candidate.npz",dest)
        # Agrupa 2 entradas en un diccionario. Asigna el resultado a «report['selected']».
        report["selected"]={"type":"baseline","reason":"Sin candidato elegible que supere al modelo base en validación."}
        # Asigna a «report['validation']» la referencia actual de «baseline_val».
        report["validation"]=baseline_val
        # Entra en esta rama si se cumple «experimental is not None».
        if experimental is not None:
            # Asigna a «(p, c, m)» la referencia actual de «experimental».
            p,c,m=experimental
            # Llama a «write_candidate» con «path ← output / 'temporal_experimental.npz', params ← p,
            # classes».
            write_candidate(output/"temporal_experimental.npz",p,classes)
            # Agrupa 2 entradas en un diccionario. Asigna el resultado a «report['experimental']».
            report["experimental"]={**c,"file":"temporal_experimental.npz"}
    # Copia el archivo al destino indicado mediante «shutil.copyfile» con «baseline / 'static_candidate.npz',
    # output / 'static_candidate.npz'».
    shutil.copyfile(baseline/"static_candidate.npz",output/"static_candidate.npz")
    # Evaluar exclusivamente el seleccionado y la base después de seleccionar.
    # Llama a «Candidate» con «path ← dest, expected_route ← 'temporal'». Asigna el resultado a «selected».
    selected=Candidate(dest,"temporal")
    # Llama a «scored» con «candidate ← base, x ← x[test], y ← y[test]». Asigna el resultado a
    # «report['base_test']».
    report["base_test"]=scored(base,x[test],y[test])
    # Llama a «scored» con «candidate ← selected, x ← x[test], y ← y[test]». Asigna el resultado a
    # «report['test']».
    report["test"]=scored(selected,x[test],y[test])
    # Llama a «dynamic_metric» con «report ← report['test'], key ← 'f1'». Asigna el resultado a
    # «report['test_dynamic_f1']».
    report["test_dynamic_f1"]=dynamic_metric(report["test"],"f1")
    # Llama a «dynamic_metric» con «report ← report['base_test'], key ← 'f1'». Asigna el resultado a
    # «report['base_test_dynamic_f1']».
    report["base_test_dynamic_f1"]=dynamic_metric(report["base_test"],"f1")
    # Recorre «sorted(DYNAMIC)» usando «l» para producir «l → {'before':
    # report['base_test']['per_class'].get(l), 'after': …». Asigna el resultado a «report['dynamic_letters']».
    report["dynamic_letters"]={l:{"before":report["base_test"]["per_class"].get(l),
                                    # Guarda en la clave «'after'» el valor
                                    # «report['test']['per_class'].get(l)».
                                    "after":report["test"]["per_class"].get(l)}
                               # Continúa la expresión de optimize con «for l in sorted(DYNAMIC)}».
                               for l in sorted(DYNAMIC)}
    # Llama a «write_json» con «path, data ← report».
    write_json(path,report)
    # Llama a «write_json» con «path ← output / 'status.json', data ← {'status': 'completed', 'kind':
    # 'temporal', '…».
    write_json(output/"status.json",{"status":"completed","kind":"temporal","baseline":baseline.name})
    # Escribe en la salida «f"Seleccionado: {report['selected']['type']} …, flush=True». Llamadas de esta
    # línea → print(f"Seleccionado: {report['selected']['type']} …, flush=True).
    print(f"Seleccionado: {report['selected']['type']} | F1 dinamicas test "
          # Pasa el argumento flush = «True» a «print».
          f"{report['base_test_dynamic_f1']:.3f} -> {report['test_dynamic_f1']:.3f}",flush=True)
    # Recorre «report['dynamic_letters'].items()» y asigna cada elemento a «(l, results)».
    for l,results in report["dynamic_letters"].items():
        # Usa «(results['before'], results['after'])». Asigna el resultado a «(a, b)».
        a,b=results["before"],results["after"]
        # Entra en esta rama si se cumple «a and b and a['support']».
        if a and b and a["support"]:
            # Escribe en la salida «f" {l.upper()}: recall {a['recall']:.1%} -> {…, flush=True». Llamadas de
            # esta línea → print(f" {l.upper()}: recall {a['recall']:.1%} -> {…, flush=True).
            print(f"  {l.upper()}: recall {a['recall']:.1%} -> {b['recall']:.1%}",flush=True)
    # Escribe en la salida «'Informe:', path, flush=True». Llamadas de esta línea → print('Informe:', path,
    # flush=True).
    print("Informe:",path,flush=True)
    # Entrega «report» al código que llamó a la función.
    return report


# main — Interpreta rutas y opciones para iniciar la optimización.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, find_run, datetime.now().strftime, datetime.now, optimize.
# Al terminar normalmente devuelve None.
def main(argv=None):
    # Llama a «argparse.ArgumentParser» con «description=__doc__». Asigna el resultado a «parser».
    parser=argparse.ArgumentParser(description=__doc__)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--dataset', type=Path, default=DEFAULT_OUTPUT».
    parser.add_argument("--dataset",type=Path,default=DEFAULT_OUTPUT)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--corrections', type=Path, default=CORRECTIONS».
    parser.add_argument("--corrections",type=Path,default=CORRECTIONS)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--baseline', type=Path».
    parser.add_argument("--baseline",type=Path)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--output', type=Path».
    parser.add_argument("--output",type=Path)
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args=parser.parse_args(argv)
    # Evalúa de izquierda a derecha «args.baseline or find_run()» hasta el primer valor verdadero. Asigna el
    # resultado a «baseline».
    baseline=args.baseline or find_run()
    # Evalúa de izquierda a derecha «args.output or RUNS / ('temporal_' + datetime.now().strftime('%Y%…» hasta
    # el primer valor verdadero. Asigna el resultado a «output».
    output=args.output or RUNS/("temporal_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    # Llama a «optimize» con «dataset ← args.dataset, corrections ← args.corrections, baseline, output».
    optimize(args.dataset,args.corrections,baseline,output)


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Llama a «main» sin pasar argumentos.
    main()
