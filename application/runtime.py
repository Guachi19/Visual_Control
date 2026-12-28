"""Motor único de cámara, sin imshow, sin imports de training ni UI."""
from pathlib import Path
import threading
import time

from core.paths import MODELS_DIR
from application.live_gestures import (frame_samples,command_gesture,MouseProfile,
                                       MultimediaProfile,LSCProfile,CADProfile,finger_number)


class Runtime:
    def __init__(self,command_callback=lambda *_:None, cad_callback=lambda *_:None,
                 models=MODELS_DIR):
        self.command_callback=command_callback
        self.cad_callback=cad_callback
        self.models=Path(models)
        self.mode="mouse";self.settings={}
        self.lock=threading.RLock()
        self.stop_event=threading.Event()
        self.thread=None
        self.status={"camera":"off","detail":"Cámara desconectada","hands":0,"letter":None,
                     "raw":None,"number":None,"static":None,"fps":0.}
        self.generation=0

    def configure(self,mode,settings):
        with self.lock:
            if mode!=self.mode or settings!=self.settings:
                self.generation+=1
            self.mode=mode;self.settings=dict(settings)
            if mode not in ("lsc","keyboard"):
                self.status.update(letter=None,raw=None,number=None,static=None)

    def snapshot(self):
        with self.lock:
            return dict(self.status)

    def start(self):
        with self.lock:
            if self.thread is not None and self.thread.is_alive():
                return False
            self.stop_event.clear()
            self.status.update(camera="starting",detail="Conectando cámara...")
            self.thread=threading.Thread(target=self._run,name="VC-camera",daemon=True)
            self.thread.start()
            return True

    def stop(self,wait=False):
        with self.lock:
            self.stop_event.set()
            self.generation+=1
            if self.thread is not None and self.thread.is_alive():
                self.status.update(camera="stopping",detail="Deteniendo cámara...",letter=None,raw=None,number=None,static=None)
        thread=self.thread
        if wait and thread is not None:
            thread.join(2.)

    def _run(self):
        cam=None;detector=None;error=None
        try:
            import cv2
            import mediapipe as mp
            from mediapipe.tasks import python
            from mediapipe.tasks.python import vision
            from application.desktop.windows_actions import WindowsActions
            import sys
            os_actions=WindowsActions() if sys.platform=="win32" else None
            model=self.models/"hand_landmarker.task"
            if not model.is_file():
                raise FileNotFoundError("Falta models/hand_landmarker.task")
            options=vision.HandLandmarkerOptions(
                base_options=python.BaseOptions(model_asset_path=str(model)),
                running_mode=vision.RunningMode.VIDEO,num_hands=2)
            detector=vision.HandLandmarker.create_from_options(options)
            cam=cv2.VideoCapture(0)
            if not cam.isOpened():
                raise RuntimeError("No se pudo abrir la cámara")
            cam.set(cv2.CAP_PROP_FRAME_WIDTH,640);cam.set(cv2.CAP_PROP_FRAME_HEIGHT,480)
            mouse=MouseProfile();media=MultimediaProfile();cad=CADProfile()
            lsc=None;lsc_error=None;generation=-1;last_ts=-1;last_frame=time.monotonic();fps=0.
            while not self.stop_event.is_set():
                tick=time.monotonic()
                ok,frame=cam.read()
                if not ok:
                    raise RuntimeError("No se pudo leer la cámara")
                frame=cv2.flip(frame,1)
                rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
                ts=max(last_ts+1,time.monotonic_ns()//1_000_000);last_ts=ts
                results=detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=rgb),ts)
                h,w=frame.shape[:2]
                sample=frame_samples(results,w,h)
                now=time.monotonic()
                elapsed=max(now-last_frame,.001);last_frame=now
                fps=.85*fps+.15/elapsed if fps else 1/elapsed
                # Lock evita inyectar eventos de un modo que ya fue desactivado.
                with self.lock:
                    if self.stop_event.is_set():
                        break
                    mode,settings=self.mode,self.settings
                    if self.generation!=generation:
                        mouse.reset();media.reset();cad.reset()
                        if mode not in ("lsc","keyboard"):
                            lsc=None;lsc_error=None
                        elif lsc:
                            lsc.reset()
                        generation=self.generation
                    cmd=command_gesture(sample)
                    self.command_callback(cmd,now)
                    actions=[];letter=None;raw=None;number=None;static=None
                    details="Cámara activa · acciones gestuales"
                    if cmd:
                        mouse.reset();media.reset();cad.reset()
                        if lsc:lsc.reset()
                        details="Comando bimanual"
                    elif mode=="mouse":
                        if settings.get("mouse_backend")=="ink":
                            details="Windows Ink aún no conectado; usa Mouse normal"
                        elif os_actions:
                            actions=mouse.update(sample,settings,os_actions.screen)
                        else: details="Mouse del sistema requiere Windows"
                    elif mode=="multimedia":
                        if os_actions:actions=media.update(sample,settings)
                        else:details="Multimedia requiere Windows"
                    elif mode in ("lsc","keyboard"):
                        if lsc is None and lsc_error is None:
                            try: lsc=LSCProfile(self.models/"lsc70")
                            except (OSError,ValueError,KeyError) as exc:lsc_error=str(exc)
                        if lsc:
                            letter=lsc.update(sample,now);raw=lsc.raw;static=lsc.static_label
                            details="LSC provisional · confirma la letra antes de añadir"
                        else:details="Faltan pesos LSC70 exportados en models/lsc70"
                        if sample[3][0]:
                            number=finger_number(sample[1][0],sample[2])
                    elif mode=="cad":
                        actions=cad.update(sample)
                        details="Visor STL · pinza índice/pulgar izquierda para girar"
                    else:details="Reposo · sin acciones del sistema"
                    for action in actions:
                        if action[0]=="cad_rotate":
                            scale=float(settings.get("cad_step",5))/5
                            self.cad_callback(action[1]*scale,action[2]*scale)
                        elif os_actions:
                            os_actions.execute(action)
                    self.status={"camera":"on","detail":details,"hands":int(sample[3].sum()),
                                 "letter":letter,"raw":raw,"number":number,"static":static,"fps":round(fps,1)}
                self.stop_event.wait(max(0.,1/20-(time.monotonic()-tick)))
        except Exception as exc:
            error=str(exc)
        finally:
            try:
                if cam is not None:cam.release()
            finally:
                try:
                    if detector is not None:detector.close()
                except Exception:
                    pass
            with self.lock:
                self.status={"camera":"error" if error else "off","detail":error or "Cámara desconectada",
                             "hands":0,"letter":None,"raw":None,"number":None,"static":None,"fps":0.}
