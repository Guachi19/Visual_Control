"""Prueba en vivo de los candidatos LSC70. No modifica modelos ni guarda imágenes."""
import argparse
from collections import deque
from datetime import datetime
from pathlib import Path
import json
import time

import numpy as np

from application.lsc.lsc70_inference import Candidate, sequence_features, HAND_SLOTS, N_FRAMES
from application.lsc.lsc_clasificador import normalizar_landmarks
from application.lsc.temporal_features import TemporalStabilizer
from core.paths import PROJECT_ROOT

RUNS = PROJECT_ROOT / "training" / "runs"


# Localiza una ejecución con los candidatos necesarios.
def find_run(root=RUNS, include_corrected=True):
    if root.exists():
        folders = list(root.glob("overnight_*"))
        if include_corrected:
            folders += list(root.glob("corrected_*")) + list(root.glob("temporal_*"))
        for folder in sorted(folders, key=lambda p: p.name.partition("_")[2], reverse=True):
            if not all((folder / (route+"_candidate.npz")).is_file() for route in ("static", "temporal")):
                continue
            try:
                status = json.loads((folder / "status.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if status.get("status") == "completed":
                return folder
    raise FileNotFoundError("No hay ejecución completa con ambos modelos. Usa --run RUTA si los guardaste aparte.")


# Convierte el resultado de la cámara al formato que espera el banco de evaluación.
def make_sample(results, width, height, get_side):
    features = np.full((2, 63), np.nan, dtype=np.float32)
    points = np.full((2, 21, 3), np.nan, dtype=np.float32)
    valid = np.zeros(2, dtype=bool)
    confidence = np.full(2, -1., dtype=np.float32)
    for hand, categories in zip(results.hand_landmarks, results.handedness):
        if len(hand) != 21 or not categories:
            continue
        side = get_side(categories[0].category_name)
        if side not in HAND_SLOTS:
            continue
        h = HAND_SLOTS.index(side)
        if categories[0].score <= confidence[h]:
            continue
        try:
            f = normalizar_landmarks(hand, width, height)
        except ValueError:
            continue
        p = np.asarray([(p.x,p.y,p.z) for p in hand], dtype=np.float32)
        if not np.isfinite(f).all() or not np.isfinite(p).all():
            continue
        features[h], points[h], valid[h], confidence[h] = f, p, True, categories[0].score
    return features, points, np.array([width,height], dtype=np.int32), valid


# Clasifica la misma muestra por las rutas disponibles.
def infer(samples, static, temporal):
    if len(samples) != N_FRAMES:
        return None, None, None
    vectors = sequence_features(*(np.stack(a) for a in zip(*samples)))
    if vectors is None:
        return None, None, None
    return vectors, static.predict(vectors.static), temporal.predict(vectors.temporal)


# Agrupa los resultados de los intentos.
def summary(trials, static_classes, temporal_classes):
    output = {}
    for route, classes in (("static", static_classes), ("temporal", temporal_classes)):
        eligible = [t for t in trials if t["target"] in classes]
        correct = sum(t[route] == t["target"] for t in eligible)
        missing = sum(t[route] is None for t in eligible)
        output[route] = {"attempts": len(eligible), "correct": correct, "no_prediction": missing,
                         "accuracy": correct/len(eligible) if eligible else None}
    return output


# Escribe el registro de la sesión para revisarlo después.
def save_session(path, run, interval, trials, static, temporal):
    data = {"candidate_run": run.name, "temporal_model": str(getattr(temporal,"path","")), "sample_interval_ms": interval,
            "window_span_ms": interval * 5, "trials": trials,
            "note_intervals": "Cada ensayo conserva su intervalo; la cabecera indica el último configurado.",
            "summary": summary(trials, set(static.classes), set(temporal.classes)),
            "note": "Ensayos manuales de cámara; fallos de detección cuentan como error. No incluye fotos."}
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


# Adapta una etiqueta a la tipografía del visor.
def ascii_label(value):
    return value.upper().replace("Ñ", "N~") if value else "--"


# Coordina la letra solicitada, los intentos y las predicciones actuales.
class CameraTrial:
    # Carga candidatos y prepara el registro de la sesión.
    def __init__(self, static, temporal, run, interval_ms, target, cv2, connections, get_side, confirmations=2):
        self.static, self.temporal, self.run = static, temporal, run
        self.cv2, self.connections, self.get_side = cv2, connections, get_side
        self.interval_ms = interval_ms
        self.interval = interval_ms / 1000.
        self.targets = sorted(set(static.classes) | set(temporal.classes))
        self.index = self.targets.index(target) if target in self.targets else 0
        self.samples = deque(maxlen=N_FRAMES)
        self.next_sample = None
        self.pred = (None, None, None)
        self.stable = TemporalStabilizer(confirmations=confirmations)
        self.trials = []
        self.trial_samples = []
        self.trial_start = None
        self.trial_target = None
        self.last_trial = None
        self.trial_due = None
        self.output = RUNS / ("live_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f")) / "session.json"

    @property
    # Identifica la letra que se solicita al usuario.
    def target(self):
        return self.targets[self.index]

    # Registra el resultado del intento antes de pasar al siguiente.
    def finish_trial(self):
        v, a, b = infer(self.trial_samples, self.static, self.temporal)
        # No presentar una clasificación forzada como error de una letra fuera del modelo.
        if self.trial_target not in self.static.classes:
            a = None
        row = {"target": self.trial_target,
               "static": a.label if a else None, "temporal": b.label if b else None,
               "static_margin": a.margin if a else None, "temporal_margin": b.margin if b else None,
               "hand": v.hand if v else None, "valid_frames": v.valid_frames if v else 0,
               "sampled_frames": len(self.trial_samples),
               "sample_interval_ms": self.interval_ms}
        self.trials.append(row)
        self.last_trial = row
        self.trial_start = self.trial_due = None
        self.trial_target = None
        self.trial_samples = []
        save_session(self.output, self.run, self.interval_ms, self.trials, self.static, self.temporal)
        print("Ensayo:", row, flush=True)
        print("Resumen:", summary(self.trials, set(self.static.classes), set(self.temporal.classes)), flush=True)

    # Limpia la ventana temporal y la predicción anterior.
    def reset_live(self):
        self.samples.clear()
        self.pred = (None,None,None)
        self.next_sample = None
        self.stable.reset()

    # Interpreta los controles de la prueba.
    def key(self, code):
        if code in (ord("+"),ord("="),ord("-"),ord("_")) and self.trial_start is None:
            self.interval_ms=max(80,min(500,self.interval_ms+(40 if code in (ord("+"),ord("=")) else -40)))
            self.interval=self.interval_ms/1000.
            self.reset_live()
            return True
        if code in (ord("a"), ord("A"), ord("d"), ord("D")) and self.trial_start is None:
            self.index = (self.index + (-1 if code in (ord("a"), ord("A")) else 1)) % len(self.targets)
            self.reset_live()
            return True
        if code == 32 and self.trial_start is None:
            self.trial_start = time.monotonic() + .7
            self.trial_due = self.trial_start
            self.trial_target = self.target
            self.trial_samples = []
            return True
        if code == ord("r") and self.trial_start is None:
            self.reset_live()
            return True
        return False

    # Añade las mediciones del fotograma y actualiza las predicciones.
    def frame(self, image, results):
        cv = self.cv2
        now = time.monotonic()
        height, width = image.shape[:2]
        sample = make_sample(results, width, height, self.get_side)
        # Un salto de cámara invalida la ventana; no repetir el mismo fotograma.
        if self.next_sample is not None and now - self.next_sample > 1.5*self.interval:
            self.reset_live()
        if not sample[3].any():
            self.stable.missing(now)
        if self.next_sample is None or now >= self.next_sample:
            self.samples.append(sample)
            self.pred = infer(self.samples, self.static, self.temporal)
            if sample[3].any():
                self.stable.update(self.pred[2],self.pred[0],now)
            self.next_sample = now + self.interval
        if self.trial_start is not None and now >= self.trial_start:
            # Ensayo independiente de la ventana rodante: seis muestras a tiempo fijo.
            if now - self.trial_due > 1.5 * self.interval:
                self.finish_trial()  # ensayo fallido, no sustituir fotogramas perdidos
            elif now >= self.trial_due:
                self.trial_samples.append(sample)
                self.trial_due += self.interval
                if len(self.trial_samples) == N_FRAMES:
                    self.finish_trial()
        for hand in results.hand_landmarks:
            if len(hand) != 21:
                continue
            for c in self.connections:
                a,b = hand[c.start], hand[c.end]
                cv.line(image,(int(a.x*width),int(a.y*height)),(int(b.x*width),int(b.y*height)),(238,139,156),2)
            for p in hand:
                cv.circle(image,(int(p.x*width),int(p.y*height)),3,(55,221,253),-1)
        v,a,b = self.pred if sample[3].any() else (None,None,None)
        scale = max(.34, min(.65, width / 950.))
        line = max(17, int(29*scale/.65))
        # Franja superior translúcida; no crea otra cámara ni ventanas adicionales.
        top = min(height, line*5+8)
        overlay = image[:top].copy()
        cv.rectangle(overlay,(0,0),(width,top),(55,45,45),-1)
        cv.addWeighted(overlay,.85,image[:top],.15,0,image[:top])
        # Superpone una cadena en la imagen.
        def put(text, y, color=(235,235,235)):
            cv.putText(image,text,(10,y),cv.FONT_HERSHEY_SIMPLEX,scale,color,1,cv.LINE_AA)
        # Prepara la línea que muestra el resultado de una ruta.
        def predline(name,p):
            if not p:
                return name + ": --"
            return f"{name}: {ascii_label(p.label)}  | otras: {' '.join(map(ascii_label,p.alternatives))}  | margen {p.margin:.2f}"
        put(predline("ESTATICO",a) if self.target in self.static.classes else
            f"ESTATICO: no aplica a {ascii_label(self.target)}",line,(55,221,253))
        put(f"TEMPORAL: {ascii_label(self.stable.label)} | raw: {ascii_label(b.label if b else None)}"+
            (" | retenida" if self.stable.latched else " | confirmando"),2*line,(238,139,156))
        put(f"Ventana: {len(self.samples)}/6  | mano: {v.hand if v else '--'}  | validos: {v.valid_frames if v else '--'}  | {self.interval_ms} ms",3*line)
        if self.trial_start is not None:
            status = "PREPARATE..." if now < self.trial_start else f"HAZ {ascii_label(self.trial_target)} AHORA ({len(self.trial_samples)}/6)"
        elif self.last_trial:
            status = f"Ultimo {ascii_label(self.last_trial['target'])}: E={ascii_label(self.last_trial['static'])} T={ascii_label(self.last_trial['temporal'])}"
        else:
            status = "Espacio inicia un ensayo independiente"
        put(f"Objetivo: {ascii_label(self.target)}  | {status}",4*line,(55,221,253))
        put(f"A/D: letra  +/-: tiempo  Espacio: ensayo  R: limpiar  Q: salir",5*line)


# Arranca el ensayo con la cámara y los modelos elegidos.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="Carpeta de los candidatos; por defecto la última ejecución completa.")
    parser.add_argument("--temporal-model",type=Path,help="Modelo temporal experimental explícito (opcional).")
    parser.add_argument("--sample-ms", type=int, default=240, help="Intervalo aproximado entre los seis cuadros (80–500 ms).")
    parser.add_argument("--target", type=str, default="a", help="Letra inicial para ensayos.")
    parser.add_argument("--confirmations",type=int,choices=(1,2,3),default=2,help="Ventanas consecutivas para confirmar una letra en vivo.")
    parser.add_argument("--source", type=Path, help="Ruta local de LSC70 si no está en la carpeta habitual.")
    args = parser.parse_args(argv)
    if not 80 <= args.sample_ms <= 500:
        parser.error("--sample-ms debe estar entre 80 y 500.")
    run = (args.run or find_run()).resolve()
    static = Candidate(run / "static_candidate.npz", "static")
    temporal = Candidate(args.temporal_model or run / "temporal_candidate.npz", "temporal")
    import cv2
    from mediapipe.tasks.python import vision
    from core.detector_comun import ejecutar_detector, obtener_lado_espejado
    trial = CameraTrial(static, temporal, run, args.sample_ms, args.target.casefold(), cv2,
                        vision.HandLandmarksConnections.HAND_CONNECTIONS, obtener_lado_espejado, args.confirmations)
    from training.lsc70_guide import GuidePanel
    guide = GuidePanel(cv2, args.source)
    print(f"Modelos: {run}\nEstático: {static.model_type} ({len(static.classes)} clases); temporal: {temporal.model_type} ({len(temporal.classes)} clases).")
    print("A/D cambia la letra objetivo. ESPACIO inicia un ensayo: espera HAZ AHORA y realiza la seña.")
    print("N~ representa Ñ. +/- ajusta el tiempo. TEMPORAL retiene la letra; raw muestra la salida instantánea.")
    print("Para salir pulsa Q. No se guardan fotos ni vídeos.",flush=True)
    ejecutar_detector(trial.frame, "Visual Control - LSC70 en vivo", num_manos=2, procesar_tecla=trial.key,
                      render_frame=lambda image: guide.render(image, trial.target, time.monotonic(),
                                                               trial.interval, trial.trial_start, storyboard=True))
    if trial.trials:
        print(f"Informe: {trial.output}")


if __name__ == "__main__":
    main()
