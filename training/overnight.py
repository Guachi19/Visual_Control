"""Cola local de entrenamiento con presupuesto de tiempo y resultados aislados."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import subprocess
import sys
import time
import math

from training.importers.lsc70 import DEFAULT_OUTPUT
from training.benchmark_lsc70 import write_json

ROOT = Path(__file__).resolve().parents[1]


# Coordina las etapas de procesamiento y evaluación de la sesión nocturna.
def run(hours, dataset, output):
    if not math.isfinite(hours) or hours <= 0:
        raise ValueError("El presupuesto de horas debe ser un número positivo.")
    output.mkdir(parents=True, exist_ok=False)
    deadline = time.monotonic() + hours * 3600
    status = {"hours_limit": hours, "dataset": str(dataset), "steps": [],
              "status": "running", "started": datetime.now().isoformat()}
    status_path = output / "status.json"
    write_json(status_path, status)
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8")
    for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        env[key] = "2"
    jobs = []
    if not dataset.is_file():
        jobs.append(("import", ["-m", "training.importers.lsc70", "--output", str(dataset)]))
    jobs.append(("benchmark", ["-m", "training.benchmark_lsc70", "--dataset", str(dataset),
                               "--output", str(output)]))
    print(f"Presupuesto máximo: {hours:g} horas. Resultados: {output}", flush=True)
    try:
        for name, args in jobs:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                status["status"] = "timeout"
                break
            step = {"name": name, "status": "running"}
            status["steps"].append(step)
            write_json(status_path, status)
            print(f"Etapa: {name} (restan {remaining / 60:.1f} min)", flush=True)
            # Evita acumular el log completo en RAM: la salida va directamente al archivo.
            with (output / f"{name}.log").open("w", encoding="utf-8") as log:
                process = subprocess.Popen([sys.executable, "-u", *args], cwd=ROOT,
                                           env=env, stdout=log, stderr=subprocess.STDOUT)
                try:
                    code = process.wait(timeout=remaining)
                except (subprocess.TimeoutExpired, KeyboardInterrupt):
                    process.kill()
                    process.wait()
                    raise
            step.update(status="completed" if code == 0 else "failed", returncode=code)
            write_json(status_path, status)
            if code:
                print(f"Falló {name}. Consulta {output / (name + '.log')}", flush=True)
                status["status"] = "failed"
                break
        else:
            status["status"] = "completed"
    except subprocess.TimeoutExpired:
        status["status"] = "timeout"
        status["steps"][-1]["status"] = "timeout"
    except KeyboardInterrupt:
        status["status"] = "interrupted"
        status["steps"][-1]["status"] = "interrupted"
    except Exception as exc:
        status["status"] = "failed"
        status["error"] = str(exc)
        if status["steps"]:
            status["steps"][-1]["status"] = "failed"
    finally:
        status["finished"] = datetime.now().isoformat()
        write_json(status_path, status)
        print(f"Estado: {status['status']}. Informe: {status_path}", flush=True)
    return 0 if status["status"] == "completed" else 1


# Lee los argumentos para ejecutar el flujo de entrenamiento.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", type=float, default=4)
    parser.add_argument("--dataset", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    output = args.output or ROOT / "training" / "runs" / datetime.now().strftime("overnight_%Y%m%d_%H%M%S_%f")
    return run(args.hours, args.dataset.resolve(), output.resolve())


if __name__ == "__main__":
    raise SystemExit(main())
