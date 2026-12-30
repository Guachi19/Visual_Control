"""Captura correctiva en cámara para LSC70: seis fotogramas por ejemplo."""
import argparse
import time
import uuid
from pathlib import Path
import numpy as np

from training.lsc70_corrections import (CORRECTIONS, counts, labels_for, save_correction,
                                        validate_label, discard_latest, restore_latest)
from training.live_lsc70 import ascii_label, make_sample
from training.lsc70_guide import GuidePanel


# Recoge correcciones personales sin modificar las imágenes originales.
class Capture:
    # Prepara el modo, la letra y la secuencia en curso.
    def __init__(self, cv, connections, get_side, mode, label, interval_ms, folder, guide):
        self.cv, self.connections, self.get_side = cv, connections, get_side
        self.mode, self.label = mode, validate_label(mode, label)
        self.interval_ms = interval_ms
        self.interval = interval_ms / 1000.
        self.folder, self.guide = folder, guide
        self.totals = counts(folder)
        self.session = uuid.uuid4().hex
        self.start = self.due = None
        self.samples = []
        self.edit = False
        self.text = ""
        self.message = "C/Espacio: capturar una secuencia"
        self.button_bounds = {}
        self.last_edit = float("-inf")

    # Adapta el formulario a correcciones estáticas o temporales.
    def choose_mode(self):
        self.mode = "temporal" if self.mode == "static" else "static"
        if self.label not in labels_for(self.mode):
            self.label = labels_for(self.mode)[0]
        self.message = "Modo cambiado: " + self.mode

    # Permite descartar o recuperar la muestra más reciente de la letra elegida.
    def edit_last(self, restore=False):
        if self.start is not None or self.edit:
            return False
        # Evita retirar varias muestras por un doble clic o repetición de tecla.
        now=time.monotonic()
        if now-self.last_edit < .45:
            return False
        self.last_edit=now
        try:
            path=(restore_latest if restore else discard_latest)(self.mode,self.label,self.folder)
            if path is None:
                self.message="No hay muestras que " + ("restaurar" if restore else "retirar")
                return False
            self.totals[self.mode,self.label] += 1 if restore else -1
            self.message=f"{'RESTAURADA' if restore else 'RETIRADA'} {ascii_label(self.label)} | {self.totals[self.mode,self.label]} ejemplos"
            print(self.message, path.name, flush=True)
            return True
        except (OSError,ValueError) as exc:
            self.message="No se pudo modificar la muestra"
            print(self.message,exc,flush=True)
            return False

    # Traduce la posición del clic al control de captura.
    def mouse(self,event,x,y,flags,param):
        if event != self.cv.EVENT_LBUTTONDOWN:
            return
        for action,(x0,y0,x1,y1) in self.button_bounds.items():
            if x0 <= x < x1 and y0 <= y < y1:
                self.edit_last(restore=(action=="restore"))
                break

    # Procesa las teclas de selección y grabación.
    def key(self, key):
        if self.edit:
            if key in (10,13):
                try:
                    self.label = validate_label(self.mode,self.text)
                    self.message = "Letra seleccionada: " + ascii_label(self.label)
                except ValueError:
                    self.message = "Letra no disponible: usa M para cambiar modo"
                self.edit = False
            elif key == 27:
                self.edit = False
            elif key in (8,127):
                self.text = ""
            elif key in (ord("["),241,209):
                self.text = "ñ"
            elif 65 <= key <= 90 or 97 <= key <= 122:
                self.text = chr(key).lower()
            return True
        if self.start is not None:
            if key == 27:
                self.start = self.due = None
                self.samples=[]
                self.message="Captura cancelada"
                return True
            return False
        if key in (ord("+"),ord("="),ord("-"),ord("_")):
            self.interval_ms=max(80,min(500,self.interval_ms+(40 if key in (ord("+"),ord("=")) else -40)))
            self.interval=self.interval_ms/1000.
            self.message=f"Intervalo {self.interval_ms} ms | ventana {self.interval_ms*5} ms"
            return True
        if key in (ord("z"),ord("Z"),ord("u"),ord("U")):
            self.edit_last(restore=key in (ord("u"),ord("U")))
            return True
        if key in (ord("m"),ord("M")):
            self.choose_mode()
            return True
        if key in (ord("a"),ord("A"),ord("d"),ord("D")):
            labels=labels_for(self.mode)
            j=labels.index(self.label)
            self.label=labels[(j+(-1 if key in (ord("a"),ord("A")) else 1))%len(labels)]
            return True
        if key in (10,13):
            self.edit=True
            self.text=""
            return True
        if key in (32,ord("c"),ord("C")):
            self.start=time.monotonic()+.7
            self.due=self.start
            self.samples=[]
            return True
        return False

    # Valida y termina la secuencia antes de guardarla.
    def finish(self):
        try:
            path=save_correction(self.samples,self.mode,self.label,self.interval_ms,self.folder,self.session)
            self.totals[self.mode,self.label]+=1
            self.message=f"GUARDADA {ascii_label(self.label)} | {self.totals[self.mode,self.label]} ejemplos"
            print(self.message, path.name, flush=True)
        except (OSError,ValueError) as exc:
            self.message="No guardada: repite con la mano visible"
            print("Captura rechazada:",exc,flush=True)
        self.start=self.due=None
        self.samples=[]

    # Reúne muestras de la cámara en el orden de captura.
    def frame(self,image,results):
        cv=self.cv
        now=time.monotonic()
        h,w=image.shape[:2]
        sample=make_sample(results,w,h,self.get_side)
        if self.start is not None and now>=self.start:
            if now-self.due>1.5*self.interval:
                self.start=self.due=None
                self.samples=[]
                self.message="Captura lenta/interrumpida: repite"
            elif now>=self.due:
                self.samples.append(sample)
                self.due+=self.interval
                if len(self.samples)==6:
                    self.finish()
        for hand in results.hand_landmarks:
            if len(hand)!=21:
                continue
            for c in self.connections:
                a,b=hand[c.start],hand[c.end]
                cv.line(image,(int(a.x*w),int(a.y*h)),(int(b.x*w),int(b.y*h)),(238,139,156),2)
            for p in hand:
                cv.circle(image,(int(p.x*w),int(p.y*h)),3,(55,221,253),-1)
        scale=max(.35,min(.65,w/950))
        line=max(18,int(29*scale/.65))
        top=min(h,line*5+8)
        overlay=image[:top].copy()
        cv.rectangle(overlay,(0,0),(w,top),(55,45,45),-1)
        cv.addWeighted(overlay,.85,image[:top],.15,0,image[:top])
        # Coloca texto sobre la imagen de diagnóstico.
        def put(text,row,color=(235,235,235)):
            cv.putText(image,text,(10,line*row),cv.FONT_HERSHEY_SIMPLEX,scale,color,1,cv.LINE_AA)
        yellow=(55,221,253)
        put(f"CORRECCION {self.mode.upper()} | LETRA {ascii_label(self.label)} | {self.totals[self.mode,self.label]} guardadas",1,yellow)
        put(f"Manos: {int(sample[3].sum())} | intervalo {self.interval_ms} ms | 6 muestras",2)
        if self.edit:
            status=f"Escribe letra ([ = N~): {ascii_label(self.text)}; Enter confirma"
        elif self.start is not None:
            status="PREPARATE..." if now < self.start else f"HAZ {ascii_label(self.label)} AHORA ({len(self.samples)}/6)"
        else:
            status=self.message
        put(status,3,yellow)
        put("M: modo | A/D: letra | Enter: escribir letra | C/Espacio: capturar",4)
        put("+/-: tiempo | Esc: cancelar | Z/U: retirar/restaurar | Q: salir",5)

    # Dibuja la referencia y el progreso del intento.
    def render(self,camera):
        shown=self.guide.render(camera,self.label,time.monotonic(),self.interval,self.start,storyboard=True)
        cv=self.cv
        h,w=shown.shape[:2]
        bar=np.full((48,w,3),(65,65,82),dtype=np.uint8)
        self.button_bounds={}
        inactive=self.start is not None or self.edit
        items=[("discard","Eliminar ultima (Z)"),("restore","Restaurar (U)")]
        bw=min(240,(w-36)//2)
        for i,(action,label) in enumerate(items):
            x0=12+i*(bw+12); x1=x0+bw
            y0,y1=6,42
            self.button_bounds[action]=(x0,h+y0,x1,h+y1)
            color=(90,90,100) if inactive or (action=="discard" and not self.totals[self.mode,self.label]) else ((23,31,146) if action=="discard" else (125,104,104))
            cv.rectangle(bar,(x0,y0),(x1,y1),color,-1)
            scale=.52
            tw,th=cv.getTextSize(label,cv.FONT_HERSHEY_SIMPLEX,scale,1)[0]
            if tw>bw-14:
                scale=scale*(bw-14)/tw
                tw,th=cv.getTextSize(label,cv.FONT_HERSHEY_SIMPLEX,scale,1)[0]
            cv.putText(bar,label,(x0+(bw-tw)//2,y0+(y1-y0+th)//2),
                       cv.FONT_HERSHEY_SIMPLEX,scale,(55,221,253) if not inactive else (170,170,170),1,cv.LINE_AA)
        return np.concatenate((shown,bar),axis=0)


# Inicia la captura interactiva de correcciones.
def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("static","temporal"),default="temporal")
    parser.add_argument("--target",default=None)
    parser.add_argument("--sample-ms",type=int,default=240)
    parser.add_argument("--source",type=Path)
    parser.add_argument("--output",type=Path,default=CORRECTIONS)
    args=parser.parse_args(argv)
    if not 80<=args.sample_ms<=500:
        parser.error("--sample-ms debe estar entre 80 y 500.")
    label=args.target or ("h" if args.mode=="temporal" else "a")
    try:
        validate_label(args.mode,label)
    except ValueError as exc:
        parser.error(str(exc))
    import cv2
    from mediapipe.tasks.python import vision
    from core.detector_comun import ejecutar_detector, obtener_lado_espejado
    capture=Capture(cv2,vision.HandLandmarksConnections.HAND_CONNECTIONS,obtener_lado_espejado,
                    args.mode,label,args.sample_ms,args.output,GuidePanel(cv2,args.source))
    print("Captura correctiva. M cambia modo, Enter escribe letra, C/Espacio captura. Solo landmarks.",flush=True)
    ejecutar_detector(capture.frame,"Visual Control - Correcciones LSC70",num_manos=2,
                      procesar_tecla=capture.key,render_frame=capture.render,procesar_mouse=capture.mouse)


if __name__=="__main__":
    main()
