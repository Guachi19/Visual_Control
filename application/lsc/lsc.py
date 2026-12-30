# Documentación original de lsc.py.
"""Visualiza y clasifica las señas estáticas de la mano derecha en LSC."""

# Carga cv2 para usarlo en este ámbito.
import cv2
# Importa vision desde mediapipe.tasks.python.
from mediapipe.tasks.python import vision

# Importa ejecutar_detector, obtener_lado_espejado desde core.detector_comun.
from core.detector_comun import ejecutar_detector, obtener_lado_espejado
# Importa ClasificadorLSC, normalizar_landmarks desde application.lsc.lsc_clasificador.
from application.lsc.lsc_clasificador import ClasificadorLSC, normalizar_landmarks


# crear_procesador — Prepara el clasificador y devuelve una función que conserva su estado entre imágenes.
# Parámetro clasificador → se acepta para mantener la firma de la llamada.
# Retornos explícitos → procesar_imagen.
def crear_procesador(clasificador):
    # L11 · Documentación original de crear_procesador.
    # L13 · Parte del texto de varias líneas iniciado en la línea 11.
    # L14 · Parte del texto de varias líneas iniciado en la línea 11.
    # L16 · Parte del texto de varias líneas iniciado en la línea 11.
    # L17 · Parte del texto de varias líneas iniciado en la línea 11.
    # L18 · Parte del texto de varias líneas iniciado en la línea 11.
    """Crea el callback por frame que dibuja y clasifica la mano derecha.

    Args:
        clasificador: Instancia de :class:`ClasificadorLSC` ya cargada.

    Returns:
        Función ``(imagen, resultados)`` compatible con ``ejecutar_detector``.
    """
    # crear_procesador.procesar_imagen — Extrae los puntos válidos y muestra la letra estimada en la imagen.
    # Parámetro imagen → fotograma que se procesa.
    # Parámetro resultados → resultado del detector de manos.
    # Llamadas directas según la ruta que se tome → enumerate, obtener_lado_espejado, int, cv2.line,
    # cv2.circle, cv2.putText, normalizar_landmarks, clasificador.predecir, prediccion.upper.
    # Al terminar normalmente devuelve None.
    def procesar_imagen(imagen, resultados):
        # L20 · Documentación original de crear_procesador.procesar_imagen.
        # L22 · Parte del texto de varias líneas iniciado en la línea 20.
        # L23 · Parte del texto de varias líneas iniciado en la línea 20.
        # L24 · Parte del texto de varias líneas iniciado en la línea 20.
        # L25 · Parte del texto de varias líneas iniciado en la línea 20.
        """Dibuja landmarks y la predicción de la mano derecha detectada.

        Args:
            imagen: Frame BGR sobre el que se dibuja.
            resultados: Resultado de MediaPipe con landmarks y lateralidad.
        """
        # Lee de «imagen.shape» la selección «:2». Asigna el resultado a «(alto, ancho)».
        alto, ancho = imagen.shape[:2]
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
            # Usa «(0, 255, 0)». Asigna el resultado a «color».
            color = (0, 255, 0)
            # Lee de «puntos_mano» la selección «0». Asigna el resultado a «muneca».
            muneca = puntos_mano[0]
            # Usa «(int(muneca.x * ancho), int(muneca.y * alto))». Asigna el resultado a «posicion_muneca».
            posicion_muneca = (int(muneca.x * ancho), int(muneca.y * alto))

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

            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Mano derecha
            # ({categoria.score:.0%})', (posicion_muneca[0] + 10, posicion_muneca[1] …,
            # cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «f'Mano derecha ({categoria.score:.0%})'» a «cv2.putText».
                f"Mano derecha ({categoria.score:.0%})",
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

            # Llama a «normalizar_landmarks» con «puntos_mano, ancho, alto». Asigna el resultado a
            # «caracteristicas».
            caracteristicas = normalizar_landmarks(puntos_mano, ancho, alto)
            # Llama a «clasificador.predecir» con «caracteristicas». Asigna el resultado a «prediccion».
            prediccion = clasificador.predecir(caracteristicas)
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Prediccion:
            # {prediccion.upper()}', (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 3».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «f'Prediccion: {prediccion.upper()}'» a «cv2.putText».
                f"Prediccion: {prediccion.upper()}",
                # Pasa «(20, 80)» a «cv2.putText».
                (20, 80),
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «1.0» a «cv2.putText».
                1.0,
                # Pasa «(0, 255, 255)» a «cv2.putText».
                (0, 255, 255),
                # Pasa «3» a «cv2.putText».
                3,
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Abandona el bucle más cercano.
            break

        # Entra en esta rama si se cumple «not mano_derecha_detectada».
        if not mano_derecha_detectada:
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, 'No se detecta la mano
            # derecha', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «'No se detecta la mano derecha'» a «cv2.putText».
                "No se detecta la mano derecha",
                # Pasa «(20, 40)» a «cv2.putText».
                (20, 40),
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «0.8» a «cv2.putText».
                0.8,
                # Pasa «(0, 255, 0)» a «cv2.putText».
                (0, 255, 0),
                # Pasa «2» a «cv2.putText».
                2,
            # Termina la expresión abierta en las líneas anteriores.
            )

    # Entrega «procesar_imagen» al código que llamó a la función.
    return procesar_imagen


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «ClasificadorLSC.cargar» sin pasar argumentos. Asigna el resultado a «clasificador».
    clasificador = ClasificadorLSC.cargar()
    # Llama a «ejecutar_detector» con «crear_procesador(clasificador), 'LSC - mano derecha - presiona q para
    # salir', num_manos=2».
    ejecutar_detector(
        # Pasa «crear_procesador(clasificador)» a «ejecutar_detector».
        crear_procesador(clasificador),
        # Pasa «'LSC - mano derecha - presiona q para salir'» a «ejecutar_detector».
        "LSC - mano derecha - presiona q para salir",
        # Pasa el argumento num_manos = «2» a «ejecutar_detector».
        num_manos=2,
    # Termina la expresión abierta en las líneas anteriores.
    )
