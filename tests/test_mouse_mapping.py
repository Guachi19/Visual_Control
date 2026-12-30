"""Pruebas de la transformación de mouse sin cámara, pantalla ni Win32."""

import unittest
from application.desktop.mouse_mapping import calcular_area_mouse


# Agrupa los casos que comprueban mouse mapping.
class MouseMappingTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Centro y esquinas.
    def test_esquinas_y_centro(self):
        area = calcular_area_mouse(640, 480, 1920, 1080)
        esquinas = (
            ((area.x0, area.y0), (0, 0)),
            ((area.x1, area.y0), (1919, 0)),
            ((area.x0, area.y1), (0, 1079)),
            ((area.x1, area.y1), (1919, 1079)),
        )
        for punto, esperado in esquinas:
            self.assertEqual(area.mapear(*punto, 1920, 1080), esperado)
        self.assertEqual(area.mapear((area.x0 + area.x1) / 2,
                                     (area.y0 + area.y1) / 2,
                                     1920, 1080), (960, 540))

    # Comprueba el siguiente comportamiento. Proporción y centrado.
    def test_proporcion_y_centrado(self):
        for camara, monitor in (
            ((640, 480), (1920, 1080)),
            ((1280, 720), (3440, 1440)),
            ((1280, 720), (1080, 1920)),
            ((1920, 1080), (1920, 1080)),
        ):
            area = calcular_area_mouse(*camara, *monitor)
            self.assertLess(abs(area.ancho - area.alto * monitor[0] / monitor[1]), 2.5)
            self.assertLessEqual(abs(area.x0 - (camara[0] - 1 - area.x1)), 1)
            self.assertLessEqual(abs(area.y0 - (camara[1] - 1 - area.y1)), 1)
            self.assertLess(area.ancho, camara[0] - 1)
            self.assertLess(area.alto, camara[1] - 1)

    # Comprueba el siguiente comportamiento. Saturación en bordes.
    def test_saturacion_fuera_de_area(self):
        area = calcular_area_mouse(640, 480, 1920, 1080)
        self.assertEqual(area.mapear(-20, -30, 1920, 1080), (0, 0))
        self.assertEqual(area.mapear(700, 500, 1920, 1080), (1919, 1079))

    # Comprueba el siguiente comportamiento. Fracción configurable de la cámara.
    def test_fraccion_configurable(self):
        pequena = calcular_area_mouse(640, 480, 1920, 1080, 0.4)
        grande = calcular_area_mouse(640, 480, 1920, 1080, 0.8)
        self.assertGreater(grande.ancho, pequena.ancho)
        self.assertGreater(grande.alto, pequena.alto)
        with self.assertRaises(ValueError):
            calcular_area_mouse(640, 480, 1920, 1080, 0)
