# Documentación original de prueba_camara.py.
"""Prueba mínima para confirmar que la cámara puede abrirse."""

# Importa ejecutar_camara desde core.detector_comun.
from core.detector_comun import ejecutar_camara


# El procesador vacío permite comprobar la captura sin cargar un clasificador.
if __name__ == "__main__":
    # Llama a «ejecutar_camara» con «lambda imagen: None, 'Prueba de camara'».
    ejecutar_camara(lambda imagen: None, "Prueba de camara")
