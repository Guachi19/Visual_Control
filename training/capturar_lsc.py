# Documentación original de capturar_lsc.py.
"""Captura ejemplos etiquetados de la mano derecha para el alfabeto LSC."""

# Carga csv para usarlo en este ámbito.
import csv
# Importa Counter desde collections.
from collections import Counter

# Carga cv2 para usarlo en este ámbito.
import cv2
# Importa vision desde mediapipe.tasks.python.
from mediapipe.tasks.python import vision

# Importa ejecutar_detector, obtener_lado_espejado desde core.detector_comun.
from core.detector_comun import ejecutar_detector, obtener_lado_espejado
# Importa normalizar_landmarks desde application.lsc.lsc_clasificador.
from application.lsc.lsc_clasificador import normalizar_landmarks

# Importa COLUMNAS, RUTA_DATOS desde training.dataset.
from training.dataset import COLUMNAS, RUTA_DATOS


# CapturadorLSC — Administra la captura de ejemplos estáticos para el CSV clásico.
# Métodos definidos aquí → __init__, cargar_conteos_existentes, procesar_imagen, procesar_tecla.
class CapturadorLSC:
    # Documentación original de CapturadorLSC.
    """Mantiene etiqueta, conteos y landmarks durante una sesión de captura."""

    # CapturadorLSC.__init__ — Prepara etiquetas, estado y conteos de muestras.
    # Parámetro writer → escritor que añade las filas al conjunto de datos.
    # Parámetro archivo → archivo abierto que recibe las muestras.
    # Puede modificar self.writer, self.archivo, self.etiqueta, self.editando_etiqueta, self.texto_etiqueta,
    # self.landmarks_actuales, self.confianza_actual, self.conteos, self.estado.
    # Llamadas directas según la ruta que se tome → Counter, self.cargar_conteos_existentes.
    # Al terminar normalmente devuelve None.
    def __init__(self, writer, archivo):
        # L19 · Documentación original de CapturadorLSC.__init__.
        # L21 · Parte del texto de varias líneas iniciado en la línea 19.
        # L22 · Parte del texto de varias líneas iniciado en la línea 19.
        # L23 · Parte del texto de varias líneas iniciado en la línea 19.
        # L24 · Parte del texto de varias líneas iniciado en la línea 19.
        # L25 · Parte del texto de varias líneas iniciado en la línea 19.
        """Prepara el capturador y carga los conteos guardados previamente.

        Args:
            writer: Escritor CSV que recibe cada nuevo ejemplo.
            archivo: Archivo CSV abierto en modo anexar, que se vacía tras
                guardar cada fila para conservar los datos ante un cierre.
        """
        # Asigna a «self.writer» la referencia actual de «writer».
        self.writer = writer
        # Asigna a «self.archivo» la referencia actual de «archivo».
        self.archivo = archivo
        # Asigna «''» a «self.etiqueta».
        self.etiqueta = ""
        # Asigna «False» a «self.editando_etiqueta».
        self.editando_etiqueta = False
        # Asigna «''» a «self.texto_etiqueta».
        self.texto_etiqueta = ""
        # Deja «self.landmarks_actuales» sin un valor activo (None).
        self.landmarks_actuales = None
        # Asigna «0.0» a «self.confianza_actual».
        self.confianza_actual = 0.0
        # Llama a «Counter» sin pasar argumentos. Asigna el resultado a «self.conteos».
        self.conteos = Counter()
        # Asigna «'Enter: etiqueta | C: capturar | Q: salir'» a «self.estado».
        self.estado = "Enter: etiqueta | C: capturar | Q: salir"
        # Llama a «self.cargar_conteos_existentes» sin pasar argumentos.
        self.cargar_conteos_existentes()

    # CapturadorLSC.cargar_conteos_existentes — Reconstruye los conteos al reabrir un dataset existente.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → RUTA_DATOS.is_file, RUTA_DATOS.stat, RUTA_DATOS.open,
    # csv.DictReader, ValueError, self.conteos.update.
    # Retornos explícitos → None.
    def cargar_conteos_existentes(self):
        # Documentación original de CapturadorLSC.cargar_conteos_existentes.
        """Lee cuántos ejemplos hay por etiqueta y valida el encabezado."""
        # Entra en esta rama si se cumple «not RUTA_DATOS.is_file() or RUTA_DATOS.stat().st_size == 0».
        if not RUTA_DATOS.is_file() or RUTA_DATOS.stat().st_size == 0:
            # Termina la función en este punto y devuelve None.
            return

        # Usa «RUTA_DATOS.open('r', newline='', encoding='utf-8')» durante el bloque y ejecuta su salida
        # incluso si hay un error.
        with RUTA_DATOS.open("r", newline="", encoding="utf-8") as entrada:
            # Llama a «csv.DictReader» con «entrada». Asigna el resultado a «lector».
            lector = csv.DictReader(entrada)
            # Entra en esta rama si se cumple «lector.fieldnames != COLUMNAS».
            if lector.fieldnames != COLUMNAS:
                # Interrumpe el flujo y comunica «ValueError(f'El formato de {RUTA_DATOS.name} no coincide con
                # el formato actual. Renombr…».
                raise ValueError(
                    # Pasa «f'El formato de {RUTA_DATOS.name} no coincide con el formato actu…» a
                    # «ValueError».
                    f"El formato de {RUTA_DATOS.name} no coincide con el "
                    # Continúa la expresión de CapturadorLSC.cargar_conteos_existentes con «"formato actual.
                    # Renombra o mueve ese archivo antes "».
                    "formato actual. Renombra o mueve ese archivo antes "
                    # Continúa la expresión de CapturadorLSC.cargar_conteos_existentes con «"de iniciar una
                    # nueva captura."».
                    "de iniciar una nueva captura."
                # Termina la expresión abierta en las líneas anteriores.
                )
            # Llama a «self.conteos.update» con «(fila['etiqueta'] for fila in lector)».
            self.conteos.update(fila["etiqueta"] for fila in lector)

    # CapturadorLSC.procesar_imagen — Transforma la detección y guarda ejemplos cuando la captura está activa.
    # Parámetro imagen → fotograma que se procesa.
    # Parámetro resultados → resultado del detector de manos.
    # Puede modificar self.landmarks_actuales, self.confianza_actual.
    # Llamadas directas según la ruta que se tome → enumerate, obtener_lado_espejado, normalizar_landmarks,
    # cv2.line, int, cv2.circle, cv2.putText.
    # Al terminar normalmente devuelve None.
    def procesar_imagen(self, imagen, resultados):
        # L53 · Documentación original de CapturadorLSC.procesar_imagen.
        # L55 · Parte del texto de varias líneas iniciado en la línea 53.
        # L56 · Parte del texto de varias líneas iniciado en la línea 53.
        # L57 · Parte del texto de varias líneas iniciado en la línea 53.
        # L58 · Parte del texto de varias líneas iniciado en la línea 53.
        """Actualiza landmarks de la mano derecha y dibuja el estado actual.

        Args:
            imagen: Frame BGR sobre el que se dibuja la vista de captura.
            resultados: Landmarks y lateralidad detectados por MediaPipe.
        """
        # Lee de «imagen.shape» la selección «:2». Asigna el resultado a «(alto, ancho)».
        alto, ancho = imagen.shape[:2]
        # Deja «self.landmarks_actuales» sin un valor activo (None).
        self.landmarks_actuales = None
        # Asigna «0.0» a «self.confianza_actual».
        self.confianza_actual = 0.0
        # Asigna «False» a «mano_derecha_detectada».
        mano_derecha_detectada = False

        # Recorre «enumerate(resultados.hand_landmarks)» y asigna cada elemento a «(indice, puntos_mano)».
        for indice, puntos_mano in enumerate(resultados.hand_landmarks):
            # Lee de «resultados.handedness[indice]» la selección «0». Asigna el resultado a «categoria».
            categoria = resultados.handedness[indice][0]
            # Entra en esta rama si se cumple «obtener_lado_espejado(categoria.category_name) != 'Der'».
            if obtener_lado_espejado(categoria.category_name) != "Der":
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue

            # Asigna «True» a «mano_derecha_detectada».
            mano_derecha_detectada = True
            # Llama a «normalizar_landmarks» con «puntos_mano, ancho, alto». Asigna el resultado a
            # «self.landmarks_actuales».
            self.landmarks_actuales = normalizar_landmarks(
                # Pasa «puntos_mano» a «normalizar_landmarks».
                puntos_mano,
                # Pasa «ancho» a «normalizar_landmarks».
                ancho,
                # Pasa «alto» a «normalizar_landmarks».
                alto,
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Asigna a «self.confianza_actual» la referencia actual de «categoria.score».
            self.confianza_actual = categoria.score

            # Recorre «vision.HandLandmarksConnections.HAND_CONNECTIONS» y asigna cada elemento a «conexion».
            for conexion in vision.HandLandmarksConnections.HAND_CONNECTIONS:
                # Lee de «puntos_mano» la selección «conexion.start». Asigna el resultado a «inicio».
                inicio = puntos_mano[conexion.start]
                # Lee de «puntos_mano» la selección «conexion.end». Asigna el resultado a «fin».
                fin = puntos_mano[conexion.end]
                # Llama a «cv2.line» con «imagen, (int(inicio.x * ancho), int(inicio.y * alto)), (int(fin.x *
                # ancho), int(fin.y * alto)), (0, 255, 0), 2».
                cv2.line(
                    # Pasa «imagen» a «cv2.line».
                    imagen,
                    # Pasa «(int(inicio.x * ancho), int(inicio.y * alto))» a «cv2.line».
                    (int(inicio.x * ancho), int(inicio.y * alto)),
                    # Pasa «(int(fin.x * ancho), int(fin.y * alto))» a «cv2.line».
                    (int(fin.x * ancho), int(fin.y * alto)),
                    # Pasa «(0, 255, 0)» a «cv2.line».
                    (0, 255, 0),
                    # Pasa «2» a «cv2.line».
                    2,
                # Termina la expresión abierta en las líneas anteriores.
                )

            # Recorre «puntos_mano» y asigna cada elemento a «punto».
            for punto in puntos_mano:
                # Llama a «cv2.circle» con «imagen, (int(punto.x * ancho), int(punto.y * alto)), 5, (0, 0,
                # 255), cv2.FILLED».
                cv2.circle(
                    # Pasa «imagen» a «cv2.circle».
                    imagen,
                    # Pasa «(int(punto.x * ancho), int(punto.y * alto))» a «cv2.circle».
                    (int(punto.x * ancho), int(punto.y * alto)),
                    # Pasa «5» a «cv2.circle».
                    5,
                    # Pasa «(0, 0, 255)» a «cv2.circle».
                    (0, 0, 255),
                    # Pasa «cv2.FILLED» a «cv2.circle».
                    cv2.FILLED,
                # Termina la expresión abierta en las líneas anteriores.
                )
            # Abandona el bucle más cercano.
            break

        # Elige «'Mano derecha detectada'» si se cumple «mano_derecha_detectada» y en otro caso usa «'No se
        # detecta la mano derecha'». Asigna el resultado a «texto_mano».
        texto_mano = (
            # Continúa la expresión de CapturadorLSC.procesar_imagen con «"Mano derecha detectada"».
            "Mano derecha detectada"
            # Continúa la expresión de CapturadorLSC.procesar_imagen con «if mano_derecha_detectada».
            if mano_derecha_detectada
            # Continúa la expresión de CapturadorLSC.procesar_imagen con «else "No se detecta la mano
            # derecha"».
            else "No se detecta la mano derecha"
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, texto_mano, (20, 35),
        # cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «texto_mano» a «cv2.putText».
            texto_mano,
            # Pasa «(20, 35)» a «cv2.putText».
            (20, 35),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.7» a «cv2.putText».
            0.7,
            # Pasa «(0, 255, 0)» a «cv2.putText».
            (0, 255, 0),
            # Pasa «2» a «cv2.putText».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Elige «f'Escribiendo etiqueta: {self.texto_etiqueta}_'» si se cumple «self.editando_etiqueta» y en
        # otro caso usa «f"Etiqueta: {self.etiqueta or '(sin seleccionar)'}"». Asigna el resultado a
        # «texto_etiqueta».
        texto_etiqueta = (
            # Continúa la expresión de CapturadorLSC.procesar_imagen con «f"Escribiendo etiqueta:
            # {self.texto_etiqueta}_"».
            f"Escribiendo etiqueta: {self.texto_etiqueta}_"
            # Continúa la expresión de CapturadorLSC.procesar_imagen con «if self.editando_etiqueta».
            if self.editando_etiqueta
            # Continúa la expresión de CapturadorLSC.procesar_imagen con «else f"Etiqueta: {self.etiqueta or
            # '(sin seleccionar)'}"».
            else f"Etiqueta: {self.etiqueta or '(sin seleccionar)'}"
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, texto_etiqueta, (20, 70),
        # cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «texto_etiqueta» a «cv2.putText».
            texto_etiqueta,
            # Pasa «(20, 70)» a «cv2.putText».
            (20, 70),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.7» a «cv2.putText».
            0.7,
            # Pasa «(255, 255, 0)» a «cv2.putText».
            (255, 255, 0),
            # Pasa «2» a «cv2.putText».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Ejemplos guardados:
        # {self.conteos[self.etiq…, (20, 105), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «f'Ejemplos guardados: {self.conteos[self.etiqueta]}'» a «cv2.putText».
            f"Ejemplos guardados: {self.conteos[self.etiqueta]}",
            # Pasa «(20, 105)» a «cv2.putText».
            (20, 105),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.7» a «cv2.putText».
            0.7,
            # Pasa «(255, 255, 0)» a «cv2.putText».
            (255, 255, 0),
            # Pasa «2» a «cv2.putText».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, self.estado[:70], (20,
        # alto - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «self.estado[:70]» a «cv2.putText».
            self.estado[:70],
            # Pasa «(20, alto - 20)» a «cv2.putText».
            (20, alto - 20),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.55» a «cv2.putText».
            0.55,
            # Pasa «(255, 255, 255)» a «cv2.putText».
            (255, 255, 255),
            # Pasa «2» a «cv2.putText».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )

    # CapturadorLSC.procesar_tecla — Interpreta la tecla que elige la etiqueta o cambia la captura.
    # Parámetro tecla → tecla que se acaba de pulsar.
    # Puede modificar self.etiqueta, self.estado, self.texto_etiqueta, self.editando_etiqueta.
    # Llamadas directas según la ruta que se tome → self.texto_etiqueta.strip().lower,
    # self.texto_etiqueta.strip, ord, len, chr, caracter.isalnum, self.writer.writerow, self.archivo.flush.
    # Retornos explícitos → True o False.
    def procesar_tecla(self, tecla):
        # L146 · Documentación original de CapturadorLSC.procesar_tecla.
        # L148 · Parte del texto de varias líneas iniciado en la línea 146.
        # L149 · Parte del texto de varias líneas iniciado en la línea 146.
        # L150 · Parte del texto de varias líneas iniciado en la línea 146.
        # L152 · Parte del texto de varias líneas iniciado en la línea 146.
        # L153 · Parte del texto de varias líneas iniciado en la línea 146.
        # L154 · Parte del texto de varias líneas iniciado en la línea 146.
        """Edita la etiqueta o guarda el ejemplo según la tecla recibida.

        Args:
            tecla: Código de tecla de OpenCV; Enter edita/acepta etiqueta,
                ``C`` captura y ``Esc`` cancela la edición.

        Returns:
            ``True`` si la tecla fue consumida por el capturador.
        """
        # Entra en esta rama si se cumple «self.editando_etiqueta».
        if self.editando_etiqueta:
            # Entra en esta rama si se cumple «tecla in (10, 13)».
            if tecla in (10, 13):
                # Llama a «self.texto_etiqueta.strip().lower» sin pasar argumentos. Asigna el resultado a
                # «etiqueta».
                etiqueta = self.texto_etiqueta.strip().lower()
                # Entra en esta rama si se cumple «etiqueta».
                if etiqueta:
                    # Asigna a «self.etiqueta» la referencia actual de «etiqueta».
                    self.etiqueta = etiqueta
                    # Forma el texto sustituyendo las expresiones entre llaves en «f'Etiqueta seleccionada:
                    # {etiqueta}'». Asigna el resultado a «self.estado».
                    self.estado = f"Etiqueta seleccionada: {etiqueta}"
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Asigna «'Etiqueta vacia; escribe una y pulsa Enter'» a «self.estado».
                    self.estado = "Etiqueta vacia; escribe una y pulsa Enter"
                # Asigna «''» a «self.texto_etiqueta».
                self.texto_etiqueta = ""
                # Asigna «False» a «self.editando_etiqueta».
                self.editando_etiqueta = False
                # Entrega «True» al código que llamó a la función.
                return True
            # Entra en esta rama si se cumple «tecla == 27».
            if tecla == 27:
                # Asigna «''» a «self.texto_etiqueta».
                self.texto_etiqueta = ""
                # Asigna «False» a «self.editando_etiqueta».
                self.editando_etiqueta = False
                # Asigna «'Edicion de etiqueta cancelada'» a «self.estado».
                self.estado = "Edicion de etiqueta cancelada"
                # Entrega «True» al código que llamó a la función.
                return True
            # Entra en esta rama si se cumple «tecla in (8, 127)».
            if tecla in (8, 127):
                # Lee de «self.texto_etiqueta» la selección «:-1». Asigna el resultado a
                # «self.texto_etiqueta».
                self.texto_etiqueta = self.texto_etiqueta[:-1]
                # Entrega «True» al código que llamó a la función.
                return True
            # Entra en esta rama si se cumple «tecla in (ord('['), 241) and len(self.texto_etiqueta) < 30».
            if tecla in (ord("["), 241) and len(self.texto_etiqueta) < 30:
                # Suma o incorpora «'ñ'» y actualiza «self.texto_etiqueta».
                self.texto_etiqueta += "ñ"
                # Entrega «True» al código que llamó a la función.
                return True
            # Entra en esta rama si se cumple «32 <= tecla <= 126 and len(self.texto_etiqueta) < 30».
            if 32 <= tecla <= 126 and len(self.texto_etiqueta) < 30:
                # Llama a «chr» con «tecla». Asigna el resultado a «caracter».
                caracter = chr(tecla)
                # Entra en esta rama si se cumple «caracter.isalnum() or caracter in ' _-'».
                if caracter.isalnum() or caracter in " _-":
                    # Suma o incorpora «caracter» y actualiza «self.texto_etiqueta».
                    self.texto_etiqueta += caracter
                # Entrega «True» al código que llamó a la función.
                return True
            # Entrega «True» al código que llamó a la función.
            return True

        # Entra en esta rama si se cumple «tecla in (10, 13)».
        if tecla in (10, 13):
            # Asigna «True» a «self.editando_etiqueta».
            self.editando_etiqueta = True
            # Asigna «''» a «self.texto_etiqueta».
            self.texto_etiqueta = ""
            # Asigna «'Escribe etiqueta; [ = ñ; Enter guarda; Esc cancela'» a «self.estado».
            self.estado = "Escribe etiqueta; [ = ñ; Enter guarda; Esc cancela"
            # Entrega «True» al código que llamó a la función.
            return True

        # Entra en esta rama si se cumple «tecla == ord('c')».
        if tecla == ord("c"):
            # Entra en esta rama si se cumple «not self.etiqueta».
            if not self.etiqueta:
                # Asigna «'Primero define una etiqueta con Enter'» a «self.estado».
                self.estado = "Primero define una etiqueta con Enter"
            # Si las ramas anteriores fallaron, comprueba «self.landmarks_actuales is None».
            elif self.landmarks_actuales is None:
                # Asigna «'No hay mano derecha visible para capturar'» a «self.estado».
                self.estado = "No hay mano derecha visible para capturar"
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Llama a «self.writer.writerow» con «[self.etiqueta, f'{self.confianza_actual:.6f}…».
                self.writer.writerow(
                    # Pasa «[self.etiqueta, f'{self.confianza_actual:.6f}', *(f'{valor:.8f}' …» a
                    # «self.writer.writerow».
                    [
                        # Continúa la expresión de CapturadorLSC.procesar_tecla con «self.etiqueta,».
                        self.etiqueta,
                        # Continúa la expresión de CapturadorLSC.procesar_tecla con
                        # «f"{self.confianza_actual:.6f}",».
                        f"{self.confianza_actual:.6f}",
                        # Continúa la expresión de CapturadorLSC.procesar_tecla con «*(».
                        *(
                            # Continúa la expresión de CapturadorLSC.procesar_tecla con «f"{valor:.8f}"».
                            f"{valor:.8f}"
                            # Continúa la expresión de CapturadorLSC.procesar_tecla con «for valor in
                            # self.landmarks_actuales».
                            for valor in self.landmarks_actuales
                        # Termina la expresión abierta en las líneas anteriores.
                        ),
                    # Termina la expresión abierta en las líneas anteriores.
                    ]
                # Termina la expresión abierta en las líneas anteriores.
                )
                # Llama a «self.archivo.flush» sin pasar argumentos.
                self.archivo.flush()
                # Suma o incorpora «1» y actualiza «self.conteos[self.etiqueta]».
                self.conteos[self.etiqueta] += 1
                # Forma el texto sustituyendo las expresiones entre llaves en «f'Ejemplo guardado para
                # {self.etiqueta}'». Asigna el resultado a «self.estado».
                self.estado = f"Ejemplo guardado para {self.etiqueta}"
            # Entrega «True» al código que llamó a la función.
            return True

        # Entrega «False» al código que llamó a la función.
        return False


# iniciar_captura — Prepara la adquisición de muestras para la letra elegida.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → RUTA_DATOS.parent.mkdir, RUTA_DATOS.exists, RUTA_DATOS.stat,
# RUTA_DATOS.open, csv.reader, next, ValueError, csv.writer, writer.writerow, archivo.flush, CapturadorLSC,
# ejecutar_detector.
# Al terminar normalmente devuelve None.
def iniciar_captura():
    # L215 · Documentación original de iniciar_captura.
    # L217 · Parte del texto de varias líneas iniciado en la línea 215.
    # L218 · Parte del texto de varias líneas iniciado en la línea 215.
    # L219 · Parte del texto de varias líneas iniciado en la línea 215.
    """Valida o crea el CSV y abre la cámara para capturar ejemplos LSC.

    Los landmarks se guardan localmente en ``datos_lsc.csv``; no se guardan
    fotogramas ni imágenes.
    """
    # Crea el directorio que recibirá los archivos mediante «RUTA_DATOS.parent.mkdir» con «parents=True,
    # exist_ok=True».
    RUTA_DATOS.parent.mkdir(parents=True, exist_ok=True)
    # Evalúa de izquierda a derecha «RUTA_DATOS.exists() and RUTA_DATOS.stat().st_size > 0» hasta el primer
    # valor falso. Asigna el resultado a «archivo_existe».
    archivo_existe = RUTA_DATOS.exists() and RUTA_DATOS.stat().st_size > 0
    # Entra en esta rama si se cumple «archivo_existe».
    if archivo_existe:
        # Usa «RUTA_DATOS.open('r', newline='', encoding='utf-8')» durante el bloque y ejecuta su salida
        # incluso si hay un error.
        with RUTA_DATOS.open("r", newline="", encoding="utf-8") as entrada:
            # Llama a «csv.reader» con «entrada». Asigna el resultado a «lector».
            lector = csv.reader(entrada)
            # Entra en esta rama si se cumple «next(lector, []) != COLUMNAS».
            if next(lector, []) != COLUMNAS:
                # Interrumpe el flujo y comunica «ValueError(f'El formato de {RUTA_DATOS.name} no coincide con
                # el capturador. Renombra o …».
                raise ValueError(
                    # Pasa «f'El formato de {RUTA_DATOS.name} no coincide con el capturador. …» a
                    # «ValueError».
                    f"El formato de {RUTA_DATOS.name} no coincide con el "
                    # Continúa la expresión de iniciar_captura con «"capturador. Renombra o mueve ese archivo
                    # para iniciar "».
                    "capturador. Renombra o mueve ese archivo para iniciar "
                    # Continúa la expresión de iniciar_captura con «"una captura nueva."».
                    "una captura nueva."
                # Termina la expresión abierta en las líneas anteriores.
                )

    # Usa «RUTA_DATOS.open('a', newline='', encoding='utf-8')» durante el bloque y ejecuta su salida incluso
    # si hay un error.
    with RUTA_DATOS.open("a", newline="", encoding="utf-8") as archivo:
        # Llama a «csv.writer» con «archivo». Asigna el resultado a «writer».
        writer = csv.writer(archivo)
        # Entra en esta rama si se cumple «not archivo_existe».
        if not archivo_existe:
            # Llama a «writer.writerow» con «COLUMNAS».
            writer.writerow(COLUMNAS)
            # Llama a «archivo.flush» sin pasar argumentos.
            archivo.flush()

        # Llama a «CapturadorLSC» con «writer, archivo». Asigna el resultado a «capturador».
        capturador = CapturadorLSC(writer, archivo)
        # Llama a «ejecutar_detector» con «capturador.procesar_imagen, 'Captura local de landmarks LSC',
        # num_manos=2, procesar_tecla=capturador.procesar_tecla».
        ejecutar_detector(
            # Pasa «capturador.procesar_imagen» a «ejecutar_detector».
            capturador.procesar_imagen,
            # Pasa «'Captura local de landmarks LSC'» a «ejecutar_detector».
            "Captura local de landmarks LSC",
            # Pasa el argumento num_manos = «2» a «ejecutar_detector».
            num_manos=2,
            # Pasa el argumento procesar_tecla = «capturador.procesar_tecla» a «ejecutar_detector».
            procesar_tecla=capturador.procesar_tecla,
        # Termina la expresión abierta en las líneas anteriores.
        )


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «iniciar_captura» sin pasar argumentos.
    iniciar_captura()
