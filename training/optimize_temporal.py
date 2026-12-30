"""Compara modelos de movimiento compactos, aumento temporal y correcciones locales."""
import argparse
import os
# Evitar que la búsqueda acapare todos los hilos BLAS.
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"):
    os.environ[key]="2"
from collections import Counter
from datetime import datetime
from pathlib import Path
import shutil
import numpy as np

from application.lsc.lsc70_inference import Candidate
from application.lsc.temporal_features import DYNAMIC, temporal_warp, transform_temporal, rff_design
from training.benchmark_lsc70 import prepare, fit, predict, metrics, write_json
from training.importers.lsc70 import DEFAULT_OUTPUT, save_npz_atomic
from training.live_lsc70 import RUNS, find_run
from training.lsc70_corrections import CORRECTIONS, load_corrections
from training.retrain_lsc70 import scored

WARP_GRIDS = ([0,.65,1.55,2.9,4.1,5], [0,1.6,2.75,3.65,4.35,5])


# Resume el resultado de las clases dinámicas.
def dynamic_metric(report,key):
    values=[report["per_class"][l][key] for l in DYNAMIC if l in report["per_class"]
            and report["per_class"][l]["support"]]
    return float(np.mean(values)) if values else 0.


# Amplía solo los ejemplos de entrenamiento y pondera los gestos dinámicos.
def expanded_training(x,y,local,augment=False,dynamic_weight=1):
    """Muestras nuevas SOLO en train; no altera los participantes de val/test."""
    data=[v for v in x]
    labels=list(y)
    for v,label in local:
        data.extend((v,v))
        labels.extend((label,label))
    if augment:
        for v,label in list(zip(data,labels)):
            if label not in DYNAMIC:
                continue
            for grid in WARP_GRIDS:
                warped=temporal_warp(v,grid)
                if warped is not None:
                    data.append(warped)
                    labels.append(label)
    if dynamic_weight>1:
        for v,label in list(zip(data,labels)):
            if label in DYNAMIC:
                data.extend([v]*(dynamic_weight-1))
                labels.extend([label]*(dynamic_weight-1))
    return np.asarray(data,dtype=np.float32),np.asarray(labels)


# Guarda los parámetros y clases del candidato temporal.
def write_candidate(path, params, classes):
    save_npz_atomic(path, schema_version=np.asarray(2),route=np.asarray("temporal"),
                    classes=classes,**params)


# Compara transformaciones, regularización y proyecciones mediante validación antes de abrir el
# conjunto de prueba.
def optimize(dataset,corrections,baseline,output):
    dataset,baseline,output=Path(dataset),Path(baseline),Path(output)
    _,x,y,split,audit=prepare(dataset)
    train,val,test=(split==s for s in ("train","validation","test"))
    if not train.any() or not val.any() or not test.any():
        raise ValueError("Se esperan las tres particiones LSC70 originales.")
    classes=np.unique(y[train])
    base=Candidate(baseline/"temporal_candidate.npz","temporal")
    if not np.array_equal(base.classes,classes):
        raise ValueError("El modelo base no corresponde a este dataset.")
    local,rejected=load_corrections(corrections)
    corrections_used=[(v,l) for v,l in local["temporal"] if l in classes]
    baseline_val=scored(base,x[val],y[val])
    base_score=(dynamic_metric(baseline_val,"f1"),baseline_val["macro_f1"],baseline_val["accuracy"])
    report={"dataset":str(dataset),"baseline":str(baseline),"corrections":dict(Counter(l for _,l in corrections_used)),
            "rejected_corrections":rejected,"base_validation":baseline_val,"base_dynamic_f1":base_score[0],
            "candidates":[],"selection_rule":"Max F1 macro de letras dinámicas, sin perder más de 2 puntos de F1 global; el test solo se consulta al final.",
            "note":"El aumento por deformación temporal conserva orden y extremos; no simula tiempos reales de las imágenes originales."}
    output.mkdir(parents=True,exist_ok=False)
    path=output/"temporal_report.json"
    write_json(path,report)
    best=None;best_score=base_score
    experimental=None;experimental_score=(-1.,-1.,-1.)
    # Variantes lineales y no lineales. El tamaño de RFF es acotado;
    # los candidatos guardan pesos, no todos los ejemplos.
    configs=[
        ("raw",False,1,0),("raw",True,1,0),("raw",True,2,0),
        ("motion",False,1,0),("motion",True,1,0),("motion",True,2,0),
        ("raw",True,1,192),("motion",True,1,192),("motion",True,2,256),
    ]
    for transform,augment,weight,hidden in configs:
        tx,ty=expanded_training(x[train],y[train],corrections_used,augment,weight)
        tx=transform_temporal(tx,transform)
        vx=transform_temporal(x[val],transform)
        mean=tx.mean(axis=0).astype(np.float32)
        std=tx.std(axis=0).astype(np.float32)
        std[std<1e-6]=1.
        z=((tx-mean)/std).astype(np.float32)
        zv=((vx-mean)/std).astype(np.float32)
        params={"transform":np.asarray(transform),"mean":mean,"std":std,
                "model_type":np.asarray("rff_ridge" if hidden else "ridge")}
        if hidden:
            rng=np.random.default_rng(42+hidden)
            projection=rng.normal(0,1./np.sqrt(z.shape[1]),(z.shape[1],hidden)).astype(np.float32)
            phase=rng.uniform(0,2*np.pi,hidden).astype(np.float32)
            params.update(projection=projection,phase=phase)
            z=rff_design(z,projection,phase)
            zv=rff_design(zv,projection,phase)
        yi=np.searchsorted(classes,ty)
        # Varios grados de regularización, evitando una búsqueda demasiado pesada.
        for alpha in (1.,10.,40.):
            model=fit("ridge",z,yi,classes,alpha)
            m=metrics(y[val],predict("ridge",model,zv,classes),classes)
            score=(dynamic_metric(m,"f1"),m["macro_f1"],m["accuracy"])
            config={"transform":transform,"warp":augment,"dynamic_weight":weight,
                    "nonlinear_features":hidden,"alpha":alpha,"training_rows":len(ty),
                    "dynamic_f1":score[0],"dynamic_recall":dynamic_metric(m,"recall"),
                    "macro_f1":score[1],"accuracy":score[2],
                    "eligible":score[1]>=base_score[1]-.02 and score[0]>=base_score[0]}
            report["candidates"].append(config)
            item=({**params,**model},config,m)
            if score>experimental_score:
                experimental_score=score;experimental=item
            if config["eligible"] and score>best_score:
                best_score=score;best=item
            print(f"{transform} warp={augment} peso={weight} rff={hidden} alpha={alpha:g} "
                  f"| val F1 dinamicas={score[0]:.3f}, global={score[1]:.3f}",flush=True)
            write_json(path,report)
    dest=output/"temporal_candidate.npz"
    if best is not None:
        p,c,m=best
        write_candidate(dest,p,classes)
        report["selected"]={"type":"optimized",**c}
        report["validation"]=m
    else:
        shutil.copyfile(baseline/"temporal_candidate.npz",dest)
        report["selected"]={"type":"baseline","reason":"Sin candidato elegible que supere al modelo base en validación."}
        report["validation"]=baseline_val
        if experimental is not None:
            p,c,m=experimental
            write_candidate(output/"temporal_experimental.npz",p,classes)
            report["experimental"]={**c,"file":"temporal_experimental.npz"}
    shutil.copyfile(baseline/"static_candidate.npz",output/"static_candidate.npz")
    # Evaluar exclusivamente el seleccionado y la base después de seleccionar.
    selected=Candidate(dest,"temporal")
    report["base_test"]=scored(base,x[test],y[test])
    report["test"]=scored(selected,x[test],y[test])
    report["test_dynamic_f1"]=dynamic_metric(report["test"],"f1")
    report["base_test_dynamic_f1"]=dynamic_metric(report["base_test"],"f1")
    report["dynamic_letters"]={l:{"before":report["base_test"]["per_class"].get(l),
                                    "after":report["test"]["per_class"].get(l)}
                               for l in sorted(DYNAMIC)}
    write_json(path,report)
    write_json(output/"status.json",{"status":"completed","kind":"temporal","baseline":baseline.name})
    print(f"Seleccionado: {report['selected']['type']} | F1 dinamicas test "
          f"{report['base_test_dynamic_f1']:.3f} -> {report['test_dynamic_f1']:.3f}",flush=True)
    for l,results in report["dynamic_letters"].items():
        a,b=results["before"],results["after"]
        if a and b and a["support"]:
            print(f"  {l.upper()}: recall {a['recall']:.1%} -> {b['recall']:.1%}",flush=True)
    print("Informe:",path,flush=True)
    return report


# Interpreta rutas y opciones para iniciar la optimización.
def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset",type=Path,default=DEFAULT_OUTPUT)
    parser.add_argument("--corrections",type=Path,default=CORRECTIONS)
    parser.add_argument("--baseline",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    baseline=args.baseline or find_run()
    output=args.output or RUNS/("temporal_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    optimize(args.dataset,args.corrections,baseline,output)


if __name__=="__main__":
    main()
