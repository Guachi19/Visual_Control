# Documentación original de runtime.py.
"""Una cámara local. Las acciones lentas se despachan fuera del hilo de visión."""
# Importa Path desde pathlib.
from pathlib import Path
# Carga threading para usarlo en este ámbito.
import threading
# Carga time para usarlo en este ámbito.
import time
# Importa Engine desde application.controls.
from application.controls import Engine
# Importa LockGestures, desktop_available desde application.desktop.lock_session.
from application.desktop.lock_session import LockGestures, desktop_available
# Importa MouseFeedback, camera_preview desde application.mouse_diagnostics.
from application.mouse_diagnostics import MouseFeedback, camera_preview
# Importa frame_samples desde application.live_gestures.
from application.live_gestures import frame_samples
# Importa MODELS_DIR desde core.paths.
from core.paths import MODELS_DIR

# Runtime — Administra una sola fuente de vídeo y comparte instantáneas del motor con la sesión.
# Métodos definidos aquí → __init__, blank, configure, set_keyboard_open, toggle_media, snapshot, start, stop,
# _run.
class Runtime:
    # Runtime.__init__ — Separa el estado protegido por bloqueo de las funciones que despachan eventos.
    # Parámetro command_callback por defecto lambda *_: None → se acepta para mantener la firma de la llamada.
    # Parámetro cad_callback por defecto lambda *_: None → se acepta para mantener la firma de la llamada.
    # Parámetro models por defecto MODELS_DIR → directorio de modelos para inferencia.
    # Parámetro emit por defecto None → función que envía órdenes al resto de la aplicación.
    # Puede modificar self.mode, self.reset, self.settings, self.models, self.lock, self.stop_event,
    # self.phone, self.thread, self.lock_gestures, self.pending_drag, self.engine, self.emit, self.status,
    # self.feedback.
    # Llamadas directas según la ruta que se tome → DEFAULTS.copy, Path, threading.RLock, threading.Event,
    # LockGestures, Engine, self.blank, MouseFeedback.
    # Al terminar normalmente devuelve None.
    def __init__(self,command_callback=lambda *_:None,cad_callback=lambda *_:None,
                 # Asigna a «models» el resultado de «MODELS_DIR,emit=None):».
                 models=MODELS_DIR,emit=None):
        # Importa DEFAULTS desde app.preferences.
        from app.preferences import DEFAULTS
        # Asigna «'mouse'» a «self.mode».
        self.mode='mouse'
        # Asigna «True» a «self.reset».
        self.reset=True
        # Obtiene una copia de los datos mediante «DEFAULTS.copy». Asigna el resultado a «self.settings».
        self.settings=DEFAULTS.copy()
        # Llama a «Path» con «models». Asigna el resultado a «self.models».
        self.models=Path(models)
        # Llama a «threading.RLock» sin pasar argumentos. Asigna el resultado a «self.lock».
        self.lock=threading.RLock()
        # Llama a «threading.Event» sin pasar argumentos. Asigna el resultado a «self.stop_event».
        self.stop_event=threading.Event()
        # Deja «self.phone» sin un valor activo (None).
        self.phone=None
        # Deja «self.thread» sin un valor activo (None).
        self.thread=None
        # Llama a «LockGestures» sin pasar argumentos. Asigna el resultado a «self.lock_gestures».
        self.lock_gestures=LockGestures()
        # Deja «self.pending_drag» sin un valor activo (None).
        self.pending_drag=None
        # Llama a «Engine» con «models ← self.models / 'lsc70'». Asigna el resultado a «self.engine».
        self.engine=Engine(self.models/'lsc70')
        # Evalúa de izquierda a derecha «emit or (lambda event: None)» hasta el primer valor verdadero. Asigna
        # el resultado a «self.emit».
        self.emit=emit or (lambda event:None)
        # Llama a «self.blank» sin pasar argumentos. Asigna el resultado a «self.status».
        self.status=self.blank()
        # Llama a «MouseFeedback» sin pasar argumentos. Asigna el resultado a «self.feedback».
        self.feedback=MouseFeedback()

    # Aplica «@staticmethod» a la declaración siguiente.
    @staticmethod
    # Runtime.blank — Crea la respuesta mínima que la interfaz puede mostrar sin una imagen válida.
    # Parámetro camera por defecto 'off' → estado o fuente de la cámara.
    # Parámetro detail por defecto '' → mensaje para el panel.
    # Llamadas directas según la ruta que se tome → dict.
    # Retornos explícitos → dict(camera=camera, detail=detail, letter=None, static=None, hands=0, fps=0).
    def blank(camera='off',detail=''):
        # Crea un diccionario con «camera=camera, detail=detail, letter=None, static=None, hands=0, fps=0» y
        # devuelve el resultado.
        return dict(camera=camera,detail=detail,letter=None,static=None,hands=0,fps=0)

    # Runtime.configure — Compara opciones para decidir si se reinicia el gesto. Mostrar el monitor no debe
    # cortar el arrastre.
    # Parámetro mode → modo de trabajo.
    # Parámetro settings → copia de las preferencias que usará el hilo de cámara.
    # Puede modificar self.feedback, self.reset, self.lock_gestures, self.mode, self.settings.
    # Llamadas directas según la ruta que se tome → new.get, self.status.pop, any, self.settings.get,
    # new.items, MouseFeedback, self.status.update, self.engine.media.reset_navigation,
    # self.engine.media.pinch.clear, LockGestures, self.engine.keys.clear.
    # Al terminar normalmente devuelve None.
    def configure(self,mode,settings):
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Agrupa 2 entradas en un diccionario. Asigna el resultado a «new».
            new={**self.settings,**settings}
            # Abrir o cerrar la imagen no debe reiniciar un arrastre ni el modelo LSC.
            # Entra en esta rama si se cumple «not new.get('preview')».
            if not new.get('preview'):
                # Llama a «self.status.pop» con «'preview', None».
                self.status.pop('preview',None)
            # Entra en esta rama si se cumple «self.mode != mode or any((v != self.settings.get(k) for k, v in
            # new.items() if k not in…».
            if self.mode!=mode or any(v!=self.settings.get(k) for k,v in new.items() if k not in ('preview','hidden')):
                # Entra en esta rama si se cumple «self.mode != mode or new.get('testing') !=
                # self.settings.get('testing') or new['swap_ha…».
                if self.mode!=mode or new.get('testing')!=self.settings.get('testing') or new['swap_hands']!=self.settings['swap_hands']:
                    # Llama a «MouseFeedback» sin pasar argumentos. Asigna el resultado a «self.feedback».
                    self.feedback=MouseFeedback()
                    # Llama a «self.status.pop» con «'clicks', None».
                    self.status.pop('clicks',None)
                # Llama a «self.status.pop» con «'preview', None».
                self.status.pop('preview',None)
                # Asigna «True» a «self.reset».
                self.reset=True
                # Actualiza los campos de «self.status» con «letter=None, static=None, ctrl=False, side=None».
                # Llamadas de esta línea → self.status.update(letter=None, static=None, ctrl=False,
                # side=None).
                self.status.update(letter=None,static=None,ctrl=False,side=None)
            # Entra en esta rama si se cumple «new.get('hidden') != self.settings.get('hidden')».
            if new.get('hidden')!=self.settings.get('hidden'):
                # Llama a «self.engine.media.reset_navigation» sin pasar argumentos.
                self.engine.media.reset_navigation()
                # Entra en esta rama si se cumple «not self.engine.media.pinch.latched».
                if not self.engine.media.pinch.latched:
                    # Llama a «self.engine.media.pinch.clear» sin pasar argumentos.
                    self.engine.media.pinch.clear()
            # Entra en esta rama si se cumple «new.get('desktop', 'desktop') != self.settings.get('desktop',
            # 'desktop')».
            if new.get('desktop','desktop')!=self.settings.get('desktop','desktop'):
                # Llama a «LockGestures» sin pasar argumentos. Asigna el resultado a «self.lock_gestures».
                self.lock_gestures=LockGestures()
                # Llama a «self.engine.keys.clear» sin pasar argumentos.
                self.engine.keys.clear()
                # Asigna «False» a «self.engine.was_control».
                self.engine.was_control=False
                # Llama a «self.status.pop» con «'preview', None».
                self.status.pop('preview',None)
                # Actualiza los campos de «self.status» con «ctrl=False, action=None, letter=None, detail=''».
                # Llamadas de esta línea → self.status.update(ctrl=False, action=None, letter=None,
                # detail='').
                self.status.update(ctrl=False,action=None,letter=None,detail='')
            # Usa «(mode, new)». Asigna el resultado a «(self.mode, self.settings)».
            self.mode,self.settings=mode,new

    # Runtime.set_keyboard_open — Comunica al motor si la ventana de teclas está desplegada.
    # Parámetro opened → indica si la ventana está abierta.
    # Al terminar normalmente devuelve None.
    def set_keyboard_open(self,opened):
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Asigna a «self.settings['keyboard_open']» la referencia actual de «opened».
            self.settings['keyboard_open']=opened

    # Runtime.toggle_media — Solicita la selección multimedia que atenderá el hilo de captura.
    # Parámetro sub por defecto None → submodo multimedia elegido.
    # Llamadas directas según la ruta que se tome → m.select, self.status.update.
    # Al terminar normalmente devuelve None.
    def toggle_media(self,sub=None):
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Asigna a «m» la referencia actual de «self.engine.media».
            m=self.engine.media
            # Llama a «m.select» con «sub».
            m.select(sub)
            # Actualiza los campos de «self.status» con «side=None, sub=m.sub, nav=None». Llamadas de esta
            # línea → self.status.update(side=None, sub=m.sub, nav=None).
            self.status.update(side=None,sub=m.sub,nav=None)

    # Runtime.snapshot — Copia el estado mientras tiene el bloqueo para que la interfaz vea un mismo
    # fotograma.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → dict, state.update.
    # Retornos explícitos → state.
    def snapshot(self):
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Crea un diccionario con «self.status, sub=self.engine.media.sub». Asigna el resultado a «state».
            state=dict(self.status,sub=self.engine.media.sub)
            # Entra en esta rama si se cumple «self.phone and state['camera'] == 'starting'».
            if self.phone and state['camera']=='starting':
                # Actualiza los campos de «state» con «pair=self.phone.stage, code=self.phone.code». Llamadas
                # de esta línea → state.update(pair=self.phone.stage, code=self.phone.code).
                state.update(pair=self.phone.stage, code=self.phone.code)
            # Entrega «state» al código que llamó a la función.
            return state

    # Runtime.start — Inicia el procesamiento en segundo plano y evita abrir dos veces la fuente.
    # Parámetro source por defecto None → canal de entrada de la cámara.
    # Puede modificar self.phone, self.feedback, self.status, self.reset, self.thread.
    # Llamadas directas según la ruta que se tome → self.thread.is_alive, self.stop_event.clear, Phone,
    # MouseFeedback, self.blank, threading.Thread, self.thread.start.
    # Retornos explícitos → False o True.
    def start(self,source=None):
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Entra en esta rama si se cumple «self.thread and self.thread.is_alive()». Entrega «False» al
            # código que llamó a la función.
            if self.thread and self.thread.is_alive():return False
            # Llama a «self.stop_event.clear» sin pasar argumentos.
            self.stop_event.clear()
            # Deja «self.phone» sin un valor activo (None).
            self.phone=None
            # Entra en esta rama si se cumple «source».
            if source:
                # Importa Phone desde application.phone.
                from application.phone import Phone
                # Llama a «Phone» con «source, stop ← self.stop_event». Asigna el resultado a «self.phone».
                self.phone=Phone(source,self.stop_event)
            # Llama a «MouseFeedback» sin pasar argumentos. Asigna el resultado a «self.feedback».
            self.feedback=MouseFeedback()
            # Llama a «self.blank» con «camera ← 'starting', detail ← 'Conectando cámara…'». Asigna el
            # resultado a «self.status».
            self.status=self.blank('starting','Conectando cámara…')
            # Asigna «True» a «self.reset».
            self.reset=True
            # Prepara un hilo para ejecutar el trabajo por separado mediante «threading.Thread» con
            # «target=self._run, daemon=True». Asigna el resultado a «self.thread».
            self.thread=threading.Thread(target=self._run,daemon=True)
            # Llama a «self.thread.start» sin pasar argumentos.
            self.thread.start()
            # Entrega «True» al código que llamó a la función.
            return True

    # Runtime.stop — Pide al bucle que termine y permite esperar la liberación de la cámara.
    # Parámetro wait por defecto False → indica si se espera la terminación del hilo.
    # Puede modificar self.status.
    # Llamadas directas según la ruta que se tome → self.stop_event.set, self.thread.is_alive, self.blank,
    # self.thread.join.
    # Al terminar normalmente devuelve None.
    def stop(self,wait=False):
        # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.lock:
            # Llama a «self.stop_event.set» sin pasar argumentos.
            self.stop_event.set()
            # Entra en esta rama si se cumple «self.thread and self.thread.is_alive()». Llama a «self.blank»
            # con «camera ← 'stopping'». Asigna el resultado a «self.status».
            if self.thread and self.thread.is_alive():self.status=self.blank('stopping')
        # Entra en esta rama si se cumple «wait and self.thread». Une los fragmentos de «3» con el separador
        # «self.thread». Llamadas de esta línea → self.thread.join(3).
        if wait and self.thread:self.thread.join(3)

    # Runtime._run — Abre webcam o móvil, refleja y convierte el color, detecta manos con tiempos crecientes,
    # ejecuta las órdenes permitidas y cierra recursos al salir.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.pending_drag, self.reset, self.status.
    # Llamadas directas según la ruta que se tome → WindowsActions, desktop_available,
    # self.pending_drag.release, vision.HandLandmarkerOptions, python.BaseOptions, (self.models /
    # 'hand_landmarker.task').read_bytes, vision.HandLandmarker.create_from_options, self.status.update,
    # cam.connect, cv2.VideoCapture, cam.isOpened, RuntimeError, cam.set, time.monotonic,
    # self.stop_event.is_set, cam.read, cv2.flip, cv2.cvtColor, max, time.monotonic_ns,
    # detector.detect_for_video, mp.Image, frame_samples, self.settings.get, self.lock_gestures.step,
    # self.emit, dict, list, sample[2].tolist, int, sample[3].sum, round, actions.release, self.engine.reset,
    # self.engine.step, self.feedback.route, status.get, any, abs, zip, camera_preview, foreground, indicator,
    # response.update, self.status.get, cam.reply, min, self.stop_event.wait, str, release, self.blank.
    # Al terminar normalmente devuelve None.
    def _run(self):
        # Deja «cam» y «detector» y «actions» sin un valor activo (None).
        cam=detector=actions=None
        # Asigna «''» a «error».
        error=''
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Carga cv2 para usarlo en este ámbito.
            import cv2
            # Carga mediapipe como mp para usarlo en este ámbito.
            import mediapipe as mp
            # Importa python desde mediapipe.tasks.
            from mediapipe.tasks import python
            # Importa vision desde mediapipe.tasks.python.
            from mediapipe.tasks.python import vision
            # Importa WindowsActions desde application.desktop.windows_actions.
            from application.desktop.windows_actions import WindowsActions
            # Llama a «WindowsActions» sin pasar argumentos. Asigna el resultado a «actions».
            actions=WindowsActions()
            # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
            with self.lock:
                # Entra en esta rama si se cumple «self.pending_drag and desktop_available()».
                if self.pending_drag and desktop_available():
                    # Llama a «self.pending_drag.release» sin pasar argumentos.
                    self.pending_drag.release()
                    # Deja «self.pending_drag» sin un valor activo (None).
                    self.pending_drag=None
            # Llama a «vision.HandLandmarkerOptions» con
            # «base_options=python.BaseOptions(model_asset_buffer=(self…,
            # running_mode=vision.RunningMode.VIDEO, num_hands=2». Asigna el resultado a «opts».
            opts=vision.HandLandmarkerOptions(base_options=python.BaseOptions(
                # Pasa el argumento model_asset_buffer = «(self.models / 'hand_landmarker.task').read_bytes()»
                # a «python.BaseOptions».
                model_asset_buffer=(self.models/'hand_landmarker.task').read_bytes()),
                # Pasa el argumento num_hands = «2» a «vision.HandLandmarkerOptions».
                running_mode=vision.RunningMode.VIDEO,num_hands=2)
            # Llama a «vision.HandLandmarker.create_from_options» con «opts». Asigna el resultado a
            # «detector».
            detector=vision.HandLandmarker.create_from_options(opts)
            # Entra en esta rama si se cumple «self.phone».
            if self.phone:
                # Asigna a «cam» la referencia actual de «self.phone».
                cam=self.phone
                # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
                with self.lock:
                    # Actualiza los campos de «self.status» con «detail='Esperando al celular…'». Llamadas de
                    # esta línea → self.status.update(detail='Esperando al celular…').
                    self.status.update(detail='Esperando al celular…')
                # Llama a «cam.connect» sin pasar argumentos.
                cam.connect()
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Abre la fuente de vídeo indicada mediante «cv2.VideoCapture» con «0». Asigna el resultado a
                # «cam».
                cam=cv2.VideoCapture(0)
                # Entra en esta rama si se cumple «not cam.isOpened()». Interrumpe el flujo y comunica
                # «RuntimeError('Cámara no disponible')».
                if not cam.isOpened():raise RuntimeError('Cámara no disponible')
                # Llama a «cam.set» con «cv2.CAP_PROP_FRAME_WIDTH, 640».
                cam.set(cv2.CAP_PROP_FRAME_WIDTH,640)
                # Llama a «cam.set» con «cv2.CAP_PROP_FRAME_HEIGHT, 480».
                cam.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
                # Llama a «cam.set» con «cv2.CAP_PROP_BUFFERSIZE, 1».
                cam.set(cv2.CAP_PROP_BUFFERSIZE,1)
            # Asigna «0» a «rate» y «fps» y «preview_due».
            rate=fps=preview_due=0
            # Asigna «0» a «title_due».
            title_due=0
            # Asigna «''» a «title».
            title=""
            # Deja «pressed_at» sin un valor activo (None).
            pressed_at=None
            # Un reloj monotónico permite medir intervalos aunque cambie la hora del sistema.
            prev=time.monotonic()
            # Usa «-1». Asigna el resultado a «ts».
            ts=-1
            # Repite captura, detección y despacho hasta que otro hilo pida detener el motor.
            while not self.stop_event.is_set():
                # Guarda el inicio de la vuelta para calcular cuánto tiempo queda antes del siguiente
                # fotograma.
                tick=time.monotonic()
                # Lee el límite de FPS actual para poder aplicar cambios sin reiniciar la cámara.
                target=self.settings['fps']
                # Solo reconfigura la fuente cuando se modifica la frecuencia solicitada.
                if rate!=target:
                    # Asigna a «rate» la referencia actual de «target».
                    rate=target
                    # Envía la frecuencia solicitada a la cámara local. El teléfono gestiona su propia
                    # captura.
                    if not self.phone:cam.set(cv2.CAP_PROP_FPS,rate)
                # cam.read entrega un indicador de éxito y la imagen, tanto para la webcam como para el
                # teléfono.
                ok,frame=cam.read()
                # Entra en esta rama si se cumple «not ok». Interrumpe el flujo y comunica «RuntimeError('No
                # se pudo leer la cámara.')».
                if not ok:raise RuntimeError('No se pudo leer la cámara.')
                # Refleja horizontalmente la imagen con cv2.flip para que el movimiento del puntero se sienta
                # como un espejo.
                frame=cv2.flip(frame,1)
                # OpenCV lee en BGR y MediaPipe recibe RGB. cvtColor invierte el orden de los canales de
                # color.
                rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                # Convierte el tiempo monotónico a milisegundos y exige un valor mayor que el anterior aunque
                # dos imágenes lleguen en el mismo milisegundo.
                ts=max(ts+1,time.monotonic_ns()//1_000_000)
                # Envuelve la matriz RGB en mp.Image y llama al detector de vídeo con la marca temporal para
                # que pueda seguir las manos entre imágenes.
                result=detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb),ts)
                # Lee segundos en un reloj que solo avanza mediante «time.monotonic». Asigna el resultado a
                # «now».
                now=time.monotonic()
                # Conserva el 88 % de la estimación anterior y suma el 12 % de la lectura instantánea. El
                # mínimo de un milisegundo impide dividir entre cero.
                fps=.88*fps+.12/max(.001,now-prev)
                # Asigna a «prev» la referencia actual de «now».
                prev=now
                # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error.
                with self.lock:
                    # Entra en esta rama si se cumple «self.stop_event.is_set()». Abandona el bucle más
                    # cercano.
                    if self.stop_event.is_set():break
                    # Lee de «self.settings» la selección «'swap_hands'». Asigna el resultado a «swap».
                    swap=self.settings['swap_hands']
                    # Llama a «frame_samples» con «results ← result, width ← rgb.shape[1], height ←
                    # rgb.shape[0], swap». Asigna el resultado a «sample».
                    sample=frame_samples(result,rgb.shape[1],rgb.shape[0],swap)
                    # Lee la clave «'desktop'» de «self.settings». Si falta, usa «'desktop'». Asigna el
                    # resultado a «access». Llamadas de esta línea → self.settings.get('desktop', 'desktop').
                    access=self.settings.get('desktop','desktop')
                    # Evalúa de izquierda a derecha «access != 'desktop' or not desktop_available()» hasta el
                    # primer valor verdadero. Asigna el resultado a «protected».
                    protected=access!='desktop' or not desktop_available()
                    # Entra en esta rama si se cumple «protected».
                    if protected:
                        # No enviar entradas, imágenes, letras ni atajos al escritorio protegido.
                        # Asigna «True» a «self.reset».
                        self.reset=True
                        # Evalúa de izquierda a derecha «access == 'locked' and
                        # self.settings.get('lock_active', False)» hasta el primer valor falso. Asigna el
                        # resultado a «active».
                        active=access=='locked' and self.settings.get('lock_active',False)
                        # Entra en esta rama si se cumple «active».
                        if active:
                            # Recorre «self.lock_gestures.step(sample, now, self.settings)» y asigna cada
                            # elemento a «event».
                            for event in self.lock_gestures.step(sample,now,self.settings):
                                # Llama a «self.emit» con «(*event, self.settings['epoch'])».
                                self.emit((*event,self.settings['epoch']))
                        # Crea un diccionario con «camera='on', screen=list(actions.screen),
                        # size=sample[2].tolist(), hands=int(sample[3].sum()), fps=round(fps, 1), cursor=None,
                        # action=self.lock_gestures.last if active else '', de…». Asigna el resultado a
                        # «self.status».
                        self.status=dict(camera='on',screen=list(actions.screen),size=sample[2].tolist(),
                                         # Pasa el argumento cursor = «None» a «dict». Llamadas de esta línea
                                         # → sample[3].sum().
                                         hands=int(sample[3].sum()),fps=round(fps,1),cursor=None,
                                         # Pasa el argumento action = «self.lock_gestures.last if active else
                                         # ''» a «dict».
                                         action=self.lock_gestures.last if active else '',
                                         # Pasa el argumento detail = «'Windows bloqueado · Multimedia' if
                                         # active else 'Control suspendi…» a «dict».
                                         detail='Windows bloqueado · Multimedia' if active else 'Control suspendido')
                    # Sigue esta alternativa si no se tomó la rama anterior.
                    else:
                        # Entra en esta rama si se cumple «self.reset».
                        if self.reset:
                            # Solo WindowsActions sabe si quedó un arrastre real pendiente.
                            # Un arrastre simulado nunca debe generar un 'up' en Windows.
                            # Llama a «actions.release» sin pasar argumentos.
                            actions.release()
                            # Deja «pressed_at» sin un valor activo (None).
                            pressed_at=None
                            # Llama a «self.engine.reset» con «self.mode».
                            self.engine.reset(self.mode)
                            # Asigna «False» a «self.reset».
                            self.reset=False
                        # Llama a «self.engine.step» con «sample, now, actions.screen, self.settings,
                        # self.mode». Asigna el resultado a «(status, events)».
                        status,events=self.engine.step(sample,now,actions.screen,self.settings,self.mode)
                        # Lee la clave «'testing'» de «self.settings». Si falta, usa «False». Asigna el
                        # resultado a «testing». Llamadas de esta línea → self.settings.get('testing', False).
                        testing=self.settings.get('testing',False)
                        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                        try:
                            # Llama a «self.feedback.route» con «events, actions, self.emit, testing». Asigna
                            # el resultado a «counts».
                            counts=self.feedback.route(events,actions,self.emit,testing)
                        # Atiende «OSError» en esta rama.
                        except OSError:
                            # Entra en esta rama si se cumple «desktop_available()». Vuelve a propagar el
                            # error recibido.
                            if desktop_available():raise
                            # Asigna «True» a «self.reset».
                            self.reset=True
                            # Omite el resto de esta vuelta y pasa a la siguiente.
                            continue
                        # El teclado flotante solo debe seguir clics izquierdos, no arrastres.
                        # Entra en esta rama si se cumple «self.settings.get('hidden') and self.mode in
                        # ('keyboard', 'multimedia', 'mouse', 'home'…».
                        if self.settings.get('hidden') and self.mode in ('keyboard','multimedia','mouse','home') and not testing:
                            # Lee la clave «'cursor'» de «status». Si falta, obtiene None. Asigna el resultado
                            # a «cursor». Llamadas de esta línea → status.get('cursor').
                            cursor=status.get('cursor')
                            # Entra en esta rama si se cumple «('down',) in events». Asigna a «pressed_at» la
                            # referencia actual de «cursor».
                            if ('down',) in events:pressed_at=cursor
                            # Se convierte la diferencia normalizada a píxeles. Si se superan seis en algún
                            # eje, el teclado deja de tratar el movimiento como clic.
                            if pressed_at and (not cursor or any(abs(u-v)*n>6 for u,v,n in zip(pressed_at,cursor,actions.screen))):
                                # Deja «pressed_at» sin un valor activo (None).
                                pressed_at=None
                            # Entra en esta rama si se cumple «('click', 'left') in events or (('up',) in
                            # events and pressed_at)».
                            if ('click','left') in events or (('up',) in events and pressed_at):
                                # Llama a «self.emit» con «('keyboard_click', cursor, actions.screen)».
                                self.emit(('keyboard_click',cursor,actions.screen))
                            # Entra en esta rama si se cumple «('up',) in events». Deja «pressed_at» sin un
                            # valor activo (None).
                            if ('up',) in events:pressed_at=None
                        # Deja «pressed_at» sin un valor activo (None).
                        else:pressed_at=None
                        # Entra en esta rama si se cumple «self.mode in ('mouse', 'home', 'keyboard',
                        # 'multimedia', 'lsc')».
                        if self.mode in ('mouse','home','keyboard','multimedia','lsc'):
                            # Asigna a «status['clicks']» la referencia actual de «counts».
                            status['clicks']=counts
                            # Asigna a «status['action']» la referencia actual de «self.feedback.action».
                            status['action']=self.feedback.action
                        # La vista previa se comprime como máximo unas diez veces por segundo y reutiliza la
                        # imagen entre refrescos.
                        if self.settings.get('preview'):
                            # Entra en esta rama si se cumple «now >= preview_due or 'preview' not in
                            # self.status».
                            if now>=preview_due or 'preview' not in self.status:
                                # Llama a «camera_preview» con «cv ← cv2, frame, sample, swap». Asigna el
                                # resultado a «status['preview']».
                                status['preview']=camera_preview(cv2,frame,sample,swap)
                                # Combina «now» y «0.1». Asigna el resultado a «preview_due».
                                preview_due=now+.1
                            # Sigue esta alternativa si no se tomó la rama anterior.
                            else:
                                # Lee de «self.status» la selección «'preview'». Asigna el resultado a
                                # «status['preview']».
                                status['preview']=self.status['preview']
                        # Crea un diccionario con «status, camera='on', hands=int(sample[3].sum()),
                        # fps=round(fps, 1)». Asigna el resultado a «self.status».
                        self.status=dict(status,camera='on',hands=int(sample[3].sum()),fps=round(fps,1))
                    # Entra en esta rama si se cumple «self.phone».
                    if self.phone:
                        # Importa indicator desde application.phone.
                        from application.phone import indicator
                        # Entra en esta rama si se cumple «protected».
                        if protected:
                            # Asigna «''» a «title».
                            title=''
                            # Asigna «0» a «title_due».
                            title_due=0
                        # Si las ramas anteriores fallaron, comprueba «now >= title_due».
                        elif now>=title_due:
                            # Importa foreground desde application.desktop.system_io.
                            from application.desktop.system_io import foreground
                            # Lee de «foreground()» la selección «1». Asigna el resultado a «title».
                            title=foreground()[1]
                            # Combina «now» y «0.25». Asigna el resultado a «title_due».
                            title_due=now+.25
                        # Llama a «indicator» con «status ← self.status, mode ← self.mode, cfg ←
                        # self.settings, sample». Asigna el resultado a «response».
                        response=indicator(self.status,self.mode,self.settings,sample)
                        # Actualiza los campos de «response» con «window=title, protected=protected,
                        # side=self.status.get('side')». Llamadas de esta línea →
                        # response.update(window=title, protected=protected, side=self.status.get('side')).
                        response.update(window=title, protected=protected, side=self.status.get('side'))
                # Entra en esta rama si se cumple «self.phone». Llama a «cam.reply» con «response».
                if self.phone:cam.reply(response)
                # Elige «min(20, rate)» si se cumple «access != 'desktop'» y en otro caso usa «rate». Asigna
                # el resultado a «limit».
                limit=min(20,rate) if access!='desktop' else rate
                # Llama a «self.stop_event.wait» con «max(0, 1 / limit - (time.monotonic() - tick))».
                self.stop_event.wait(max(0,1/limit-(time.monotonic()-tick)))
        # Atiende «Exception» en esta rama. Elige «''» si se cumple «self.stop_event.is_set()» y en otro caso
        # usa «str(exc) or 'No se pudo verificar la conexión.'». Asigna el resultado a «error».
        except Exception as exc:error='' if self.stop_event.is_set() else str(exc) or 'No se pudo verificar la conexión.'
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Entra en esta rama si se cumple «actions and actions.drag».
            if actions and actions.drag:
                # Esperar al escritorio normal para soltar un arrastre interrumpido.
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Entra en esta rama si se cumple «desktop_available()». Llama a «actions.release» sin
                    # pasar argumentos.
                    if desktop_available():actions.release()
                # Atiende «OSError» en esta rama. Deja esta rama sin acciones adicionales.
                except OSError:pass
                # Entra en esta rama si se cumple «actions.drag». Asigna a «self.pending_drag» la referencia
                # actual de «actions».
                if actions.drag:self.pending_drag=actions
            # Recorre «(lambda: cam and cam.release(), lambda: detector and detector.close())» y asigna cada
            # elemento a «release».
            for release in (lambda:cam and cam.release(),
                            # Continúa la expresión de Runtime._run con «lambda:detector and
                            # detector.close()):».
                            lambda:detector and detector.close()):
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes. Llama a «release» sin
                # pasar argumentos.
                try:release()
                # Atiende «Exception» en esta rama. Deja esta rama sin acciones adicionales.
                except Exception:pass
            # Usa «self.lock» durante el bloque y ejecuta su salida incluso si hay un error. Llama a
            # «self.blank» con «camera ← 'error' if error else 'off', detail ← error». Asigna el resultado a
            # «self.status».
            with self.lock:self.status=self.blank('error' if error else 'off',error)
