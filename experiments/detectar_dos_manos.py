# Documentación original de detectar_dos_manos.py.
"""Ejemplo para mostrar hasta dos manos y su lateralidad."""

# Carga cv2 para usarlo en este ámbito.
import cv2
# Importa vision desde mediapipe.tasks.python.
from mediapipe.tasks.python import vision

# Importa ejecutar_detector, obtener_lado_espejado desde core.detector_comun.
from core.detector_comun import ejecutar_detector, obtener_lado_espejado


# procesar_imagen — Recorre las dos detecciones y dibuja las articulaciones que permiten comprobar la
# lateralidad.
# Parámetro imagen → fotograma que se procesa.
# Parámetro resultados → resultado del detector de manos.
# Llamadas directas según la ruta que se tome → enumerate, obtener_lado_espejado, int, cv2.putText, cv2.line,
# cv2.circle, len.
# Al terminar normalmente devuelve None.
def procesar_imagen(imagen, resultados):
    # L10 · Documentación original de procesar_imagen.
    # L12 · Parte del texto de varias líneas iniciado en la línea 10.
    # L13 · Parte del texto de varias líneas iniciado en la línea 10.
    # L14 · Parte del texto de varias líneas iniciado en la línea 10.
    # L15 · Parte del texto de varias líneas iniciado en la línea 10.
    """Dibuja landmarks, lado y cantidad de manos detectadas.

    Args:
        imagen: Frame BGR sobre el que se dibuja.
        resultados: Resultado de MediaPipe, incluyendo landmarks y lados.
    """
    # Lee de «imagen.shape» la selección «:2». Asigna el resultado a «(alto, ancho)».
    alto, ancho = imagen.shape[:2]

    # Recorre «enumerate(resultados.hand_landmarks)» y asigna cada elemento a «(indice, puntos_mano)».
    for indice, puntos_mano in enumerate(resultados.hand_landmarks):
        # Lee de «resultados.handedness[indice]» la selección «0». Asigna el resultado a «categoria».
        categoria = resultados.handedness[indice][0]
        # Llama a «obtener_lado_espejado» con «nombre_categoria ← categoria.category_name». Asigna el
        # resultado a «lado».
        lado = obtener_lado_espejado(categoria.category_name)
        # Lee de «puntos_mano» la selección «0». Asigna el resultado a «muneca».
        muneca = puntos_mano[0]
        # Usa «(int(muneca.x * ancho), int(muneca.y * alto))». Asigna el resultado a «posicion_muneca».
        posicion_muneca = (int(muneca.x * ancho), int(muneca.y * alto))
        # Elige «(0, 255, 0)» si se cumple «lado == 'Izq'» y en otro caso usa «(255, 128, 0)». Asigna el
        # resultado a «color».
        color = (0, 255, 0) if lado == "Izq" else (255, 128, 0)

        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'{lado}
        # ({categoria.score:.0%})', (posicion_muneca[0] + 10, posicion_muneca[1] …, cv2.FONT_HERSHEY_SIMPLEX,
        # 0.7, color, 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «f'{lado} ({categoria.score:.0%})'» a «cv2.putText».
            f"{lado} ({categoria.score:.0%})",
            # Pasa «(posicion_muneca[0] + 10, posicion_muneca[1] - 10)» a «cv2.putText».
            (posicion_muneca[0] + 10, posicion_muneca[1] - 10),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.7» a «cv2.putText».
            0.7,
            # Pasa «color» a «cv2.putText».
            color,
            # Pasa «2» a «cv2.putText».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )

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
            # Llama a «cv2.line» con «imagen, inicio_px, fin_px, color, 2».
            cv2.line(imagen, inicio_px, fin_px, color, 2)

        # Recorre «puntos_mano» y asigna cada elemento a «punto».
        for punto in puntos_mano:
            # Usa «(int(punto.x * ancho), int(punto.y * alto))». Asigna el resultado a «posicion».
            posicion = (int(punto.x * ancho), int(punto.y * alto))
            # Llama a «cv2.circle» con «imagen, posicion, 5, (0, 0, 255), cv2.FILLED».
            cv2.circle(imagen, posicion, 5, (0, 0, 255), cv2.FILLED)

    # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Manos detectadas:
    # {len(resultados.hand_land…, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2».
    cv2.putText(
        # Pasa «imagen» a «cv2.putText».
        imagen,
        # Pasa «f'Manos detectadas: {len(resultados.hand_landmarks)}/2'» a «cv2.putText».
        f"Manos detectadas: {len(resultados.hand_landmarks)}/2",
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
    # Llama a «ejecutar_detector» con «procesar_imagen, 'Detector de dos manos - presiona q para sali…».
    ejecutar_detector(
        # Pasa «procesar_imagen» a «ejecutar_detector».
        procesar_imagen,
        # Pasa «'Detector de dos manos - presiona q para salir'» a «ejecutar_detector».
        "Detector de dos manos - presiona q para salir",
    # Termina la expresión abierta en las líneas anteriores.
    )
