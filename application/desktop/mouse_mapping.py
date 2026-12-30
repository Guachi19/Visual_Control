"""Transformación afín entre el área activa de cámara y el monitor principal."""

from dataclasses import dataclass


# Fracción lineal del mayor rectángulo con la proporción del monitor.
# 0.65 = zona cómoda; 1.0 = máximo rectángulo proporcional posible.
FRACCION_AREA_MOUSE = 0.65


@dataclass(frozen=True)
# Describe el área de cámara que corresponde al monitor.
class RectanguloMouse:
    x0: int
    y0: int
    x1: int
    y1: int

    @property
    # Mide la distancia horizontal entre límites.
    def ancho(self):
        return self.x1 - self.x0

    @property
    # Mide la distancia vertical entre límites.
    def alto(self):
        return self.y1 - self.y0

    # Normaliza dentro del área y escala a la resolución del monitor.
    def mapear(self, x, y, ancho_pantalla, alto_pantalla):
        """Convierte píxeles de cámara a coordenadas de pantalla.

        Las cuatro esquinas del rectángulo corresponden a las cuatro
        esquinas de pantalla. Fuera del área se satura al borde más cercano.
        """
        if ancho_pantalla < 1 or alto_pantalla < 1:
            raise ValueError("Dimensiones de pantalla inválidas")
        u = max(0.0, min(1.0, (x - self.x0) / self.ancho))
        v = max(0.0, min(1.0, (y - self.y0) / self.alto))
        return (
            round(u * (ancho_pantalla - 1)),
            round(v * (alto_pantalla - 1)),
        )


# Ajusta el rectángulo a la proporción de la pantalla y a los márgenes configurados.
def calcular_area_mouse(ancho_frame, alto_frame, ancho_pantalla, alto_pantalla,
                         fraccion=FRACCION_AREA_MOUSE):
    """Crea un rectángulo centrado que conserva la proporción del monitor.

    Se usa una fracción lineal del mayor rectángulo que cabe en la cámara.
    Los bordes se redondean a píxeles enteros para coincidir con el dibujo.
    """
    if min(ancho_frame, alto_frame, ancho_pantalla, alto_pantalla) < 2:
        raise ValueError("Las dimensiones deben ser de al menos dos píxeles")
    if not 0 < fraccion <= 1:
        raise ValueError("La fracción de área debe estar entre 0 y 1")

    disponible_x = ancho_frame - 1
    disponible_y = alto_frame - 1
    proporcion = ancho_pantalla / alto_pantalla
    ancho_max = min(disponible_x, disponible_y * proporcion)
    alto_max = ancho_max / proporcion

    ancho = max(1, min(disponible_x, round(ancho_max * fraccion)))
    alto = max(1, min(disponible_y, round(alto_max * fraccion)))
    x0 = (disponible_x - ancho) // 2
    y0 = (disponible_y - alto) // 2
    return RectanguloMouse(x0, y0, x0 + ancho, y0 + alto)
