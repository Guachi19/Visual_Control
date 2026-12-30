"""Regresión Ridge correctiva: conserva el dataset original y los candidatos anteriores."""
import argparse
from collections import Counter
from datetime import datetime
from pathlib import Path
import shutil
import numpy as np

from application.lsc.lsc70_inference import Candidate
from training.benchmark_lsc70 import prepare, fit, predict, metrics, write_json
from training.importers.lsc70 import DEFAULT_OUTPUT, DYNAMIC_CLASSES, save_npz_atomic
from training.live_lsc70 import RUNS, find_run
from training.lsc70_corrections import CORRECTIONS, load_corrections, ROUTES


# Calcula predicciones y métricas para un conjunto de muestras.
def scored(candidate,x,y):
    pred=np.asarray([candidate.predict(row).label for row in x])
    return metrics(y,pred,candidate.classes)


# Mide qué fracción de las señas objetivo se reconoció correctamente.
def target_recall(report,targets):
    vals=[report["per_class"][label]["recall"] for label in targets
          if label in report["per_class"] and report["per_class"][label]["support"]]
    return float(np.mean(vals)) if vals else None


# Incorpora correcciones, compara con la referencia en validación y evalúa al final sobre
# prueba.
def retrain(dataset, corrections, baseline, output):
    dataset, baseline, output = Path(dataset), Path(baseline), Path(output)
    rows,rejected=load_corrections(corrections)
    if not any(rows.values()):
        raise ValueError("No hay capturas correctivas válidas. Usa la opción 17 primero.")
    xs,xt,y,split,audit=prepare(dataset)
    output.mkdir(parents=True,exist_ok=False)
    report={"baseline":str(baseline),"dataset":str(dataset),"corrections":str(corrections),
            "rejected":rejected,"routes":{},"selection":
            "Máxima recuperación media de letras corregidas en validación, con pérdida F1 macro global <= 0.03. "
            "Sin consultar test para elegir; capturas correctivas solo en train."}
    for route,x,mask in (("static",xs,~np.isin(y,list(DYNAMIC_CLASSES))),
                         ("temporal",xt,np.ones(len(y),dtype=bool))):
        train,val,test=(mask & (split==s) for s in ("train","validation","test"))
        basefile=baseline/(route+"_candidate.npz")
        base=Candidate(basefile,route)
        classes=np.unique(y[train])
        if not np.array_equal(classes,base.classes):
            raise ValueError(f"{route}: clases de baseline distintas del dataset. Elige la ejecución original correcta.")
        usable=[(v,l) for v,l in rows[route] if l in classes]
        targets=sorted(set(l for _,l in usable))
        reference=scored(base,x[val],y[val])
        result={"corrections_by_label":dict(Counter(l for _,l in usable)),
                "ignored_labels":dict(Counter(l for _,l in rows[route] if l not in classes)),
                "baseline_validation":reference,"baseline_target_recall":target_recall(reference,targets),
                "candidates":[]}
        report["routes"][route]=result
        destination=output/(route+"_candidate.npz")
        winner=None
        if usable:
            cx=np.asarray([v for v,_ in usable])
            cy=np.asarray([l for _,l in usable])
            best=(-1.,-1.,-1.)
            for weight in (1,2,4):
                tx=np.concatenate((x[train],np.tile(cx,(weight,1))))
                ty=np.concatenate((y[train],np.tile(cy,weight)))
                mean=tx.mean(axis=0).astype(np.float32)
                std=tx.std(axis=0).astype(np.float32)
                std[std<1e-6]=1
                training=((tx-mean)/std).astype(np.float32)
                zi=np.searchsorted(classes,ty)
                zv=((x[val]-mean)/std).astype(np.float32)
                for alpha in (.1,1.,10.,100.):
                    model=fit("ridge",training,zi,classes,alpha)
                    m=metrics(y[val],predict("ridge",model,zv,classes),classes)
                    recall=target_recall(m,targets)
                    eligible=m["macro_f1"]>=reference["macro_f1"]-.03
                    result["candidates"].append({"weight":weight,"alpha":alpha,
                                                 "validation_f1":m["macro_f1"],
                                                 "validation_accuracy":m["accuracy"],
                                                 "target_recall":recall,"eligible":eligible})
                    score=(recall if recall is not None else m["macro_f1"],m["macro_f1"],m["accuracy"])
                    if eligible and score>best:
                        best=score
                        winner=(weight,alpha,model,mean,std,m)
            if winner is not None:
                weight,alpha,model,mean,std,m=winner
                save_npz_atomic(destination,model_type=np.asarray("ridge"),classes=classes,
                                mean=mean,std=std,route=np.asarray(route),schema_version=np.asarray(1),**model)
                result["selection"]={"type":"corrected","weight":weight,"alpha":alpha}
                result["validation"]=m
            else:
                result["selection"]={"type":"baseline","reason":"Ningún candidato respeta el límite de F1."}
        else:
            result["selection"]={"type":"baseline","reason":"Sin correcciones de esta ruta."}
        if winner is None:
            shutil.copyfile(basefile,destination)
            result["validation"]=reference
        # Solo evaluar en test cuando la selección por validación ya está cerrada.
        selected=Candidate(destination,route)
        result["baseline_test"]=scored(base,x[test],y[test])
        result["test"]=scored(selected,x[test],y[test])
        result["target_recall"]=target_recall(result["validation"],targets)
        result["target_test_recall"]=target_recall(result["test"],targets)
        print(f"{route}: {result['selection']['type']} | "
              f"F1 val {reference['macro_f1']:.3f} -> {result['validation']['macro_f1']:.3f} | "
              f"test accuracy {result['baseline_test']['accuracy']:.3f} -> {result['test']['accuracy']:.3f}",flush=True)
        print(f"  Correcciones {result['corrections_by_label']} | recall objetivo val {result['baseline_target_recall']} -> {result['target_recall']}",flush=True)
        write_json(output/"correction_report.json",report)
    write_json(output/"status.json",{"status":"completed","kind":"corrected","baseline":baseline.name})
    return report


# Prepara las rutas de datos, correcciones y salida del reentrenamiento.
def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset",type=Path,default=DEFAULT_OUTPUT)
    parser.add_argument("--corrections",type=Path,default=CORRECTIONS)
    parser.add_argument("--baseline",type=Path,help="Ejecución original (overnight) que se desea conservar.")
    parser.add_argument("--output",type=Path)
    args=parser.parse_args(argv)
    baseline=args.baseline or find_run(include_corrected=False)
    output=args.output or RUNS/("corrected_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    retrain(args.dataset,args.corrections,baseline,output)
    print("Resultados:",output,flush=True)
    print("Opción 16 cargará el último candidato completo. Usa --run para volver a la base original.",flush=True)


if __name__=="__main__":
    main()
