"""Una cámara local. Las acciones lentas se despachan fuera del hilo de visión."""
from pathlib import Path
import threading
import time
from application.controls import Engine
from application.desktop.lock_session import LockGestures, desktop_available
from application.mouse_diagnostics import MouseFeedback, camera_preview
from application.live_gestures import frame_samples
from core.paths import MODELS_DIR

# Administra una sola fuente de vídeo y comparte instantáneas del motor con la sesión.
class Runtime:
    # Separa el estado protegido por bloqueo de las funciones que despachan eventos.
    def __init__(self,command_callback=lambda *_:None,cad_callback=lambda *_:None,
                 models=MODELS_DIR,emit=None):
        from app.preferences import DEFAULTS
        self.mode='mouse'
        self.reset=True
        self.settings=DEFAULTS.copy()
        self.models=Path(models)
        self.lock=threading.RLock()
        self.stop_event=threading.Event()
        self.phone=None
        self.thread=None
        self.lock_gestures=LockGestures()
        self.pending_drag=None
        self.engine=Engine(self.models/'lsc70')
        self.emit=emit or (lambda event:None)
        self.status=self.blank()
        self.feedback=MouseFeedback()

    @staticmethod
    # Crea la respuesta mínima que la interfaz puede mostrar sin una imagen válida.
    def blank(camera='off',detail=''):
        return dict(camera=camera,detail=detail,letter=None,static=None,hands=0,fps=0)

    # Compara opciones para decidir si se reinicia el gesto. Mostrar el monitor no debe cortar
    # el arrastre.
    def configure(self,mode,settings):
        with self.lock:
            new={**self.settings,**settings}
            # Abrir o cerrar la imagen no debe reiniciar un arrastre ni el modelo LSC.
            if not new.get('preview'):
                self.status.pop('preview',None)
            if self.mode!=mode or any(v!=self.settings.get(k) for k,v in new.items() if k not in ('preview','hidden')):
                if self.mode!=mode or new.get('testing')!=self.settings.get('testing') or new['swap_hands']!=self.settings['swap_hands']:
                    self.feedback=MouseFeedback()
                    self.status.pop('clicks',None)
                self.status.pop('preview',None)
                self.reset=True
                self.status.update(letter=None,static=None,ctrl=False,side=None)
            if new.get('hidden')!=self.settings.get('hidden'):
                self.engine.media.reset_navigation()
                if not self.engine.media.pinch.latched:
                    self.engine.media.pinch.clear()
            if new.get('desktop','desktop')!=self.settings.get('desktop','desktop'):
                self.lock_gestures=LockGestures()
                self.engine.keys.clear()
                self.engine.was_control=False
                self.status.pop('preview',None)
                self.status.update(ctrl=False,action=None,letter=None,detail='')
            self.mode,self.settings=mode,new

    # Comunica al motor si la ventana de teclas está desplegada.
    def set_keyboard_open(self,opened):
        with self.lock:
            self.settings['keyboard_open']=opened

    # Solicita la selección multimedia que atenderá el hilo de captura.
    def toggle_media(self,sub=None):
        with self.lock:
            m=self.engine.media
            m.select(sub)
            self.status.update(side=None,sub=m.sub,nav=None)

    # Copia el estado mientras tiene el bloqueo para que la interfaz vea un mismo fotograma.
    def snapshot(self):
        with self.lock:
            state=dict(self.status,sub=self.engine.media.sub)
            if self.phone and state['camera']=='starting':
                state.update(pair=self.phone.stage, code=self.phone.code)
            return state

    # Inicia el procesamiento en segundo plano y evita abrir dos veces la fuente.
    def start(self,source=None):
        with self.lock:
            if self.thread and self.thread.is_alive():return False
            self.stop_event.clear()
            self.phone=None
            if source:
                from application.phone import Phone
                self.phone=Phone(source,self.stop_event)
            self.feedback=MouseFeedback()
            self.status=self.blank('starting','Conectando cámara…')
            self.reset=True
            self.thread=threading.Thread(target=self._run,daemon=True)
            self.thread.start()
            return True

    # Pide al bucle que termine y permite esperar la liberación de la cámara.
    def stop(self,wait=False):
        with self.lock:
            self.stop_event.set()
            if self.thread and self.thread.is_alive():self.status=self.blank('stopping')
        if wait and self.thread:self.thread.join(3)

    # Abre webcam o móvil, refleja y convierte el color, detecta manos con tiempos crecientes,
    # ejecuta las órdenes permitidas y cierra recursos al salir.
    def _run(self):
        cam=detector=actions=None
        error=''
        try:
            import cv2
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            from application.desktop.windows_actions import WindowsActions
            actions=WindowsActions()
            with self.lock:
                if self.pending_drag and desktop_available():
                    self.pending_drag.release()
                    self.pending_drag=None
            opts=vision.HandLandmarkerOptions(base_options=python.BaseOptions(
                model_asset_buffer=(self.models/'hand_landmarker.task').read_bytes()),
                running_mode=vision.RunningMode.VIDEO,num_hands=2)
            detector=vision.HandLandmarker.create_from_options(opts)
            if self.phone:
                cam=self.phone
                with self.lock:
                    self.status.update(detail='Esperando al celular…')
                cam.connect()
            else:
                cam=cv2.VideoCapture(0)
                if not cam.isOpened():raise RuntimeError('Cámara no disponible')
                cam.set(cv2.CAP_PROP_FRAME_WIDTH,640)
                cam.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
                cam.set(cv2.CAP_PROP_BUFFERSIZE,1)
            rate=fps=preview_due=0
            title_due=0
            title=""
            pressed_at=None
            # Un reloj monotónico permite medir intervalos aunque cambie la hora del sistema.
            prev=time.monotonic()
            ts=-1
            while not self.stop_event.is_set():
                tick=time.monotonic()
                target=self.settings['fps']
                if rate!=target:
                    rate=target
                    if not self.phone:cam.set(cv2.CAP_PROP_FPS,rate)
                ok,frame=cam.read()
                if not ok:raise RuntimeError('No se pudo leer la cámara.')
                # El espejo se aplica antes de detectar las manos, por lo que la imagen de
                # diagnóstico y los puntos usan el mismo marco.
                frame=cv2.flip(frame,1)
                rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                # VIDEO necesita marcas crecientes. Si dos imágenes caen en el mismo milisegundo
                # se avanza una unidad.
                ts=max(ts+1,time.monotonic_ns()//1_000_000)
                result=detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb),ts)
                now=time.monotonic()
                # La media ponderada amortigua un fotograma excepcionalmente rápido o lento en
                # el contador de FPS.
                fps=.88*fps+.12/max(.001,now-prev)
                prev=now
                with self.lock:
                    if self.stop_event.is_set():break
                    swap=self.settings['swap_hands']
                    sample=frame_samples(result,rgb.shape[1],rgb.shape[0],swap)
                    access=self.settings.get('desktop','desktop')
                    protected=access!='desktop' or not desktop_available()
                    if protected:
                        # No enviar entradas, imágenes, letras ni atajos al escritorio protegido.
                        self.reset=True
                        active=access=='locked' and self.settings.get('lock_active',False)
                        if active:
                            for event in self.lock_gestures.step(sample,now,self.settings):
                                self.emit((*event,self.settings['epoch']))
                        self.status=dict(camera='on',screen=list(actions.screen),size=sample[2].tolist(),
                                         hands=int(sample[3].sum()),fps=round(fps,1),cursor=None,
                                         action=self.lock_gestures.last if active else '',
                                         detail='Windows bloqueado · Multimedia' if active else 'Control suspendido')
                    else:
                        if self.reset:
                            # Solo WindowsActions sabe si quedó un arrastre real pendiente.
                            # Un arrastre simulado nunca debe generar un 'up' en Windows.
                            actions.release()
                            pressed_at=None
                            self.engine.reset(self.mode)
                            self.reset=False
                        status,events=self.engine.step(sample,now,actions.screen,self.settings,self.mode)
                        testing=self.settings.get('testing',False)
                        try:
                            counts=self.feedback.route(events,actions,self.emit,testing)
                        except OSError:
                            if desktop_available():raise
                            self.reset=True
                            continue
                        # El teclado flotante solo debe seguir clics izquierdos, no arrastres.
                        if self.settings.get('hidden') and self.mode in ('keyboard','multimedia','mouse','home') and not testing:
                            cursor=status.get('cursor')
                            if ('down',) in events:pressed_at=cursor
                            # Se convierte la diferencia normalizada a píxeles. Si se superan
                            # seis en algún eje, el teclado deja de tratar el movimiento como
                            # clic.
                            if pressed_at and (not cursor or any(abs(u-v)*n>6 for u,v,n in zip(pressed_at,cursor,actions.screen))):
                                pressed_at=None
                            if ('click','left') in events or (('up',) in events and pressed_at):
                                self.emit(('keyboard_click',cursor,actions.screen))
                            if ('up',) in events:pressed_at=None
                        else:pressed_at=None
                        if self.mode in ('mouse','home','keyboard','multimedia','lsc'):
                            status['clicks']=counts
                            status['action']=self.feedback.action
                        # La vista previa se comprime como máximo unas diez veces por segundo y
                        # reutiliza la imagen entre refrescos.
                        if self.settings.get('preview'):
                            if now>=preview_due or 'preview' not in self.status:
                                status['preview']=camera_preview(cv2,frame,sample,swap)
                                preview_due=now+.1
                            else:
                                status['preview']=self.status['preview']
                        self.status=dict(status,camera='on',hands=int(sample[3].sum()),fps=round(fps,1))
                    if self.phone:
                        from application.phone import indicator
                        if protected:
                            title=''
                            title_due=0
                        elif now>=title_due:
                            from application.desktop.system_io import foreground
                            title=foreground()[1]
                            title_due=now+.25
                        response=indicator(self.status,self.mode,self.settings,sample)
                        response.update(window=title, protected=protected, side=self.status.get('side'))
                if self.phone:cam.reply(response)
                limit=min(20,rate) if access!='desktop' else rate
                self.stop_event.wait(max(0,1/limit-(time.monotonic()-tick)))
        except Exception as exc:error='' if self.stop_event.is_set() else str(exc) or 'No se pudo verificar la conexión.'
        finally:
            if actions and actions.drag:
                # Esperar al escritorio normal para soltar un arrastre interrumpido.
                try:
                    if desktop_available():actions.release()
                except OSError:pass
                if actions.drag:self.pending_drag=actions
            for release in (lambda:cam and cam.release(),
                            lambda:detector and detector.close()):
                try:release()
                except Exception:pass
            with self.lock:self.status=self.blank('error' if error else 'off',error)
