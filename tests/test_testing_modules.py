"""Pruebas del selector sin abrir ventanas ni ejecutar dispositivos."""

import sys
import unittest
from testing_modules import OPCIONES, buscar_opcion, comando


# Agrupa los casos que comprueban testing modules.
class TestingModulesTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Búsqueda por nombre y número.
    def test_buscar_por_indice_y_nombre(self):
        for i, opcion in enumerate(OPCIONES, 1):
            self.assertIs(buscar_opcion(str(i)), opcion)
            self.assertIs(buscar_opcion(opcion.clave.upper()), opcion)
        self.assertIsNone(buscar_opcion("0"))
        self.assertIsNone(buscar_opcion("no-existe"))
        self.assertIsNone(buscar_opcion(str(len(OPCIONES) + 1)))

    # Comprueba el siguiente comportamiento. Uso del intérprete actual.
    def test_comando_conserva_interprete_actual(self):
        self.assertEqual(comando(buscar_opcion("mouse")),
                         [sys.executable, "-u", "main.py", "mouse"])
        self.assertEqual(comando(buscar_opcion("evaluar-lsc"))[-2:],
                         ["training.auditar_lsc", "--holdout"])

    # Comprueba el siguiente comportamiento. Confirmación antes de modificar datos.
    def test_operaciones_que_escriben_datos_requieren_confirmacion(self):
        self.assertEqual({op.clave for op in OPCIONES if op.modifica},
                         {"capturar-lsc", "entrenar-lsc"})
