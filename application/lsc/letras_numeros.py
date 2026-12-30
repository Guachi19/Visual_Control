# Documentación original de letras_numeros.py.
"""Programa coordinador para alternar entre reconocimiento LSC y números."""

# Carga time para usarlo en este ámbito.
import time

# Carga cv2 para usarlo en este ámbito.
import cv2

# Importa crear_procesador desde application.lsc.lsc.
from application.lsc.lsc import crear_procesador
# Importa ejecutar_detector, obtener_lado_espejado desde core.detector_comun.
from core.detector_comun import ejecutar_detector, obtener_lado_espejado
# Importa ClasificadorLSC, normalizar_landmarks desde application.lsc.lsc_clasificador.
from application.lsc.lsc_clasificador import ClasificadorLSC, normalizar_landmarks
# Importa procesar_imagen como procesar_numeros desde application.lsc.numeros.
from application.lsc.numeros import procesar_imagen as procesar_numeros

# Asigna «2.5» a «DURACION_CIERRE_Q».
DURACION_CIERRE_Q = 2.5


# ControlGestosManoDerecha — Estabiliza la interpretación de gestos de la mano derecha en esta prueba.
# Métodos definidos aquí → __init__, sin_mano, actualizar, progreso_q.
class ControlGestosManoDerecha:
    # Documentación original de ControlGestosManoDerecha.
    """Controla el cambio de modo por zonas y el cierre al mantener la Q."""

    # ControlGestosManoDerecha.__init__ — Prepara la memoria de posturas y tiempos.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.modo, self.flechas_armada, self.inicio_q, self.cerrar, self.estado.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Documentación original de ControlGestosManoDerecha.__init__.
        """Inicia en modo letras, esperando centrar la mano para armar el gesto."""
        # Asigna «'letras'» a «self.modo».
        self.modo = "letras"
        # Asigna «False» a «self.flechas_armada».
        self.flechas_armada = False
        # Deja «self.inicio_q» sin un valor activo (None).
        self.inicio_q = None
        # Asigna «False» a «self.cerrar».
        self.cerrar = False
        # Asigna «'Centra la mano para activar el cambio'» a «self.estado».
        self.estado = "Centra la mano para activar el cambio"

    # ControlGestosManoDerecha.sin_mano — Descarta el gesto interrumpido al perder la mano.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.flechas_armada, self.inicio_q, self.estado.
    # Al terminar normalmente devuelve None.
    def sin_mano(self):
        # Documentación original de ControlGestosManoDerecha.sin_mano.
        """Desarma el cambio y reinicia el temporizador si no se ve la mano."""
        # Asigna «False» a «self.flechas_armada».
        self.flechas_armada = False
        # Deja «self.inicio_q» sin un valor activo (None).
        self.inicio_q = None
        # Asigna «'No se detecta la mano derecha'» a «self.estado».
        self.estado = "No se detecta la mano derecha"

    # ControlGestosManoDerecha.actualizar — Relaciona predicción, posición horizontal y tiempo para decidir el
    # gesto.
    # Parámetro prediccion → resultado propuesto por el clasificador.
    # Parámetro posicion_x → ubicación horizontal medida.
    # Parámetro instante → momento en que se tomó la lectura.
    # Puede modificar self.inicio_q, self.flechas_armada, self.cerrar, self.estado, self.modo.
    # Llamadas directas según la ruta que se tome → prediccion.strip().lower, prediccion.strip, max.
    # Retornos explícitos → self.cerrar.
    def actualizar(self, prediccion, posicion_x, instante):
        # L33 · Documentación original de ControlGestosManoDerecha.actualizar.
        # L35 · Parte del texto de varias líneas iniciado en la línea 33.
        # L36 · Parte del texto de varias líneas iniciado en la línea 33.
        # L37 · Parte del texto de varias líneas iniciado en la línea 33.
        # L38 · Parte del texto de varias líneas iniciado en la línea 33.
        # L40 · Parte del texto de varias líneas iniciado en la línea 33.
        # L41 · Parte del texto de varias líneas iniciado en la línea 33.
        # L42 · Parte del texto de varias líneas iniciado en la línea 33.
        """Actualiza modo o temporizador a partir de la seña y zona de la mano.

        Args:
            prediccion: Etiqueta predicha para la mano derecha.
            posicion_x: Posición horizontal normalizada del centro de la palma.
            instante: Tiempo monotónico actual, en segundos.

        Returns:
            ``True`` si la seña Q se mantuvo durante el tiempo de cierre.
        """
        # Entra en esta rama si se cumple «prediccion.strip().lower() == 'q'».
        if prediccion.strip().lower() == "q":
            # Entra en esta rama si se cumple «self.inicio_q is None».
            if self.inicio_q is None:
                # Asigna a «self.inicio_q» la referencia actual de «instante».
                self.inicio_q = instante
            # Asigna «False» a «self.flechas_armada».
            self.flechas_armada = False
            # Selecciona el máximo de «0.0, DURACION_CIERRE_Q - (instante - self.inicio_q)». Asigna el
            # resultado a «tiempo_restante».
            tiempo_restante = max(
                # Pasa «0.0» a «max».
                0.0,
                # Pasa «DURACION_CIERRE_Q - (instante - self.inicio_q)» a «max».
                DURACION_CIERRE_Q - (instante - self.inicio_q),
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Entra en esta rama si se cumple «tiempo_restante == 0».
            if tiempo_restante == 0:
                # Asigna «True» a «self.cerrar».
                self.cerrar = True
                # Asigna «'Cerrando...'» a «self.estado».
                self.estado = "Cerrando..."
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Forma el texto sustituyendo las expresiones entre llaves en «f'Mantén Q para cerrar:
                # {tiempo_restante:.1f}s'». Asigna el resultado a «self.estado».
                self.estado = f"Mantén Q para cerrar: {tiempo_restante:.1f}s"
            # Entrega «self.cerrar» al código que llamó a la función.
            return self.cerrar

        # Deja «self.inicio_q» sin un valor activo (None).
        self.inicio_q = None
        # Entra en esta rama si se cumple «posicion_x < 1 / 3».
        if posicion_x < 1 / 3:
            # Asigna «'izquierda'» a «zona».
            zona = "izquierda"
        # Si las ramas anteriores fallaron, comprueba «posicion_x > 2 / 3».
        elif posicion_x > 2 / 3:
            # Asigna «'derecha'» a «zona».
            zona = "derecha"
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna «'centro'» a «zona».
            zona = "centro"

        # Entra en esta rama si se cumple «zona == 'centro'».
        if zona == "centro":
            # Asigna «True» a «self.flechas_armada».
            self.flechas_armada = True
            # Asigna «'Gesto armado; desplaza la mano a un lado'» a «self.estado».
            self.estado = "Gesto armado; desplaza la mano a un lado"
        # Si las ramas anteriores fallaron, comprueba «self.flechas_armada».
        elif self.flechas_armada:
            # Elige «'numeros'» si se cumple «zona == 'izquierda'» y en otro caso usa «'letras'». Asigna el
            # resultado a «self.modo».
            self.modo = "numeros" if zona == "izquierda" else "letras"
            # Asigna «False» a «self.flechas_armada».
            self.flechas_armada = False
            # Elige «'Modo números seleccionado'» si se cumple «self.modo == 'numeros'» y en otro caso usa
            # «'Modo letras seleccionado'». Asigna el resultado a «self.estado».
            self.estado = (
                # Continúa la expresión de ControlGestosManoDerecha.actualizar con «"Modo números
                # seleccionado"».
                "Modo números seleccionado"
                # Completa la expresión con «if self.modo == "numeros"».
                if self.modo == "numeros"
                # Continúa la expresión de ControlGestosManoDerecha.actualizar con «else "Modo letras
                # seleccionado"».
                else "Modo letras seleccionado"
            # Termina la expresión abierta en las líneas anteriores.
            )
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna «'Vuelve al centro para armar el cambio'» a «self.estado».
            self.estado = "Vuelve al centro para armar el cambio"
        # Entrega «self.cerrar» al código que llamó a la función.
        return self.cerrar

    # ControlGestosManoDerecha.progreso_q — Calcula qué fracción de la espera para Q se ha cumplido.
    # Parámetro instante → momento en que se tomó la lectura.
    # Llamadas directas según la ruta que se tome → min.
    # Retornos explícitos → 0.0 o min(DURACION_CIERRE_Q, instante - self.inicio_q).
    def progreso_q(self, instante):
        # L82 · Documentación original de ControlGestosManoDerecha.progreso_q.
        # L84 · Parte del texto de varias líneas iniciado en la línea 82.
        # L85 · Parte del texto de varias líneas iniciado en la línea 82.
        # L86 · Parte del texto de varias líneas iniciado en la línea 82.
        """Devuelve cuánto tiempo lleva manteniéndose la seña Q.

        Args:
            instante: Tiempo monotónico actual, en segundos.
        """
        # Entra en esta rama si se cumple «self.inicio_q is None».
        if self.inicio_q is None:
            # Entrega «0.0» al código que llamó a la función.
            return 0.0
        # Selecciona el mínimo de «DURACION_CIERRE_Q, instante - self.inicio_q» y devuelve el resultado.
        return min(DURACION_CIERRE_Q, instante - self.inicio_q)


# iniciar — Conecta el detector con los controles de esta prueba.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → ClasificadorLSC.cargar, crear_procesador,
# ControlGestosManoDerecha, ejecutar_detector.
# Al terminar normalmente devuelve None.
def iniciar():
    # L93 · Documentación original de iniciar.
    # L95 · Parte del texto de varias líneas iniciado en la línea 93.
    # L96 · Parte del texto de varias líneas iniciado en la línea 93.
    # L97 · Parte del texto de varias líneas iniciado en la línea 93.
    # L98 · Parte del texto de varias líneas iniciado en la línea 93.
    # L99 · Parte del texto de varias líneas iniciado en la línea 93.
    """Carga el modelo LSC y arranca una cámara compartida por ambos modos.

    Centrar la mano derecha y desplazarla a la izquierda selecciona números;
    desplazarla a la derecha selecciona letras. Mantener la seña Q por
    ``DURACION_CIERRE_Q`` segundos cierra el programa. Las teclas ``L`` y ``N``
    también permiten cambiar de modo manualmente.
    """
    # Llama a «ClasificadorLSC.cargar» sin pasar argumentos. Asigna el resultado a «clasificador».
    clasificador = ClasificadorLSC.cargar()
    # Llama a «crear_procesador» con «clasificador». Asigna el resultado a «procesar_letras».
    procesar_letras = crear_procesador(clasificador)
    # Llama a «ControlGestosManoDerecha» sin pasar argumentos. Asigna el resultado a «control».
    control = ControlGestosManoDerecha()

    # iniciar.procesar_imagen — Procesa las manos detectadas y superpone los resultados sobre la cámara.
    # Parámetro imagen → fotograma que se procesa.
    # Parámetro resultados → resultado del detector de manos.
    # Llamadas directas según la ruta que se tome → zip, obtener_lado_espejado, control.sin_mano,
    # normalizar_landmarks, clasificador.predecir, sum, control.actualizar, time.monotonic, procesar_letras,
    # procesar_numeros, cv2.line, cv2.putText, control.progreso_q, control.modo.upper.
    # Al terminar normalmente devuelve None.
    def procesar_imagen(imagen, resultados):
        # L105 · Documentación original de iniciar.procesar_imagen.
        # L107 · Parte del texto de varias líneas iniciado en la línea 105.
        # L108 · Parte del texto de varias líneas iniciado en la línea 105.
        # L109 · Parte del texto de varias líneas iniciado en la línea 105.
        # L110 · Parte del texto de varias líneas iniciado en la línea 105.
        """Controla gestos y envía el frame al procesador del modo activo.

        Args:
            imagen: Frame BGR espejado que se dibuja en pantalla.
            resultados: Landmarks y lateralidad de MediaPipe para ese frame.
        """
        # Lee de «imagen.shape» la selección «:2». Asigna el resultado a «(alto, ancho)».
        alto, ancho = imagen.shape[:2]
        # Deja «mano_derecha» sin un valor activo (None).
        mano_derecha = None
        # Recorre «zip(resultados.hand_landmarks, resultados.handedness)» y asigna cada elemento a
        # «(puntos_mano, categorias)».
        for puntos_mano, categorias in zip(
            # Pasa «resultados.hand_landmarks» a «zip».
            resultados.hand_landmarks,
            # Pasa «resultados.handedness» a «zip».
            resultados.handedness,
        # Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
        ):
            # Entra en esta rama si se cumple «obtener_lado_espejado(categorias[0].category_name) == 'Der'».
            if obtener_lado_espejado(categorias[0].category_name) == "Der":
                # Asigna a «mano_derecha» la referencia actual de «puntos_mano».
                mano_derecha = puntos_mano
                # Abandona el bucle más cercano.
                break

        # Entra en esta rama si se cumple «mano_derecha is None».
        if mano_derecha is None:
            # Llama a «control.sin_mano» sin pasar argumentos.
            control.sin_mano()
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «normalizar_landmarks» con «puntos_mano ← mano_derecha, ancho, alto». Asigna el
            # resultado a «caracteristicas».
            caracteristicas = normalizar_landmarks(
                # Pasa «mano_derecha» a «normalizar_landmarks».
                mano_derecha,
                # Pasa «ancho» a «normalizar_landmarks».
                ancho,
                # Pasa «alto» a «normalizar_landmarks».
                alto,
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Llama a «clasificador.predecir» con «caracteristicas». Asigna el resultado a «prediccion».
            prediccion = clasificador.predecir(caracteristicas)
            # Divide «sum((mano_derecha[indice].x for indice in (0, 5, 9, 13, 17)))» por «5». Asigna el
            # resultado a «centro_palma_x».
            centro_palma_x = sum(
                # Continúa la expresión de iniciar.procesar_imagen con «mano_derecha[indice].x».
                mano_derecha[indice].x
                # Continúa la expresión de iniciar.procesar_imagen con «for indice in (0, 5, 9, 13, 17)».
                for indice in (0, 5, 9, 13, 17)
            # Termina la expresión abierta en las líneas anteriores.
            ) / 5
            # Llama a «control.actualizar» con «prediccion, centro_palma_x, time.monotonic()».
            control.actualizar(
                # Pasa «prediccion» a «control.actualizar».
                prediccion,
                # Pasa «centro_palma_x» a «control.actualizar».
                centro_palma_x,
                # Pasa «time.monotonic()» a «control.actualizar».
                time.monotonic(),
            # Termina la expresión abierta en las líneas anteriores.
            )

        # Entra en esta rama si se cumple «control.modo == 'letras'».
        if control.modo == "letras":
            # Llama a «procesar_letras» con «imagen, resultados».
            procesar_letras(imagen, resultados)
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «procesar_numeros» con «imagen, resultados».
            procesar_numeros(imagen, resultados)

        # Llama a «cv2.line» con «imagen, (ancho // 3, 0), (ancho // 3, alto), (100, 100, 100), 1».
        cv2.line(
            # Pasa «imagen» a «cv2.line».
            imagen,
            # Pasa «(ancho // 3, 0)» a «cv2.line».
            (ancho // 3, 0),
            # Pasa «(ancho // 3, alto)» a «cv2.line».
            (ancho // 3, alto),
            # Pasa «(100, 100, 100)» a «cv2.line».
            (100, 100, 100),
            # Pasa «1» a «cv2.line».
            1,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Llama a «cv2.line» con «imagen, (2 * ancho // 3, 0), (2 * ancho // 3, alto), (100, 100, 100), 1».
        cv2.line(
            # Pasa «imagen» a «cv2.line».
            imagen,
            # Pasa «(2 * ancho // 3, 0)» a «cv2.line».
            (2 * ancho // 3, 0),
            # Pasa «(2 * ancho // 3, alto)» a «cv2.line».
            (2 * ancho // 3, alto),
            # Pasa «(100, 100, 100)» a «cv2.line».
            (100, 100, 100),
            # Pasa «1» a «cv2.line».
            1,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Lee segundos en un reloj que solo avanza mediante «time.monotonic». Asigna el resultado a
        # «instante».
        instante = time.monotonic()
        # Entra en esta rama si se cumple «control.inicio_q is not None».
        if control.inicio_q is not None:
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Q:
            # {control.progreso_q(instante):.1f}/{DURA…, (20, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0,
            # 255), 2».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «f'Q: {control.progreso_q(instante):.1f}/{DURACION_CIERRE_Q:.1f}s'» a «cv2.putText».
                f"Q: {control.progreso_q(instante):.1f}/{DURACION_CIERRE_Q:.1f}s",
                # Pasa «(20, 115)» a «cv2.putText».
                (20, 115),
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «0.8» a «cv2.putText».
                0.8,
                # Pasa «(0, 0, 255)» a «cv2.putText».
                (0, 0, 255),
                # Pasa «2» a «cv2.putText».
                2,
            # Termina la expresión abierta en las líneas anteriores.
            )
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Modo:
        # {control.modo.upper()} | centro > izq…, (20, alto - 42), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255,
        # 255), 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «f'Modo: {control.modo.upper()} | centro > izq: N | centro > der: …» a «cv2.putText».
            f"Modo: {control.modo.upper()} | centro > izq: N | centro > der: L",
            # Pasa «(20, alto - 42)» a «cv2.putText».
            (20, alto - 42),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.6» a «cv2.putText».
            0.6,
            # Pasa «(255, 255, 255)» a «cv2.putText».
            (255, 255, 255),
            # Pasa «2» a «cv2.putText».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, control.estado, (20, alto
        # - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «control.estado» a «cv2.putText».
            control.estado,
            # Pasa «(20, alto - 15)» a «cv2.putText».
            (20, alto - 15),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.55» a «cv2.putText».
            0.55,
            # Pasa «(255, 255, 255)» a «cv2.putText».
            (255, 255, 255),
            # Pasa «1» a «cv2.putText».
            1,
        # Termina la expresión abierta en las líneas anteriores.
        )

    # iniciar.procesar_tecla — Procesa las teclas de control de la demostración.
    # Parámetro tecla → tecla que se acaba de pulsar.
    # Llamadas directas según la ruta que se tome → ord.
    # Retornos explícitos → True o False.
    def procesar_tecla(tecla):
        # L190 · Documentación original de iniciar.procesar_tecla.
        # L192 · Parte del texto de varias líneas iniciado en la línea 190.
        # L193 · Parte del texto de varias líneas iniciado en la línea 190.
        # L195 · Parte del texto de varias líneas iniciado en la línea 190.
        # L196 · Parte del texto de varias líneas iniciado en la línea 190.
        # L197 · Parte del texto de varias líneas iniciado en la línea 190.
        """Cambia el modo si se pulsa ``L`` o ``N``.

        Args:
            tecla: Código de tecla entregado por OpenCV.

        Returns:
            ``True`` si la tecla fue atendida y ``False`` en caso contrario.
        """
        # Entra en esta rama si se cumple «tecla in (ord('l'), ord('L'))».
        if tecla in (ord("l"), ord("L")):
            # Asigna «'letras'» a «control.modo».
            control.modo = "letras"
            # Asigna «False» a «control.flechas_armada».
            control.flechas_armada = False
            # Entrega «True» al código que llamó a la función.
            return True
        # Entra en esta rama si se cumple «tecla in (ord('n'), ord('N'))».
        if tecla in (ord("n"), ord("N")):
            # Asigna «'numeros'» a «control.modo».
            control.modo = "numeros"
            # Asigna «False» a «control.flechas_armada».
            control.flechas_armada = False
            # Entrega «True» al código que llamó a la función.
            return True
        # Entrega «False» al código que llamó a la función.
        return False

    # Llama a «ejecutar_detector» con «procesar_imagen, 'LSC + numeros - L: letras | N: numeros | Q: …,
    # num_manos=2, procesar_tecla=procesar_tecla, debe_cerrar=lambda: control.cerrar».
    ejecutar_detector(
        # Pasa «procesar_imagen» a «ejecutar_detector».
        procesar_imagen,
        # Pasa «'LSC + numeros - L: letras | N: numeros | Q: salir'» a «ejecutar_detector».
        "LSC + numeros - L: letras | N: numeros | Q: salir",
        # Pasa el argumento num_manos = «2» a «ejecutar_detector».
        num_manos=2,
        # Pasa el argumento procesar_tecla = «procesar_tecla» a «ejecutar_detector».
        procesar_tecla=procesar_tecla,
        # Pasa el argumento debe_cerrar = «lambda: control.cerrar» a «ejecutar_detector».
        debe_cerrar=lambda: control.cerrar,
    # Termina la expresión abierta en las líneas anteriores.
    )


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «iniciar» sin pasar argumentos.
    iniciar()
