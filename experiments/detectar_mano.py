# Documentación original de detectar_mano.py.
"""Ejemplo de detección y dibujo de una sola mano con MediaPipe."""

# Carga cv2 para usarlo en este ámbito.
import cv2
# Importa vision desde mediapipe.tasks.python.
from mediapipe.tasks.python import vision

# Importa ejecutar_detector desde core.detector_comun.
from core.detector_comun import ejecutar_detector


# procesar_imagen — Marca los puntos de la mano para comprobar la detección sin ejecutar acciones del
# escritorio.
# Parámetro imagen → fotograma que se procesa.
# Parámetro resultados → resultado del detector de manos.
# Llamadas directas según la ruta que se tome → int, cv2.line, cv2.circle, cv2.putText.
# Al terminar normalmente devuelve None.
def procesar_imagen(imagen, resultados):
    # L10 · Documentación original de procesar_imagen.
    # L12 · Parte del texto de varias líneas iniciado en la línea 10.
    # L13 · Parte del texto de varias líneas iniciado en la línea 10.
    # L14 · Parte del texto de varias líneas iniciado en la línea 10.
    # L15 · Parte del texto de varias líneas iniciado en la línea 10.
    """Dibuja los landmarks detectados en el frame.

    Args:
        imagen: Frame BGR sobre el que se dibuja.
        resultados: Resultado de MediaPipe para el frame actual.
    """
    # Lee de «imagen.shape» la selección «:2». Asigna el resultado a «(alto, ancho)».
    alto, ancho = imagen.shape[:2]
    # Recorre «resultados.hand_landmarks» y asigna cada elemento a «puntos_mano».
    for puntos_mano in resultados.hand_landmarks:
        # Recorre «vision.HandLandmarksConnections.HAND_CONNECTIONS» y asigna cada elemento a «conexion».
        for conexion in vision.HandLandmarksConnections.HAND_CONNECTIONS:
            # Lee de «puntos_mano» la selección «conexion.start». Asigna el resultado a «inicio».
            inicio = puntos_mano[conexion.start]
            # Lee de «puntos_mano» la selección «conexion.end». Asigna el resultado a «fin».
            fin = puntos_mano[conexion.end]
            # Usa «(int(inicio.x * ancho), int(inicio.y * alto))». Asigna el resultado a «inicio_px».
            inicio_px = (int(inicio.x * ancho), int(inicio.y * alto))
            # Usa «(int(fin.x * ancho), int(fin.y * alto))». Asigna el resultado a «fin_px».
            fin_px = (int(fin.x * ancho), int(fin.y * alto))
            # Llama a «cv2.line» con «imagen, inicio_px, fin_px, (0, 255, 0), 2».
            cv2.line(imagen, inicio_px, fin_px, (0, 255, 0), 2)

        # Recorre «puntos_mano» y asigna cada elemento a «punto».
        for punto in puntos_mano:
            # Usa «(int(punto.x * ancho), int(punto.y * alto))». Asigna el resultado a «posicion».
            posicion = (int(punto.x * ancho), int(punto.y * alto))
            # Llama a «cv2.circle» con «imagen, posicion, 5, (0, 0, 255), cv2.FILLED».
            cv2.circle(imagen, posicion, 5, (0, 0, 255), cv2.FILLED)

    # Elige «'Mano detectada'» si se cumple «resultados.hand_landmarks» y en otro caso usa «'No se detecta una
    # mano'». Asigna el resultado a «texto».
    texto = "Mano detectada" if resultados.hand_landmarks else "No se detecta una mano"
    # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, texto, (20, 40),
    # cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2».
    cv2.putText(
        # Pasa «imagen» a «cv2.putText».
        imagen,
        # Pasa «texto» a «cv2.putText».
        texto,
        # Pasa «(20, 40)» a «cv2.putText».
        (20, 40),
        # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
        cv2.FONT_HERSHEY_SIMPLEX,
        # Pasa «1» a «cv2.putText».
        1,
        # Pasa «(0, 255, 0)» a «cv2.putText».
        (0, 255, 0),
        # Pasa «2» a «cv2.putText».
        2,
    # Termina la expresión abierta en las líneas anteriores.
    )


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «ejecutar_detector» con «procesar_imagen, 'Detector de mano - presiona q para salir',
    # num_manos=1».
    ejecutar_detector(
        # Pasa «procesar_imagen» a «ejecutar_detector».
        procesar_imagen,
        # Pasa «'Detector de mano - presiona q para salir'» a «ejecutar_detector».
        "Detector de mano - presiona q para salir",
        # Pasa el argumento num_manos = «1» a «ejecutar_detector».
        num_manos=1,
    # Termina la expresión abierta en las líneas anteriores.
    )
