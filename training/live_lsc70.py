# Documentación original de live_lsc70.py.
"""Prueba en vivo de los candidatos LSC70. No modifica modelos ni guarda imágenes."""
# Carga argparse para usarlo en este ámbito.
import argparse
# Importa deque desde collections.
from collections import deque
# Importa datetime desde datetime.
from datetime import datetime
# Importa Path desde pathlib.
from pathlib import Path
# Carga json para usarlo en este ámbito.
import json
# Carga time para usarlo en este ámbito.
import time

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa Candidate, sequence_features, HAND_SLOTS, N_FRAMES desde application.lsc.lsc70_inference.
from application.lsc.lsc70_inference import Candidate, sequence_features, HAND_SLOTS, N_FRAMES
# Importa normalizar_landmarks desde application.lsc.lsc_clasificador.
from application.lsc.lsc_clasificador import normalizar_landmarks
# Importa TemporalStabilizer desde application.lsc.temporal_features.
from application.lsc.temporal_features import TemporalStabilizer
# Importa PROJECT_ROOT desde core.paths.
from core.paths import PROJECT_ROOT

# Forma la ruta «PROJECT_ROOT / 'training' / 'runs'». Asigna el resultado a «RUNS».
RUNS = PROJECT_ROOT / "training" / "runs"


# find_run — Localiza una ejecución con los candidatos necesarios.
# Parámetro root por defecto RUNS → raíz desde la que se resuelven los recursos.
# Parámetro include_corrected por defecto True → incluye entrenamientos con correcciones locales.
# Llamadas directas según la ruta que se tome → root.exists, list, root.glob, sorted, all, (folder / (route +
# '_candidate.npz')).is_file, json.loads, (folder / 'status.json').read_text, status.get, FileNotFoundError.
# Retornos explícitos → folder.
def find_run(root=RUNS, include_corrected=True):
    # Entra en esta rama si se cumple «root.exists()».
    if root.exists():
        # Construye una lista a partir de «root.glob('overnight_*')». Asigna el resultado a «folders».
        folders = list(root.glob("overnight_*"))
        # Entra en esta rama si se cumple «include_corrected».
        if include_corrected:
            # Suma o incorpora «list(root.glob('corrected_*')) + list(root.glob('temporal_*'))» y actualiza
            # «folders».
            folders += list(root.glob("corrected_*")) + list(root.glob("temporal_*"))
        # Recorre «sorted(folders, key=lambda p: p.name.partition('_')[2], reverse=True)» y asigna cada
        # elemento a «folder».
        for folder in sorted(folders, key=lambda p: p.name.partition("_")[2], reverse=True):
            # Entra en esta rama si se cumple «not all(((folder / (route + '_candidate.npz')).is_file() for
            # route in ('static', 'tempo…».
            if not all((folder / (route+"_candidate.npz")).is_file() for route in ("static", "temporal")):
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Interpreta el texto JSON mediante «json.loads» con «(folder /
                # 'status.json').read_text(encoding='…». Asigna el resultado a «status».
                status = json.loads((folder / "status.json").read_text(encoding="utf-8"))
            # Atiende «(OSError, ValueError)» en esta rama.
            except (OSError, ValueError):
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
            # Entra en esta rama si se cumple «status.get('status') == 'completed'».
            if status.get("status") == "completed":
                # Entrega «folder» al código que llamó a la función.
                return folder
    # Interrumpe el flujo y comunica «FileNotFoundError('No hay ejecución completa con ambos modelos. Usa
    # --run RUTA si los g…».
    raise FileNotFoundError("No hay ejecución completa con ambos modelos. Usa --run RUTA si los guardaste aparte.")


# make_sample — Convierte el resultado de la cámara al formato que espera el banco de evaluación.
# Parámetro results → resultados que entrega el detector.
# Parámetro width → ancho en píxeles.
# Parámetro height → alto en píxeles.
# Parámetro get_side → función para obtener el lado de la mano.
# Llamadas directas según la ruta que se tome → np.full, np.zeros, zip, len, get_side, HAND_SLOTS.index,
# normalizar_landmarks, np.asarray, np.isfinite(f).all, np.isfinite, np.isfinite(p).all, np.array.
# Retornos explícitos → (features, points, np.array([width, height], dtype=np.int32), valid).
def make_sample(results, width, height, get_side):
    # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(2, 63), np.nan,
    # dtype=np.float32». Asigna el resultado a «features».
    features = np.full((2, 63), np.nan, dtype=np.float32)
    # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(2, 21, 3), np.nan,
    # dtype=np.float32». Asigna el resultado a «points».
    points = np.full((2, 21, 3), np.nan, dtype=np.float32)
    # Prepara una matriz inicializada en cero mediante «np.zeros» con «2, dtype=bool». Asigna el resultado a
    # «valid».
    valid = np.zeros(2, dtype=bool)
    # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «2, -1.0, dtype=np.float32».
    # Asigna el resultado a «confidence».
    confidence = np.full(2, -1., dtype=np.float32)
    # Recorre «zip(results.hand_landmarks, results.handedness)» y asigna cada elemento a «(hand, categories)».
    for hand, categories in zip(results.hand_landmarks, results.handedness):
        # Entra en esta rama si se cumple «len(hand) != 21 or not categories».
        if len(hand) != 21 or not categories:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Llama a «get_side» con «categories[0].category_name». Asigna el resultado a «side».
        side = get_side(categories[0].category_name)
        # Entra en esta rama si se cumple «side not in HAND_SLOTS».
        if side not in HAND_SLOTS:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Llama a «HAND_SLOTS.index» con «side». Asigna el resultado a «h».
        h = HAND_SLOTS.index(side)
        # Entra en esta rama si se cumple «categories[0].score <= confidence[h]».
        if categories[0].score <= confidence[h]:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «normalizar_landmarks» con «puntos_mano ← hand, ancho ← width, alto ← height». Asigna el
            # resultado a «f».
            f = normalizar_landmarks(hand, width, height)
        # Atiende «ValueError» en esta rama.
        except ValueError:
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «[(p.x, p.y, p.z) for p in
        # hand], dtype=np.float32». Asigna el resultado a «p».
        p = np.asarray([(p.x,p.y,p.z) for p in hand], dtype=np.float32)
        # Entra en esta rama si se cumple «not np.isfinite(f).all() or not np.isfinite(p).all()».
        if not np.isfinite(f).all() or not np.isfinite(p).all():
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Usa «(f, p, True, categories[0].score)». Asigna el resultado a «(features[h], points[h], valid[h],
        # confidence[h])».
        features[h], points[h], valid[h], confidence[h] = f, p, True, categories[0].score
    # Entrega «(features, points, np.array([width, height], dtype=np.int32), valid)» al código que llamó a la
    # función.
    return features, points, np.array([width,height], dtype=np.int32), valid


# infer — Clasifica la misma muestra por las rutas disponibles.
# Parámetro samples → muestras reunidas para el análisis.
# Parámetro static → modelo de señas estáticas.
# Parámetro temporal → modelo de secuencias con movimiento.
# Llamadas directas según la ruta que se tome → len, sequence_features, np.stack, zip, static.predict,
# temporal.predict.
# Retornos explícitos → (None, None, None) o (vectors, static.predict(vectors.static),
# temporal.predict(vectors.temporal)).
def infer(samples, static, temporal):
    # Entra en esta rama si se cumple «len(samples) != N_FRAMES».
    if len(samples) != N_FRAMES:
        # Entrega «(None, None, None)» al código que llamó a la función.
        return None, None, None
    # Llama a «sequence_features» con «*(np.stack(a) for a in zip(*samples))». Asigna el resultado a
    # «vectors».
    vectors = sequence_features(*(np.stack(a) for a in zip(*samples)))
    # Entra en esta rama si se cumple «vectors is None».
    if vectors is None:
        # Entrega «(None, None, None)» al código que llamó a la función.
        return None, None, None
    # Entrega «(vectors, static.predict(vectors.static), temporal.predict(vectors.temporal))» al código que
    # llamó a la función.
    return vectors, static.predict(vectors.static), temporal.predict(vectors.temporal)


# summary — Agrupa los resultados de los intentos.
# Parámetro trials → intentos registrados en la prueba.
# Parámetro static_classes → categorías evaluadas como estáticas.
# Parámetro temporal_classes → categorías evaluadas con movimiento.
# Llamadas directas según la ruta que se tome → sum, len.
# Retornos explícitos → output.
def summary(trials, static_classes, temporal_classes):
    # Agrupa 0 entradas en un diccionario. Asigna el resultado a «output».
    output = {}
    # Recorre «(('static', static_classes), ('temporal', temporal_classes))» y asigna cada elemento a «(route,
    # classes)».
    for route, classes in (("static", static_classes), ("temporal", temporal_classes)):
        # Recorre «trials» usando «t» para producir «t» cuando se cumple «t['target'] in classes». Asigna el
        # resultado a «eligible».
        eligible = [t for t in trials if t["target"] in classes]
        # Suma los elementos mediante «sum» con «(t[route] == t['target'] for t in eligible)». Asigna el
        # resultado a «correct».
        correct = sum(t[route] == t["target"] for t in eligible)
        # Suma los elementos mediante «sum» con «(t[route] is None for t in eligible)». Asigna el resultado a
        # «missing».
        missing = sum(t[route] is None for t in eligible)
        # Agrupa 4 entradas en un diccionario. Asigna el resultado a «output[route]».
        output[route] = {"attempts": len(eligible), "correct": correct, "no_prediction": missing,
                         # Guarda en la clave «'accuracy'» el valor «correct / len(eligible) if eligible else
                         # None».
                         "accuracy": correct/len(eligible) if eligible else None}
    # Entrega «output» al código que llamó a la función.
    return output


# save_session — Escribe el registro de la sesión para revisarlo después.
# Parámetro path → ruta en el sistema de archivos.
# Parámetro run → carpeta de una ejecución de entrenamiento.
# Parámetro interval → tiempo entre lecturas o imágenes de referencia.
# Parámetro trials → intentos registrados en la prueba.
# Parámetro static → modelo de señas estáticas.
# Parámetro temporal → modelo de secuencias con movimiento.
# Llamadas directas según la ruta que se tome → str, getattr, summary, set, path.parent.mkdir,
# path.with_suffix, tmp.write_text, json.dumps, tmp.replace.
# Al terminar normalmente devuelve None.
def save_session(path, run, interval, trials, static, temporal):
    # Agrupa 8 entradas en un diccionario. Asigna el resultado a «data».
    data = {"candidate_run": run.name, "temporal_model": str(getattr(temporal,"path","")), "sample_interval_ms": interval,
            # Guarda en la clave «'trials'» el valor «trials».
            "window_span_ms": interval * 5, "trials": trials,
            # Guarda en la clave «'note_intervals'» el valor «'Cada ensayo conserva su intervalo; la cabecera
            # indica el último …».
            "note_intervals": "Cada ensayo conserva su intervalo; la cabecera indica el último configurado.",
            # Guarda en la clave «'summary'» el valor «summary(trials, set(static.classes),
            # set(temporal.classes))».
            "summary": summary(trials, set(static.classes), set(temporal.classes)),
            # Guarda en la clave «'note'» el valor «'Ensayos manuales de cámara; fallos de detección cuentan
            # como err…».
            "note": "Ensayos manuales de cámara; fallos de detección cuentan como error. No incluye fotos."}
    # Crea el directorio que recibirá los archivos mediante «path.parent.mkdir» con «parents=True,
    # exist_ok=True».
    path.parent.mkdir(parents=True, exist_ok=True)
    # Llama a «path.with_suffix» con «'.tmp'». Asigna el resultado a «tmp».
    tmp = path.with_suffix(".tmp")
    # Guarda texto en disco mediante «tmp.write_text» con «json.dumps(data, ensure_ascii=False, indent=2),
    # encoding='utf-8'».
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    # Llama a «tmp.replace» con «path».
    tmp.replace(path)


# ascii_label — Adapta una etiqueta a la tipografía del visor.
# Parámetro value → valor que se desea aplicar.
# Llamadas directas según la ruta que se tome → value.upper().replace, value.upper.
# Retornos explícitos → value.upper().replace('Ñ', 'N~') if value else '--'.
def ascii_label(value):
    # Elige «value.upper().replace('Ñ', 'N~')» si se cumple «value» y en otro caso usa «'--'» y devuelve el
    # resultado.
    return value.upper().replace("Ñ", "N~") if value else "--"


# CameraTrial — Coordina la letra solicitada, los intentos y las predicciones actuales.
# Métodos definidos aquí → __init__, target, finish_trial, reset_live, key, frame.
class CameraTrial:
    # CameraTrial.__init__ — Carga candidatos y prepara el registro de la sesión.
    # Parámetro static → modelo de señas estáticas.
    # Parámetro temporal → modelo de secuencias con movimiento.
    # Parámetro run → carpeta de una ejecución de entrenamiento.
    # Parámetro interval_ms → intervalo entre actualizaciones en milisegundos.
    # Parámetro target → seña con la que se inicia la prueba.
    # Parámetro cv2 → módulo de OpenCV usado por la prueba.
    # Parámetro connections → pares de articulaciones que se conectan.
    # Parámetro get_side → función para obtener el lado de la mano.
    # Parámetro confirmations por defecto 2 → número de evidencias exigidas para aceptar la seña.
    # Puede modificar self.static, self.temporal, self.run, self.cv2, self.connections, self.get_side,
    # self.interval_ms, self.interval, self.targets, self.index, self.samples, self.next_sample, self.pred,
    # self.stable, self.trials, self.trial_samples, self.trial_start, self.trial_target, self.last_trial,
    # self.trial_due, self.output.
    # Llamadas directas según la ruta que se tome → sorted, set, self.targets.index, deque,
    # TemporalStabilizer, datetime.now().strftime, datetime.now.
    # Al terminar normalmente devuelve None.
    def __init__(self, static, temporal, run, interval_ms, target, cv2, connections, get_side, confirmations=2):
        # Usa «(static, temporal, run)». Asigna el resultado a «(self.static, self.temporal, self.run)».
        self.static, self.temporal, self.run = static, temporal, run
        # Usa «(cv2, connections, get_side)». Asigna el resultado a «(self.cv2, self.connections,
        # self.get_side)».
        self.cv2, self.connections, self.get_side = cv2, connections, get_side
        # Asigna a «self.interval_ms» la referencia actual de «interval_ms».
        self.interval_ms = interval_ms
        # Divide «interval_ms» por «1000.0». Asigna el resultado a «self.interval».
        self.interval = interval_ms / 1000.
        # Genera una secuencia ordenada mediante «sorted» con «set(static.classes) | set(temporal.classes)».
        # Asigna el resultado a «self.targets».
        self.targets = sorted(set(static.classes) | set(temporal.classes))
        # Elige «self.targets.index(target)» si se cumple «target in self.targets» y en otro caso usa «0».
        # Asigna el resultado a «self.index».
        self.index = self.targets.index(target) if target in self.targets else 0
        # Llama a «deque» con «maxlen=N_FRAMES». Asigna el resultado a «self.samples».
        self.samples = deque(maxlen=N_FRAMES)
        # Deja «self.next_sample» sin un valor activo (None).
        self.next_sample = None
        # Usa «(None, None, None)». Asigna el resultado a «self.pred».
        self.pred = (None, None, None)
        # Llama a «TemporalStabilizer» con «confirmations=confirmations». Asigna el resultado a «self.stable».
        self.stable = TemporalStabilizer(confirmations=confirmations)
        # Usa «[]». Asigna el resultado a «self.trials».
        self.trials = []
        # Usa «[]». Asigna el resultado a «self.trial_samples».
        self.trial_samples = []
        # Deja «self.trial_start» sin un valor activo (None).
        self.trial_start = None
        # Deja «self.trial_target» sin un valor activo (None).
        self.trial_target = None
        # Deja «self.last_trial» sin un valor activo (None).
        self.last_trial = None
        # Deja «self.trial_due» sin un valor activo (None).
        self.trial_due = None
        # Forma la ruta «RUNS / ('live_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f')) / …». Asigna el
        # resultado a «self.output».
        self.output = RUNS / ("live_" + datetime.now().strftime("%Y%m%d_%H%M%S_%f")) / "session.json"

    # Aplica «@property» a la declaración siguiente.
    @property
    # CameraTrial.target — Identifica la letra que se solicita al usuario.
    # Sin argumentos explícitos además de la instancia.
    # Retornos explícitos → self.targets[self.index].
    def target(self):
        # Entrega «self.targets[self.index]» al código que llamó a la función.
        return self.targets[self.index]

    # CameraTrial.finish_trial — Registra el resultado del intento antes de pasar al siguiente.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.last_trial, self.trial_start, self.trial_due, self.trial_target,
    # self.trial_samples.
    # Llamadas directas según la ruta que se tome → infer, len, self.trials.append, save_session, print,
    # summary, set.
    # Al terminar normalmente devuelve None.
    def finish_trial(self):
        # Llama a «infer» con «samples ← self.trial_samples, static ← self.static, temporal ← self.temporal».
        # Asigna el resultado a «(v, a, b)».
        v, a, b = infer(self.trial_samples, self.static, self.temporal)
        # No presentar una clasificación forzada como error de una letra fuera del modelo.
        # Entra en esta rama si se cumple «self.trial_target not in self.static.classes».
        if self.trial_target not in self.static.classes:
            # Deja «a» sin un valor activo (None).
            a = None
        # Agrupa 9 entradas en un diccionario. Asigna el resultado a «row».
        row = {"target": self.trial_target,
               # Guarda en la clave «'temporal'» el valor «b.label if b else None».
               "static": a.label if a else None, "temporal": b.label if b else None,
               # Guarda en la clave «'temporal_margin'» el valor «b.margin if b else None».
               "static_margin": a.margin if a else None, "temporal_margin": b.margin if b else None,
               # Guarda en la clave «'valid_frames'» el valor «v.valid_frames if v else 0».
               "hand": v.hand if v else None, "valid_frames": v.valid_frames if v else 0,
               # Guarda en la clave «'sampled_frames'» el valor «len(self.trial_samples)».
               "sampled_frames": len(self.trial_samples),
               # Guarda en la clave «'sample_interval_ms'» el valor «self.interval_ms».
               "sample_interval_ms": self.interval_ms}
        # Agrega a «self.trials» el valor «row». Llamadas de esta línea → self.trials.append(row).
        self.trials.append(row)
        # Asigna a «self.last_trial» la referencia actual de «row».
        self.last_trial = row
        # Deja «self.trial_start» y «self.trial_due» sin un valor activo (None).
        self.trial_start = self.trial_due = None
        # Deja «self.trial_target» sin un valor activo (None).
        self.trial_target = None
        # Usa «[]». Asigna el resultado a «self.trial_samples».
        self.trial_samples = []
        # Llama a «save_session» con «path ← self.output, run ← self.run, interval ← self.interval_ms, trials
        # ← self.trials, static ← self.static, temporal ← self.temporal».
        save_session(self.output, self.run, self.interval_ms, self.trials, self.static, self.temporal)
        # Escribe en la salida «'Ensayo:', row, flush=True». Llamadas de esta línea → print('Ensayo:', row,
        # flush=True).
        print("Ensayo:", row, flush=True)
        # Escribe en la salida «'Resumen:', summary(self.trials, set(self.static.classes)…, flush=True».
        # Llamadas de esta línea → print('Resumen:', summary(self.trials, set(self.static.classes)…,
        # flush=T…).
        print("Resumen:", summary(self.trials, set(self.static.classes), set(self.temporal.classes)), flush=True)

    # CameraTrial.reset_live — Limpia la ventana temporal y la predicción anterior.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.pred, self.next_sample.
    # Llamadas directas según la ruta que se tome → self.samples.clear, self.stable.reset.
    # Al terminar normalmente devuelve None.
    def reset_live(self):
        # Llama a «self.samples.clear» sin pasar argumentos.
        self.samples.clear()
        # Usa «(None, None, None)». Asigna el resultado a «self.pred».
        self.pred = (None,None,None)
        # Deja «self.next_sample» sin un valor activo (None).
        self.next_sample = None
        # Llama a «self.stable.reset» sin pasar argumentos.
        self.stable.reset()

    # CameraTrial.key — Interpreta los controles de la prueba.
    # Parámetro code → código de la tecla pulsada.
    # Puede modificar self.interval_ms, self.interval, self.index, self.trial_start, self.trial_due,
    # self.trial_target, self.trial_samples.
    # Llamadas directas según la ruta que se tome → ord, max, min, self.reset_live, len, time.monotonic.
    # Retornos explícitos → True o False.
    def key(self, code):
        # Entra en esta rama si se cumple «code in (ord('+'), ord('='), ord('-'), ord('_')) and
        # self.trial_start is None».
        if code in (ord("+"),ord("="),ord("-"),ord("_")) and self.trial_start is None:
            # Selecciona el máximo de «80, min(500, self.interval_ms + (40 if code in (o…». Asigna el
            # resultado a «self.interval_ms». Llamadas de esta línea → ord('+'), ord('=').
            self.interval_ms=max(80,min(500,self.interval_ms+(40 if code in (ord("+"),ord("=")) else -40)))
            # Divide «self.interval_ms» por «1000.0». Asigna el resultado a «self.interval».
            self.interval=self.interval_ms/1000.
            # Llama a «self.reset_live» sin pasar argumentos.
            self.reset_live()
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «code in (ord('a'), ord('A'), ord('d'), ord('D')) and
        # self.trial_start is None».
        if code in (ord("a"), ord("A"), ord("d"), ord("D")) and self.trial_start is None:
            # Aplica el operador % a «self.index + (-1 if code in (ord('a'), ord('A')) else 1)» y
            # «len(self.targets)». Asigna el resultado a «self.index».
            self.index = (self.index + (-1 if code in (ord("a"), ord("A")) else 1)) % len(self.targets)
            # Llama a «self.reset_live» sin pasar argumentos.
            self.reset_live()
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «code == 32 and self.trial_start is None».
        if code == 32 and self.trial_start is None:
            # Combina «time.monotonic()» y «0.7». Asigna el resultado a «self.trial_start».
            self.trial_start = time.monotonic() + .7
            # Asigna a «self.trial_due» la referencia actual de «self.trial_start».
            self.trial_due = self.trial_start
            # Asigna a «self.trial_target» la referencia actual de «self.target».
            self.trial_target = self.target
            # Usa «[]». Asigna el resultado a «self.trial_samples».
            self.trial_samples = []
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «code == ord('r') and self.trial_start is None».
        if code == ord("r") and self.trial_start is None:
            # Llama a «self.reset_live» sin pasar argumentos.
            self.reset_live()
            # Entrega «True» al código que llamó a la función.
            return True
        # Entrega «False» al código que llamó a la función.
        return False

    # CameraTrial.frame — Añade las mediciones del fotograma y actualiza las predicciones.
    # Parámetro image → imagen de entrada.
    # Parámetro results → resultados que entrega el detector.
    # Puede modificar self.pred, self.next_sample, self.trial_due.
    # Llamadas directas según la ruta que se tome → time.monotonic, make_sample, self.reset_live,
    # sample[3].any, self.stable.missing, self.samples.append, infer, self.stable.update, self.finish_trial,
    # self.trial_samples.append, len, cv.line, int, cv.circle, max, min, image[:top].copy, cv.rectangle,
    # cv.addWeighted, put, predline, ascii_label.
    # Al terminar normalmente devuelve None.
    def frame(self, image, results):
        # Asigna a «cv» la referencia actual de «self.cv2».
        cv = self.cv2
        # Lee segundos en un reloj que solo avanza mediante «time.monotonic». Asigna el resultado a «now».
        now = time.monotonic()
        # Lee de «image.shape» la selección «:2». Asigna el resultado a «(height, width)».
        height, width = image.shape[:2]
        # Llama a «make_sample» con «results, width, height, get_side ← self.get_side». Asigna el resultado a
        # «sample».
        sample = make_sample(results, width, height, self.get_side)
        # Un salto de cámara invalida la ventana; no repetir el mismo fotograma.
        # Entra en esta rama si se cumple «self.next_sample is not None and now - self.next_sample > 1.5 *
        # self.interval».
        if self.next_sample is not None and now - self.next_sample > 1.5*self.interval:
            # Llama a «self.reset_live» sin pasar argumentos.
            self.reset_live()
        # Entra en esta rama si se cumple «not sample[3].any()».
        if not sample[3].any():
            # Llama a «self.stable.missing» con «now».
            self.stable.missing(now)
        # Entra en esta rama si se cumple «self.next_sample is None or now >= self.next_sample».
        if self.next_sample is None or now >= self.next_sample:
            # Agrega a «self.samples» el valor «sample». Llamadas de esta línea → self.samples.append(sample).
            self.samples.append(sample)
            # Llama a «infer» con «samples ← self.samples, static ← self.static, temporal ← self.temporal».
            # Asigna el resultado a «self.pred».
            self.pred = infer(self.samples, self.static, self.temporal)
            # Entra en esta rama si se cumple «sample[3].any()».
            if sample[3].any():
                # Llama a «self.stable.update» con «self.pred[2], self.pred[0], now».
                self.stable.update(self.pred[2],self.pred[0],now)
            # Combina «now» y «self.interval». Asigna el resultado a «self.next_sample».
            self.next_sample = now + self.interval
        # Entra en esta rama si se cumple «self.trial_start is not None and now >= self.trial_start».
        if self.trial_start is not None and now >= self.trial_start:
            # Ensayo independiente de la ventana rodante: seis muestras a tiempo fijo.
            # Entra en esta rama si se cumple «now - self.trial_due > 1.5 * self.interval».
            if now - self.trial_due > 1.5 * self.interval:
                # Llama a «self.finish_trial» sin pasar argumentos.
                self.finish_trial()  # ensayo fallido, no sustituir fotogramas perdidos
            # Si las ramas anteriores fallaron, comprueba «now >= self.trial_due».
            elif now >= self.trial_due:
                # Agrega a «self.trial_samples» el valor «sample». Llamadas de esta línea →
                # self.trial_samples.append(sample).
                self.trial_samples.append(sample)
                # Suma o incorpora «self.interval» y actualiza «self.trial_due».
                self.trial_due += self.interval
                # Entra en esta rama si se cumple «len(self.trial_samples) == N_FRAMES».
                if len(self.trial_samples) == N_FRAMES:
                    # Llama a «self.finish_trial» sin pasar argumentos.
                    self.finish_trial()
        # Recorre «results.hand_landmarks» y asigna cada elemento a «hand».
        for hand in results.hand_landmarks:
            # Entra en esta rama si se cumple «len(hand) != 21».
            if len(hand) != 21:
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
            # Recorre «self.connections» y asigna cada elemento a «c».
            for c in self.connections:
                # Usa «(hand[c.start], hand[c.end])». Asigna el resultado a «(a, b)».
                a,b = hand[c.start], hand[c.end]
                # Llama a «cv.line» con «image, (int(a.x * width), int(a.y * height)), (int(b.x * width),
                # int(b.y * height)), (238, 139, 156), 2».
                cv.line(image,(int(a.x*width),int(a.y*height)),(int(b.x*width),int(b.y*height)),(238,139,156),2)
            # Recorre «hand» y asigna cada elemento a «p».
            for p in hand:
                # Llama a «cv.circle» con «image, (int(p.x * width), int(p.y * height)), 3, (55, 221, 253),
                # -1».
                cv.circle(image,(int(p.x*width),int(p.y*height)),3,(55,221,253),-1)
        # Elige «self.pred» si se cumple «sample[3].any()» y en otro caso usa «(None, None, None)». Asigna el
        # resultado a «(v, a, b)».
        v,a,b = self.pred if sample[3].any() else (None,None,None)
        # Selecciona el máximo de «0.34, min(0.65, width / 950.0)». Asigna el resultado a «scale».
        scale = max(.34, min(.65, width / 950.))
        # Selecciona el máximo de «17, int(29 * scale / 0.65)». Asigna el resultado a «line».
        line = max(17, int(29*scale/.65))
        # Franja superior translúcida; no crea otra cámara ni ventanas adicionales.
        # Selecciona el mínimo de «height, line * 5 + 8». Asigna el resultado a «top».
        top = min(height, line*5+8)
        # Obtiene una copia de los datos mediante «image[:top].copy». Asigna el resultado a «overlay».
        overlay = image[:top].copy()
        # Llama a «cv.rectangle» con «overlay, (0, 0), (width, top), (55, 45, 45), -1».
        cv.rectangle(overlay,(0,0),(width,top),(55,45,45),-1)
        # Llama a «cv.addWeighted» con «overlay, 0.85, image[:top], 0.15, 0, image[:top]».
        cv.addWeighted(overlay,.85,image[:top],.15,0,image[:top])
        # CameraTrial.frame.put — Superpone una cadena en la imagen.
        # Parámetro text → texto que se muestra o procesa.
        # Parámetro y → coordenada vertical.
        # Parámetro color por defecto (235, 235, 235) → color que se aplica al elemento.
        # Llamadas directas según la ruta que se tome → cv.putText.
        # Al terminar normalmente devuelve None.
        def put(text, y, color=(235,235,235)):
            # Dibuja la etiqueta sobre el fotograma mediante «cv.putText» con «image, text, (10, y),
            # cv.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv.LINE_AA».
            cv.putText(image,text,(10,y),cv.FONT_HERSHEY_SIMPLEX,scale,color,1,cv.LINE_AA)
        # CameraTrial.frame.predline — Prepara la línea que muestra el resultado de una ruta.
        # Parámetro name → nombre que identifica el elemento.
        # Parámetro p → interviene en «if not p:».
        # Llamadas directas según la ruta que se tome → ascii_label, ' '.join, map.
        # Retornos explícitos → name + ': --' o f"{name}: {ascii_label(p.label)} | otras: {'
        # '.join(map(ascii_label, p.alternatives))} …
        def predline(name,p):
            # Entra en esta rama si se cumple «not p».
            if not p:
                # Entrega «name + ': --'» al código que llamó a la función.
                return name + ": --"
            # Entrega «f"{name}: {ascii_label(p.label)} | otras: {' '.join(map(ascii_label, p.alternatives))}
            # …» al código que llamó a la función.
            return f"{name}: {ascii_label(p.label)}  | otras: {' '.join(map(ascii_label,p.alternatives))}  | margen {p.margin:.2f}"
        # Encola el mensaje para el consumidor mediante «put» con «predline('ESTATICO', a) if self.target in
        # sel…, line, (55, 221, 253)».
        put(predline("ESTATICO",a) if self.target in self.static.classes else
            # Pasa «(55, 221, 253)» a «put». Llamadas de esta línea → ascii_label(value ← self.target).
            f"ESTATICO: no aplica a {ascii_label(self.target)}",line,(55,221,253))
        # Encola el mensaje para el consumidor mediante «put» con «f'TEMPORAL:
        # {ascii_label(self.stable.label)} …, 2 * line, (238, 139, 156)».
        put(f"TEMPORAL: {ascii_label(self.stable.label)} | raw: {ascii_label(b.label if b else None)}"+
            # Pasa «(238, 139, 156)» a «put».
            (" | retenida" if self.stable.latched else " | confirmando"),2*line,(238,139,156))
        # Encola el mensaje para el consumidor mediante «put» con «f"Ventana: {len(self.samples)}/6 | mano:
        # {(v.…, 3 * line».
        put(f"Ventana: {len(self.samples)}/6  | mano: {v.hand if v else '--'}  | validos: {v.valid_frames if v else '--'}  | {self.interval_ms} ms",3*line)
        # Entra en esta rama si se cumple «self.trial_start is not None».
        if self.trial_start is not None:
            # Elige «'PREPARATE...'» si se cumple «now < self.trial_start» y en otro caso usa «f'HAZ
            # {ascii_label(self.trial_target)} AHORA ({len(self.trial_samples)}/6)'». Asigna el resultado a
            # «status».
            status = "PREPARATE..." if now < self.trial_start else f"HAZ {ascii_label(self.trial_target)} AHORA ({len(self.trial_samples)}/6)"
        # Si las ramas anteriores fallaron, comprueba «self.last_trial».
        elif self.last_trial:
            # Forma el texto sustituyendo las expresiones entre llaves en «f"Ultimo
            # {ascii_label(self.last_trial['target'])}: E={ascii_label…». Asigna el resultado a «status».
            status = f"Ultimo {ascii_label(self.last_trial['target'])}: E={ascii_label(self.last_trial['static'])} T={ascii_label(self.last_trial['temporal'])}"
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna «'Espacio inicia un ensayo independiente'» a «status».
            status = "Espacio inicia un ensayo independiente"
        # Encola el mensaje para el consumidor mediante «put» con «f'Objetivo: {ascii_label(self.target)} |
        # {sta…, 4 * line, (55, 221, 253)».
        put(f"Objetivo: {ascii_label(self.target)}  | {status}",4*line,(55,221,253))
        # Encola el mensaje para el consumidor mediante «put» con «f'A/D: letra +/-: tiempo Espacio: ensayo R:
        # l…, 5 * line».
        put(f"A/D: letra  +/-: tiempo  Espacio: ensayo  R: limpiar  Q: salir",5*line)


# main — Arranca el ensayo con la cámara y los modelos elegidos.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, parser.error, (args.run or find_run()).resolve, find_run, Candidate, CameraTrial,
# args.target.casefold, GuidePanel, print, len, ejecutar_detector.
# Al terminar normalmente devuelve None.
def main(argv=None):
    # Llama a «argparse.ArgumentParser» con «description=__doc__». Asigna el resultado a «parser».
    parser = argparse.ArgumentParser(description=__doc__)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--run', type=Path, help='Carpeta de los candidatos; por defecto la …».
    parser.add_argument("--run", type=Path, help="Carpeta de los candidatos; por defecto la última ejecución completa.")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--temporal-model', type=Path, help='Modelo temporal experimental explícito (op…».
    parser.add_argument("--temporal-model",type=Path,help="Modelo temporal experimental explícito (opcional).")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--sample-ms', type=int, default=240, help='Intervalo aproximado entre los seis cuadro…».
    parser.add_argument("--sample-ms", type=int, default=240, help="Intervalo aproximado entre los seis cuadros (80–500 ms).")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--target', type=str, default='a', help='Letra inicial para ensayos.'».
    parser.add_argument("--target", type=str, default="a", help="Letra inicial para ensayos.")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--confirmations', type=int, choices=(1, 2, 3), default=2, help='Ventanas consecutivas para confirmar
    # una l…».
    parser.add_argument("--confirmations",type=int,choices=(1,2,3),default=2,help="Ventanas consecutivas para confirmar una letra en vivo.")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--source', type=Path, help='Ruta local de LSC70 si no está en la carpe…».
    parser.add_argument("--source", type=Path, help="Ruta local de LSC70 si no está en la carpeta habitual.")
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args = parser.parse_args(argv)
    # Entra en esta rama si se cumple «not 80 <= args.sample_ms <= 500».
    if not 80 <= args.sample_ms <= 500:
        # Llama a «parser.error» con «'--sample-ms debe estar entre 80 y 500.'».
        parser.error("--sample-ms debe estar entre 80 y 500.")
    # Llama a «(args.run or find_run()).resolve» sin pasar argumentos. Asigna el resultado a «run».
    run = (args.run or find_run()).resolve()
    # Llama a «Candidate» con «path ← run / 'static_candidate.npz', expected_route ← 'static'». Asigna el
    # resultado a «static».
    static = Candidate(run / "static_candidate.npz", "static")
    # Llama a «Candidate» con «path ← args.temporal_model or run / 'temporal_candid…, expected_route ←
    # 'temporal'». Asigna el resultado a «temporal».
    temporal = Candidate(args.temporal_model or run / "temporal_candidate.npz", "temporal")
    # Carga cv2 para usarlo en este ámbito.
    import cv2
    # Importa vision desde mediapipe.tasks.python.
    from mediapipe.tasks.python import vision
    # Importa ejecutar_detector, obtener_lado_espejado desde core.detector_comun.
    from core.detector_comun import ejecutar_detector, obtener_lado_espejado
    # Llama a «CameraTrial» con «static, temporal, run, interval_ms ← args.sample_ms, target ←
    # args.target.casefold(), cv2, connections ← vision.HandLandmarksConnections.HAND_CONNECTI…, get_side ←
    # obtener_lado_espejado, conf…». Asigna el resultado a «trial».
    trial = CameraTrial(static, temporal, run, args.sample_ms, args.target.casefold(), cv2,
                        # Pasa «args.confirmations» a «CameraTrial».
                        vision.HandLandmarksConnections.HAND_CONNECTIONS, obtener_lado_espejado, args.confirmations)
    # Importa GuidePanel desde training.lsc70_guide.
    from training.lsc70_guide import GuidePanel
    # Llama a «GuidePanel» con «cv ← cv2, source ← args.source». Asigna el resultado a «guide».
    guide = GuidePanel(cv2, args.source)
    # Escribe en la salida «f'Modelos: {run}\nEstático: {static.model_typ…». Llamadas de esta línea →
    # print(f'Modelos: {run}\nEstático: {static.model_typ…).
    print(f"Modelos: {run}\nEstático: {static.model_type} ({len(static.classes)} clases); temporal: {temporal.model_type} ({len(temporal.classes)} clases).")
    # Escribe en la salida «'A/D cambia la letra objetivo. ESPACIO inicia…». Llamadas de esta línea →
    # print('A/D cambia la letra objetivo. ESPACIO inicia…).
    print("A/D cambia la letra objetivo. ESPACIO inicia un ensayo: espera HAZ AHORA y realiza la seña.")
    # Escribe en la salida «'N~ representa Ñ. +/- ajusta el tiempo. TEMPO…». Llamadas de esta línea →
    # print('N~ representa Ñ. +/- ajusta el tiempo. TEMPO…).
    print("N~ representa Ñ. +/- ajusta el tiempo. TEMPORAL retiene la letra; raw muestra la salida instantánea.")
    # Escribe en la salida «'Para salir pulsa Q. No se guardan fotos ni v…, flush=True». Llamadas de esta
    # línea → print('Para salir pulsa Q. No se guardan fotos ni v…, flush=True).
    print("Para salir pulsa Q. No se guardan fotos ni vídeos.",flush=True)
    # Llama a «ejecutar_detector» con «trial.frame, 'Visual Control - LSC70 en vivo', num_manos=2,
    # procesar_tecla=trial.key, render_frame=lambda image: guide.render(image, trial.tar…».
    ejecutar_detector(trial.frame, "Visual Control - LSC70 en vivo", num_manos=2, procesar_tecla=trial.key,
                      # Pasa el argumento render_frame = «lambda image: guide.render(image, trial.target,
                      # time.monotonic(),…» a «ejecutar_detector».
                      render_frame=lambda image: guide.render(image, trial.target, time.monotonic(),
                                                               # Pasa el argumento storyboard = «True» a «guide.render».
                                                               trial.interval, trial.trial_start, storyboard=True))
    # Entra en esta rama si se cumple «trial.trials».
    if trial.trials:
        # Escribe en la salida «f'Informe: {trial.output}'». Llamadas de esta línea → print(f'Informe:
        # {trial.output}').
        print(f"Informe: {trial.output}")


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «main» sin pasar argumentos.
    main()
