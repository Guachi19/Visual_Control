# Documentación original de detector_comun.py.
"""Captura de cámara y configuración compartida del detector de manos."""

# Carga time para usarlo en este ámbito.
import time

# Carga cv2 para usarlo en este ámbito.
import cv2
# Carga mediapipe como mp para usarlo en este ámbito.
import mediapipe as mp
# Importa python desde mediapipe.tasks.
from mediapipe.tasks import python
# Importa vision desde mediapipe.tasks.python.
from mediapipe.tasks.python import vision

# Importa MODELS_DIR desde core.paths.
from core.paths import MODELS_DIR

# Forma la ruta «MODELS_DIR / 'hand_landmarker.task'». Asigna el resultado a «RUTA_MODELO».
RUTA_MODELO = MODELS_DIR / "hand_landmarker.task"


# obtener_lado_espejado — Traduce la lateralidad del detector a la vista en espejo de las pruebas.
# Parámetro nombre_categoria → lateralidad devuelta por el detector.
# Llamadas directas según la ruta que se tome → {'Left': 'Der', 'Right': 'Izq'}.get.
# Retornos explícitos → {'Left': 'Der', 'Right': 'Izq'}.get(nombre_categoria, nombre_categoria).
def obtener_lado_espejado(nombre_categoria):
    # L16 · Documentación original de obtener_lado_espejado.
    # L18 · Parte del texto de varias líneas iniciado en la línea 16.
    # L19 · Parte del texto de varias líneas iniciado en la línea 16.
    # L20 · Parte del texto de varias líneas iniciado en la línea 16.
    # L22 · Parte del texto de varias líneas iniciado en la línea 16.
    # L23 · Parte del texto de varias líneas iniciado en la línea 16.
    # L24 · Parte del texto de varias líneas iniciado en la línea 16.
    # L25 · Parte del texto de varias líneas iniciado en la línea 16.
    """Convierte la lateralidad de MediaPipe en el lado visible tras el espejo.

    Args:
        nombre_categoria: Etiqueta de MediaPipe, normalmente ``Left`` o
            ``Right``.

    Returns:
        ``"Der"`` o ``"Izq"`` según el lado que aparece en la imagen espejada;
        devuelve la categoría original si no es una de las dos conocidas.
    """
    # Llama a «{'Left': 'Der', 'Right': 'Izq'}.get» con «nombre_categoria, nombre_categoria» y devuelve el
    # resultado.
    return {"Left": "Der", "Right": "Izq"}.get(
        # Pasa «nombre_categoria» a «{'Left': 'Der', 'Right': 'Izq'}.get».
        nombre_categoria,
        # Pasa «nombre_categoria» a «{'Left': 'Der', 'Right': 'Izq'}.get».
        nombre_categoria,
    # Termina la expresión abierta en las líneas anteriores.
    )


# ejecutar_camara — Abre la cámara, entrega cada imagen al procesador y libera los recursos al salir.
# Parámetro procesar_imagen → función que transforma cada imagen leída.
# Parámetro titulo_ventana → nombre de la ventana de OpenCV.
# Parámetro procesar_tecla por defecto None → función que responde a una pulsación.
# Parámetro debe_cerrar por defecto None → función que indica cuándo terminar la captura.
# Parámetro render_frame por defecto None → función que dibuja el fotograma.
# Parámetro procesar_mouse por defecto None → función que atiende los eventos del ratón.
# Llamadas directas según la ruta que se tome → cv2.VideoCapture, camara.isOpened, RuntimeError, camara.read,
# print, cv2.flip, procesar_imagen, render_frame, cv2.imshow, cv2.setMouseCallback, cv2.waitKey,
# procesar_tecla, debe_cerrar, ord, camara.release, cv2.destroyAllWindows.
# Al terminar normalmente devuelve None.
def ejecutar_camara(
    # Continúa la expresión de ejecutar_camara con «procesar_imagen,».
    procesar_imagen,
    # Continúa la expresión de ejecutar_camara con «titulo_ventana,».
    titulo_ventana,
    # Asigna a «procesar_tecla» el resultado de «None,».
    procesar_tecla=None,
    # Asigna a «debe_cerrar» el resultado de «None,».
    debe_cerrar=None,
    # Asigna a «render_frame» el resultado de «None,».
    render_frame=None,
    # Asigna a «procesar_mouse» el resultado de «None,».
    procesar_mouse=None,
# Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
):
    # L40 · Documentación original de ejecutar_camara.
    # L42 · Parte del texto de varias líneas iniciado en la línea 40.
    # L43 · Parte del texto de varias líneas iniciado en la línea 40.
    # L44 · Parte del texto de varias líneas iniciado en la línea 40.
    # L45 · Parte del texto de varias líneas iniciado en la línea 40.
    # L46 · Parte del texto de varias líneas iniciado en la línea 40.
    # L47 · Parte del texto de varias líneas iniciado en la línea 40.
    # L48 · Parte del texto de varias líneas iniciado en la línea 40.
    # L49 · Parte del texto de varias líneas iniciado en la línea 40.
    # L50 · Parte del texto de varias líneas iniciado en la línea 40.
    # L51 · Parte del texto de varias líneas iniciado en la línea 40.
    # L52 · Parte del texto de varias líneas iniciado en la línea 40.
    # L53 · Parte del texto de varias líneas iniciado en la línea 40.
    # L55 · Parte del texto de varias líneas iniciado en la línea 40.
    # L56 · Parte del texto de varias líneas iniciado en la línea 40.
    # L57 · Parte del texto de varias líneas iniciado en la línea 40.
    """Abre la cámara y procesa imágenes hasta recibir la tecla de salida.

    Args:
        procesar_imagen: Función que recibe cada imagen BGR ya espejada y puede
            modificarla para dibujar resultados.
        titulo_ventana: Texto que identifica la ventana de OpenCV.
        procesar_tecla: Función opcional que recibe el código de una tecla y
            devuelve ``True`` si la consumió. La tecla ``q`` no consumida cierra
            el programa.
        debe_cerrar: Función opcional sin argumentos que devuelve ``True``
            cuando el procesador solicita cerrar el bucle de cámara.
        render_frame: Composición opcional posterior al procesamiento; solo cambia
            la imagen mostrada, no la imagen enviada al detector.
        procesar_mouse: Callback opcional de OpenCV para clics en la ventana.

    Raises:
        RuntimeError: Si no se puede abrir la cámara.
    """
    # Abre la fuente de vídeo indicada mediante «cv2.VideoCapture» con «0». Asigna el resultado a «camara».
    camara = cv2.VideoCapture(0)
    # Entra en esta rama si se cumple «not camara.isOpened()».
    if not camara.isOpened():
        # Interrumpe el flujo y comunica «RuntimeError('No se pudo abrir la camara')».
        raise RuntimeError("No se pudo abrir la camara")

    # Evalúa la comparación «procesar_mouse is not None». Asigna el resultado a «callback_pendiente».
    callback_pendiente = procesar_mouse is not None
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Repite el bloque mientras se cumpla «True».
        while True:
            # Llama a «camara.read» sin pasar argumentos. Asigna el resultado a «(ok, imagen)».
            ok, imagen = camara.read()
            # Entra en esta rama si se cumple «not ok».
            if not ok:
                # Escribe en la salida «'No se pudo leer una imagen de la camara'». Llamadas de esta línea →
                # print('No se pudo leer una imagen de la camara').
                print("No se pudo leer una imagen de la camara")
                # Abandona el bucle más cercano.
                break

            # Refleja la imagen de la cámara mediante «cv2.flip» con «imagen, 1». Asigna el resultado a
            # «imagen».
            imagen = cv2.flip(imagen, 1)
            # Llama a «procesar_imagen» con «imagen».
            procesar_imagen(imagen)
            # Elige «render_frame(imagen)» si se cumple «render_frame is not None» y en otro caso usa
            # «imagen». Asigna el resultado a «mostrada».
            mostrada = render_frame(imagen) if render_frame is not None else imagen
            # Presenta la imagen en la ventana de diagnóstico mediante «cv2.imshow» con «titulo_ventana,
            # mostrada».
            cv2.imshow(titulo_ventana, mostrada)
            # Entra en esta rama si se cumple «callback_pendiente».
            if callback_pendiente:
                # Asigna «False» a «callback_pendiente».
                callback_pendiente = False
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Llama a «cv2.setMouseCallback» con «titulo_ventana, procesar_mouse».
                    cv2.setMouseCallback(titulo_ventana, procesar_mouse)
                # Atiende «cv2.error» en esta rama.
                except cv2.error as exc:
                    # Escribe en la salida «f'No se pudo activar el mouse de la ventana: …». Llamadas de esta
                    # línea → print(f'No se pudo activar el mouse de la ventana: …).
                    print(f"No se pudo activar el mouse de la ventana: {exc}")

            # Opera con «cv2.waitKey(1)» y «255». Asigna el resultado a «tecla».
            tecla = cv2.waitKey(1) & 0xFF
            # Elige «procesar_tecla(tecla)» si se cumple «procesar_tecla» y en otro caso usa «False». Asigna
            # el resultado a «tecla_consumida».
            tecla_consumida = procesar_tecla(tecla) if procesar_tecla else False
            # Elige «debe_cerrar()» si se cumple «debe_cerrar» y en otro caso usa «False». Asigna el resultado
            # a «cierre_solicitado».
            cierre_solicitado = debe_cerrar() if debe_cerrar else False
            # Entra en esta rama si se cumple «cierre_solicitado or (tecla == ord('q') and (not
            # tecla_consumida))».
            if cierre_solicitado or (tecla == ord("q") and not tecla_consumida):
                # Abandona el bucle más cercano.
                break
    # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
    finally:
        # Llama a «camara.release» sin pasar argumentos.
        camara.release()
        # Cierra las ventanas abiertas por OpenCV mediante «cv2.destroyAllWindows».
        cv2.destroyAllWindows()


# ejecutar_detector — Crea el detector MediaPipe con el número de manos solicitado y lo conecta al bucle de
# cámara.
# Parámetro procesar_imagen → se acepta para mantener la firma de la llamada.
# Parámetro titulo_ventana → nombre de la ventana de OpenCV.
# Parámetro num_manos por defecto 2 → límite de manos a detectar.
# Parámetro procesar_tecla por defecto None → función que responde a una pulsación.
# Parámetro debe_cerrar por defecto None → función que indica cuándo terminar la captura.
# Parámetro render_frame por defecto None → función que dibuja el fotograma.
# Parámetro procesar_mouse por defecto None → función que atiende los eventos del ratón.
# Llamadas directas según la ruta que se tome → RUTA_MODELO.is_file, FileNotFoundError,
# vision.HandLandmarkerOptions, python.BaseOptions, str, vision.HandLandmarker.create_from_options,
# ejecutar_camara.
# Al terminar normalmente devuelve None.
def ejecutar_detector(
    # Continúa la expresión de ejecutar_detector con «procesar_imagen,».
    procesar_imagen,
    # Continúa la expresión de ejecutar_detector con «titulo_ventana,».
    titulo_ventana,
    # Asigna a «num_manos» el resultado de «2,».
    num_manos=2,
    # Asigna a «procesar_tecla» el resultado de «None,».
    procesar_tecla=None,
    # Asigna a «debe_cerrar» el resultado de «None,».
    debe_cerrar=None,
    # Asigna a «render_frame» el resultado de «None,».
    render_frame=None,
    # Asigna a «procesar_mouse» el resultado de «None,».
    procesar_mouse=None,
# Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
):
    # L100 · Documentación original de ejecutar_detector.
    # L102 · Parte del texto de varias líneas iniciado en la línea 100.
    # L103 · Parte del texto de varias líneas iniciado en la línea 100.
    # L104 · Parte del texto de varias líneas iniciado en la línea 100.
    # L105 · Parte del texto de varias líneas iniciado en la línea 100.
    # L106 · Parte del texto de varias líneas iniciado en la línea 100.
    # L107 · Parte del texto de varias líneas iniciado en la línea 100.
    # L108 · Parte del texto de varias líneas iniciado en la línea 100.
    # L109 · Parte del texto de varias líneas iniciado en la línea 100.
    # L110 · Parte del texto de varias líneas iniciado en la línea 100.
    # L112 · Parte del texto de varias líneas iniciado en la línea 100.
    # L113 · Parte del texto de varias líneas iniciado en la línea 100.
    # L114 · Parte del texto de varias líneas iniciado en la línea 100.
    """Ejecuta MediaPipe en cada imagen y entrega resultados al procesador.

    Args:
        procesar_imagen: Callback con firma ``(imagen, resultados)`` para
            procesar cada frame y sus landmarks.
        titulo_ventana: Título de la ventana de cámara.
        num_manos: Máximo de manos que MediaPipe buscará simultáneamente.
        procesar_tecla: Callback opcional de teclado, reenviado a
            :func:`ejecutar_camara`.
        debe_cerrar: Callback opcional de cierre, reenviado a
            :func:`ejecutar_camara`.

    Raises:
        FileNotFoundError: Si falta el modelo local ``hand_landmarker.task``.
    """
    # Entra en esta rama si se cumple «not RUTA_MODELO.is_file()».
    if not RUTA_MODELO.is_file():
        # Interrumpe el flujo y comunica «FileNotFoundError(f'No se encontro el modelo de manos:
        # {RUTA_MODELO}\nColoca el modelo …».
        raise FileNotFoundError(
            # Pasa «f'No se encontro el modelo de manos: {RUTA_MODELO}\nColoca el mod…» a «FileNotFoundError».
            f"No se encontro el modelo de manos: {RUTA_MODELO}\n"
            # Continúa la expresión de ejecutar_detector con «"Coloca el modelo en models/ y ejecuta python
            # main.py mano."».
            "Coloca el modelo en models/ y ejecuta python main.py mano."
        # Termina la expresión abierta en las líneas anteriores.
        )

    # Llama a «vision.HandLandmarkerOptions» con «base_options=python.BaseOptions(model_asset_path=str(RUT…,
    # running_mode=vision.RunningMode.VIDEO, num_hands=num_manos». Asigna el resultado a «opciones».
    opciones = vision.HandLandmarkerOptions(
        # Pasa el argumento base_options = «python.BaseOptions(model_asset_path=str(RUTA_MODELO))» a
        # «vision.HandLandmarkerOptions».
        base_options=python.BaseOptions(model_asset_path=str(RUTA_MODELO)),
        # Pasa el argumento running_mode = «vision.RunningMode.VIDEO» a «vision.HandLandmarkerOptions».
        running_mode=vision.RunningMode.VIDEO,
        # Pasa el argumento num_hands = «num_manos» a «vision.HandLandmarkerOptions».
        num_hands=num_manos,
    # Termina la expresión abierta en las líneas anteriores.
    )

    # Usa «vision.HandLandmarker.create_from_options(opciones)» durante el bloque y ejecuta su salida incluso
    # si hay un error.
    with vision.HandLandmarker.create_from_options(opciones) as detector:
        # ejecutar_detector.procesar_con_detector — Prepara la entrada del detector y pasa imagen y resultados
        # al procesador específico.
        # Parámetro imagen → fotograma que se procesa.
        # Llamadas directas según la ruta que se tome → cv2.cvtColor, mp.Image, time.monotonic_ns,
        # detector.detect_for_video, procesar_imagen.
        # Al terminar normalmente devuelve None.
        def procesar_con_detector(imagen):
            # Documentación original de ejecutar_detector.procesar_con_detector.
            """Calcula landmarks del frame y los entrega al callback."""
            # Convierte los canales de color al formato de destino mediante «cv2.cvtColor» con «imagen,
            # cv2.COLOR_BGR2RGB». Asigna el resultado a «imagen_rgb».
            imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)
            # Llama a «mp.Image» con «image_format=mp.ImageFormat.SRGB, data=imagen_rgb». Asigna el resultado
            # a «entrada».
            entrada = mp.Image(
                # Pasa el argumento image_format = «mp.ImageFormat.SRGB» a «mp.Image».
                image_format=mp.ImageFormat.SRGB,
                # Pasa el argumento data = «imagen_rgb» a «mp.Image».
                data=imagen_rgb,
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Aplica división entera a «time.monotonic_ns()» y «1000000». Asigna el resultado a «tiempo_ms».
            tiempo_ms = time.monotonic_ns() // 1_000_000
            # Obtiene las manos del fotograma con su marca de tiempo mediante «detector.detect_for_video» con
            # «entrada, tiempo_ms». Asigna el resultado a «resultados».
            resultados = detector.detect_for_video(entrada, tiempo_ms)
            # Llama a «procesar_imagen» con «imagen, resultados».
            procesar_imagen(imagen, resultados)

        # Llama a «ejecutar_camara» con «procesar_con_detector, titulo_ventana, procesar_tecla=procesar_tecla,
        # debe_cerrar=debe_cerrar, render_frame=render_frame, procesar_mouse=procesar_mouse».
        ejecutar_camara(
            # Pasa «procesar_con_detector» a «ejecutar_camara».
            procesar_con_detector,
            # Pasa «titulo_ventana» a «ejecutar_camara».
            titulo_ventana,
            # Pasa el argumento procesar_tecla = «procesar_tecla» a «ejecutar_camara».
            procesar_tecla=procesar_tecla,
            # Pasa el argumento debe_cerrar = «debe_cerrar» a «ejecutar_camara».
            debe_cerrar=debe_cerrar,
            # Pasa el argumento render_frame = «render_frame» a «ejecutar_camara».
            render_frame=render_frame,
            # Pasa el argumento procesar_mouse = «procesar_mouse» a «ejecutar_camara».
            procesar_mouse=procesar_mouse,
        # Termina la expresión abierta en las líneas anteriores.
        )
