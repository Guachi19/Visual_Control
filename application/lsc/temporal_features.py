"""Características de movimiento y estabilización temporal independientes de la cámara."""
import numpy as np

DYNAMIC = frozenset("ghjñsz")
TEMPORAL_SIZE = 396


# Añade diferencias entre las seis poses, cambios de velocidad de muñeca y amplitudes de
# movimiento.
def motion_features(x):
    """Agrega velocidades, aceleración de muñeca y resúmenes de trayectoria."""
    x = np.asarray(x, dtype=np.float32)
    if x.shape[-1] != TEMPORAL_SIZE:
        raise ValueError("Se esperan 396 características temporales.")
    # Seis filas de 65 valores ocupan las primeras 390 entradas. El final contiene seis
    # indicadores de disponibilidad.
    rows = x[..., :390].reshape(x.shape[:-1]+(6,65))
    # Al restar filas contiguas quedan cinco intervalos. Cada uno aporta cambios de forma y de
    # posición.
    delta = np.diff(rows, axis=-2)
    # Las dos últimas columnas de cada fila representan la trayectoria de la muñeca.
    wrist = rows[..., :, 63:65]
    velocity = delta[..., :, 63:65]
    pose = rows[..., :, :63]
    extra = [
        delta.reshape(x.shape[:-1]+(325,)),
        np.diff(velocity, axis=-2).reshape(x.shape[:-1]+(8,)),
        np.ptp(wrist, axis=-2),
        np.abs(velocity).sum(axis=-2),
        wrist[..., -1,:]-wrist[..., 0,:],
        np.ptp(pose, axis=-2),
    ]
    return np.concatenate((x,*extra),axis=-1).astype(np.float32)


# Selecciona la representación que espera el candidato entrenado.
def transform_temporal(x, kind):
    if kind == "raw":
        return np.asarray(x,dtype=np.float32)
    if kind == "motion":
        return motion_features(x)
    raise ValueError("Transformación temporal desconocida.")


# Proyecta los rasgos con los parámetros de Fourier del modelo para permitir una frontera no
# lineal.
def rff_design(z, projection, phase):
    """Capa no lineal compacta de Fourier aleatoria + parte lineal."""
    z = np.asarray(z, dtype=np.float32)
    nonlinear = np.sqrt(2.) * np.cos(z @ projection + phase)
    return np.concatenate((z,nonlinear),axis=-1).astype(np.float32)


# Remuestrea el gesto en el tiempo para simular variaciones de velocidad.
def temporal_warp(x, positions):
    """Cambia el ritmo relativo, sin invertir ni recortar el gesto."""
    v=np.asarray(x,dtype=np.float32)
    times=np.asarray(positions,dtype=float)
    if v.shape != (TEMPORAL_SIZE,) or times.shape!=(6,) or times[0]!=0 or times[-1]!=5 or not (np.diff(times)>0).all():
        raise ValueError("Secuencia o tiempos no válidos.")
    if not (v[390:] >= .5).all():
        return None  # no inventar detecciones ausentes
    rows=v[:390].reshape(6,65)
    new=np.column_stack([np.interp(times,np.arange(6),rows[:,j]) for j in range(65)])
    return np.concatenate((new.ravel(),v[390:])).astype(np.float32)


# Estima el movimiento entre fotogramas consecutivos del vector temporal.
def motion_steps(vector):
    """Evidencia geométrica aproximada en unidades de tamaño de palma."""
    x=np.asarray(vector)
    if x.shape!=(TEMPORAL_SIZE,) or not np.isfinite(x).all():
        return np.zeros(5)
    rows=x[:390].reshape(6,65)
    valid=x[390:]>.5
    valid_pairs=valid[1:] & valid[:-1]
    delta=np.diff(rows,axis=0)
    wrist=np.linalg.norm(delta[:,63:65],axis=1)
    posture=np.sqrt(np.mean(delta[:,:63]**2,axis=1))*2.5
    return np.where(valid_pairs,np.maximum(wrist,posture),0.)


# Separa el movimiento acumulado del último paso para distinguir trayectoria de reposo.
def motion_evidence(vector):
    step=motion_steps(vector)
    return float(step.sum()),float(step[-1])


# Conserva la letra dinámica al terminar el gesto y bloquea las poses intermedias.
class TemporalStabilizer:
    """FSM de visualización: confirma, retiene la seña y rearma con otro movimiento."""
    # Configura votos mínimos, umbrales de movimiento, pausa y tolerancia a pérdidas.
    def __init__(self, confirmations=2, motion_threshold=.18, step_threshold=.10, quiet_samples=2, lost_seconds=.65):
        self.confirmations=confirmations
        self.motion_threshold=motion_threshold
        self.step_threshold=step_threshold
        self.quiet_samples=quiet_samples
        self.lost_seconds=lost_seconds
        self.reset()

    # Vacía historial, votos, mano y bloqueo de la letra previa.
    def reset(self):
        self.label=None
        self.candidate=None
        self.votes=0
        self.quiet=0
        self.latched=False
        self.armed=False
        self.last_seen=None
        self.hand=None

    # Tolera ausencias cortas y olvida la letra al superar el tiempo permitido.
    def missing(self,now):
        if self.last_seen is not None and now-self.last_seen>=self.lost_seconds:
            self.reset()
        return self.label

    # Descarta dinámicas sin recorrido y estáticas en movimiento. Tras confirmar una dinámica
    # espera reposo y nuevo movimiento.
    def update(self,prediction,vectors,now):
        if vectors is None or prediction is None:
            return self.missing(now)
        if self.hand is not None and self.hand!=vectors.hand:
            self.reset()
        self.hand=vectors.hand
        self.last_seen=now
        energy,step=motion_evidence(vectors.temporal)
        moving=step>=self.step_threshold
        if moving:
            if self.latched and self.armed:
                # Nueva acción tras reposo; elimina los votos del gesto anterior.
                self.label=self.candidate=None
                self.votes=0
                self.latched=self.armed=False
            self.quiet=0
        else:
            self.quiet+=1
            if self.latched and self.quiet>=self.quiet_samples:
                self.armed=True
        if self.latched:
            return self.label
        label=prediction.label
        if label in DYNAMIC and energy<self.motion_threshold:
            self.candidate=None
            self.votes=0
            return self.label
        if label not in DYNAMIC and moving:
            # Una postura intermedia no debe convertirse en letra al mover la mano.
            self.candidate=None
            self.votes=0
            return self.label
        if label==self.candidate:
            self.votes+=1
        else:
            self.candidate=label
            self.votes=1
        if self.votes>=self.confirmations:
            self.label=label
            if label in DYNAMIC:
                self.latched=True
                self.armed=self.quiet>=self.quiet_samples
                self.quiet=0
        return self.label
