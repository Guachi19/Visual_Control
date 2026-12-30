"""Exporta únicamente parámetros compactos y atribución para la aplicación."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import numpy as np

from application.lsc.lsc70_inference import Candidate
from core.paths import MODELS_DIR
from training.live_lsc70 import find_run

ATTRIBUTION = """# Origen del modelo LSC70
Muñoz Galindez, Jader Alejandro; Villota Coral, Leidy Verónica; Vargas-Canas, Rubiel (2024).
Speak in Colombian Sign Language: A Dynamic LSC70 Database, v2, Universidad del Cauca.
DOI https://doi.org/10.17632/9ssyn8tff5.2
Dataset bajo CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
Visual Control entrena clasificadores propios sobre landmarks extraídos mediante MediaPipe.
No se incluyen imágenes, landmarks de entrenamiento ni correcciones individuales.
"""


# Obtiene la huella del artefacto que se incluirá en el manifiesto.
def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


# Rechaza salidas existentes y modelos que conservan muestras. Prepara pesos y atribución en una
# carpeta temporal.
def export(run, output):
    run,output=Path(run),Path(output)
    if output.exists():
        raise FileExistsError(f"Ya existe {output}; elige otra salida o conserva/mueve la anterior.")
    candidates={route:Candidate(run/(route+"_candidate.npz"),route) for route in ("static","temporal")}
    if any(c.model_type not in ("ridge","rff_ridge","centroid") for c in candidates.values()):
        raise ValueError("No se exporta KNN porque incluye ejemplos individuales de entrenamiento.")
    output.parent.mkdir(parents=True,exist_ok=True)
    staging=Path(tempfile.mkdtemp(prefix="lsc70_export_",dir=output.parent))
    try:
        manifest={"schema_version":1,"source_run":run.name,"dataset_doi":"10.17632/9ssyn8tff5.2",
                  "models":{}}
        for route,c in candidates.items():
            keys={"ridge":("weights",),"rff_ridge":("weights","projection","phase"),"centroid":("centroids",)}[c.model_type]
            payload={k:c.params[k] for k in keys}
            schema=getattr(c,"schema",1)
            if schema==2:
                payload["transform"]=np.asarray(c.transform)
            dest=staging/(route+"_candidate.npz")
            np.savez_compressed(dest,schema_version=np.asarray(schema),route=np.asarray(route),
                                model_type=np.asarray(c.model_type),classes=c.classes,mean=c.mean,std=c.std,**payload)
            Candidate(dest,route)
            manifest["models"][route]={"file":dest.name,"sha256":sha256(dest),"bytes":dest.stat().st_size,
                                       "model_type":c.model_type,"classes":c.classes.tolist()}
        (staging/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        (staging/"ATTRIBUTION.md").write_text(ATTRIBUTION,encoding="utf-8")
        staging.rename(output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    print(f"Exportación: {output}\nSolo pesos, normalización, clases y atribución.",flush=True)
    return output


# Elige la ejecución entrenada y el directorio que recibirá los artefactos.
def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",type=Path)
    parser.add_argument("--output",type=Path,default=MODELS_DIR/"lsc70")
    args=parser.parse_args(argv)
    export(args.run or find_run(),args.output)


if __name__=="__main__":
    main()
