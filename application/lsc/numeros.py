# Documentación original de numeros.py.
"""Detecta la mano derecha y muestra sus dedos como número binario."""

# Carga math para usarlo en este ámbito.
import math

# Carga cv2 para usarlo en este ámbito.
import cv2
# Carga numpy como np para usarlo en este ámbito.
import numpy as np
# Importa vision desde mediapipe.tasks.python.
from mediapipe.tasks.python import vision

# Importa ejecutar_detector, obtener_lado_espejado desde core.detector_comun.
from core.detector_comun import ejecutar_detector, obtener_lado_espejado

# Agrupa 4 entradas en un diccionario. Asigna el resultado a «UMBRALES_EXTENSION».
UMBRALES_EXTENSION = {
    # Guarda en la clave «'I'» el valor «170».
    "I": 170,
    # Guarda en la clave «'C'» el valor «170».
    "C": 170,
    # Guarda en la clave «'A'» el valor «155».
    "A": 155,
    # Guarda en la clave «'M'» el valor «170».
    "M": 170,
# Termina la expresión abierta en las líneas anteriores.
}
# Asigna «0.25» a «MARGEN_EXTENSION_PULGAR».
MARGEN_EXTENSION_PULGAR = 0.25


# angulo_articulacion — Mide la flexión de un dedo mediante sus tres puntos.
# Parámetro puntos_mano → articulaciones de la mano detectada.
# Parámetro inicio → primer punto del ángulo.
# Parámetro articulacion → vértice donde se mide el ángulo.
# Parámetro fin → último punto del ángulo.
# Parámetro ancho → ancho de la imagen en píxeles.
# Parámetro alto → alto de la imagen en píxeles.
# Llamadas directas según la ruta que se tome → math.hypot, math.degrees, math.acos, max, min.
# Retornos explícitos → 0 o math.degrees(math.acos(max(-1.0, min(1.0, coseno)))).
def angulo_articulacion(puntos_mano, inicio, articulacion, fin, ancho, alto):
    # L21 · Documentación original de angulo_articulacion.
    # L23 · Parte del texto de varias líneas iniciado en la línea 21.
    # L24 · Parte del texto de varias líneas iniciado en la línea 21.
    # L25 · Parte del texto de varias líneas iniciado en la línea 21.
    # L26 · Parte del texto de varias líneas iniciado en la línea 21.
    # L27 · Parte del texto de varias líneas iniciado en la línea 21.
    # L28 · Parte del texto de varias líneas iniciado en la línea 21.
    # L29 · Parte del texto de varias líneas iniciado en la línea 21.
    # L31 · Parte del texto de varias líneas iniciado en la línea 21.
    # L32 · Parte del texto de varias líneas iniciado en la línea 21.
    # L33 · Parte del texto de varias líneas iniciado en la línea 21.
    """Calcula el ángulo en una articulación usando coordenadas de píxel.

    Args:
        puntos_mano: Landmarks de la mano detectada por MediaPipe.
        inicio: Índice del landmark anterior a la articulación.
        articulacion: Índice del landmark que forma el vértice del ángulo.
        fin: Índice del landmark posterior a la articulación.
        ancho: Ancho del frame en píxeles.
        alto: Alto del frame en píxeles.

    Returns:
        Ángulo en grados entre los dos segmentos.
    """
    # Usa «(puntos_mano[inicio].x * ancho, puntos_mano[inicio].y * alto)». Asigna el resultado a «punto_a».
    punto_a = (
        # Continúa la expresión de angulo_articulacion con «puntos_mano[inicio].x * ancho,».
        puntos_mano[inicio].x * ancho,
        # Continúa la expresión de angulo_articulacion con «puntos_mano[inicio].y * alto,».
        puntos_mano[inicio].y * alto,
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Usa «(puntos_mano[articulacion].x * ancho, puntos_mano[articulacion].y * alto)». Asigna el resultado a
    # «punto_b».
    punto_b = (
        # Continúa la expresión de angulo_articulacion con «puntos_mano[articulacion].x * ancho,».
        puntos_mano[articulacion].x * ancho,
        # Continúa la expresión de angulo_articulacion con «puntos_mano[articulacion].y * alto,».
        puntos_mano[articulacion].y * alto,
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Usa «(puntos_mano[fin].x * ancho, puntos_mano[fin].y * alto)». Asigna el resultado a «punto_c».
    punto_c = (
        # Continúa la expresión de angulo_articulacion con «puntos_mano[fin].x * ancho,».
        puntos_mano[fin].x * ancho,
        # Continúa la expresión de angulo_articulacion con «puntos_mano[fin].y * alto,».
        puntos_mano[fin].y * alto,
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Usa «(punto_a[0] - punto_b[0], punto_a[1] - punto_b[1])». Asigna el resultado a «vector_ba».
    vector_ba = (punto_a[0] - punto_b[0], punto_a[1] - punto_b[1])
    # Usa «(punto_c[0] - punto_b[0], punto_c[1] - punto_b[1])». Asigna el resultado a «vector_bc».
    vector_bc = (punto_c[0] - punto_b[0], punto_c[1] - punto_b[1])
    # Multiplica «math.hypot(*vector_ba)» y «math.hypot(*vector_bc)». Asigna el resultado a «magnitud».
    magnitud = math.hypot(*vector_ba) * math.hypot(*vector_bc)
    # Entra en esta rama si se cumple «magnitud == 0».
    if magnitud == 0:
        # Entrega «0» al código que llamó a la función.
        return 0

    # Divide «vector_ba[0] * vector_bc[0] + vector_ba[1] * vector_bc[1]» por «magnitud». Asigna el resultado a
    # «coseno».
    coseno = (
        # Continúa la expresión de angulo_articulacion con «vector_ba[0] * vector_bc[0] + vector_ba[1] *
        # vector_bc[1]».
        vector_ba[0] * vector_bc[0] + vector_ba[1] * vector_bc[1]
    # Termina la expresión abierta en las líneas anteriores.
    ) / magnitud
    # Llama a «math.degrees» con «math.acos(max(-1.0, min(1.0, coseno)))» y devuelve el resultado.
    return math.degrees(math.acos(max(-1.0, min(1.0, coseno))))


# procesar_imagen — Combina articulaciones y lateralidad para mostrar los números detectados.
# Parámetro imagen → fotograma que se procesa.
# Parámetro resultados → resultado del detector de manos.
# Llamadas directas según la ruta que se tome → enumerate, obtener_lado_espejado, int, np.array, math.hypot,
# cv2.polylines, cv2.line, cv2.circle, cv2.pointPolygonTest, angulo_articulacion, bits.append, cv2.putText,
# ''.join, map, reversed.
# Al terminar normalmente devuelve None.
def procesar_imagen(imagen, resultados):
    # L59 · Documentación original de procesar_imagen.
    # L61 · Parte del texto de varias líneas iniciado en la línea 59.
    # L62 · Parte del texto de varias líneas iniciado en la línea 59.
    # L63 · Parte del texto de varias líneas iniciado en la línea 59.
    # L64 · Parte del texto de varias líneas iniciado en la línea 59.
    """Dibuja la mano derecha y convierte dedos extendidos en valor binario.

    Args:
        imagen: Frame BGR sobre el que se dibujan la mano y el resultado.
        resultados: Resultado de MediaPipe con landmarks y lateralidad.
    """
    # Lee de «imagen.shape» la selección «:2». Asigna el resultado a «(alto, ancho)».
    alto, ancho = imagen.shape[:2]
    # Asigna «False» a «mano_derecha_detectada».
    mano_derecha_detectada = False
    # Deja «contador_binario» sin un valor activo (None).
    contador_binario = None

    # Recorre «enumerate(resultados.hand_landmarks)» y asigna cada elemento a «(indice, puntos_mano)».
    for indice, puntos_mano in enumerate(resultados.hand_landmarks):
        # Lee de «resultados.handedness[indice]» la selección «0». Asigna el resultado a «categoria».
        categoria = resultados.handedness[indice][0]
        # Llama a «obtener_lado_espejado» con «nombre_categoria ← categoria.category_name». Asigna el
        # resultado a «lado».
        lado = obtener_lado_espejado(categoria.category_name)
        # Entra en esta rama si se cumple «lado != 'Der'».
        if lado != "Der":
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
        # Construye un arreglo con los datos recibidos mediante «np.array» con «[(int(puntos_mano[indice].x *
        # ancho), int(pun…, dtype=np.int32». Asigna el resultado a «contorno_palma».
        contorno_palma = np.array(
            # Pasa «[(int(puntos_mano[indice].x * ancho), int(puntos_mano[indice].y *…» a «np.array».
            [
                # Continúa la expresión de procesar_imagen con «(».
                (
                    # Continúa la expresión de procesar_imagen con «int(puntos_mano[indice].x * ancho),».
                    int(puntos_mano[indice].x * ancho),
                    # Continúa la expresión de procesar_imagen con «int(puntos_mano[indice].y * alto),».
                    int(puntos_mano[indice].y * alto),
                # Termina la expresión abierta en las líneas anteriores.
                )
                # Continúa la expresión de procesar_imagen con «for indice in (0, 5, 9, 13, 17)».
                for indice in (0, 5, 9, 13, 17)
            # Termina la expresión abierta en las líneas anteriores.
            ],
            # Pasa el argumento dtype = «np.int32» a «np.array».
            dtype=np.int32,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Llama a «math.hypot» con «(puntos_mano[5].x - puntos_mano[17].x) * ancho, (puntos_mano[5].y -
        # puntos_mano[17].y) * alto». Asigna el resultado a «ancho_palma».
        ancho_palma = math.hypot(
            # Pasa «(puntos_mano[5].x - puntos_mano[17].x) * ancho» a «math.hypot».
            (puntos_mano[5].x - puntos_mano[17].x) * ancho,
            # Pasa «(puntos_mano[5].y - puntos_mano[17].y) * alto» a «math.hypot».
            (puntos_mano[5].y - puntos_mano[17].y) * alto,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Llama a «cv2.polylines» con «imagen, [contorno_palma], isClosed=True, color=(255, 255, 0),
        # thickness=2».
        cv2.polylines(
            # Pasa «imagen» a «cv2.polylines».
            imagen,
            # Pasa «[contorno_palma]» a «cv2.polylines».
            [contorno_palma],
            # Pasa el argumento isClosed = «True» a «cv2.polylines».
            isClosed=True,
            # Pasa el argumento color = «(255, 255, 0)» a «cv2.polylines».
            color=(255, 255, 0),
            # Pasa el argumento thickness = «2» a «cv2.polylines».
            thickness=2,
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

        # Usa «(('P', 4, None), ('I', 8, (5, 6, 7)), ('C', 12, (9, 10, 11)), ('A', 16, (13, 14, 15)), …».
        # Asigna el resultado a «dedos».
        dedos = (
            # Continúa la expresión de procesar_imagen con «("P", 4, None),».
            ("P", 4, None),
            # Continúa la expresión de procesar_imagen con «("I", 8, (5, 6, 7)),».
            ("I", 8, (5, 6, 7)),
            # Continúa la expresión de procesar_imagen con «("C", 12, (9, 10, 11)),».
            ("C", 12, (9, 10, 11)),
            # Continúa la expresión de procesar_imagen con «("A", 16, (13, 14, 15)),».
            ("A", 16, (13, 14, 15)),
            # Continúa la expresión de procesar_imagen con «("M", 20, (17, 18, 19)),».
            ("M", 20, (17, 18, 19)),
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Usa «[]». Asigna el resultado a «bits».
        bits = []
        # Recorre «dedos» y asigna cada elemento a «(nombre, punta, articulaciones)».
        for nombre, punta, articulaciones in dedos:
            # Entra en esta rama si se cumple «articulaciones is None».
            if articulaciones is None:
                # Usa «(puntos_mano[4].x * ancho, puntos_mano[4].y * alto)». Asigna el resultado a
                # «punta_pulgar».
                punta_pulgar = (
                    # Continúa la expresión de procesar_imagen con «puntos_mano[4].x * ancho,».
                    puntos_mano[4].x * ancho,
                    # Continúa la expresión de procesar_imagen con «puntos_mano[4].y * alto,».
                    puntos_mano[4].y * alto,
                # Termina la expresión abierta en las líneas anteriores.
                )
                # Llama a «cv2.pointPolygonTest» con «contorno_palma, punta_pulgar, True». Asigna el resultado
                # a «distancia_contorno».
                distancia_contorno = cv2.pointPolygonTest(
                    # Pasa «contorno_palma» a «cv2.pointPolygonTest».
                    contorno_palma,
                    # Pasa «punta_pulgar» a «cv2.pointPolygonTest».
                    punta_pulgar,
                    # Pasa «True» a «cv2.pointPolygonTest».
                    True,
                # Termina la expresión abierta en las líneas anteriores.
                )
                # Evalúa la comparación «distancia_contorno < -MARGEN_EXTENSION_PULGAR * ancho_palma». Asigna
                # el resultado a «extendido».
                extendido = (
                    # Continúa la expresión de procesar_imagen con «distancia_contorno».
                    distancia_contorno
                    # Continúa la expresión de procesar_imagen con «< -MARGEN_EXTENSION_PULGAR * ancho_palma».
                    < -MARGEN_EXTENSION_PULGAR * ancho_palma
                # Termina la expresión abierta en las líneas anteriores.
                )
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Asigna a «(inicio, articulacion, fin)» la referencia actual de «articulaciones».
                inicio, articulacion, fin = articulaciones
                # Evalúa la comparación «angulo_articulacion(puntos_mano, inicio, articulacion, fin, ancho,
                # alto) >= UMBRALES_EX…». Asigna el resultado a «extendido».
                extendido = (
                    # Continúa la expresión de procesar_imagen con «angulo_articulacion(».
                    angulo_articulacion(
                        # Pasa «puntos_mano» a «angulo_articulacion».
                        puntos_mano,
                        # Pasa «inicio» a «angulo_articulacion».
                        inicio,
                        # Pasa «articulacion» a «angulo_articulacion».
                        articulacion,
                        # Pasa «fin» a «angulo_articulacion».
                        fin,
                        # Pasa «ancho» a «angulo_articulacion».
                        ancho,
                        # Pasa «alto» a «angulo_articulacion».
                        alto,
                    # Termina la expresión abierta en las líneas anteriores.
                    )
                    # Continúa la expresión de procesar_imagen con «>= UMBRALES_EXTENSION[nombre]».
                    >= UMBRALES_EXTENSION[nombre]
                # Termina la expresión abierta en las líneas anteriores.
                )
            # Agrega a «bits» el valor «int(extendido)». Llamadas de esta línea → bits.append(int(extendido)).
            bits.append(int(extendido))

            # Lee de «puntos_mano» la selección «punta». Asigna el resultado a «punto_punta».
            punto_punta = puntos_mano[punta]
            # Usa «(int(punto_punta.x * ancho) + 8, int(punto_punta.y * alto) - 8)». Asigna el resultado a
            # «posicion_etiqueta».
            posicion_etiqueta = (
                # Continúa la expresión de procesar_imagen con «int(punto_punta.x * ancho) + 8,».
                int(punto_punta.x * ancho) + 8,
                # Continúa la expresión de procesar_imagen con «int(punto_punta.y * alto) - 8,».
                int(punto_punta.y * alto) - 8,
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen,
            # f'{nombre}:{int(extendido)}', posicion_etiqueta, cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0) if
            # extendido else (0, 0, 255), 2».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «f'{nombre}:{int(extendido)}'» a «cv2.putText».
                f"{nombre}:{int(extendido)}",
                # Pasa «posicion_etiqueta» a «cv2.putText».
                posicion_etiqueta,
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «0.55» a «cv2.putText».
                0.55,
                # Pasa «(0, 255, 0) if extendido else (0, 0, 255)» a «cv2.putText».
                (0, 255, 0) if extendido else (0, 0, 255),
                # Pasa «2» a «cv2.putText».
                2,
            # Termina la expresión abierta en las líneas anteriores.
            )

        # Une los fragmentos de «map(str, reversed(bits))» con el separador «''». Asigna el resultado a
        # «secuencia_binaria». Llamadas de esta línea → ''.join(map(str, reversed(bits))).
        secuencia_binaria = "".join(map(str, reversed(bits)))
        # Convierte el valor a entero mediante «int» con «secuencia_binaria, 2». Asigna el resultado a
        # «valor_decimal».
        valor_decimal = int(secuencia_binaria, 2)
        # Forma el texto sustituyendo las expresiones entre llaves en «f'Binario (Me-A-C-I-P):
        # {secuencia_binaria} = {valor_decimal}'». Asigna el resultado a «contador_binario».
        contador_binario = (
            # Completa la expresión con «f"Binario (Me-A-C-I-P): {secuencia_binaria} = {valor_decimal}"».
            f"Binario (Me-A-C-I-P): {secuencia_binaria} = {valor_decimal}"
        # Termina la expresión abierta en las líneas anteriores.
        )

        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Mano Derecha
        # ({categoria.score:.0%})', (posicion_muneca[0] + 10, posicion_muneca[1] …, cv2.FONT_HERSHEY_SIMPLEX,
        # 0.7, color, 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «f'Mano Derecha ({categoria.score:.0%})'» a «cv2.putText».
            f"Mano Derecha ({categoria.score:.0%})",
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

    # Elige «'Mano Derecha detectada'» si se cumple «mano_derecha_detectada» y en otro caso usa «'No se
    # detecta la mano Deercha'». Asigna el resultado a «texto».
    texto = (
        # Continúa la expresión de procesar_imagen con «"Mano Derecha detectada"».
        "Mano Derecha detectada"
        # Continúa la expresión de procesar_imagen con «if mano_derecha_detectada».
        if mano_derecha_detectada
        # Continúa la expresión de procesar_imagen con «else "No se detecta la mano Deercha"».
        else "No se detecta la mano Deercha"
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, texto, (20, 40),
    # cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2».
    cv2.putText(
        # Pasa «imagen» a «cv2.putText».
        imagen,
        # Pasa «texto» a «cv2.putText».
        texto,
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
    # Entra en esta rama si se cumple «contador_binario is not None».
    if contador_binario is not None:
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, contador_binario, (20,
        # 75), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «contador_binario» a «cv2.putText».
            contador_binario,
            # Pasa «(20, 75)» a «cv2.putText».
            (20, 75),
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


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «ejecutar_detector» con «procesar_imagen, 'Detector de mano Derecha - presiona q para s…».
    ejecutar_detector(
        # Pasa «procesar_imagen» a «ejecutar_detector».
        procesar_imagen,
        # Pasa «'Detector de mano Derecha - presiona q para salir'» a «ejecutar_detector».
        "Detector de mano Derecha - presiona q para salir",
    # Termina la expresión abierta en las líneas anteriores.
    )
