# Documentación original de overnight.py.
"""Cola local de entrenamiento con presupuesto de tiempo y resultados aislados."""
# Carga argparse para usarlo en este ámbito.
import argparse
# Importa datetime desde datetime.
from datetime import datetime
# Carga os para usarlo en este ámbito.
import os
# Importa Path desde pathlib.
from pathlib import Path
# Carga subprocess para usarlo en este ámbito.
import subprocess
# Carga sys para usarlo en este ámbito.
import sys
# Carga time para usarlo en este ámbito.
import time
# Carga math para usarlo en este ámbito.
import math

# Importa DEFAULT_OUTPUT desde training.importers.lsc70.
from training.importers.lsc70 import DEFAULT_OUTPUT
# Importa write_json desde training.benchmark_lsc70.
from training.benchmark_lsc70 import write_json

# Lee de «Path(__file__).resolve().parents» la selección «1». Asigna el resultado a «ROOT».
ROOT = Path(__file__).resolve().parents[1]


# run — Coordina las etapas de procesamiento y evaluación de la sesión nocturna.
# Parámetro hours → presupuesto de tiempo en horas.
# Parámetro dataset → conjunto de muestras de entrenamiento o evaluación.
# Parámetro output → destino de los resultados.
# Llamadas directas según la ruta que se tome → math.isfinite, ValueError, output.mkdir, time.monotonic, str,
# datetime.now().isoformat, datetime.now, write_json, dict, dataset.is_file, jobs.append, print,
# status['steps'].append, (output / f'{name}.log').open, subprocess.Popen, process.wait, process.kill,
# step.update.
# Retornos explícitos → 0 if status['status'] == 'completed' else 1.
def run(hours, dataset, output):
    # Entra en esta rama si se cumple «not math.isfinite(hours) or hours <= 0».
    if not math.isfinite(hours) or hours <= 0:
        # Interrumpe el flujo y comunica «ValueError('El presupuesto de horas debe ser un número positivo.')».
        raise ValueError("El presupuesto de horas debe ser un número positivo.")
    # Crea el directorio que recibirá los archivos mediante «output.mkdir» con «parents=True, exist_ok=False».
    output.mkdir(parents=True, exist_ok=False)
    # Combina «time.monotonic()» y «hours * 3600». Asigna el resultado a «deadline».
    deadline = time.monotonic() + hours * 3600
    # Agrupa 5 entradas en un diccionario. Asigna el resultado a «status».
    status = {"hours_limit": hours, "dataset": str(dataset), "steps": [],
              # Guarda en la clave «'started'» el valor «datetime.now().isoformat()».
              "status": "running", "started": datetime.now().isoformat()}
    # Forma la ruta «output / 'status.json'». Asigna el resultado a «status_path».
    status_path = output / "status.json"
    # Llama a «write_json» con «path ← status_path, data ← status».
    write_json(status_path, status)
    # Crea un diccionario con «os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8'». Asigna el resultado a
    # «env».
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    # Recorre «('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS')» y asigna cada elemento a «key».
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        # Asigna «'2'» a «env[key]».
        env[key] = "2"
    # Usa «[]». Asigna el resultado a «jobs».
    jobs = []
    # Entra en esta rama si se cumple «not dataset.is_file()».
    if not dataset.is_file():
        # Agrega a «jobs» el valor «('import', ['-m', 'training.importers.lsc70',…». Llamadas de esta línea →
        # jobs.append(('import', ['-m', 'training.importers.lsc70',…).
        jobs.append(("import", ["-m", "training.importers.lsc70", "--output", str(dataset)]))
    # Agrega a «jobs» el valor «('benchmark', ['-m', 'training.benchmark_lsc7…». Llamadas de esta línea →
    # jobs.append(('benchmark', ['-m', 'training.benchmark_lsc7…).
    jobs.append(("benchmark", ["-m", "training.benchmark_lsc70", "--dataset", str(dataset),
                               # Continúa la expresión de run con «"--output", str(output)]))».
                               "--output", str(output)]))
    # Escribe en la salida «f'Presupuesto máximo: {hours:g} horas. Result…, flush=True». Llamadas de esta
    # línea → print(f'Presupuesto máximo: {hours:g} horas. Result…, flush=True).
    print(f"Presupuesto máximo: {hours:g} horas. Resultados: {output}", flush=True)
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Recorre «jobs» y asigna cada elemento a «(name, args)».
        for name, args in jobs:
            # Calcula la diferencia entre «deadline» y «time.monotonic()». Asigna el resultado a «remaining».
            remaining = deadline - time.monotonic()
            # Entra en esta rama si se cumple «remaining <= 0».
            if remaining <= 0:
                # Asigna «'timeout'» a «status['status']».
                status["status"] = "timeout"
                # Abandona el bucle más cercano.
                break
            # Agrupa 2 entradas en un diccionario. Asigna el resultado a «step».
            step = {"name": name, "status": "running"}
            # Agrega a «status['steps']» el valor «step». Llamadas de esta línea →
            # status['steps'].append(step).
            status["steps"].append(step)
            # Llama a «write_json» con «path ← status_path, data ← status».
            write_json(status_path, status)
            # Escribe en la salida «f'Etapa: {name} (restan {remaining / 60:.1f} …, flush=True». Llamadas de
            # esta línea → print(f'Etapa: {name} (restan {remaining / 60:.1f} …, flush=True).
            print(f"Etapa: {name} (restan {remaining / 60:.1f} min)", flush=True)
            # Evita acumular el log completo en RAM: la salida va directamente al archivo.
            # Usa «(output / f'{name}.log').open('w', encoding='utf-8')» durante el bloque y ejecuta su salida
            # incluso si hay un error.
            with (output / f"{name}.log").open("w", encoding="utf-8") as log:
                # Llama a «subprocess.Popen» con «[sys.executable, '-u', *args], cwd=ROOT, env=env,
                # stdout=log, stderr=subprocess.STDOUT». Asigna el resultado a «process».
                process = subprocess.Popen([sys.executable, "-u", *args], cwd=ROOT,
                                           # Pasa el argumento stderr = «subprocess.STDOUT» a
                                           # «subprocess.Popen».
                                           env=env, stdout=log, stderr=subprocess.STDOUT)
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Llama a «process.wait» con «timeout=remaining». Asigna el resultado a «code».
                    code = process.wait(timeout=remaining)
                # Atiende «(subprocess.TimeoutExpired, KeyboardInterrupt)» en esta rama.
                except (subprocess.TimeoutExpired, KeyboardInterrupt):
                    # Llama a «process.kill» sin pasar argumentos.
                    process.kill()
                    # Llama a «process.wait» sin pasar argumentos.
                    process.wait()
                    # Vuelve a propagar el error recibido.
                    raise
            # Actualiza los campos de «step» con «status='completed' if code == 0 else 'failed',
            # returncode=code». Llamadas de esta línea → step.update(status='completed' if code == 0 else
            # 'failed', returncode=code).
            step.update(status="completed" if code == 0 else "failed", returncode=code)
            # Llama a «write_json» con «path ← status_path, data ← status».
            write_json(status_path, status)
            # Entra en esta rama si se cumple «code».
            if code:
                # Escribe en la salida «f"Falló {name}. Consulta {output / (name + '.…, flush=True». Llamadas
                # de esta línea → print(f"Falló {name}. Consulta {output / (name + '.…, flush=True).
                print(f"Falló {name}. Consulta {output / (name + '.log')}", flush=True)
                # Asigna «'failed'» a «status['status']».
                status["status"] = "failed"
                # Abandona el bucle más cercano.
                break
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna «'completed'» a «status['status']».
            status["status"] = "completed"
    # Atiende «subprocess.TimeoutExpired» en esta rama.
    except subprocess.TimeoutExpired:
        # Asigna «'timeout'» a «status['status']».
        status["status"] = "timeout"
        # Asigna «'timeout'» a «status['steps'][-1]['status']».
        status["steps"][-1]["status"] = "timeout"
    # Atiende «KeyboardInterrupt» en esta rama.
    except KeyboardInterrupt:
        # Asigna «'interrupted'» a «status['status']».
        status["status"] = "interrupted"
        # Asigna «'interrupted'» a «status['steps'][-1]['status']».
        status["steps"][-1]["status"] = "interrupted"
    # Atiende «Exception» en esta rama.
    except Exception as exc:
        # Asigna «'failed'» a «status['status']».
        status["status"] = "failed"
        # Obtiene la representación en texto mediante «str» con «exc». Asigna el resultado a
        # «status['error']».
        status["error"] = str(exc)
        # Entra en esta rama si se cumple «status['steps']».
        if status["steps"]:
            # Asigna «'failed'» a «status['steps'][-1]['status']».
            status["steps"][-1]["status"] = "failed"
    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
    finally:
        # Llama a «datetime.now().isoformat» sin pasar argumentos. Asigna el resultado a «status['finished']».
        status["finished"] = datetime.now().isoformat()
        # Llama a «write_json» con «path ← status_path, data ← status».
        write_json(status_path, status)
        # Escribe en la salida «f"Estado: {status['status']}. Informe: {statu…, flush=True». Llamadas de esta
        # línea → print(f"Estado: {status['status']}. Informe: {statu…, flush=True).
        print(f"Estado: {status['status']}. Informe: {status_path}", flush=True)
    # Elige «0» si se cumple «status['status'] == 'completed'» y en otro caso usa «1» y devuelve el resultado.
    return 0 if status["status"] == "completed" else 1


# main — Lee los argumentos para ejecutar el flujo de entrenamiento.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, datetime.now().strftime, datetime.now, run, args.dataset.resolve, output.resolve.
# Retornos explícitos → run(args.hours, args.dataset.resolve(), output.resolve()).
def main():
    # Llama a «argparse.ArgumentParser» con «description=__doc__». Asigna el resultado a «parser».
    parser = argparse.ArgumentParser(description=__doc__)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--hours', type=float, default=4».
    parser.add_argument("--hours", type=float, default=4)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--dataset', type=Path, default=DEFAULT_OUTPUT».
    parser.add_argument("--dataset", type=Path, default=DEFAULT_OUTPUT)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--output', type=Path, default=None».
    parser.add_argument("--output", type=Path, default=None)
    # Lee y valida las opciones de consola mediante «parser.parse_args». Asigna el resultado a «args».
    args = parser.parse_args()
    # Evalúa de izquierda a derecha «args.output or ROOT / 'training' / 'runs' / datetime.now().strfti…» hasta
    # el primer valor verdadero. Asigna el resultado a «output». Llamadas de esta línea →
    # datetime.now().strftime('overnight_%Y%m%d_%H%M%S_%f').
    output = args.output or ROOT / "training" / "runs" / datetime.now().strftime("overnight_%Y%m%d_%H%M%S_%f")
    # Llama a «run» con «args.hours, args.dataset.resolve(), output.resolve()» y devuelve el resultado.
    return run(args.hours, args.dataset.resolve(), output.resolve())


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Interrumpe el flujo y comunica «SystemExit(main())».
    raise SystemExit(main())
