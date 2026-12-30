# Documentación original de test_testing_modules.py.
"""Pruebas del selector sin abrir ventanas ni ejecutar dispositivos."""

# Carga sys para usarlo en este ámbito.
import sys
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa OPCIONES, buscar_opcion, comando desde testing_modules.
from testing_modules import OPCIONES, buscar_opcion, comando


# TestingModulesTests — Agrupa los casos que comprueban testing modules.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_buscar_por_indice_y_nombre, test_comando_conserva_interprete_actual,
# test_operaciones_que_escriben_datos_requieren_confirmacion.
class TestingModulesTests(unittest.TestCase):
    # TestingModulesTests.test_buscar_por_indice_y_nombre — Comprueba el siguiente comportamiento. Búsqueda
    # por nombre y número.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → enumerate, self.assertIs, buscar_opcion, str,
    # opcion.clave.upper, self.assertIsNone, len.
    # Al terminar normalmente devuelve None.
    def test_buscar_por_indice_y_nombre(self):
        # Recorre «enumerate(OPCIONES, 1)» y asigna cada elemento a «(i, opcion)».
        for i, opcion in enumerate(OPCIONES, 1):
            # Llama a «self.assertIs» con «buscar_opcion(str(i)), opcion».
            self.assertIs(buscar_opcion(str(i)), opcion)
            # Llama a «self.assertIs» con «buscar_opcion(opcion.clave.upper()), opcion».
            self.assertIs(buscar_opcion(opcion.clave.upper()), opcion)
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «buscar_opcion('0')».
        self.assertIsNone(buscar_opcion("0"))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «buscar_opcion('no-existe')».
        self.assertIsNone(buscar_opcion("no-existe"))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con
        # «buscar_opcion(str(len(OPCIONES) + 1))».
        self.assertIsNone(buscar_opcion(str(len(OPCIONES) + 1)))

    # TestingModulesTests.test_comando_conserva_interprete_actual — Comprueba el siguiente comportamiento. Uso
    # del intérprete actual.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual, comando, buscar_opcion.
    # Al terminar normalmente devuelve None.
    def test_comando_conserva_interprete_actual(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «comando(buscar_opcion('mouse')), [sys.executable, '-u', 'main.py', 'mouse']».
        self.assertEqual(comando(buscar_opcion("mouse")),
                         # Pasa «[sys.executable, '-u', 'main.py', 'mouse']» a «self.assertEqual».
                         [sys.executable, "-u", "main.py", "mouse"])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «comando(buscar_opcion('evaluar-lsc'))[-2:], ['training.auditar_lsc', '--holdout']».
        self.assertEqual(comando(buscar_opcion("evaluar-lsc"))[-2:],
                         # Pasa «['training.auditar_lsc', '--holdout']» a «self.assertEqual».
                         ["training.auditar_lsc", "--holdout"])

    # TestingModulesTests.test_operaciones_que_escriben_datos_requieren_confirmacion — Comprueba el siguiente
    # comportamiento. Confirmación antes de modificar datos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_operaciones_que_escriben_datos_requieren_confirmacion(self):
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «{op.clave for
        # op in OPCIONES if op.modifica}, {'capturar-lsc', 'entrenar-lsc'}».
        self.assertEqual({op.clave for op in OPCIONES if op.modifica},
                         # Pasa «{'capturar-lsc', 'entrenar-lsc'}» a «self.assertEqual».
                         {"capturar-lsc", "entrenar-lsc"})
