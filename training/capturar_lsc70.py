# Documentación original de capturar_lsc70.py.
"""Captura correctiva en cámara para LSC70: seis fotogramas por ejemplo."""
# Carga argparse para usarlo en este ámbito.
import argparse
# Carga time para usarlo en este ámbito.
import time
# Carga uuid para usarlo en este ámbito.
import uuid
# Importa Path desde pathlib.
from pathlib import Path
# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa CORRECTIONS, counts, labels_for, save_correction, validate_label, discard_latest, restore_latest
# desde training.lsc70_corrections.
from training.lsc70_corrections import (CORRECTIONS, counts, labels_for, save_correction,
                                        # Continúa la expresión de capturar_lsc70.py con «validate_label,
                                        # discard_latest, restore_latest)».
                                        validate_label, discard_latest, restore_latest)
# Importa ascii_label, make_sample desde training.live_lsc70.
from training.live_lsc70 import ascii_label, make_sample
# Importa GuidePanel desde training.lsc70_guide.
from training.lsc70_guide import GuidePanel


# Capture — Recoge correcciones personales sin modificar las imágenes originales.
# Métodos definidos aquí → __init__, choose_mode, edit_last, mouse, key, finish, frame, render.
class Capture:
    # Capture.__init__ — Prepara el modo, la letra y la secuencia en curso.
    # Parámetro cv → módulo de visión usado por la rutina.
    # Parámetro connections → pares de articulaciones que se conectan.
    # Parámetro get_side → función para obtener el lado de la mano.
    # Parámetro mode → modalidad de la seña, estática o temporal.
    # Parámetro label → etiqueta asociada al elemento.
    # Parámetro interval_ms → intervalo entre actualizaciones en milisegundos.
    # Parámetro folder → carpeta de trabajo.
    # Parámetro guide → referencia visual de las señas.
    # Puede modificar self.cv, self.connections, self.get_side, self.mode, self.label, self.interval_ms,
    # self.interval, self.folder, self.guide, self.totals, self.session, self.start, self.due, self.samples,
    # self.edit, self.text, self.message, self.button_bounds, self.last_edit.
    # Llamadas directas según la ruta que se tome → validate_label, counts, uuid.uuid4, float.
    # Al terminar normalmente devuelve None.
    def __init__(self, cv, connections, get_side, mode, label, interval_ms, folder, guide):
        # Usa «(cv, connections, get_side)». Asigna el resultado a «(self.cv, self.connections,
        # self.get_side)».
        self.cv, self.connections, self.get_side = cv, connections, get_side
        # Usa «(mode, validate_label(mode, label))». Asigna el resultado a «(self.mode, self.label)».
        self.mode, self.label = mode, validate_label(mode, label)
        # Asigna a «self.interval_ms» la referencia actual de «interval_ms».
        self.interval_ms = interval_ms
        # Divide «interval_ms» por «1000.0». Asigna el resultado a «self.interval».
        self.interval = interval_ms / 1000.
        # Usa «(folder, guide)». Asigna el resultado a «(self.folder, self.guide)».
        self.folder, self.guide = folder, guide
        # Llama a «counts» con «folder». Asigna el resultado a «self.totals».
        self.totals = counts(folder)
        # Asigna a «self.session» la referencia actual de «uuid.uuid4().hex».
        self.session = uuid.uuid4().hex
        # Deja «self.start» y «self.due» sin un valor activo (None).
        self.start = self.due = None
        # Usa «[]». Asigna el resultado a «self.samples».
        self.samples = []
        # Asigna «False» a «self.edit».
        self.edit = False
        # Asigna «''» a «self.text».
        self.text = ""
        # Asigna «'C/Espacio: capturar una secuencia'» a «self.message».
        self.message = "C/Espacio: capturar una secuencia"
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.button_bounds».
        self.button_bounds = {}
        # Interpreta el valor como número de punto flotante mediante «float» con «'-inf'». Asigna el resultado
        # a «self.last_edit».
        self.last_edit = float("-inf")

    # Capture.choose_mode — Adapta el formulario a correcciones estáticas o temporales.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.mode, self.label, self.message.
    # Llamadas directas según la ruta que se tome → labels_for.
    # Al terminar normalmente devuelve None.
    def choose_mode(self):
        # Elige «'temporal'» si se cumple «self.mode == 'static'» y en otro caso usa «'static'». Asigna el
        # resultado a «self.mode».
        self.mode = "temporal" if self.mode == "static" else "static"
        # Entra en esta rama si se cumple «self.label not in labels_for(self.mode)».
        if self.label not in labels_for(self.mode):
            # Lee de «labels_for(self.mode)» la selección «0». Asigna el resultado a «self.label».
            self.label = labels_for(self.mode)[0]
        # Combina «'Modo cambiado: '» y «self.mode». Asigna el resultado a «self.message».
        self.message = "Modo cambiado: " + self.mode

    # Capture.edit_last — Permite descartar o recuperar la muestra más reciente de la letra elegida.
    # Parámetro restore por defecto False → indica si se recupera la muestra retirada.
    # Puede modificar self.last_edit, self.message.
    # Llamadas directas según la ruta que se tome → time.monotonic, restore_latest if restore else
    # discard_latest, ascii_label, print.
    # Retornos explícitos → False o True.
    def edit_last(self, restore=False):
        # Entra en esta rama si se cumple «self.start is not None or self.edit».
        if self.start is not None or self.edit:
            # Entrega «False» al código que llamó a la función.
            return False
        # Evita retirar varias muestras por un doble clic o repetición de tecla.
        # Lee segundos en un reloj que solo avanza mediante «time.monotonic». Asigna el resultado a «now».
        now=time.monotonic()
        # Entra en esta rama si se cumple «now - self.last_edit < 0.45».
        if now-self.last_edit < .45:
            # Entrega «False» al código que llamó a la función.
            return False
        # Asigna a «self.last_edit» la referencia actual de «now».
        self.last_edit=now
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «restore_latest if restore else discard_latest» con «self.mode, self.label,
            # self.folder». Asigna el resultado a «path».
            path=(restore_latest if restore else discard_latest)(self.mode,self.label,self.folder)
            # Entra en esta rama si se cumple «path is None».
            if path is None:
                # Combina «'No hay muestras que '» y «'restaurar' if restore else 'retirar'». Asigna el
                # resultado a «self.message».
                self.message="No hay muestras que " + ("restaurar" if restore else "retirar")
                # Entrega «False» al código que llamó a la función.
                return False
            # Suma o incorpora «1 if restore else -1» y actualiza «self.totals[self.mode, self.label]».
            self.totals[self.mode,self.label] += 1 if restore else -1
            # Forma el texto sustituyendo las expresiones entre llaves en «f"{('RESTAURADA' if restore else
            # 'RETIRADA')} {ascii_label(self.l…». Asigna el resultado a «self.message».
            self.message=f"{'RESTAURADA' if restore else 'RETIRADA'} {ascii_label(self.label)} | {self.totals[self.mode,self.label]} ejemplos"
            # Escribe en la salida «self.message, path.name, flush=True». Llamadas de esta línea →
            # print(self.message, path.name, flush=True).
            print(self.message, path.name, flush=True)
            # Entrega «True» al código que llamó a la función.
            return True
        # Atiende «(OSError, ValueError)» en esta rama.
        except (OSError,ValueError) as exc:
            # Asigna «'No se pudo modificar la muestra'» a «self.message».
            self.message="No se pudo modificar la muestra"
            # Escribe en la salida «self.message, exc, flush=True». Llamadas de esta línea →
            # print(self.message, exc, flush=True).
            print(self.message,exc,flush=True)
            # Entrega «False» al código que llamó a la función.
            return False

    # Capture.mouse — Traduce la posición del clic al control de captura.
    # Parámetro event → evento que desencadenó la operación.
    # Parámetro x → coordenada horizontal.
    # Parámetro y → coordenada vertical.
    # Parámetro flags → se acepta para mantener la firma de la llamada.
    # Parámetro param → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → self.button_bounds.items, self.edit_last.
    # Retornos explícitos → None.
    def mouse(self,event,x,y,flags,param):
        # Entra en esta rama si se cumple «event != self.cv.EVENT_LBUTTONDOWN».
        if event != self.cv.EVENT_LBUTTONDOWN:
            # Termina la función en este punto y devuelve None.
            return
        # Recorre «self.button_bounds.items()» y asigna cada elemento a «(action, (x0, y0, x1, y1))».
        for action,(x0,y0,x1,y1) in self.button_bounds.items():
            # Entra en esta rama si se cumple «x0 <= x < x1 and y0 <= y < y1».
            if x0 <= x < x1 and y0 <= y < y1:
                # Llama a «self.edit_last» con «restore=action == 'restore'».
                self.edit_last(restore=(action=="restore"))
                # Abandona el bucle más cercano.
                break

    # Capture.key — Procesa las teclas de selección y grabación.
    # Parámetro key → identificador de la tecla o del campo.
    # Puede modificar self.label, self.message, self.edit, self.text, self.start, self.due, self.samples,
    # self.interval_ms, self.interval.
    # Llamadas directas según la ruta que se tome → validate_label, ascii_label, ord, chr(key).lower, chr,
    # max, min, self.edit_last, self.choose_mode, labels_for, labels.index, len, time.monotonic.
    # Retornos explícitos → True o False.
    def key(self, key):
        # Entra en esta rama si se cumple «self.edit».
        if self.edit:
            # Entra en esta rama si se cumple «key in (10, 13)».
            if key in (10,13):
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Llama a «validate_label» con «mode ← self.mode, label ← self.text». Asigna el resultado
                    # a «self.label».
                    self.label = validate_label(self.mode,self.text)
                    # Combina «'Letra seleccionada: '» y «ascii_label(self.label)». Asigna el resultado a
                    # «self.message».
                    self.message = "Letra seleccionada: " + ascii_label(self.label)
                # Atiende «ValueError» en esta rama.
                except ValueError:
                    # Asigna «'Letra no disponible: usa M para cambiar modo'» a «self.message».
                    self.message = "Letra no disponible: usa M para cambiar modo"
                # Asigna «False» a «self.edit».
                self.edit = False
            # Si las ramas anteriores fallaron, comprueba «key == 27».
            elif key == 27:
                # Asigna «False» a «self.edit».
                self.edit = False
            # Si las ramas anteriores fallaron, comprueba «key in (8, 127)».
            elif key in (8,127):
                # Asigna «''» a «self.text».
                self.text = ""
            # Si las ramas anteriores fallaron, comprueba «key in (ord('['), 241, 209)».
            elif key in (ord("["),241,209):
                # Asigna «'ñ'» a «self.text».
                self.text = "ñ"
            # Si las ramas anteriores fallaron, comprueba «65 <= key <= 90 or 97 <= key <= 122».
            elif 65 <= key <= 90 or 97 <= key <= 122:
                # Llama a «chr(key).lower» sin pasar argumentos. Asigna el resultado a «self.text».
                self.text = chr(key).lower()
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «self.start is not None».
        if self.start is not None:
            # Entra en esta rama si se cumple «key == 27».
            if key == 27:
                # Deja «self.start» y «self.due» sin un valor activo (None).
                self.start = self.due = None
                # Usa «[]». Asigna el resultado a «self.samples».
                self.samples=[]
                # Asigna «'Captura cancelada'» a «self.message».
                self.message="Captura cancelada"
                # Entrega «True» al código que llamó a la función.
                return True
            # Entrega «False» al código que llamó a la función.
            return False
        # Entra en esta rama si se cumple «key in (ord('+'), ord('='), ord('-'), ord('_'))».
        if key in (ord("+"),ord("="),ord("-"),ord("_")):
            # Selecciona el máximo de «80, min(500, self.interval_ms + (40 if key in (or…». Asigna el
            # resultado a «self.interval_ms». Llamadas de esta línea → ord('+'), ord('=').
            self.interval_ms=max(80,min(500,self.interval_ms+(40 if key in (ord("+"),ord("=")) else -40)))
            # Divide «self.interval_ms» por «1000.0». Asigna el resultado a «self.interval».
            self.interval=self.interval_ms/1000.
            # Forma el texto sustituyendo las expresiones entre llaves en «f'Intervalo {self.interval_ms} ms |
            # ventana {self.interval_ms * 5…». Asigna el resultado a «self.message».
            self.message=f"Intervalo {self.interval_ms} ms | ventana {self.interval_ms*5} ms"
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «key in (ord('z'), ord('Z'), ord('u'), ord('U'))».
        if key in (ord("z"),ord("Z"),ord("u"),ord("U")):
            # Llama a «self.edit_last» con «restore=key in (ord('u'), ord('U'))».
            self.edit_last(restore=key in (ord("u"),ord("U")))
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «key in (ord('m'), ord('M'))».
        if key in (ord("m"),ord("M")):
            # Llama a «self.choose_mode» sin pasar argumentos.
            self.choose_mode()
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «key in (ord('a'), ord('A'), ord('d'), ord('D'))».
        if key in (ord("a"),ord("A"),ord("d"),ord("D")):
            # Llama a «labels_for» con «mode ← self.mode». Asigna el resultado a «labels».
            labels=labels_for(self.mode)
            # Llama a «labels.index» con «self.label». Asigna el resultado a «j».
            j=labels.index(self.label)
            # Lee de «labels» la selección «(j + (-1 if key in (ord('a'), ord('A')) else 1)) % len(labels)».
            # Asigna el resultado a «self.label».
            self.label=labels[(j+(-1 if key in (ord("a"),ord("A")) else 1))%len(labels)]
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «key in (10, 13)».
        if key in (10,13):
            # Asigna «True» a «self.edit».
            self.edit=True
            # Asigna «''» a «self.text».
            self.text=""
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «key in (32, ord('c'), ord('C'))».
        if key in (32,ord("c"),ord("C")):
            # Combina «time.monotonic()» y «0.7». Asigna el resultado a «self.start».
            self.start=time.monotonic()+.7
            # Asigna a «self.due» la referencia actual de «self.start».
            self.due=self.start
            # Usa «[]». Asigna el resultado a «self.samples».
            self.samples=[]
            # Entrega «True» al código que llamó a la función.
            return True
        # Entrega «False» al código que llamó a la función.
        return False

    # Capture.finish — Valida y termina la secuencia antes de guardarla.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.message, self.start, self.due, self.samples.
    # Llamadas directas según la ruta que se tome → save_correction, ascii_label, print.
    # Al terminar normalmente devuelve None.
    def finish(self):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «save_correction» con «samples ← self.samples, mode ← self.mode, label ← self.label,
            # interval_ms ← self.interval_ms, folder ← self.folder, session ← self.session». Asigna el
            # resultado a «path».
            path=save_correction(self.samples,self.mode,self.label,self.interval_ms,self.folder,self.session)
            # Suma o incorpora «1» y actualiza «self.totals[self.mode, self.label]».
            self.totals[self.mode,self.label]+=1
            # Forma el texto sustituyendo las expresiones entre llaves en «f'GUARDADA
            # {ascii_label(self.label)} | {self.totals[self.mode, se…». Asigna el resultado a «self.message».
            self.message=f"GUARDADA {ascii_label(self.label)} | {self.totals[self.mode,self.label]} ejemplos"
            # Escribe en la salida «self.message, path.name, flush=True». Llamadas de esta línea →
            # print(self.message, path.name, flush=True).
            print(self.message, path.name, flush=True)
        # Atiende «(OSError, ValueError)» en esta rama.
        except (OSError,ValueError) as exc:
            # Asigna «'No guardada: repite con la mano visible'» a «self.message».
            self.message="No guardada: repite con la mano visible"
            # Escribe en la salida «'Captura rechazada:', exc, flush=True». Llamadas de esta línea →
            # print('Captura rechazada:', exc, flush=True).
            print("Captura rechazada:",exc,flush=True)
        # Deja «self.start» y «self.due» sin un valor activo (None).
        self.start=self.due=None
        # Usa «[]». Asigna el resultado a «self.samples».
        self.samples=[]

    # Capture.frame — Reúne muestras de la cámara en el orden de captura.
    # Parámetro image → imagen de entrada.
    # Parámetro results → resultados que entrega el detector.
    # Puede modificar self.start, self.due, self.samples, self.message.
    # Llamadas directas según la ruta que se tome → time.monotonic, make_sample, self.samples.append, len,
    # self.finish, cv.line, int, cv.circle, max, min, image[:top].copy, cv.rectangle, cv.addWeighted, put,
    # self.mode.upper, ascii_label, sample[3].sum.
    # Al terminar normalmente devuelve None.
    def frame(self,image,results):
        # Asigna a «cv» la referencia actual de «self.cv».
        cv=self.cv
        # Lee segundos en un reloj que solo avanza mediante «time.monotonic». Asigna el resultado a «now».
        now=time.monotonic()
        # Lee de «image.shape» la selección «:2». Asigna el resultado a «(h, w)».
        h,w=image.shape[:2]
        # Llama a «make_sample» con «results, width ← w, height ← h, get_side ← self.get_side». Asigna el
        # resultado a «sample».
        sample=make_sample(results,w,h,self.get_side)
        # Entra en esta rama si se cumple «self.start is not None and now >= self.start».
        if self.start is not None and now>=self.start:
            # Entra en esta rama si se cumple «now - self.due > 1.5 * self.interval».
            if now-self.due>1.5*self.interval:
                # Deja «self.start» y «self.due» sin un valor activo (None).
                self.start=self.due=None
                # Usa «[]». Asigna el resultado a «self.samples».
                self.samples=[]
                # Asigna «'Captura lenta/interrumpida: repite'» a «self.message».
                self.message="Captura lenta/interrumpida: repite"
            # Si las ramas anteriores fallaron, comprueba «now >= self.due».
            elif now>=self.due:
                # Agrega a «self.samples» el valor «sample». Llamadas de esta línea →
                # self.samples.append(sample).
                self.samples.append(sample)
                # Suma o incorpora «self.interval» y actualiza «self.due».
                self.due+=self.interval
                # Entra en esta rama si se cumple «len(self.samples) == 6».
                if len(self.samples)==6:
                    # Llama a «self.finish» sin pasar argumentos.
                    self.finish()
        # Recorre «results.hand_landmarks» y asigna cada elemento a «hand».
        for hand in results.hand_landmarks:
            # Entra en esta rama si se cumple «len(hand) != 21».
            if len(hand)!=21:
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
            # Recorre «self.connections» y asigna cada elemento a «c».
            for c in self.connections:
                # Usa «(hand[c.start], hand[c.end])». Asigna el resultado a «(a, b)».
                a,b=hand[c.start],hand[c.end]
                # Llama a «cv.line» con «image, (int(a.x * w), int(a.y * h)), (int(b.x * w), int(b.y * h)),
                # (238, 139, 156), 2».
                cv.line(image,(int(a.x*w),int(a.y*h)),(int(b.x*w),int(b.y*h)),(238,139,156),2)
            # Recorre «hand» y asigna cada elemento a «p».
            for p in hand:
                # Llama a «cv.circle» con «image, (int(p.x * w), int(p.y * h)), 3, (55, 221, 253), -1».
                cv.circle(image,(int(p.x*w),int(p.y*h)),3,(55,221,253),-1)
        # Selecciona el máximo de «0.35, min(0.65, w / 950)». Asigna el resultado a «scale».
        scale=max(.35,min(.65,w/950))
        # Selecciona el máximo de «18, int(29 * scale / 0.65)». Asigna el resultado a «line».
        line=max(18,int(29*scale/.65))
        # Selecciona el mínimo de «h, line * 5 + 8». Asigna el resultado a «top».
        top=min(h,line*5+8)
        # Obtiene una copia de los datos mediante «image[:top].copy». Asigna el resultado a «overlay».
        overlay=image[:top].copy()
        # Llama a «cv.rectangle» con «overlay, (0, 0), (w, top), (55, 45, 45), -1».
        cv.rectangle(overlay,(0,0),(w,top),(55,45,45),-1)
        # Llama a «cv.addWeighted» con «overlay, 0.85, image[:top], 0.15, 0, image[:top]».
        cv.addWeighted(overlay,.85,image[:top],.15,0,image[:top])
        # Capture.frame.put — Coloca texto sobre la imagen de diagnóstico.
        # Parámetro text → texto que se muestra o procesa.
        # Parámetro row → fila que se procesa.
        # Parámetro color por defecto (235, 235, 235) → color que se aplica al elemento.
        # Llamadas directas según la ruta que se tome → cv.putText.
        # Al terminar normalmente devuelve None.
        def put(text,row,color=(235,235,235)):
            # Dibuja la etiqueta sobre el fotograma mediante «cv.putText» con «image, text, (10, line * row),
            # cv.FONT_HERSHEY_SIMPLEX, scale, color, 1, cv.LINE_AA».
            cv.putText(image,text,(10,line*row),cv.FONT_HERSHEY_SIMPLEX,scale,color,1,cv.LINE_AA)
        # Usa «(55, 221, 253)». Asigna el resultado a «yellow».
        yellow=(55,221,253)
        # Encola el mensaje para el consumidor mediante «put» con «f'CORRECCION {self.mode.upper()} | LETRA
        # {asc…, 1, yellow». Llamadas de esta línea → ascii_label(value ← self.label).
        put(f"CORRECCION {self.mode.upper()} | LETRA {ascii_label(self.label)} | {self.totals[self.mode,self.label]} guardadas",1,yellow)
        # Encola el mensaje para el consumidor mediante «put» con «f'Manos: {int(sample[3].sum())} | intervalo
        # {…, 2».
        put(f"Manos: {int(sample[3].sum())} | intervalo {self.interval_ms} ms | 6 muestras",2)
        # Entra en esta rama si se cumple «self.edit».
        if self.edit:
            # Forma el texto sustituyendo las expresiones entre llaves en «f'Escribe letra ([ = N~):
            # {ascii_label(self.text)}; Enter confirm…». Asigna el resultado a «status».
            status=f"Escribe letra ([ = N~): {ascii_label(self.text)}; Enter confirma"
        # Si las ramas anteriores fallaron, comprueba «self.start is not None».
        elif self.start is not None:
            # Elige «'PREPARATE...'» si se cumple «now < self.start» y en otro caso usa «f'HAZ
            # {ascii_label(self.label)} AHORA ({len(self.samples)}/6)'». Asigna el resultado a «status».
            status="PREPARATE..." if now < self.start else f"HAZ {ascii_label(self.label)} AHORA ({len(self.samples)}/6)"
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna a «status» la referencia actual de «self.message».
            status=self.message
        # Encola el mensaje para el consumidor mediante «put» con «status, 3, yellow».
        put(status,3,yellow)
        # Encola el mensaje para el consumidor mediante «put» con «'M: modo | A/D: letra | Enter: escribir
        # letra…, 4».
        put("M: modo | A/D: letra | Enter: escribir letra | C/Espacio: capturar",4)
        # Encola el mensaje para el consumidor mediante «put» con «'+/-: tiempo | Esc: cancelar | Z/U:
        # retirar/r…, 5».
        put("+/-: tiempo | Esc: cancelar | Z/U: retirar/restaurar | Q: salir",5)

    # Capture.render — Dibuja la referencia y el progreso del intento.
    # Parámetro camera → estado o fuente de la cámara.
    # Puede modificar self.button_bounds.
    # Llamadas directas según la ruta que se tome → self.guide.render, time.monotonic, np.full, min,
    # enumerate, cv.rectangle, cv.getTextSize, cv.putText, np.concatenate.
    # Retornos explícitos → np.concatenate((shown, bar), axis=0).
    def render(self,camera):
        # Llama a «self.guide.render» con «camera, self.label, time.monotonic(), self.interval, self.start,
        # storyboard=True». Asigna el resultado a «shown».
        shown=self.guide.render(camera,self.label,time.monotonic(),self.interval,self.start,storyboard=True)
        # Asigna a «cv» la referencia actual de «self.cv».
        cv=self.cv
        # Lee de «shown.shape» la selección «:2». Asigna el resultado a «(h, w)».
        h,w=shown.shape[:2]
        # Reserva un arreglo con el valor inicial indicado mediante «np.full» con «(48, w, 3), (65, 65, 82),
        # dtype=np.uint8». Asigna el resultado a «bar».
        bar=np.full((48,w,3),(65,65,82),dtype=np.uint8)
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.button_bounds».
        self.button_bounds={}
        # Evalúa de izquierda a derecha «self.start is not None or self.edit» hasta el primer valor verdadero.
        # Asigna el resultado a «inactive».
        inactive=self.start is not None or self.edit
        # Usa «[('discard', 'Eliminar ultima (Z)'), ('restore', 'Restaurar (U)')]». Asigna el resultado a
        # «items».
        items=[("discard","Eliminar ultima (Z)"),("restore","Restaurar (U)")]
        # Selecciona el mínimo de «240, (w - 36) // 2». Asigna el resultado a «bw».
        bw=min(240,(w-36)//2)
        # Recorre «enumerate(items)» y asigna cada elemento a «(i, (action, label))».
        for i,(action,label) in enumerate(items):
            # Combina «12» y «i * (bw + 12)». Asigna el resultado a «x0». Combina «x0» y «bw». Asigna el
            # resultado a «x1».
            x0=12+i*(bw+12); x1=x0+bw
            # Usa «(6, 42)». Asigna el resultado a «(y0, y1)».
            y0,y1=6,42
            # Usa «(x0, h + y0, x1, h + y1)». Asigna el resultado a «self.button_bounds[action]».
            self.button_bounds[action]=(x0,h+y0,x1,h+y1)
            # Elige «(90, 90, 100)» si se cumple «inactive or (action == 'discard' and (not
            # self.totals[self.mode, self.label]))» y en otro caso usa «(23, 31, 146) if action == 'discard'
            # else (125, 104, 104)». Asigna el resultado a «color».
            color=(90,90,100) if inactive or (action=="discard" and not self.totals[self.mode,self.label]) else ((23,31,146) if action=="discard" else (125,104,104))
            # Llama a «cv.rectangle» con «bar, (x0, y0), (x1, y1), color, -1».
            cv.rectangle(bar,(x0,y0),(x1,y1),color,-1)
            # Asigna «0.52» a «scale».
            scale=.52
            # Lee de «cv.getTextSize(label, cv.FONT_HERSHEY_SIMPLEX, scale, 1)» la selección «0». Asigna el
            # resultado a «(tw, th)».
            tw,th=cv.getTextSize(label,cv.FONT_HERSHEY_SIMPLEX,scale,1)[0]
            # Entra en esta rama si se cumple «tw > bw - 14».
            if tw>bw-14:
                # Divide «scale * (bw - 14)» por «tw». Asigna el resultado a «scale».
                scale=scale*(bw-14)/tw
                # Lee de «cv.getTextSize(label, cv.FONT_HERSHEY_SIMPLEX, scale, 1)» la selección «0». Asigna
                # el resultado a «(tw, th)».
                tw,th=cv.getTextSize(label,cv.FONT_HERSHEY_SIMPLEX,scale,1)[0]
            # Dibuja la etiqueta sobre el fotograma mediante «cv.putText» con «bar, label, (x0 + (bw - tw) //
            # 2, y0 + (y1 - y0 + th) // …, cv.FONT_HERSHEY_SIMPLEX, scale, (55, 221, 253) if not inactive else
            # (170, 170…, 1, cv.LINE_AA».
            cv.putText(bar,label,(x0+(bw-tw)//2,y0+(y1-y0+th)//2),
                       # Pasa «cv.LINE_AA» a «cv.putText».
                       cv.FONT_HERSHEY_SIMPLEX,scale,(55,221,253) if not inactive else (170,170,170),1,cv.LINE_AA)
        # Llama a «np.concatenate» con «(shown, bar), axis=0» y devuelve el resultado.
        return np.concatenate((shown,bar),axis=0)


# main — Inicia la captura interactiva de correcciones.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, parser.error, validate_label, str, Capture, GuidePanel, print, ejecutar_detector.
# Al terminar normalmente devuelve None.
def main(argv=None):
    # Llama a «argparse.ArgumentParser» con «description=__doc__». Asigna el resultado a «parser».
    parser=argparse.ArgumentParser(description=__doc__)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--mode', choices=('static', 'temporal'), default='temporal'».
    parser.add_argument("--mode",choices=("static","temporal"),default="temporal")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--target', default=None».
    parser.add_argument("--target",default=None)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--sample-ms', type=int, default=240».
    parser.add_argument("--sample-ms",type=int,default=240)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--source', type=Path».
    parser.add_argument("--source",type=Path)
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--output', type=Path, default=CORRECTIONS».
    parser.add_argument("--output",type=Path,default=CORRECTIONS)
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args=parser.parse_args(argv)
    # Entra en esta rama si se cumple «not 80 <= args.sample_ms <= 500».
    if not 80<=args.sample_ms<=500:
        # Llama a «parser.error» con «'--sample-ms debe estar entre 80 y 500.'».
        parser.error("--sample-ms debe estar entre 80 y 500.")
    # Evalúa de izquierda a derecha «args.target or ('h' if args.mode == 'temporal' else 'a')» hasta el primer
    # valor verdadero. Asigna el resultado a «label».
    label=args.target or ("h" if args.mode=="temporal" else "a")
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Llama a «validate_label» con «mode ← args.mode, label».
        validate_label(args.mode,label)
    # Atiende «ValueError» en esta rama.
    except ValueError as exc:
        # Llama a «parser.error» con «str(exc)».
        parser.error(str(exc))
    # Carga cv2 para usarlo en este ámbito.
    import cv2
    # Importa vision desde mediapipe.tasks.python.
    from mediapipe.tasks.python import vision
    # Importa ejecutar_detector, obtener_lado_espejado desde core.detector_comun.
    from core.detector_comun import ejecutar_detector, obtener_lado_espejado
    # Llama a «Capture» con «cv ← cv2, connections ← vision.HandLandmarksConnections.HAND_CONNECTI…, get_side
    # ← obtener_lado_espejado, mode ← args.mode, label, interval_ms ← args.sample_ms, folder ← args.output,
    # guide ← …». Asigna el resultado a «capture».
    capture=Capture(cv2,vision.HandLandmarksConnections.HAND_CONNECTIONS,obtener_lado_espejado,
                    # Pasa «GuidePanel(cv2, args.source)» a «Capture».
                    args.mode,label,args.sample_ms,args.output,GuidePanel(cv2,args.source))
    # Escribe en la salida «'Captura correctiva. M cambia modo, Enter esc…, flush=True». Llamadas de esta
    # línea → print('Captura correctiva. M cambia modo, Enter esc…, flush=True).
    print("Captura correctiva. M cambia modo, Enter escribe letra, C/Espacio captura. Solo landmarks.",flush=True)
    # Llama a «ejecutar_detector» con «capture.frame, 'Visual Control - Correcciones LSC70', num_manos=2,
    # procesar_tecla=capture.key, render_frame=capture.render, procesar_mouse=capture.mouse».
    ejecutar_detector(capture.frame,"Visual Control - Correcciones LSC70",num_manos=2,
                      # Pasa el argumento procesar_mouse = «capture.mouse» a «ejecutar_detector».
                      procesar_tecla=capture.key,render_frame=capture.render,procesar_mouse=capture.mouse)


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=="__main__":
    # Llama a «main» sin pasar argumentos.
    main()
