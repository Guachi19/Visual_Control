# Documentación original de export_runtime.py.
"""Exporta únicamente parámetros compactos y atribución para la aplicación."""
# Carga argparse para usarlo en este ámbito.
import argparse
# Carga hashlib para usarlo en este ámbito.
import hashlib
# Carga json para usarlo en este ámbito.
import json
# Importa Path desde pathlib.
from pathlib import Path
# Carga shutil para usarlo en este ámbito.
import shutil
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa Candidate desde application.lsc.lsc70_inference.
from application.lsc.lsc70_inference import Candidate
# Importa MODELS_DIR desde core.paths.
from core.paths import MODELS_DIR
# Importa find_run desde training.live_lsc70.
from training.live_lsc70 import find_run

# L14 · Asigna «'# Origen del modelo LSC70\nMuñoz Galindez, Jader Alejandro; Villota Coral, Leidy Verón…» a
# «ATTRIBUTION».
# L15 · Parte del texto de varias líneas iniciado en la línea 14.
# L16 · Parte del texto de varias líneas iniciado en la línea 14.
# L17 · Parte del texto de varias líneas iniciado en la línea 14.
# L18 · Parte del texto de varias líneas iniciado en la línea 14.
# L19 · Parte del texto de varias líneas iniciado en la línea 14.
# L20 · Parte del texto de varias líneas iniciado en la línea 14.
# L21 · Parte del texto de varias líneas iniciado en la línea 14.
ATTRIBUTION = """# Origen del modelo LSC70
Muñoz Galindez, Jader Alejandro; Villota Coral, Leidy Verónica; Vargas-Canas, Rubiel (2024).
Speak in Colombian Sign Language: A Dynamic LSC70 Database, v2, Universidad del Cauca.
DOI https://doi.org/10.17632/9ssyn8tff5.2
Dataset bajo CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
Visual Control entrena clasificadores propios sobre landmarks extraídos mediante MediaPipe.
No se incluyen imágenes, landmarks de entrenamiento ni correcciones individuales.
"""


# sha256 — Obtiene la huella del artefacto que se incluirá en el manifiesto.
# Parámetro path → ruta en el sistema de archivos.
# Llamadas directas según la ruta que se tome → hashlib.sha256(path.read_bytes()).hexdigest, hashlib.sha256,
# path.read_bytes.
# Retornos explícitos → hashlib.sha256(path.read_bytes()).hexdigest().
def sha256(path):
    # Representa la huella en hexadecimal mediante «hashlib.sha256(path.read_bytes()).hexdigest» y devuelve el
    # resultado.
    return hashlib.sha256(path.read_bytes()).hexdigest()


# export — Rechaza salidas existentes y modelos que conservan muestras. Prepara pesos y atribución en una
# carpeta temporal.
# Parámetro run → carpeta de una ejecución de entrenamiento.
# Parámetro output → destino de los resultados.
# Llamadas directas según la ruta que se tome → Path, output.exists, FileExistsError, Candidate, any,
# candidates.values, ValueError, output.parent.mkdir, tempfile.mkdtemp, candidates.items, getattr, np.asarray,
# np.savez_compressed, sha256, dest.stat, c.classes.tolist, (staging / 'manifest.json').write_text,
# json.dumps, (staging / 'ATTRIBUTION.md').write_text, staging.rename, staging.exists, shutil.rmtree, print.
# Retornos explícitos → output.
def export(run, output):
    # Usa «(Path(run), Path(output))». Asigna el resultado a «(run, output)».
    run,output=Path(run),Path(output)
    # Entra en esta rama si se cumple «output.exists()».
    if output.exists():
        # Interrumpe el flujo y comunica «FileExistsError(f'Ya existe {output}; elige otra salida o
        # conserva/mueve la anterior.')».
        raise FileExistsError(f"Ya existe {output}; elige otra salida o conserva/mueve la anterior.")
    # Recorre «('static', 'temporal')» usando «route» para producir «route → Candidate(run / (route +
    # '_candidate.npz'), route)». Asigna el resultado a «candidates».
    candidates={route:Candidate(run/(route+"_candidate.npz"),route) for route in ("static","temporal")}
    # Entra en esta rama si se cumple «any((c.model_type not in ('ridge', 'rff_ridge', 'centroid') for c in
    # candidates.values(…».
    if any(c.model_type not in ("ridge","rff_ridge","centroid") for c in candidates.values()):
        # Interrumpe el flujo y comunica «ValueError('No se exporta KNN porque incluye ejemplos individuales
        # de entrenamiento.')».
        raise ValueError("No se exporta KNN porque incluye ejemplos individuales de entrenamiento.")
    # Crea el directorio que recibirá los archivos mediante «output.parent.mkdir» con «parents=True,
    # exist_ok=True».
    output.parent.mkdir(parents=True,exist_ok=True)
    # Llama a «Path» con «tempfile.mkdtemp(prefix='lsc70_export_', dir=…». Asigna el resultado a «staging».
    staging=Path(tempfile.mkdtemp(prefix="lsc70_export_",dir=output.parent))
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Agrupa 4 entradas en un diccionario. Asigna el resultado a «manifest».
        manifest={"schema_version":1,"source_run":run.name,"dataset_doi":"10.17632/9ssyn8tff5.2",
                  # Guarda en la clave «'models'» el valor «{}».
                  "models":{}}
        # Recorre «candidates.items()» y asigna cada elemento a «(route, c)».
        for route,c in candidates.items():
            # Lee de «{'ridge': ('weights',), 'rff_ridge': ('weights', 'projection', 'p…» la selección
            # «c.model_type». Asigna el resultado a «keys».
            keys={"ridge":("weights",),"rff_ridge":("weights","projection","phase"),"centroid":("centroids",)}[c.model_type]
            # Recorre «keys» usando «k» para producir «k → c.params[k]». Asigna el resultado a «payload».
            payload={k:c.params[k] for k in keys}
            # Lee un atributo por su nombre mediante «getattr» con «c, 'schema', 1». Asigna el resultado a
            # «schema».
            schema=getattr(c,"schema",1)
            # Entra en esta rama si se cumple «schema == 2».
            if schema==2:
                # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «c.transform».
                # Asigna el resultado a «payload['transform']».
                payload["transform"]=np.asarray(c.transform)
            # Divide «staging» por «route + '_candidate.npz'». Asigna el resultado a «dest».
            dest=staging/(route+"_candidate.npz")
            # Guarda las matrices comprimidas en un archivo NPZ mediante «np.savez_compressed» con «dest,
            # schema_version=np.asarray(schema), route=np.asarray(route), model_type=np.asarray(c.model_type),
            # classes=c.classes, mean=c.mean, std=c.std, **payload».
            np.savez_compressed(dest,schema_version=np.asarray(schema),route=np.asarray(route),
                                # Pasa «**payload» a «np.savez_compressed». Llamadas de esta línea →
                                # np.asarray(c.model_type).
                                model_type=np.asarray(c.model_type),classes=c.classes,mean=c.mean,std=c.std,**payload)
            # Llama a «Candidate» con «path ← dest, expected_route ← route».
            Candidate(dest,route)
            # Agrupa 5 entradas en un diccionario. Asigna el resultado a «manifest['models'][route]». Llamadas
            # de esta línea → sha256(path ← dest), dest.stat().
            manifest["models"][route]={"file":dest.name,"sha256":sha256(dest),"bytes":dest.stat().st_size,
                                       # Guarda en la clave «'classes'» el valor «c.classes.tolist()».
                                       "model_type":c.model_type,"classes":c.classes.tolist()}
        # Guarda texto en disco mediante «(staging / 'manifest.json').write_text» con «json.dumps(manifest,
        # ensure_ascii=False, inde…, encoding='utf-8'».
        (staging/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        # Guarda texto en disco mediante «(staging / 'ATTRIBUTION.md').write_text» con «ATTRIBUTION,
        # encoding='utf-8'».
        (staging/"ATTRIBUTION.md").write_text(ATTRIBUTION,encoding="utf-8")
        # Llama a «staging.rename» con «output».
        staging.rename(output)
    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
    finally:
        # Entra en esta rama si se cumple «staging.exists()».
        if staging.exists():
            # Llama a «shutil.rmtree» con «staging».
            shutil.rmtree(staging)
    # Escribe en la salida «f'Exportación: {output}\nSolo pesos, normaliz…, flush=True». Llamadas de esta
    # línea → print(f'Exportación: {output}\nSolo pesos, normaliz…, flush=True).
    print(f"Exportación: {output}\nSolo pesos, normalización, clases y atribución.",flush=True)
    # Entrega «output» al código que llamó a la función.
    return output


# main — Elige la ejecución entrenada y el directorio que recibirá los artefactos.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, export, find_run.
# Al terminar normalmente devuelve None.
def main(argv=None):
    # Llama a «argparse.ArgumentParser» con «description=__doc__». Asigna el resultado a «parser».
    parser=argparse.ArgumentParser(description=__doc__)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--run', type=Path».
    parser.add_argument("--run",type=Path)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--output', type=Path, default=MODELS_DIR / 'lsc70'».
    parser.add_argument("--output",type=Path,default=MODELS_DIR/"lsc70")
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args=parser.parse_args(argv)
    # Llama a «export» con «run ← args.run or find_run(), output ← args.output».
    export(args.run or find_run(),args.output)


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Llama a «main» sin pasar argumentos.
    main()
