# Documentación original de retrain_lsc70.py.
"""Regresión Ridge correctiva: conserva el dataset original y los candidatos anteriores."""
# Carga argparse para usarlo en este ámbito.
import argparse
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
# Importa prepare, fit, predict, metrics, write_json desde training.benchmark_lsc70.
from training.benchmark_lsc70 import prepare, fit, predict, metrics, write_json
# Importa DEFAULT_OUTPUT, DYNAMIC_CLASSES, save_npz_atomic desde training.importers.lsc70.
from training.importers.lsc70 import DEFAULT_OUTPUT, DYNAMIC_CLASSES, save_npz_atomic
# Importa RUNS, find_run desde training.live_lsc70.
from training.live_lsc70 import RUNS, find_run
# Importa CORRECTIONS, load_corrections, ROUTES desde training.lsc70_corrections.
from training.lsc70_corrections import CORRECTIONS, load_corrections, ROUTES


# scored — Calcula predicciones y métricas para un conjunto de muestras.
# Parámetro candidate → modelo candidato que se evalúa.
# Parámetro x → matriz de rasgos de entrada.
# Parámetro y → etiquetas de las muestras.
# Llamadas directas según la ruta que se tome → np.asarray, candidate.predict, metrics.
# Retornos explícitos → metrics(y, pred, candidate.classes).
def scored(candidate,x,y):
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[candidate.predict(row).label
    # for row in x]». Asigna el resultado a «pred».
    pred=np.asarray([candidate.predict(row).label for row in x])
    # Llama a «metrics» con «truth ← y, predictions ← pred, labels ← candidate.classes» y devuelve el
    # resultado.
    return metrics(y,pred,candidate.classes)


# target_recall — Mide qué fracción de las señas objetivo se reconoció correctamente.
# Parámetro report → informe que se procesa.
# Parámetro targets → categorías que interesa recuperar.
# Llamadas directas según la ruta que se tome → float, np.mean.
# Retornos explícitos → float(np.mean(vals)) if vals else None.
def target_recall(report,targets):
    # Recorre «targets» usando «label» para producir «report['per_class'][label]['recall']» cuando se cumple
    # «label in report['per_class'] and report['per_class'][label]['supp…». Asigna el resultado a «vals».
    vals=[report["per_class"][label]["recall"] for label in targets
          # Continúa la expresión de target_recall con «if label in report["per_class"] and
          # report["per_class"][label]["s…».
          if label in report["per_class"] and report["per_class"][label]["support"]]
    # Elige «float(np.mean(vals))» si se cumple «vals» y en otro caso usa «None» y devuelve el resultado.
    return float(np.mean(vals)) if vals else None


# retrain — Incorpora correcciones, compara con la referencia en validación y evalúa al final sobre prueba.
# Parámetro dataset → conjunto de muestras de entrenamiento o evaluación.
# Parámetro corrections → muestras de corrección aportadas localmente.
# Parámetro baseline → modelo de referencia para comparar resultados.
# Parámetro output → destino de los resultados.
# Llamadas directas según la ruta que se tome → Path, load_corrections, any, rows.values, ValueError, prepare,
# output.mkdir, str, np.isin, list, np.ones, len, Candidate, np.unique, np.array_equal, sorted, set, scored,
# dict, Counter, target_recall, np.asarray, np.concatenate, np.tile, tx.mean(axis=0).astype, tx.mean,
# tx.std(axis=0).astype, tx.std, ((tx - mean) / std).astype, np.searchsorted, ((x[val] - mean) / std).astype,
# fit, metrics, predict, result['candidates'].append, save_npz_atomic, shutil.copyfile, print, write_json.
# Retornos explícitos → report.
def retrain(dataset, corrections, baseline, output):
    # Usa «(Path(dataset), Path(baseline), Path(output))». Asigna el resultado a «(dataset, baseline,
    # output)».
    dataset, baseline, output = Path(dataset), Path(baseline), Path(output)
    # Llama a «load_corrections» con «folder ← corrections». Asigna el resultado a «(rows, rejected)».
    rows,rejected=load_corrections(corrections)
    # Entra en esta rama si se cumple «not any(rows.values())».
    if not any(rows.values()):
        # Interrumpe el flujo y comunica «ValueError('No hay capturas correctivas válidas. Usa la opción 17
        # primero.')».
        raise ValueError("No hay capturas correctivas válidas. Usa la opción 17 primero.")
    # Llama a «prepare» con «dataset». Asigna el resultado a «(xs, xt, y, split, audit)».
    xs,xt,y,split,audit=prepare(dataset)
    # Crea el directorio que recibirá los archivos mediante «output.mkdir» con «parents=True, exist_ok=False».
    output.mkdir(parents=True,exist_ok=False)
    # Agrupa 6 entradas en un diccionario. Asigna el resultado a «report».
    report={"baseline":str(baseline),"dataset":str(dataset),"corrections":str(corrections),
            # Guarda en la clave «'selection'» el valor «'Máxima recuperación media de letras corregidas en
            # validación, co…».
            "rejected":rejected,"routes":{},"selection":
            # Completa la expresión con «"Máxima recuperación media de letras corregidas en validación, co…».
            "Máxima recuperación media de letras corregidas en validación, con pérdida F1 macro global <= 0.03. "
            # Continúa la expresión de retrain con «"Sin consultar test para elegir; capturas correctivas solo
            # en tra…».
            "Sin consultar test para elegir; capturas correctivas solo en train."}
    # Recorre «(('static', xs, ~np.isin(y, list(DYNAMIC_CLASSES))), ('temporal', xt, np.ones(len(y), d…» y
    # asigna cada elemento a «(route, x, mask)».
    for route,x,mask in (("static",xs,~np.isin(y,list(DYNAMIC_CLASSES))),
                         # Completa la expresión con «("temporal",xt,np.ones(len(y),dtype=bool))):».
                         ("temporal",xt,np.ones(len(y),dtype=bool))):
        # Recorre «('train', 'validation', 'test')» usando «s» para producir «mask & (split == s)». Asigna el
        # resultado a «(train, val, test)».
        train,val,test=(mask & (split==s) for s in ("train","validation","test"))
        # Divide «baseline» por «route + '_candidate.npz'». Asigna el resultado a «basefile».
        basefile=baseline/(route+"_candidate.npz")
        # Llama a «Candidate» con «path ← basefile, expected_route ← route». Asigna el resultado a «base».
        base=Candidate(basefile,route)
        # Llama a «np.unique» con «y[train]». Asigna el resultado a «classes».
        classes=np.unique(y[train])
        # Entra en esta rama si se cumple «not np.array_equal(classes, base.classes)».
        if not np.array_equal(classes,base.classes):
            # Interrumpe el flujo y comunica «ValueError(f'{route}: clases de baseline distintas del dataset.
            # Elige la ejecución orig…».
            raise ValueError(f"{route}: clases de baseline distintas del dataset. Elige la ejecución original correcta.")
        # Recorre «rows[route]» usando «(v, l)» para producir «(v, l)» cuando se cumple «l in classes». Asigna
        # el resultado a «usable».
        usable=[(v,l) for v,l in rows[route] if l in classes]
        # Genera una secuencia ordenada mediante «sorted» con «set((l for _, l in usable))». Asigna el
        # resultado a «targets».
        targets=sorted(set(l for _,l in usable))
        # Llama a «scored» con «candidate ← base, x ← x[val], y ← y[val]». Asigna el resultado a «reference».
        reference=scored(base,x[val],y[val])
        # Agrupa 5 entradas en un diccionario. Asigna el resultado a «result». Llamadas de esta línea →
        # Counter((l for _, l in usable)).
        result={"corrections_by_label":dict(Counter(l for _,l in usable)),
                # Guarda en la clave «'ignored_labels'» el valor «dict(Counter((l for _, l in rows[route] if l
                # not in classes)))».
                "ignored_labels":dict(Counter(l for _,l in rows[route] if l not in classes)),
                # Guarda en la clave «'baseline_target_recall'» el valor «target_recall(reference, targets)».
                "baseline_validation":reference,"baseline_target_recall":target_recall(reference,targets),
                # Guarda en la clave «'candidates'» el valor «[]».
                "candidates":[]}
        # Asigna a «report['routes'][route]» la referencia actual de «result».
        report["routes"][route]=result
        # Forma la ruta «output / (route + '_candidate.npz')». Asigna el resultado a «destination».
        destination=output/(route+"_candidate.npz")
        # Deja «winner» sin un valor activo (None).
        winner=None
        # Entra en esta rama si se cumple «usable».
        if usable:
            # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[v for v, _ in
            # usable]». Asigna el resultado a «cx».
            cx=np.asarray([v for v,_ in usable])
            # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[l for _, l in
            # usable]». Asigna el resultado a «cy».
            cy=np.asarray([l for _,l in usable])
            # Usa «(-1.0, -1.0, -1.0)». Asigna el resultado a «best».
            best=(-1.,-1.,-1.)
            # Recorre «(1, 2, 4)» y asigna cada elemento a «weight».
            for weight in (1,2,4):
                # Llama a «np.concatenate» con «(x[train], np.tile(cx, (weight, 1)))». Asigna el resultado a
                # «tx».
                tx=np.concatenate((x[train],np.tile(cx,(weight,1))))
                # Llama a «np.concatenate» con «(y[train], np.tile(cy, weight))». Asigna el resultado a «ty».
                ty=np.concatenate((y[train],np.tile(cy,weight)))
                # Convierte el tipo de los elementos del arreglo mediante «tx.mean(axis=0).astype» con
                # «np.float32». Asigna el resultado a «mean».
                mean=tx.mean(axis=0).astype(np.float32)
                # Convierte el tipo de los elementos del arreglo mediante «tx.std(axis=0).astype» con
                # «np.float32». Asigna el resultado a «std».
                std=tx.std(axis=0).astype(np.float32)
                # Asigna «1» a «std[std < 1e-06]».
                std[std<1e-6]=1
                # Convierte el tipo de los elementos del arreglo mediante «((tx - mean) / std).astype» con
                # «np.float32». Asigna el resultado a «training».
                training=((tx-mean)/std).astype(np.float32)
                # Llama a «np.searchsorted» con «classes, ty». Asigna el resultado a «zi».
                zi=np.searchsorted(classes,ty)
                # Convierte el tipo de los elementos del arreglo mediante «((x[val] - mean) / std).astype» con
                # «np.float32». Asigna el resultado a «zv».
                zv=((x[val]-mean)/std).astype(np.float32)
                # Recorre «(0.1, 1.0, 10.0, 100.0)» y asigna cada elemento a «alpha».
                for alpha in (.1,1.,10.,100.):
                    # Llama a «fit» con «name ← 'ridge', x ← training, y ← zi, classes, parameter ← alpha».
                    # Asigna el resultado a «model».
                    model=fit("ridge",training,zi,classes,alpha)
                    # Llama a «metrics» con «truth ← y[val], predictions ← predict('ridge', model, zv,
                    # classes), labels ← classes». Asigna el resultado a «m».
                    m=metrics(y[val],predict("ridge",model,zv,classes),classes)
                    # Llama a «target_recall» con «report ← m, targets». Asigna el resultado a «recall».
                    recall=target_recall(m,targets)
                    # Evalúa la comparación «m['macro_f1'] >= reference['macro_f1'] - 0.03». Asigna el
                    # resultado a «eligible».
                    eligible=m["macro_f1"]>=reference["macro_f1"]-.03
                    # Agrega a «result['candidates']» el valor «{'weight': weight, 'alpha': alpha,
                    # 'validatio…». Llamadas de esta línea → result['candidates'].append({'weight': weight,
                    # 'alpha': alpha, 'validatio…).
                    result["candidates"].append({"weight":weight,"alpha":alpha,
                                                 # Guarda en la clave «'validation_f1'» el valor «m['macro_f1']».
                                                 "validation_f1":m["macro_f1"],
                                                 # Guarda en la clave «'validation_accuracy'» el valor
                                                 # «m['accuracy']».
                                                 "validation_accuracy":m["accuracy"],
                                                 # Guarda en la clave «'eligible'» el valor «eligible».
                                                 "target_recall":recall,"eligible":eligible})
                    # Usa «(recall if recall is not None else m['macro_f1'], m['macro_f1'], m['accuracy'])».
                    # Asigna el resultado a «score».
                    score=(recall if recall is not None else m["macro_f1"],m["macro_f1"],m["accuracy"])
                    # Entra en esta rama si se cumple «eligible and score > best».
                    if eligible and score>best:
                        # Asigna a «best» la referencia actual de «score».
                        best=score
                        # Usa «(weight, alpha, model, mean, std, m)». Asigna el resultado a «winner».
                        winner=(weight,alpha,model,mean,std,m)
            # Entra en esta rama si se cumple «winner is not None».
            if winner is not None:
                # Asigna a «(weight, alpha, model, mean, std, m)» la referencia actual de «winner».
                weight,alpha,model,mean,std,m=winner
                # Llama a «save_npz_atomic» con «path ← destination, model_type=np.asarray('ridge'),
                # classes=classes, mean=mean, std=std, route=np.asarray(route), schema_version=np.asarray(1),
                # **model».
                save_npz_atomic(destination,model_type=np.asarray("ridge"),classes=classes,
                                # Pasa «**model» a «save_npz_atomic». Llamadas de esta línea →
                                # np.asarray(route), np.asarray(1).
                                mean=mean,std=std,route=np.asarray(route),schema_version=np.asarray(1),**model)
                # Agrupa 3 entradas en un diccionario. Asigna el resultado a «result['selection']».
                result["selection"]={"type":"corrected","weight":weight,"alpha":alpha}
                # Asigna a «result['validation']» la referencia actual de «m».
                result["validation"]=m
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Agrupa 2 entradas en un diccionario. Asigna el resultado a «result['selection']».
                result["selection"]={"type":"baseline","reason":"Ningún candidato respeta el límite de F1."}
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Agrupa 2 entradas en un diccionario. Asigna el resultado a «result['selection']».
            result["selection"]={"type":"baseline","reason":"Sin correcciones de esta ruta."}
        # Entra en esta rama si se cumple «winner is None».
        if winner is None:
            # Copia el archivo al destino indicado mediante «shutil.copyfile» con «basefile, destination».
            shutil.copyfile(basefile,destination)
            # Asigna a «result['validation']» la referencia actual de «reference».
            result["validation"]=reference
        # Solo evaluar en test cuando la selección por validación ya está cerrada.
        # Llama a «Candidate» con «path ← destination, expected_route ← route». Asigna el resultado a
        # «selected».
        selected=Candidate(destination,route)
        # Llama a «scored» con «candidate ← base, x ← x[test], y ← y[test]». Asigna el resultado a
        # «result['baseline_test']».
        result["baseline_test"]=scored(base,x[test],y[test])
        # Llama a «scored» con «candidate ← selected, x ← x[test], y ← y[test]». Asigna el resultado a
        # «result['test']».
        result["test"]=scored(selected,x[test],y[test])
        # Llama a «target_recall» con «report ← result['validation'], targets». Asigna el resultado a
        # «result['target_recall']».
        result["target_recall"]=target_recall(result["validation"],targets)
        # Llama a «target_recall» con «report ← result['test'], targets». Asigna el resultado a
        # «result['target_test_recall']».
        result["target_test_recall"]=target_recall(result["test"],targets)
        # Escribe en la salida «f"{route}: {result['selection']['type']} | F1…, flush=True». Llamadas de esta
        # línea → print(f"{route}: {result['selection']['type']} | F1…, flush=True).
        print(f"{route}: {result['selection']['type']} | "
              # Continúa la expresión de retrain con «f"F1 val {reference['macro_f1']:.3f} ->
              # {result['validation']['ma…».
              f"F1 val {reference['macro_f1']:.3f} -> {result['validation']['macro_f1']:.3f} | "
              # Pasa el argumento flush = «True» a «print».
              f"test accuracy {result['baseline_test']['accuracy']:.3f} -> {result['test']['accuracy']:.3f}",flush=True)
        # Escribe en la salida «f" Correcciones {result['corrections_by_label…, flush=True». Llamadas de esta
        # línea → print(f" Correcciones {result['corrections_by_label…, flush=True).
        print(f"  Correcciones {result['corrections_by_label']} | recall objetivo val {result['baseline_target_recall']} -> {result['target_recall']}",flush=True)
        # Llama a «write_json» con «path ← output / 'correction_report.json', data ← report».
        write_json(output/"correction_report.json",report)
    # Llama a «write_json» con «path ← output / 'status.json', data ← {'status': 'completed', 'kind':
    # 'corrected', …».
    write_json(output/"status.json",{"status":"completed","kind":"corrected","baseline":baseline.name})
    # Entrega «report» al código que llamó a la función.
    return report


# main — Prepara las rutas de datos, correcciones y salida del reentrenamiento.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, find_run, datetime.now().strftime, datetime.now, retrain, print.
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
    # «'--baseline', type=Path, help='Ejecución original (overnight) que se dese…».
    parser.add_argument("--baseline",type=Path,help="Ejecución original (overnight) que se desea conservar.")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--output', type=Path».
    parser.add_argument("--output",type=Path)
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args=parser.parse_args(argv)
    # Evalúa de izquierda a derecha «args.baseline or find_run(include_corrected=False)» hasta el primer valor
    # verdadero. Asigna el resultado a «baseline».
    baseline=args.baseline or find_run(include_corrected=False)
    # Evalúa de izquierda a derecha «args.output or RUNS / ('corrected_' + datetime.now().strftime('%Y…» hasta
    # el primer valor verdadero. Asigna el resultado a «output».
    output=args.output or RUNS/("corrected_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
    # Llama a «retrain» con «dataset ← args.dataset, corrections ← args.corrections, baseline, output».
    retrain(args.dataset,args.corrections,baseline,output)
    # Escribe en la salida «'Resultados:', output, flush=True». Llamadas de esta línea → print('Resultados:',
    # output, flush=True).
    print("Resultados:",output,flush=True)
    # Escribe en la salida «'Opción 16 cargará el último candidato comple…, flush=True». Llamadas de esta
    # línea → print('Opción 16 cargará el último candidato comple…, flush=True).
    print("Opción 16 cargará el último candidato completo. Usa --run para volver a la base original.",flush=True)


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Llama a «main» sin pasar argumentos.
    main()
