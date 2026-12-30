# Documentación original de gestos1.py.
"""Reconoce gestos de la mano izquierda para mouse, porcentual y flechas."""

# Carga ctypes para usarlo en este ámbito.
import ctypes
# Importa wintypes desde ctypes.
from ctypes import wintypes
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
# Importa calcular_area_mouse desde application.desktop.mouse_mapping.
from application.desktop.mouse_mapping import calcular_area_mouse

# Asigna «0.15» a «RANGO_PELLIZCO_PALMA».
RANGO_PELLIZCO_PALMA = 0.15
# Asigna «1.5» a «RANGO_MAXIMO_PALMA».
RANGO_MAXIMO_PALMA = 1.5
# Asigna «0.3» a «UMBRAL_CAMBIO_GESTO».
UMBRAL_CAMBIO_GESTO = 0.30
# Asigna «0.35» a «UMBRAL_LIBERAR_CAMBIO».
UMBRAL_LIBERAR_CAMBIO = 0.35
# Asigna «1» a «MAX_DEDOS_EXTENDIDOS_MANO_CERRADA».
MAX_DEDOS_EXTENDIDOS_MANO_CERRADA = 1
# Usa «('Porcentual', 'OpenClose', 'Flechas', 'Mouse')». Asigna el resultado a «MODOS».
MODOS = ("Porcentual", "OpenClose", "Flechas", "Mouse")
# Lee de «MODOS» la selección «0». Asigna el resultado a «MODO_ACTIVO».
MODO_ACTIVO = MODOS[0]
# Asigna «False» a «SELECTOR_ACTIVO».
SELECTOR_ACTIVO = False
# Asigna «False» a «CLIC_IZQUIERDO_ACTIVO».
CLIC_IZQUIERDO_ACTIVO = False
# Asigna «False» a «CLIC_DERECHO_ACTIVO».
CLIC_DERECHO_ACTIVO = False
# Deja «FLECHA_VISIBLE» sin un valor activo (None).
FLECHA_VISIBLE = None
# Asigna «False» a «FLECHAS_ARMADA».
FLECHAS_ARMADA = False

# Llama a «ctypes.WinDLL» con «'user32', use_last_error=True». Asigna el resultado a «user32».
user32 = ctypes.WinDLL("user32", use_last_error=True)
# Usa «[ctypes.c_int]». Asigna el resultado a «user32.GetSystemMetrics.argtypes».
user32.GetSystemMetrics.argtypes = [ctypes.c_int]
# Asigna a «user32.GetSystemMetrics.restype» la referencia actual de «ctypes.c_int».
user32.GetSystemMetrics.restype = ctypes.c_int
# Usa «[ctypes.c_int, ctypes.c_int]». Asigna el resultado a «user32.SetCursorPos.argtypes».
user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
# Asigna a «user32.SetCursorPos.restype» la referencia actual de «ctypes.c_bool».
user32.SetCursorPos.restype = ctypes.c_bool


# EntradaMouse — Declara los campos de un evento de ratón en el prototipo.
# Hereda de ctypes.Structure.
class EntradaMouse(ctypes.Structure):
    # Documentación original de EntradaMouse.
    """Estructura de Windows para describir un evento de mouse."""

    # Usa «(('dx', wintypes.LONG), ('dy', wintypes.LONG), ('mouseData', wintypes.DWORD), ('dwFlags…». Asigna
    # el resultado a «_fields_».
    _fields_ = (
        # Continúa la expresión de EntradaMouse con «("dx", wintypes.LONG),».
        ("dx", wintypes.LONG),
        # Continúa la expresión de EntradaMouse con «("dy", wintypes.LONG),».
        ("dy", wintypes.LONG),
        # Continúa la expresión de EntradaMouse con «("mouseData", wintypes.DWORD),».
        ("mouseData", wintypes.DWORD),
        # Continúa la expresión de EntradaMouse con «("dwFlags", wintypes.DWORD),».
        ("dwFlags", wintypes.DWORD),
        # Continúa la expresión de EntradaMouse con «("time", wintypes.DWORD),».
        ("time", wintypes.DWORD),
        # Continúa la expresión de EntradaMouse con «("dwExtraInfo", wintypes.WPARAM),».
        ("dwExtraInfo", wintypes.WPARAM),
    # Termina la expresión abierta en las líneas anteriores.
    )


# UnionEntrada — Agrupa las posibles cargas de entrada.
# Hereda de ctypes.Union.
class UnionEntrada(ctypes.Union):
    # Documentación original de UnionEntrada.
    """Unión de datos de entrada usada por la API SendInput de Windows."""

    # Usa «(('mi', EntradaMouse),)». Asigna el resultado a «_fields_».
    _fields_ = (("mi", EntradaMouse),)


# Entrada — Envuelve el movimiento con el tipo que requiere Windows.
# Hereda de ctypes.Structure.
class Entrada(ctypes.Structure):
    # Documentación original de Entrada.
    """Estructura completa de evento que recibe SendInput."""

    # Usa «(('type', wintypes.DWORD), ('union', UnionEntrada))». Asigna el resultado a «_fields_».
    _fields_ = (("type", wintypes.DWORD), ("union", UnionEntrada))


# Usa «[wintypes.UINT, ctypes.POINTER(Entrada), ctypes.c_int]». Asigna el resultado a
# «user32.SendInput.argtypes».
user32.SendInput.argtypes = [
    # Continúa la expresión de gestos1.py con «wintypes.UINT,».
    wintypes.UINT,
    # Continúa la expresión de gestos1.py con «ctypes.POINTER(Entrada),».
    ctypes.POINTER(Entrada),
    # Continúa la expresión de gestos1.py con «ctypes.c_int,».
    ctypes.c_int,
# Termina la expresión abierta en las líneas anteriores.
]
# Asigna a «user32.SendInput.restype» la referencia actual de «wintypes.UINT».
user32.SendInput.restype = wintypes.UINT

# Llama a «user32.GetSystemMetrics» con «0». Asigna el resultado a «ANCHO_PANTALLA».
ANCHO_PANTALLA = user32.GetSystemMetrics(0)
# Llama a «user32.GetSystemMetrics» con «1». Asigna el resultado a «ALTO_PANTALLA».
ALTO_PANTALLA = user32.GetSystemMetrics(1)
# Asigna «2» a «MOUSEEVENTF_LEFTDOWN».
MOUSEEVENTF_LEFTDOWN = 0x0002
# Asigna «4» a «MOUSEEVENTF_LEFTUP».
MOUSEEVENTF_LEFTUP = 0x0004
# Asigna «8» a «MOUSEEVENTF_RIGHTDOWN».
MOUSEEVENTF_RIGHTDOWN = 0x0008
# Asigna «16» a «MOUSEEVENTF_RIGHTUP».
MOUSEEVENTF_RIGHTUP = 0x0010
# Asigna «0.3» a «UMBRAL_CLIC».
UMBRAL_CLIC = 0.30
# Asigna «0.4» a «UMBRAL_LIBERAR_CLIC».
UMBRAL_LIBERAR_CLIC = 0.40


# Entra en esta rama si se cumple «ANCHO_PANTALLA <= 0 or ALTO_PANTALLA <= 0».
if ANCHO_PANTALLA <= 0 or ALTO_PANTALLA <= 0:
    # Interrumpe el flujo y comunica «RuntimeError('No se pudieron obtener las dimensiones de la pantalla')».
    raise RuntimeError("No se pudieron obtener las dimensiones de la pantalla")


# mover_cursor — Lleva el cursor a la coordenada calculada por el prototipo.
# Parámetro punta_indice → coordenadas de la yema del índice.
# Parámetro ancho_frame → ancho del fotograma en píxeles.
# Parámetro alto_frame → altura del fotograma en píxeles.
# Parámetro area → región de trabajo.
# Llamadas directas según la ruta que se tome → area.mapear, user32.SetCursorPos, ctypes.WinError,
# ctypes.get_last_error.
# Al terminar normalmente devuelve None.
def mover_cursor(punta_indice, ancho_frame, alto_frame, area):
    # Documentación original de mover_cursor.
    """Proyecta la punta del índice desde el área activa al monitor."""
    # Llama a «area.mapear» con «x ← punta_indice.x * ancho_frame, y ← punta_indice.y * alto_frame,
    # ancho_pantalla ← ANCHO_PANTALLA, alto_pantalla ← ALTO_PANTALLA». Asigna el resultado a «(x, y)».
    x, y = area.mapear(
        # Pasa «punta_indice.x * ancho_frame» a «area.mapear».
        punta_indice.x * ancho_frame,
        # Pasa «punta_indice.y * alto_frame» a «area.mapear».
        punta_indice.y * alto_frame,
        # Pasa «ANCHO_PANTALLA» a «area.mapear».
        ANCHO_PANTALLA,
        # Pasa «ALTO_PANTALLA» a «area.mapear».
        ALTO_PANTALLA,
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Entra en esta rama si se cumple «not user32.SetCursorPos(x, y)».
    if not user32.SetCursorPos(x, y):
        # Interrumpe el flujo y comunica «ctypes.WinError(ctypes.get_last_error())».
        raise ctypes.WinError(ctypes.get_last_error())


# hacer_clic — Envía la pulsación y la liberación del botón.
# Parámetro flags → indicadores de estado de la operación.
# Llamadas directas según la ruta que se tome → Entrada * len(flags), len, zip, user32.SendInput,
# ctypes.sizeof, ctypes.WinError, ctypes.get_last_error.
# Al terminar normalmente devuelve None.
def hacer_clic(flags):
    # L93 · Documentación original de hacer_clic.
    # L95 · Parte del texto de varias líneas iniciado en la línea 93.
    # L96 · Parte del texto de varias líneas iniciado en la línea 93.
    # L97 · Parte del texto de varias líneas iniciado en la línea 93.
    # L99 · Parte del texto de varias líneas iniciado en la línea 93.
    # L100 · Parte del texto de varias líneas iniciado en la línea 93.
    # L101 · Parte del texto de varias líneas iniciado en la línea 93.
    """Envía uno o más eventos de botón del mouse mediante Windows.

    Args:
        flags: Secuencia de banderas de evento, por ejemplo presionar y soltar
            el botón izquierdo o derecho.

    Raises:
        OSError: Si Windows no recibe todos los eventos solicitados.
    """
    # Llama a «Entrada * len(flags)» sin pasar argumentos. Asigna el resultado a «entradas».
    entradas = (Entrada * len(flags))()
    # Recorre «zip(entradas, flags)» y asigna cada elemento a «(entrada, flag)».
    for entrada, flag in zip(entradas, flags):
        # Asigna «0» a «entrada.type».
        entrada.type = 0
        # Asigna a «entrada.union.mi.dwFlags» la referencia actual de «flag».
        entrada.union.mi.dwFlags = flag
    # Llama a «user32.SendInput» con «len(entradas), entradas, ctypes.sizeof(Entrada)». Asigna el resultado a
    # «enviados».
    enviados = user32.SendInput(
        # Pasa «len(entradas)» a «user32.SendInput».
        len(entradas),
        # Pasa «entradas» a «user32.SendInput».
        entradas,
        # Pasa «ctypes.sizeof(Entrada)» a «user32.SendInput».
        ctypes.sizeof(Entrada),
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Entra en esta rama si se cumple «enviados != len(entradas)».
    if enviados != len(entradas):
        # Interrumpe el flujo y comunica «ctypes.WinError(ctypes.get_last_error())».
        raise ctypes.WinError(ctypes.get_last_error())


# distancia_entre — Calcula la distancia entre dos puntos detectados.
# Parámetro punto_a → primer extremo del segmento.
# Parámetro punto_b → segundo extremo del segmento.
# Parámetro ancho → ancho de la imagen en píxeles.
# Parámetro alto → alto de la imagen en píxeles.
# Llamadas directas según la ruta que se tome → math.hypot.
# Retornos explícitos → math.hypot((punto_a.x - punto_b.x) * ancho, (punto_a.y - punto_b.y) * alto).
def distancia_entre(punto_a, punto_b, ancho, alto):
    # L116 · Documentación original de distancia_entre.
    # L118 · Parte del texto de varias líneas iniciado en la línea 116.
    # L119 · Parte del texto de varias líneas iniciado en la línea 116.
    # L120 · Parte del texto de varias líneas iniciado en la línea 116.
    # L121 · Parte del texto de varias líneas iniciado en la línea 116.
    # L122 · Parte del texto de varias líneas iniciado en la línea 116.
    # L123 · Parte del texto de varias líneas iniciado en la línea 116.
    """Calcula distancia euclidiana entre dos landmarks, en píxeles.

    Args:
        punto_a: Primer landmark con coordenadas ``x`` e ``y`` normalizadas.
        punto_b: Segundo landmark con coordenadas ``x`` e ``y`` normalizadas.
        ancho: Ancho del frame en píxeles.
        alto: Alto del frame en píxeles.
    """
    # Llama a «math.hypot» con «(punto_a.x - punto_b.x) * ancho, (punto_a.y - punto_b.y) * alto» y devuelve el
    # resultado.
    return math.hypot(
        # Pasa «(punto_a.x - punto_b.x) * ancho» a «math.hypot».
        (punto_a.x - punto_b.x) * ancho,
        # Pasa «(punto_a.y - punto_b.y) * alto» a «math.hypot».
        (punto_a.y - punto_b.y) * alto,
    # Termina la expresión abierta en las líneas anteriores.
    )


# calcular_porcentaje_pellizco — Expresa la apertura de pinza como porcentaje dentro del rango calibrado.
# Parámetro puntos_mano → articulaciones de la mano detectada.
# Parámetro ancho → ancho de la imagen en píxeles.
# Parámetro alto → alto de la imagen en píxeles.
# Llamadas directas según la ruta que se tome → distancia_entre, max, min, int, math.ceil.
# Retornos explícitos → int(math.ceil(porcentaje / 5) * 5).
def calcular_porcentaje_pellizco(puntos_mano, ancho, alto):
    # L131 · Documentación original de calcular_porcentaje_pellizco.
    # L133 · Parte del texto de varias líneas iniciado en la línea 131.
    # L134 · Parte del texto de varias líneas iniciado en la línea 131.
    # L135 · Parte del texto de varias líneas iniciado en la línea 131.
    # L136 · Parte del texto de varias líneas iniciado en la línea 131.
    # L137 · Parte del texto de varias líneas iniciado en la línea 131.
    # L139 · Parte del texto de varias líneas iniciado en la línea 131.
    # L140 · Parte del texto de varias líneas iniciado en la línea 131.
    # L141 · Parte del texto de varias líneas iniciado en la línea 131.
    # L142 · Parte del texto de varias líneas iniciado en la línea 131.
    """Convierte la separación pulgar-índice en porcentaje, en saltos de 5.

    Args:
        puntos_mano: Landmarks de una mano, con las puntas del pulgar e índice
            en los índices 4 y 8.
        ancho: Ancho del frame en píxeles.
        alto: Alto del frame en píxeles.

    Returns:
        Porcentaje entero entre 0 y 100, redondeado hacia arriba al siguiente
        múltiplo de cinco.
    """
    # Llama a «distancia_entre» con «punto_a ← puntos_mano[4], punto_b ← puntos_mano[8], ancho, alto». Asigna
    # el resultado a «distancia_pellizco».
    distancia_pellizco = distancia_entre(
        # Pasa «alto» a «distancia_entre».
        puntos_mano[4], puntos_mano[8], ancho, alto
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Llama a «distancia_entre» con «punto_a ← puntos_mano[5], punto_b ← puntos_mano[17], ancho, alto». Asigna
    # el resultado a «ancho_palma».
    ancho_palma = distancia_entre(puntos_mano[5], puntos_mano[17], ancho, alto)
    # Divide «distancia_pellizco» por «max(ancho_palma, 1)». Asigna el resultado a «escala».
    escala = distancia_pellizco / max(ancho_palma, 1)
    # Selecciona el máximo de «0, min(100, (escala - RANGO_PELLIZCO_PALMA) / (R…». Asigna el resultado a
    # «porcentaje».
    porcentaje = max(
        # Pasa «0» a «max».
        0,
        # Pasa «min(100, (escala - RANGO_PELLIZCO_PALMA) / (RANGO_MAXIMO_PALMA - …» a «max».
        min(
            # Pasa «100» a «min».
            100,
            # Pasa «(escala - RANGO_PELLIZCO_PALMA) / (RANGO_MAXIMO_PALMA - RANGO_PEL…» a «min».
            (escala - RANGO_PELLIZCO_PALMA)
            # Continúa la expresión de calcular_porcentaje_pellizco con «/ (RANGO_MAXIMO_PALMA -
            # RANGO_PELLIZCO_PALMA)».
            / (RANGO_MAXIMO_PALMA - RANGO_PELLIZCO_PALMA)
            # Continúa la expresión de calcular_porcentaje_pellizco con «* 100,».
            * 100,
        # Termina la expresión abierta en las líneas anteriores.
        ),
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Convierte el valor a entero mediante «int» con «math.ceil(porcentaje / 5) * 5» y devuelve el resultado.
    return int(math.ceil(porcentaje / 5) * 5)


# angulo_articulacion — Calcula el ángulo formado por tres articulaciones para decidir extensión.
# Parámetro puntos_mano → articulaciones de la mano detectada.
# Parámetro inicio → primer punto del ángulo.
# Parámetro articulacion → vértice donde se mide el ángulo.
# Parámetro fin → último punto del ángulo.
# Parámetro ancho → ancho de la imagen en píxeles.
# Parámetro alto → alto de la imagen en píxeles.
# Llamadas directas según la ruta que se tome → math.hypot, math.degrees, math.acos, max, min.
# Retornos explícitos → 0 o math.degrees(math.acos(max(-1.0, min(1.0, coseno)))).
def angulo_articulacion(puntos_mano, inicio, articulacion, fin, ancho, alto):
    # L161 · Documentación original de angulo_articulacion.
    # L163 · Parte del texto de varias líneas iniciado en la línea 161.
    # L164 · Parte del texto de varias líneas iniciado en la línea 161.
    # L165 · Parte del texto de varias líneas iniciado en la línea 161.
    # L166 · Parte del texto de varias líneas iniciado en la línea 161.
    # L167 · Parte del texto de varias líneas iniciado en la línea 161.
    # L168 · Parte del texto de varias líneas iniciado en la línea 161.
    # L169 · Parte del texto de varias líneas iniciado en la línea 161.
    # L171 · Parte del texto de varias líneas iniciado en la línea 161.
    # L172 · Parte del texto de varias líneas iniciado en la línea 161.
    # L173 · Parte del texto de varias líneas iniciado en la línea 161.
    """Calcula en grados el ángulo formado por tres landmarks de un dedo.

    Args:
        puntos_mano: Landmarks de la mano.
        inicio: Índice del primer punto del ángulo.
        articulacion: Índice del vértice del ángulo.
        fin: Índice del último punto del ángulo.
        ancho: Ancho del frame en píxeles.
        alto: Alto del frame en píxeles.

    Returns:
        Ángulo entre los segmentos en grados.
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


# procesar_imagen — Interpreta la mano en la prueba histórica de ratón y dibuja las referencias de
# calibración.
# Parámetro imagen → fotograma que se procesa.
# Parámetro resultados → resultado del detector de manos.
# Llamadas directas según la ruta que se tome → enumerate, obtener_lado_espejado, distancia_entre, max,
# MODOS.index, len, np.array, int, cv2.polylines, cv2.line, calcular_area_mouse, mover_cursor, cv2.circle,
# hacer_clic, cv2.putText, calcular_porcentaje_pellizco, cv2.pointPolygonTest, angulo_articulacion,
# estados.append, sum, cv2.rectangle, min, print.
# Al terminar normalmente devuelve None.
def procesar_imagen(imagen, resultados):
    # L199 · Documentación original de procesar_imagen.
    # L201 · Parte del texto de varias líneas iniciado en la línea 199.
    # L202 · Parte del texto de varias líneas iniciado en la línea 199.
    # L203 · Parte del texto de varias líneas iniciado en la línea 199.
    # L205 · Parte del texto de varias líneas iniciado en la línea 199.
    # L206 · Parte del texto de varias líneas iniciado en la línea 199.
    # L207 · Parte del texto de varias líneas iniciado en la línea 199.
    """Procesa gestos de la mano izquierda según el modo activo.

    Args:
        imagen: Frame BGR sobre el que se dibujan resultados y guías.
        resultados: Resultado de MediaPipe con landmarks y lateralidad.

    Efectos:
        Puede mover el cursor, generar clics o imprimir flechas según el modo.
    """
    # Conecta las asignaciones con el ámbito del módulo.
    global MODO_ACTIVO, SELECTOR_ACTIVO
    # Conecta las asignaciones con el ámbito del módulo.
    global CLIC_IZQUIERDO_ACTIVO, CLIC_DERECHO_ACTIVO
    # Conecta las asignaciones con el ámbito del módulo.
    global FLECHA_VISIBLE, FLECHAS_ARMADA

    # Lee de «imagen.shape» la selección «:2». Asigna el resultado a «(alto, ancho)».
    alto, ancho = imagen.shape[:2]
    # Asigna «False» a «mano_izquierda_detectada».
    mano_izquierda_detectada = False
    # Asigna «False» a «selector_detectado».
    selector_detectado = False
    # Deja «zona_flechas» sin un valor activo (None).
    zona_flechas = None
    # Divide «ancho» por «3». Asigna el resultado a «ancho_zona».
    ancho_zona = ancho / 3
    # Deja «area_mouse» sin un valor activo (None).
    area_mouse = None

    # Recorre «enumerate(resultados.hand_landmarks)» y asigna cada elemento a «(indice, puntos_mano)».
    for indice, puntos_mano in enumerate(resultados.hand_landmarks):
        # Lee de «resultados.handedness[indice]» la selección «0». Asigna el resultado a «categoria».
        categoria = resultados.handedness[indice][0]
        # Entra en esta rama si se cumple «obtener_lado_espejado(categoria.category_name) != 'Izq'».
        if obtener_lado_espejado(categoria.category_name) != "Izq":
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue

        # Asigna «True» a «mano_izquierda_detectada».
        mano_izquierda_detectada = True
        # Usa «(0, 255, 0)». Asigna el resultado a «color».
        color = (0, 255, 0)
        # Llama a «distancia_entre» con «punto_a ← puntos_mano[4], punto_b ← puntos_mano[20], ancho, alto».
        # Asigna el resultado a «distancia_selector».
        distancia_selector = distancia_entre(
            # Pasa «alto» a «distancia_entre».
            puntos_mano[4], puntos_mano[20], ancho, alto
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Llama a «distancia_entre» con «punto_a ← puntos_mano[5], punto_b ← puntos_mano[17], ancho, alto».
        # Asigna el resultado a «ancho_palma».
        ancho_palma = distancia_entre(
            # Pasa «alto» a «distancia_entre».
            puntos_mano[5], puntos_mano[17], ancho, alto
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Divide «distancia_selector» por «max(ancho_palma, 1)». Asigna el resultado a «escala_selector».
        escala_selector = distancia_selector / max(ancho_palma, 1)
        # Evalúa la comparación «escala_selector <= UMBRAL_CAMBIO_GESTO». Asigna el resultado a
        # «selector_detectado».
        selector_detectado = escala_selector <= UMBRAL_CAMBIO_GESTO

        # Entra en esta rama si se cumple «selector_detectado and (not SELECTOR_ACTIVO)».
        if selector_detectado and not SELECTOR_ACTIVO:
            # Asigna a «modo_anterior» la referencia actual de «MODO_ACTIVO».
            modo_anterior = MODO_ACTIVO
            # Lee de «MODOS» la selección «(MODOS.index(MODO_ACTIVO) + 1) % len(MODOS)». Asigna el resultado a
            # «MODO_ACTIVO».
            MODO_ACTIVO = MODOS[(MODOS.index(MODO_ACTIVO) + 1) % len(MODOS)]
            # Asigna «True» a «SELECTOR_ACTIVO».
            SELECTOR_ACTIVO = True
            # Entra en esta rama si se cumple «modo_anterior == 'Flechas' or MODO_ACTIVO == 'Flechas'».
            if modo_anterior == "Flechas" or MODO_ACTIVO == "Flechas":
                # Asigna «False» a «FLECHAS_ARMADA».
                FLECHAS_ARMADA = False
                # Deja «FLECHA_VISIBLE» sin un valor activo (None).
                FLECHA_VISIBLE = None
        # Si las ramas anteriores fallaron, comprueba «escala_selector > UMBRAL_LIBERAR_CAMBIO».
        elif escala_selector > UMBRAL_LIBERAR_CAMBIO:
            # Asigna «False» a «SELECTOR_ACTIVO».
            SELECTOR_ACTIVO = False

        # Construye un arreglo con los datos recibidos mediante «np.array» con «[(int(puntos_mano[punto].x *
        # ancho), int(punt…, dtype=np.int32». Asigna el resultado a «contorno_palma».
        contorno_palma = np.array(
            # Pasa «[(int(puntos_mano[punto].x * ancho), int(puntos_mano[punto].y * a…» a «np.array».
            [
                # Continúa la expresión de procesar_imagen con «(».
                (
                    # Continúa la expresión de procesar_imagen con «int(puntos_mano[punto].x * ancho),».
                    int(puntos_mano[punto].x * ancho),
                    # Continúa la expresión de procesar_imagen con «int(puntos_mano[punto].y * alto),».
                    int(puntos_mano[punto].y * alto),
                # Termina la expresión abierta en las líneas anteriores.
                )
                # Continúa la expresión de procesar_imagen con «for punto in (0, 5, 9, 13, 17)».
                for punto in (0, 5, 9, 13, 17)
            # Termina la expresión abierta en las líneas anteriores.
            ],
            # Pasa el argumento dtype = «np.int32» a «np.array».
            dtype=np.int32,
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

        # Entra en esta rama si se cumple «MODO_ACTIVO == 'Mouse'».
        if MODO_ACTIVO == "Mouse":
            # Lee de «puntos_mano» la selección «8». Asigna el resultado a «punta_indice».
            punta_indice = puntos_mano[8]
            # Llama a «calcular_area_mouse» con «ancho_frame ← ancho, alto_frame ← alto, ancho_pantalla ←
            # ANCHO_PANTALLA, alto_pantalla ← ALTO_PANTALLA». Asigna el resultado a «area_mouse».
            area_mouse = calcular_area_mouse(
                # Pasa «ALTO_PANTALLA» a «calcular_area_mouse».
                ancho, alto, ANCHO_PANTALLA, ALTO_PANTALLA
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Llama a «mover_cursor» con «punta_indice, ancho, alto, area_mouse».
            mover_cursor(punta_indice, ancho, alto, area_mouse)
            # Llama a «cv2.circle» con «imagen, (int(punta_indice.x * ancho), int(punta_indic…, 10, (255, 0,
            # 255), 2».
            cv2.circle(
                # Pasa «imagen» a «cv2.circle».
                imagen,
                # Pasa «(int(punta_indice.x * ancho), int(punta_indice.y * alto))» a «cv2.circle».
                (int(punta_indice.x * ancho), int(punta_indice.y * alto)),
                # Pasa «10» a «cv2.circle».
                10,
                # Pasa «(255, 0, 255)» a «cv2.circle».
                (255, 0, 255),
                # Pasa «2» a «cv2.circle».
                2,
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Divide «distancia_entre(puntos_mano[4], puntos_mano[12], ancho, alto)» por «max(ancho_palma,
            # 1)». Asigna el resultado a «distancia_medio».
            distancia_medio = distancia_entre(
                # Pasa «alto» a «distancia_entre».
                puntos_mano[4], puntos_mano[12], ancho, alto
            # Termina la expresión abierta en las líneas anteriores.
            ) / max(ancho_palma, 1)
            # Divide «distancia_entre(puntos_mano[4], puntos_mano[16], ancho, alto)» por «max(ancho_palma,
            # 1)». Asigna el resultado a «distancia_anular».
            distancia_anular = distancia_entre(
                # Pasa «alto» a «distancia_entre».
                puntos_mano[4], puntos_mano[16], ancho, alto
            # Termina la expresión abierta en las líneas anteriores.
            ) / max(ancho_palma, 1)

            # Evalúa la comparación «distancia_medio <= UMBRAL_CLIC». Asigna el resultado a «clic_izquierdo».
            clic_izquierdo = distancia_medio <= UMBRAL_CLIC
            # Evalúa la comparación «distancia_anular <= UMBRAL_CLIC». Asigna el resultado a «clic_derecho».
            clic_derecho = distancia_anular <= UMBRAL_CLIC

            # Entra en esta rama si se cumple «selector_detectado».
            if selector_detectado:
                # Asigna «False» a «CLIC_IZQUIERDO_ACTIVO».
                CLIC_IZQUIERDO_ACTIVO = False
                # Asigna «False» a «CLIC_DERECHO_ACTIVO».
                CLIC_DERECHO_ACTIVO = False
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Entra en esta rama si se cumple «clic_izquierdo and (not CLIC_IZQUIERDO_ACTIVO)».
                if clic_izquierdo and not CLIC_IZQUIERDO_ACTIVO:
                    # Llama a «hacer_clic» con «flags ← (MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP)».
                    hacer_clic((MOUSEEVENTF_LEFTDOWN, MOUSEEVENTF_LEFTUP))
                    # Asigna «True» a «CLIC_IZQUIERDO_ACTIVO».
                    CLIC_IZQUIERDO_ACTIVO = True
                # Si las ramas anteriores fallaron, comprueba «distancia_medio > UMBRAL_LIBERAR_CLIC».
                elif distancia_medio > UMBRAL_LIBERAR_CLIC:
                    # Asigna «False» a «CLIC_IZQUIERDO_ACTIVO».
                    CLIC_IZQUIERDO_ACTIVO = False

                # Entra en esta rama si se cumple «clic_derecho and (not CLIC_DERECHO_ACTIVO)».
                if clic_derecho and not CLIC_DERECHO_ACTIVO:
                    # Llama a «hacer_clic» con «flags ← (MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP)».
                    hacer_clic((MOUSEEVENTF_RIGHTDOWN, MOUSEEVENTF_RIGHTUP))
                    # Asigna «True» a «CLIC_DERECHO_ACTIVO».
                    CLIC_DERECHO_ACTIVO = True
                # Si las ramas anteriores fallaron, comprueba «distancia_anular > UMBRAL_LIBERAR_CLIC».
                elif distancia_anular > UMBRAL_LIBERAR_CLIC:
                    # Asigna «False» a «CLIC_DERECHO_ACTIVO».
                    CLIC_DERECHO_ACTIVO = False

        # Entra en esta rama si se cumple «selector_detectado».
        if selector_detectado:
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, 'Cambio de gesto',
            # (20, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «'Cambio de gesto'» a «cv2.putText».
                "Cambio de gesto",
                # Pasa «(20, 115)» a «cv2.putText».
                (20, 115),
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «0.8» a «cv2.putText».
                0.8,
                # Pasa «(0, 255, 255)» a «cv2.putText».
                (0, 255, 255),
                # Pasa «2» a «cv2.putText».
                2,
            # Termina la expresión abierta en las líneas anteriores.
            )
        # Si las ramas anteriores fallaron, comprueba «MODO_ACTIVO == 'Porcentual'».
        elif MODO_ACTIVO == "Porcentual":
            # Llama a «calcular_porcentaje_pellizco» con «puntos_mano, ancho, alto». Asigna el resultado a
            # «porcentaje».
            porcentaje = calcular_porcentaje_pellizco(puntos_mano, ancho, alto)
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Porcentual:
            # {porcentaje}%', (20, 115), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «f'Porcentual: {porcentaje}%'» a «cv2.putText».
                f"Porcentual: {porcentaje}%",
                # Pasa «(20, 115)» a «cv2.putText».
                (20, 115),
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «0.8» a «cv2.putText».
                0.8,
                # Pasa «(255, 255, 0)» a «cv2.putText».
                (255, 255, 0),
                # Pasa «2» a «cv2.putText».
                2,
            # Termina la expresión abierta en las líneas anteriores.
            )
        # Si las ramas anteriores fallaron, comprueba «MODO_ACTIVO == 'OpenClose'».
        elif MODO_ACTIVO == "OpenClose":
            # Usa «(('Pulgar', None), ('Indice', (5, 6, 7)), ('Medio', (9, 10, 11)), ('Anular', (13, 14, 1…».
            # Asigna el resultado a «dedos».
            dedos = (
                # Continúa la expresión de procesar_imagen con «("Pulgar", None),».
                ("Pulgar", None),
                # Continúa la expresión de procesar_imagen con «("Indice", (5, 6, 7)),».
                ("Indice", (5, 6, 7)),
                # Continúa la expresión de procesar_imagen con «("Medio", (9, 10, 11)),».
                ("Medio", (9, 10, 11)),
                # Continúa la expresión de procesar_imagen con «("Anular", (13, 14, 15)),».
                ("Anular", (13, 14, 15)),
                # Continúa la expresión de procesar_imagen con «("Menique", (17, 18, 19)),».
                ("Menique", (17, 18, 19)),
            # Termina la expresión abierta en las líneas anteriores.
            )
            # Usa «[]». Asigna el resultado a «estados».
            estados = []
            # Recorre «dedos» y asigna cada elemento a «(nombre, articulaciones)».
            for nombre, articulaciones in dedos:
                # Entra en esta rama si se cumple «articulaciones is None».
                if articulaciones is None:
                    # Usa «(puntos_mano[4].x * ancho, puntos_mano[4].y * alto)». Asigna el resultado a
                    # «punto_pulgar».
                    punto_pulgar = (
                        # Continúa la expresión de procesar_imagen con «puntos_mano[4].x * ancho,».
                        puntos_mano[4].x * ancho,
                        # Continúa la expresión de procesar_imagen con «puntos_mano[4].y * alto,».
                        puntos_mano[4].y * alto,
                    # Termina la expresión abierta en las líneas anteriores.
                    )
                    # Evalúa la comparación «cv2.pointPolygonTest(contorno_palma, punto_pulgar, False) < 0».
                    # Asigna el resultado a «extendido».
                    extendido = cv2.pointPolygonTest(
                        # Pasa «contorno_palma» a «cv2.pointPolygonTest».
                        contorno_palma,
                        # Pasa «punto_pulgar» a «cv2.pointPolygonTest».
                        punto_pulgar,
                        # Pasa «False» a «cv2.pointPolygonTest».
                        False,
                    # Termina la expresión abierta en las líneas anteriores.
                    ) < 0
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Asigna a «(inicio, articulacion, fin)» la referencia actual de «articulaciones».
                    inicio, articulacion, fin = articulaciones
                    # Elige «145» si se cumple «nombre == 'Anular'» y en otro caso usa «160». Asigna el
                    # resultado a «umbral».
                    umbral = 145 if nombre == "Anular" else 160
                    # Evalúa la comparación «angulo_articulacion(puntos_mano, inicio, articulacion, fin,
                    # ancho, alto) >= umbral». Asigna el resultado a «extendido».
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
                        # Continúa la expresión de procesar_imagen con «>= umbral».
                        >= umbral
                    # Termina la expresión abierta en las líneas anteriores.
                    )
                # Agrega a «estados» el valor «extendido». Llamadas de esta línea → estados.append(extendido).
                estados.append(extendido)

            # Suma los elementos mediante «sum» con «estados». Asigna el resultado a
            # «cantidad_dedos_extendidos».
            cantidad_dedos_extendidos = sum(estados)
            # Entra en esta rama si se cumple «cantidad_dedos_extendidos == len(estados)».
            if cantidad_dedos_extendidos == len(estados):
                # Asigna «'1'» a «estado_openclose».
                estado_openclose = "1"
            # Si las ramas anteriores fallaron, comprueba «cantidad_dedos_extendidos <=
            # MAX_DEDOS_EXTENDIDOS_MANO_CERRADA».
            elif (
                # Continúa la expresión de procesar_imagen con «cantidad_dedos_extendidos».
                cantidad_dedos_extendidos
                # Asigna a «<» el resultado de «MAX_DEDOS_EXTENDIDOS_MANO_CERRADA».
                <= MAX_DEDOS_EXTENDIDOS_MANO_CERRADA
            # Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
            ):
                # Asigna «'0'» a «estado_openclose».
                estado_openclose = "0"
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Asigna «'I'» a «estado_openclose».
                estado_openclose = "I"
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, estado_openclose, (20,
            # 115), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 0), 3».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «estado_openclose» a «cv2.putText».
                estado_openclose,
                # Pasa «(20, 115)» a «cv2.putText».
                (20, 115),
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «1.2» a «cv2.putText».
                1.2,
                # Pasa «(255, 255, 0)» a «cv2.putText».
                (255, 255, 0),
                # Pasa «3» a «cv2.putText».
                3,
            # Termina la expresión abierta en las líneas anteriores.
            )

        # Entra en esta rama si se cumple «MODO_ACTIVO == 'Flechas'».
        if MODO_ACTIVO == "Flechas":
            # Divide «sum((puntos_mano[punto].x for punto in (0, 5, 9, 13, 17)))» por «5». Asigna el resultado
            # a «centro_palma_x».
            centro_palma_x = sum(
                # Continúa la expresión de procesar_imagen con «puntos_mano[punto].x for punto in (0, 5, 9,
                # 13, 17)».
                puntos_mano[punto].x for punto in (0, 5, 9, 13, 17)
            # Termina la expresión abierta en las líneas anteriores.
            ) / 5
            # Entra en esta rama si se cumple «centro_palma_x < 1 / 3».
            if centro_palma_x < 1 / 3:
                # Asigna «'izquierda'» a «zona_flechas».
                zona_flechas = "izquierda"
            # Si las ramas anteriores fallaron, comprueba «centro_palma_x > 2 / 3».
            elif centro_palma_x > 2 / 3:
                # Asigna «'derecha'» a «zona_flechas».
                zona_flechas = "derecha"
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Asigna «'centro'» a «zona_flechas».
                zona_flechas = "centro"

    # Dibujar el área aun cuando no haya una mano detectada.
    # Entra en esta rama si se cumple «MODO_ACTIVO == 'Mouse'».
    if MODO_ACTIVO == "Mouse":
        # Entra en esta rama si se cumple «area_mouse is None».
        if area_mouse is None:
            # Llama a «calcular_area_mouse» con «ancho_frame ← ancho, alto_frame ← alto, ancho_pantalla ←
            # ANCHO_PANTALLA, alto_pantalla ← ALTO_PANTALLA». Asigna el resultado a «area_mouse».
            area_mouse = calcular_area_mouse(
                # Pasa «ALTO_PANTALLA» a «calcular_area_mouse».
                ancho, alto, ANCHO_PANTALLA, ALTO_PANTALLA
            # Termina la expresión abierta en las líneas anteriores.
            )
        # Llama a «cv2.rectangle» con «imagen, (area_mouse.x0, area_mouse.y0), (area_mouse.x1, area_mouse.y1),
        # (255, 210, 70), 2».
        cv2.rectangle(
            # Pasa «imagen» a «cv2.rectangle».
            imagen,
            # Pasa «(area_mouse.x0, area_mouse.y0)» a «cv2.rectangle».
            (area_mouse.x0, area_mouse.y0),
            # Pasa «(area_mouse.x1, area_mouse.y1)» a «cv2.rectangle».
            (area_mouse.x1, area_mouse.y1),
            # Pasa «(255, 210, 70)» a «cv2.rectangle».
            (255, 210, 70),
            # Pasa «2» a «cv2.rectangle».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, 'Area activa del mouse',
        # (area_mouse.x0, min(alto - 8, area_mouse.y1 +…, cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 210, 70), 1».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «'Area activa del mouse'» a «cv2.putText».
            "Area activa del mouse",
            # Pasa «(area_mouse.x0, min(alto - 8, area_mouse.y1 + 22))» a «cv2.putText».
            (area_mouse.x0, min(alto - 8, area_mouse.y1 + 22)),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.5» a «cv2.putText».
            0.5,
            # Pasa «(255, 210, 70)» a «cv2.putText».
            (255, 210, 70),
            # Pasa «1» a «cv2.putText».
            1,
        # Termina la expresión abierta en las líneas anteriores.
        )

    # Entra en esta rama si se cumple «MODO_ACTIVO == 'Flechas'».
    if MODO_ACTIVO == "Flechas":
        # Entra en esta rama si se cumple «zona_flechas == 'centro'».
        if zona_flechas == "centro":
            # Asigna «True» a «FLECHAS_ARMADA».
            FLECHAS_ARMADA = True
            # Deja «FLECHA_VISIBLE» sin un valor activo (None).
            FLECHA_VISIBLE = None
        # Si las ramas anteriores fallaron, comprueba «zona_flechas in ('izquierda', 'derecha') and
        # FLECHAS_ARMADA».
        elif zona_flechas in ("izquierda", "derecha") and FLECHAS_ARMADA:
            # Elige «'<-'» si se cumple «zona_flechas == 'izquierda'» y en otro caso usa «'->'». Asigna el
            # resultado a «flecha».
            flecha = "<-" if zona_flechas == "izquierda" else "->"
            # Escribe en la salida «f'Flecha {flecha}'». Llamadas de esta línea → print(f'Flecha {flecha}').
            print(f"Flecha {flecha}")
            # Asigna a «FLECHA_VISIBLE» la referencia actual de «flecha».
            FLECHA_VISIBLE = flecha
            # Asigna «False» a «FLECHAS_ARMADA».
            FLECHAS_ARMADA = False
        # Si las ramas anteriores fallaron, comprueba «zona_flechas is None».
        elif zona_flechas is None:
            # Asigna «False» a «FLECHAS_ARMADA».
            FLECHAS_ARMADA = False
            # Deja «FLECHA_VISIBLE» sin un valor activo (None).
            FLECHA_VISIBLE = None
        # Llama a «cv2.line» con «imagen, (ancho // 3, 0), (ancho // 3, alto), (100, 100, 100), 1».
        cv2.line(imagen, (ancho // 3, 0), (ancho // 3, alto), (100, 100, 100), 1)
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
        # Recorre «(('IZQ', ancho // 6), ('CENTRO', ancho // 2), ('DER', 5 * ancho // 6))» y asigna cada
        # elemento a «(etiqueta, centro_x)».
        for etiqueta, centro_x in (
            # Continúa la expresión de procesar_imagen con «("IZQ", ancho // 6),».
            ("IZQ", ancho // 6),
            # Continúa la expresión de procesar_imagen con «("CENTRO", ancho // 2),».
            ("CENTRO", ancho // 2),
            # Continúa la expresión de procesar_imagen con «("DER", 5 * ancho // 6),».
            ("DER", 5 * ancho // 6),
        # Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
        ):
            # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, etiqueta, (centro_x -
            # 35, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (180, 180, 180), 2».
            cv2.putText(
                # Pasa «imagen» a «cv2.putText».
                imagen,
                # Pasa «etiqueta» a «cv2.putText».
                etiqueta,
                # Pasa «(centro_x - 35, 30)» a «cv2.putText».
                (centro_x - 35, 30),
                # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
                cv2.FONT_HERSHEY_SIMPLEX,
                # Pasa «0.7» a «cv2.putText».
                0.7,
                # Pasa «(180, 180, 180)» a «cv2.putText».
                (180, 180, 180),
                # Pasa «2» a «cv2.putText».
                2,
            # Termina la expresión abierta en las líneas anteriores.
            )
    # Sigue esta alternativa si no se tomó la rama anterior.
    else:
        # Asigna «False» a «FLECHAS_ARMADA».
        FLECHAS_ARMADA = False
        # Deja «FLECHA_VISIBLE» sin un valor activo (None).
        FLECHA_VISIBLE = None

    # Elige «'Mano izquierda detectada'» si se cumple «mano_izquierda_detectada» y en otro caso usa «'No se
    # detecta la mano izquierda'». Asigna el resultado a «texto».
    texto = (
        # Continúa la expresión de procesar_imagen con «"Mano izquierda detectada"».
        "Mano izquierda detectada"
        # Continúa la expresión de procesar_imagen con «if mano_izquierda_detectada».
        if mano_izquierda_detectada
        # Continúa la expresión de procesar_imagen con «else "No se detecta la mano izquierda"».
        else "No se detecta la mano izquierda"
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
    # Entra en esta rama si se cumple «FLECHA_VISIBLE is not None».
    if FLECHA_VISIBLE is not None:
        # Dibuja la etiqueta sobre el fotograma mediante «cv2.putText» con «imagen, f'Flecha:
        # {FLECHA_VISIBLE}', (20, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2».
        cv2.putText(
            # Pasa «imagen» a «cv2.putText».
            imagen,
            # Pasa «f'Flecha: {FLECHA_VISIBLE}'» a «cv2.putText».
            f"Flecha: {FLECHA_VISIBLE}",
            # Pasa «(20, 150)» a «cv2.putText».
            (20, 150),
            # Pasa «cv2.FONT_HERSHEY_SIMPLEX» a «cv2.putText».
            cv2.FONT_HERSHEY_SIMPLEX,
            # Pasa «0.8» a «cv2.putText».
            0.8,
            # Pasa «(0, 255, 255)» a «cv2.putText».
            (0, 255, 255),
            # Pasa «2» a «cv2.putText».
            2,
        # Termina la expresión abierta en las líneas anteriores.
        )


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «ejecutar_detector» con «procesar_imagen, 'Gestos - presiona q para salir'».
    ejecutar_detector(
        # Pasa «procesar_imagen» a «ejecutar_detector».
        procesar_imagen,
        # Pasa «'Gestos - presiona q para salir'» a «ejecutar_detector».
        "Gestos - presiona q para salir",
    # Termina la expresión abierta en las líneas anteriores.
    )
