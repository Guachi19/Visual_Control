# Documentación original de temporal_features.py.
"""Características de movimiento y estabilización temporal independientes de la cámara."""
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Construye un conjunto inmutable a partir de «'ghjñsz'». Asigna el resultado a «DYNAMIC». Llamadas de esta
# línea → frozenset('ghjñsz').
DYNAMIC = frozenset("ghjñsz")
# Asigna «396» a «TEMPORAL_SIZE».
TEMPORAL_SIZE = 396


# motion_features — Añade diferencias entre las seis poses, cambios de velocidad de muñeca y amplitudes de
# movimiento.
# Parámetro x → matriz de rasgos de entrada.
# Llamadas directas según la ruta que se tome → np.asarray, ValueError, x[..., :390].reshape, np.diff,
# delta.reshape, np.diff(velocity, axis=-2).reshape, np.ptp, np.abs(velocity).sum, np.abs, np.concatenate((x,
# *extra), axis=-1).astype, np.concatenate.
# Retornos explícitos → np.concatenate((x, *extra), axis=-1).astype(np.float32).
def motion_features(x):
    # Documentación original de motion_features.
    """Agrega velocidades, aceleración de muñeca y resúmenes de trayectoria."""
    # Usa precisión de 32 bits para que los cálculos y las matrices del modelo trabajen en el mismo formato.
    x = np.asarray(x, dtype=np.float32)
    # Verifica que cada ejemplo temporal tenga las 396 entradas previstas antes de reorganizarlo.
    if x.shape[-1] != TEMPORAL_SIZE:
        # Interrumpe el flujo y comunica «ValueError('Se esperan 396 características temporales.')».
        raise ValueError("Se esperan 396 características temporales.")
    # Separa seis fotogramas de 65 valores. Los últimos seis valores del vector original no forman parte de
    # esas filas.
    rows = x[..., :390].reshape(x.shape[:-1]+(6,65))
    # Resta cada fotograma del siguiente. Seis observaciones dan cinco intervalos de movimiento.
    delta = np.diff(rows, axis=-2)
    # Las columnas 63 y 64 guardan la posición de la muñeca en la imagen.
    wrist = rows[..., :, 63:65]
    # Toma solo los cambios de posición de muñeca para obtener el desplazamiento por intervalo.
    velocity = delta[..., :, 63:65]
    # Las primeras 63 columnas representan tres valores por cada una de las 21 articulaciones.
    pose = rows[..., :, :63]
    # Usa «[delta.reshape(x.shape[:-1] + (325,)), np.diff(velocity, axis=-2).reshape(x.shape[:-1] …». Asigna
    # el resultado a «extra».
    extra = [
        # Aplana cinco diferencias de 65 valores para obtener 325 rasgos de movimiento.
        delta.reshape(x.shape[:-1]+(325,)),
        # Vuelve a restar los desplazamientos para medir aceleración discreta. Quedan cuatro intervalos en dos
        # ejes.
        np.diff(velocity, axis=-2).reshape(x.shape[:-1]+(8,)),
        # Mide el recorrido entre el mínimo y el máximo de la muñeca por eje.
        np.ptp(wrist, axis=-2),
        # Suma las distancias absolutas por eje para registrar el trayecto aunque la mano vuelva al inicio.
        np.abs(velocity).sum(axis=-2),
        # Compara la última posición con la inicial para conservar la dirección neta del movimiento.
        wrist[..., -1,:]-wrist[..., 0,:],
        # Mide cuánto varió cada componente de la postura a lo largo de los seis fotogramas.
        np.ptp(pose, axis=-2),
    # Termina la expresión abierta en las líneas anteriores.
    ]
    # Convierte el tipo de los elementos del arreglo mediante «np.concatenate((x, *extra), axis=-1).astype»
    # con «np.float32» y devuelve el resultado.
    return np.concatenate((x,*extra),axis=-1).astype(np.float32)


# transform_temporal — Selecciona la representación que espera el candidato entrenado.
# Parámetro x → matriz de rasgos de entrada.
# Parámetro kind → variante de la operación.
# Llamadas directas según la ruta que se tome → np.asarray, motion_features, ValueError.
# Retornos explícitos → np.asarray(x, dtype=np.float32) o motion_features(x).
def transform_temporal(x, kind):
    # Entra en esta rama si se cumple «kind == 'raw'».
    if kind == "raw":
        # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «x, dtype=np.float32» y
        # devuelve el resultado.
        return np.asarray(x,dtype=np.float32)
    # Entra en esta rama si se cumple «kind == 'motion'».
    if kind == "motion":
        # Llama a «motion_features» con «x» y devuelve el resultado.
        return motion_features(x)
    # Interrumpe el flujo y comunica «ValueError('Transformación temporal desconocida.')».
    raise ValueError("Transformación temporal desconocida.")


# rff_design — Proyecta los rasgos con los parámetros de Fourier del modelo para permitir una frontera no
# lineal.
# Parámetro z → variables de entrada a la proyección.
# Parámetro projection → matriz que proyecta los rasgos.
# Parámetro phase → desfase aplicado a las proyecciones.
# Llamadas directas según la ruta que se tome → np.asarray, np.sqrt, np.cos, np.concatenate((z, nonlinear),
# axis=-1).astype, np.concatenate.
# Retornos explícitos → np.concatenate((z, nonlinear), axis=-1).astype(np.float32).
def rff_design(z, projection, phase):
    # Documentación original de rff_design.
    """Capa no lineal compacta de Fourier aleatoria + parte lineal."""
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «z, dtype=np.float32». Asigna el
    # resultado a «z».
    z = np.asarray(z, dtype=np.float32)
    # Multiplica «np.sqrt(2.0)» y «np.cos(z @ projection + phase)». Asigna el resultado a «nonlinear».
    nonlinear = np.sqrt(2.) * np.cos(z @ projection + phase)
    # Convierte el tipo de los elementos del arreglo mediante «np.concatenate((z, nonlinear), axis=-1).astype»
    # con «np.float32» y devuelve el resultado.
    return np.concatenate((z,nonlinear),axis=-1).astype(np.float32)


# temporal_warp — Remuestrea el gesto en el tiempo para simular variaciones de velocidad.
# Parámetro x → matriz de rasgos de entrada.
# Parámetro positions → posiciones temporales donde se interpola.
# Llamadas directas según la ruta que se tome → np.asarray, (np.diff(times) > 0).all, np.diff, ValueError,
# (v[390:] >= 0.5).all, v[:390].reshape, np.column_stack, np.interp, np.arange, range,
# np.concatenate((new.ravel(), v[390:])).astype, np.concatenate, new.ravel.
# Retornos explícitos → None o np.concatenate((new.ravel(), v[390:])).astype(np.float32).
def temporal_warp(x, positions):
    # Documentación original de temporal_warp.
    """Cambia el ritmo relativo, sin invertir ni recortar el gesto."""
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «x, dtype=np.float32». Asigna el
    # resultado a «v».
    v=np.asarray(x,dtype=np.float32)
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «positions, dtype=float». Asigna
    # el resultado a «times».
    times=np.asarray(positions,dtype=float)
    # Entra en esta rama si se cumple «v.shape != (TEMPORAL_SIZE,) or times.shape != (6,) or times[0] != 0 or
    # (times[-1] != 5)…». Llamadas de esta línea → (np.diff(times) > 0).all(), np.diff(times).
    if v.shape != (TEMPORAL_SIZE,) or times.shape!=(6,) or times[0]!=0 or times[-1]!=5 or not (np.diff(times)>0).all():
        # Interrumpe el flujo y comunica «ValueError('Secuencia o tiempos no válidos.')».
        raise ValueError("Secuencia o tiempos no válidos.")
    # Entra en esta rama si se cumple «not (v[390:] >= 0.5).all()».
    if not (v[390:] >= .5).all():
        # Termina esta llamada sin entregar un valor distinto de None.
        return None  # no inventar detecciones ausentes
    # Reorganiza las dimensiones sin cambiar el orden de las muestras mediante «v[:390].reshape» con «6, 65».
    # Asigna el resultado a «rows».
    rows=v[:390].reshape(6,65)
    # Llama a «np.column_stack» con «[np.interp(times, np.arange(6), rows[:, j]) f…». Asigna el resultado a
    # «new».
    new=np.column_stack([np.interp(times,np.arange(6),rows[:,j]) for j in range(65)])
    # Convierte el tipo de los elementos del arreglo mediante «np.concatenate((new.ravel(), v[390:])).astype»
    # con «np.float32» y devuelve el resultado.
    return np.concatenate((new.ravel(),v[390:])).astype(np.float32)


# motion_steps — Estima el movimiento entre fotogramas consecutivos del vector temporal.
# Parámetro vector → rasgos de una observación.
# Llamadas directas según la ruta que se tome → np.asarray, np.isfinite(x).all, np.isfinite, np.zeros,
# x[:390].reshape, np.diff, np.linalg.norm, np.sqrt, np.mean, np.where, np.maximum.
# Retornos explícitos → np.zeros(5) o np.where(valid_pairs, np.maximum(wrist, posture), 0.0).
def motion_steps(vector):
    # Documentación original de motion_steps.
    """Evidencia geométrica aproximada en unidades de tamaño de palma."""
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «vector». Asigna el resultado a
    # «x».
    x=np.asarray(vector)
    # Entra en esta rama si se cumple «x.shape != (TEMPORAL_SIZE,) or not np.isfinite(x).all()».
    if x.shape!=(TEMPORAL_SIZE,) or not np.isfinite(x).all():
        # Prepara una matriz inicializada en cero mediante «np.zeros» con «5» y devuelve el resultado.
        return np.zeros(5)
    # Reorganiza las dimensiones sin cambiar el orden de las muestras mediante «x[:390].reshape» con «6, 65».
    # Asigna el resultado a «rows».
    rows=x[:390].reshape(6,65)
    # Evalúa la comparación «x[390:] > 0.5». Asigna el resultado a «valid».
    valid=x[390:]>.5
    # Opera con «valid[1:]» y «valid[:-1]». Asigna el resultado a «valid_pairs».
    valid_pairs=valid[1:] & valid[:-1]
    # Llama a «np.diff» con «rows, axis=0». Asigna el resultado a «delta».
    delta=np.diff(rows,axis=0)
    # Calcula la norma de «delta[:, 63:65], axis=1». Asigna el resultado a «wrist». Llamadas de esta línea →
    # np.linalg.norm(delta[:, 63:65], axis=1).
    wrist=np.linalg.norm(delta[:,63:65],axis=1)
    # Multiplica «np.sqrt(np.mean(delta[:, :63] ** 2, axis=1))» y «2.5». Asigna el resultado a «posture».
    posture=np.sqrt(np.mean(delta[:,:63]**2,axis=1))*2.5
    # Llama a «np.where» con «valid_pairs, np.maximum(wrist, posture), 0.0» y devuelve el resultado.
    return np.where(valid_pairs,np.maximum(wrist,posture),0.)


# motion_evidence — Separa el movimiento acumulado del último paso para distinguir trayectoria de reposo.
# Parámetro vector → rasgos de una observación.
# Llamadas directas según la ruta que se tome → motion_steps, float, step.sum.
# Retornos explícitos → (float(step.sum()), float(step[-1])).
def motion_evidence(vector):
    # Llama a «motion_steps» con «vector». Asigna el resultado a «step».
    step=motion_steps(vector)
    # Entrega «(float(step.sum()), float(step[-1]))» al código que llamó a la función.
    return float(step.sum()),float(step[-1])


# TemporalStabilizer — Conserva la letra dinámica al terminar el gesto y bloquea las poses intermedias.
# Métodos definidos aquí → __init__, reset, missing, update.
class TemporalStabilizer:
    # Documentación original de TemporalStabilizer.
    """FSM de visualización: confirma, retiene la seña y rearma con otro movimiento."""
    # TemporalStabilizer.__init__ — Configura votos mínimos, umbrales de movimiento, pausa y tolerancia a
    # pérdidas.
    # Parámetro confirmations por defecto 2 → número de evidencias exigidas para aceptar la seña.
    # Parámetro motion_threshold por defecto 0.18 → umbral de movimiento de la secuencia.
    # Parámetro step_threshold por defecto 0.1 → umbral entre fotogramas consecutivos.
    # Parámetro quiet_samples por defecto 2 → cantidad de lecturas en reposo.
    # Parámetro lost_seconds por defecto 0.65 → tolerancia en segundos a la pérdida de la mano.
    # Puede modificar self.confirmations, self.motion_threshold, self.step_threshold, self.quiet_samples,
    # self.lost_seconds.
    # Llamadas directas según la ruta que se tome → self.reset.
    # Al terminar normalmente devuelve None.
    def __init__(self, confirmations=2, motion_threshold=.18, step_threshold=.10, quiet_samples=2, lost_seconds=.65):
        # Asigna a «self.confirmations» la referencia actual de «confirmations».
        self.confirmations=confirmations
        # Asigna a «self.motion_threshold» la referencia actual de «motion_threshold».
        self.motion_threshold=motion_threshold
        # Asigna a «self.step_threshold» la referencia actual de «step_threshold».
        self.step_threshold=step_threshold
        # Asigna a «self.quiet_samples» la referencia actual de «quiet_samples».
        self.quiet_samples=quiet_samples
        # Asigna a «self.lost_seconds» la referencia actual de «lost_seconds».
        self.lost_seconds=lost_seconds
        # Llama a «self.reset» sin pasar argumentos.
        self.reset()

    # TemporalStabilizer.reset — Vacía historial, votos, mano y bloqueo de la letra previa.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.label, self.candidate, self.votes, self.quiet, self.latched, self.armed,
    # self.last_seen, self.hand.
    # Al terminar normalmente devuelve None.
    def reset(self):
        # Deja «self.label» sin un valor activo (None).
        self.label=None
        # Deja «self.candidate» sin un valor activo (None).
        self.candidate=None
        # Asigna «0» a «self.votes».
        self.votes=0
        # Asigna «0» a «self.quiet».
        self.quiet=0
        # Asigna «False» a «self.latched».
        self.latched=False
        # Asigna «False» a «self.armed».
        self.armed=False
        # Deja «self.last_seen» sin un valor activo (None).
        self.last_seen=None
        # Deja «self.hand» sin un valor activo (None).
        self.hand=None

    # TemporalStabilizer.missing — Tolera ausencias cortas y olvida la letra al superar el tiempo permitido.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Llamadas directas según la ruta que se tome → self.reset.
    # Retornos explícitos → self.label.
    def missing(self,now):
        # Entra en esta rama si se cumple «self.last_seen is not None and now - self.last_seen >=
        # self.lost_seconds».
        if self.last_seen is not None and now-self.last_seen>=self.lost_seconds:
            # Llama a «self.reset» sin pasar argumentos.
            self.reset()
        # Entrega «self.label» al código que llamó a la función.
        return self.label

    # TemporalStabilizer.update — Descarta dinámicas sin recorrido y estáticas en movimiento. Tras confirmar
    # una dinámica espera reposo y nuevo movimiento.
    # Parámetro prediction → predicción que se desea estabilizar.
    # Parámetro vectors → historial de rasgos de la mano.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.hand, self.last_seen, self.label, self.candidate, self.votes, self.latched,
    # self.armed, self.quiet.
    # Llamadas directas según la ruta que se tome → self.missing, self.reset, motion_evidence.
    # Retornos explícitos → self.missing(now) o self.label.
    def update(self,prediction,vectors,now):
        # Entra en esta rama si se cumple «vectors is None or prediction is None».
        if vectors is None or prediction is None:
            # Llama a «self.missing» con «now» y devuelve el resultado.
            return self.missing(now)
        # Entra en esta rama si se cumple «self.hand is not None and self.hand != vectors.hand».
        if self.hand is not None and self.hand!=vectors.hand:
            # Llama a «self.reset» sin pasar argumentos.
            self.reset()
        # Asigna a «self.hand» la referencia actual de «vectors.hand».
        self.hand=vectors.hand
        # Asigna a «self.last_seen» la referencia actual de «now».
        self.last_seen=now
        # Llama a «motion_evidence» con «vector ← vectors.temporal». Asigna el resultado a «(energy, step)».
        energy,step=motion_evidence(vectors.temporal)
        # Evalúa la comparación «step >= self.step_threshold». Asigna el resultado a «moving».
        moving=step>=self.step_threshold
        # Entra en esta rama si se cumple «moving».
        if moving:
            # Entra en esta rama si se cumple «self.latched and self.armed».
            if self.latched and self.armed:
                # Nueva acción tras reposo; elimina los votos del gesto anterior.
                # Deja «self.label» y «self.candidate» sin un valor activo (None).
                self.label=self.candidate=None
                # Asigna «0» a «self.votes».
                self.votes=0
                # Asigna «False» a «self.latched» y «self.armed».
                self.latched=self.armed=False
            # Asigna «0» a «self.quiet».
            self.quiet=0
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Suma o incorpora «1» y actualiza «self.quiet».
            self.quiet+=1
            # Entra en esta rama si se cumple «self.latched and self.quiet >= self.quiet_samples».
            if self.latched and self.quiet>=self.quiet_samples:
                # Asigna «True» a «self.armed».
                self.armed=True
        # Entra en esta rama si se cumple «self.latched».
        if self.latched:
            # Entrega «self.label» al código que llamó a la función.
            return self.label
        # Asigna a «label» la referencia actual de «prediction.label».
        label=prediction.label
        # Entra en esta rama si se cumple «label in DYNAMIC and energy < self.motion_threshold».
        if label in DYNAMIC and energy<self.motion_threshold:
            # Deja «self.candidate» sin un valor activo (None).
            self.candidate=None
            # Asigna «0» a «self.votes».
            self.votes=0
            # Entrega «self.label» al código que llamó a la función.
            return self.label
        # Entra en esta rama si se cumple «label not in DYNAMIC and moving».
        if label not in DYNAMIC and moving:
            # Una postura intermedia no debe convertirse en letra al mover la mano.
            # Deja «self.candidate» sin un valor activo (None).
            self.candidate=None
            # Asigna «0» a «self.votes».
            self.votes=0
            # Entrega «self.label» al código que llamó a la función.
            return self.label
        # Entra en esta rama si se cumple «label == self.candidate».
        if label==self.candidate:
            # Suma o incorpora «1» y actualiza «self.votes».
            self.votes+=1
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna a «self.candidate» la referencia actual de «label».
            self.candidate=label
            # Asigna «1» a «self.votes».
            self.votes=1
        # Entra en esta rama si se cumple «self.votes >= self.confirmations».
        if self.votes>=self.confirmations:
            # Asigna a «self.label» la referencia actual de «label».
            self.label=label
            # Entra en esta rama si se cumple «label in DYNAMIC».
            if label in DYNAMIC:
                # Asigna «True» a «self.latched».
                self.latched=True
                # Evalúa la comparación «self.quiet >= self.quiet_samples». Asigna el resultado a
                # «self.armed».
                self.armed=self.quiet>=self.quiet_samples
                # Asigna «0» a «self.quiet».
                self.quiet=0
        # Entrega «self.label» al código que llamó a la función.
        return self.label
