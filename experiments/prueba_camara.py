"""Prueba mínima para confirmar que la cámara puede abrirse."""

from core.detector_comun import ejecutar_camara


# El procesador vacío permite comprobar la captura sin cargar un clasificador.
if __name__ == "__main__":
    ejecutar_camara(lambda imagen: None, "Prueba de camara")
