# Documentación original de test_mouse_mapping.py.
"""Pruebas de la transformación de mouse sin cámara, pantalla ni Win32."""

# Carga unittest para usarlo en este ámbito.
import unittest
# Importa calcular_area_mouse desde application.desktop.mouse_mapping.
from application.desktop.mouse_mapping import calcular_area_mouse


# MouseMappingTests — Agrupa los casos que comprueban mouse mapping.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_esquinas_y_centro, test_proporcion_y_centrado, test_saturacion_fuera_de_area,
# test_fraccion_configurable.
class MouseMappingTests(unittest.TestCase):
    # MouseMappingTests.test_esquinas_y_centro — Comprueba el siguiente comportamiento. Centro y esquinas.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → calcular_area_mouse, self.assertEqual, area.mapear.
    # Al terminar normalmente devuelve None.
    def test_esquinas_y_centro(self):
        # Llama a «calcular_area_mouse» con «ancho_frame ← 640, alto_frame ← 480, ancho_pantalla ← 1920,
        # alto_pantalla ← 1080». Asigna el resultado a «area».
        area = calcular_area_mouse(640, 480, 1920, 1080)
        # Usa «(((area.x0, area.y0), (0, 0)), ((area.x1, area.y0), (1919, 0)), ((area.x0, area.y1), (0…».
        # Asigna el resultado a «esquinas».
        esquinas = (
            # Continúa la expresión de MouseMappingTests.test_esquinas_y_centro con «((area.x0, area.y0), (0,
            # 0)),».
            ((area.x0, area.y0), (0, 0)),
            # Continúa la expresión de MouseMappingTests.test_esquinas_y_centro con «((area.x1, area.y0),
            # (1919, 0)),».
            ((area.x1, area.y0), (1919, 0)),
            # Continúa la expresión de MouseMappingTests.test_esquinas_y_centro con «((area.x0, area.y1), (0,
            # 1079)),».
            ((area.x0, area.y1), (0, 1079)),
            # Continúa la expresión de MouseMappingTests.test_esquinas_y_centro con «((area.x1, area.y1),
            # (1919, 1079)),».
            ((area.x1, area.y1), (1919, 1079)),
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Recorre «esquinas» y asigna cada elemento a «(punto, esperado)».
        for punto, esperado in esquinas:
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «area.mapear(*punto, 1920, 1080), esperado».
            self.assertEqual(area.mapear(*punto, 1920, 1080), esperado)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «area.mapear((area.x0 + area.x1) / 2, (area.y0…, (960, 540)».
        self.assertEqual(area.mapear((area.x0 + area.x1) / 2,
                                     # Pasa «(area.y0 + area.y1) / 2» a «area.mapear».
                                     (area.y0 + area.y1) / 2,
                                     # Pasa «1080» a «area.mapear».
                                     1920, 1080), (960, 540))

    # MouseMappingTests.test_proporcion_y_centrado — Comprueba el siguiente comportamiento. Proporción y
    # centrado.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → calcular_area_mouse, self.assertLess, abs,
    # self.assertLessEqual.
    # Al terminar normalmente devuelve None.
    def test_proporcion_y_centrado(self):
        # Recorre «(((640, 480), (1920, 1080)), ((1280, 720), (3440, 1440)), ((1280, 720), (1080, 1920)), …» y
        # asigna cada elemento a «(camara, monitor)».
        for camara, monitor in (
            # Continúa la expresión de MouseMappingTests.test_proporcion_y_centrado con «((640, 480), (1920,
            # 1080)),».
            ((640, 480), (1920, 1080)),
            # Continúa la expresión de MouseMappingTests.test_proporcion_y_centrado con «((1280, 720), (3440,
            # 1440)),».
            ((1280, 720), (3440, 1440)),
            # Continúa la expresión de MouseMappingTests.test_proporcion_y_centrado con «((1280, 720), (1080,
            # 1920)),».
            ((1280, 720), (1080, 1920)),
            # Continúa la expresión de MouseMappingTests.test_proporcion_y_centrado con «((1920, 1080), (1920,
            # 1080)),».
            ((1920, 1080), (1920, 1080)),
        # Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
        ):
            # Llama a «calcular_area_mouse» con «*camara, *monitor». Asigna el resultado a «area».
            area = calcular_area_mouse(*camara, *monitor)
            # Llama a «self.assertLess» con «abs(area.ancho - area.alto * monitor[0] / mon…, 2.5».
            self.assertLess(abs(area.ancho - area.alto * monitor[0] / monitor[1]), 2.5)
            # Llama a «self.assertLessEqual» con «abs(area.x0 - (camara[0] - 1 - area.x1)), 1».
            self.assertLessEqual(abs(area.x0 - (camara[0] - 1 - area.x1)), 1)
            # Llama a «self.assertLessEqual» con «abs(area.y0 - (camara[1] - 1 - area.y1)), 1».
            self.assertLessEqual(abs(area.y0 - (camara[1] - 1 - area.y1)), 1)
            # Llama a «self.assertLess» con «area.ancho, camara[0] - 1».
            self.assertLess(area.ancho, camara[0] - 1)
            # Llama a «self.assertLess» con «area.alto, camara[1] - 1».
            self.assertLess(area.alto, camara[1] - 1)

    # MouseMappingTests.test_saturacion_fuera_de_area — Comprueba el siguiente comportamiento. Saturación en
    # bordes.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → calcular_area_mouse, self.assertEqual, area.mapear.
    # Al terminar normalmente devuelve None.
    def test_saturacion_fuera_de_area(self):
        # Llama a «calcular_area_mouse» con «ancho_frame ← 640, alto_frame ← 480, ancho_pantalla ← 1920,
        # alto_pantalla ← 1080». Asigna el resultado a «area».
        area = calcular_area_mouse(640, 480, 1920, 1080)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «area.mapear(-20, -30, 1920, 1080), (0, 0)».
        self.assertEqual(area.mapear(-20, -30, 1920, 1080), (0, 0))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «area.mapear(700, 500, 1920, 1080), (1919, 1079)».
        self.assertEqual(area.mapear(700, 500, 1920, 1080), (1919, 1079))

    # MouseMappingTests.test_fraccion_configurable — Comprueba el siguiente comportamiento. Fracción
    # configurable de la cámara.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → calcular_area_mouse, self.assertGreater,
    # self.assertRaises.
    # Al terminar normalmente devuelve None.
    def test_fraccion_configurable(self):
        # Llama a «calcular_area_mouse» con «ancho_frame ← 640, alto_frame ← 480, ancho_pantalla ← 1920,
        # alto_pantalla ← 1080, fraccion ← 0.4». Asigna el resultado a «pequena».
        pequena = calcular_area_mouse(640, 480, 1920, 1080, 0.4)
        # Llama a «calcular_area_mouse» con «ancho_frame ← 640, alto_frame ← 480, ancho_pantalla ← 1920,
        # alto_pantalla ← 1080, fraccion ← 0.8». Asigna el resultado a «grande».
        grande = calcular_area_mouse(640, 480, 1920, 1080, 0.8)
        # Llama a «self.assertGreater» con «grande.ancho, pequena.ancho».
        self.assertGreater(grande.ancho, pequena.ancho)
        # Llama a «self.assertGreater» con «grande.alto, pequena.alto».
        self.assertGreater(grande.alto, pequena.alto)
        # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un error.
        with self.assertRaises(ValueError):
            # Llama a «calcular_area_mouse» con «ancho_frame ← 640, alto_frame ← 480, ancho_pantalla ← 1920,
            # alto_pantalla ← 1080, fraccion ← 0».
            calcular_area_mouse(640, 480, 1920, 1080, 0)
