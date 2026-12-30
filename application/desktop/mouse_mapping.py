# Documentación original de mouse_mapping.py.
"""Transformación afín entre el área activa de cámara y el monitor principal."""

# Importa dataclass desde dataclasses.
from dataclasses import dataclass


# Fracción lineal del mayor rectángulo con la proporción del monitor.
# 0.65 = zona cómoda; 1.0 = máximo rectángulo proporcional posible.
# Asigna «0.65» a «FRACCION_AREA_MOUSE».
FRACCION_AREA_MOUSE = 0.65


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# RectanguloMouse — Describe el área de cámara que corresponde al monitor.
# Métodos definidos aquí → ancho, alto, mapear.
class RectanguloMouse:
    # Declara «x0» de tipo «int».
    x0: int
    # Declara «y0» de tipo «int».
    y0: int
    # Declara «x1» de tipo «int».
    x1: int
    # Declara «y1» de tipo «int».
    y1: int

    # Aplica «@property» a la declaración siguiente.
    @property
    # RectanguloMouse.ancho — Mide la distancia horizontal entre límites.
    # Sin argumentos explícitos además de la instancia.
    # Retornos explícitos → self.x1 - self.x0.
    def ancho(self):
        # Entrega «self.x1 - self.x0» al código que llamó a la función.
        return self.x1 - self.x0

    # Aplica «@property» a la declaración siguiente.
    @property
    # RectanguloMouse.alto — Mide la distancia vertical entre límites.
    # Sin argumentos explícitos además de la instancia.
    # Retornos explícitos → self.y1 - self.y0.
    def alto(self):
        # Entrega «self.y1 - self.y0» al código que llamó a la función.
        return self.y1 - self.y0

    # RectanguloMouse.mapear — Normaliza dentro del área y escala a la resolución del monitor.
    # Parámetro x → posición horizontal en la imagen.
    # Parámetro y → posición vertical en la imagen.
    # Parámetro ancho_pantalla → ancho del monitor en píxeles.
    # Parámetro alto_pantalla → altura del monitor en píxeles.
    # Llamadas directas según la ruta que se tome → ValueError, max, min, round.
    # Retornos explícitos → (round(u * (ancho_pantalla - 1)), round(v * (alto_pantalla - 1))).
    def mapear(self, x, y, ancho_pantalla, alto_pantalla):
        # L27 · Documentación original de RectanguloMouse.mapear.
        # L29 · Parte del texto de varias líneas iniciado en la línea 27.
        # L30 · Parte del texto de varias líneas iniciado en la línea 27.
        # L31 · Parte del texto de varias líneas iniciado en la línea 27.
        """Convierte píxeles de cámara a coordenadas de pantalla.

        Las cuatro esquinas del rectángulo corresponden a las cuatro
        esquinas de pantalla. Fuera del área se satura al borde más cercano.
        """
        # Entra en esta rama si se cumple «ancho_pantalla < 1 or alto_pantalla < 1».
        if ancho_pantalla < 1 or alto_pantalla < 1:
            # Interrumpe el flujo y comunica «ValueError('Dimensiones de pantalla inválidas')».
            raise ValueError("Dimensiones de pantalla inválidas")
        # Selecciona el máximo de «0.0, min(1.0, (x - self.x0) / self.ancho)». Asigna el resultado a «u».
        u = max(0.0, min(1.0, (x - self.x0) / self.ancho))
        # Selecciona el máximo de «0.0, min(1.0, (y - self.y0) / self.alto)». Asigna el resultado a «v».
        v = max(0.0, min(1.0, (y - self.y0) / self.alto))
        # Entrega «(round(u * (ancho_pantalla - 1)), round(v * (alto_pantalla - 1)))» al código que llamó a la
        # función.
        return (
            # Continúa la expresión de RectanguloMouse.mapear con «round(u * (ancho_pantalla - 1)),».
            round(u * (ancho_pantalla - 1)),
            # Continúa la expresión de RectanguloMouse.mapear con «round(v * (alto_pantalla - 1)),».
            round(v * (alto_pantalla - 1)),
        # Termina la expresión abierta en las líneas anteriores.
        )


# calcular_area_mouse — Ajusta el rectángulo a la proporción de la pantalla y a los márgenes configurados.
# Parámetro ancho_frame → ancho del fotograma en píxeles.
# Parámetro alto_frame → altura del fotograma en píxeles.
# Parámetro ancho_pantalla → ancho del monitor en píxeles.
# Parámetro alto_pantalla → altura del monitor en píxeles.
# Parámetro fraccion por defecto FRACCION_AREA_MOUSE → proporción del espacio que se aprovecha.
# Llamadas directas según la ruta que se tome → min, ValueError, max, round, RectanguloMouse.
# Retornos explícitos → RectanguloMouse(x0, y0, x0 + ancho, y0 + alto).
def calcular_area_mouse(ancho_frame, alto_frame, ancho_pantalla, alto_pantalla,
                         # Asigna a «fraccion» el resultado de «FRACCION_AREA_MOUSE):».
                         fraccion=FRACCION_AREA_MOUSE):
    # L44 · Documentación original de calcular_area_mouse.
    # L46 · Parte del texto de varias líneas iniciado en la línea 44.
    # L47 · Parte del texto de varias líneas iniciado en la línea 44.
    # L48 · Parte del texto de varias líneas iniciado en la línea 44.
    """Crea un rectángulo centrado que conserva la proporción del monitor.

    Se usa una fracción lineal del mayor rectángulo que cabe en la cámara.
    Los bordes se redondean a píxeles enteros para coincidir con el dibujo.
    """
    # Entra en esta rama si se cumple «min(ancho_frame, alto_frame, ancho_pantalla, alto_pantalla) < 2».
    if min(ancho_frame, alto_frame, ancho_pantalla, alto_pantalla) < 2:
        # Interrumpe el flujo y comunica «ValueError('Las dimensiones deben ser de al menos dos píxeles')».
        raise ValueError("Las dimensiones deben ser de al menos dos píxeles")
    # Entra en esta rama si se cumple «not 0 < fraccion <= 1».
    if not 0 < fraccion <= 1:
        # Interrumpe el flujo y comunica «ValueError('La fracción de área debe estar entre 0 y 1')».
        raise ValueError("La fracción de área debe estar entre 0 y 1")

    # Calcula la diferencia entre «ancho_frame» y «1». Asigna el resultado a «disponible_x».
    disponible_x = ancho_frame - 1
    # Calcula la diferencia entre «alto_frame» y «1». Asigna el resultado a «disponible_y».
    disponible_y = alto_frame - 1
    # Divide «ancho_pantalla» por «alto_pantalla». Asigna el resultado a «proporcion».
    proporcion = ancho_pantalla / alto_pantalla
    # Selecciona el mínimo de «disponible_x, disponible_y * proporcion». Asigna el resultado a «ancho_max».
    ancho_max = min(disponible_x, disponible_y * proporcion)
    # Divide «ancho_max» por «proporcion». Asigna el resultado a «alto_max».
    alto_max = ancho_max / proporcion

    # Selecciona el máximo de «1, min(disponible_x, round(ancho_max * fraccion))». Asigna el resultado a
    # «ancho».
    ancho = max(1, min(disponible_x, round(ancho_max * fraccion)))
    # Selecciona el máximo de «1, min(disponible_y, round(alto_max * fraccion))». Asigna el resultado a
    # «alto».
    alto = max(1, min(disponible_y, round(alto_max * fraccion)))
    # Aplica división entera a «disponible_x - ancho» y «2». Asigna el resultado a «x0».
    x0 = (disponible_x - ancho) // 2
    # Aplica división entera a «disponible_y - alto» y «2». Asigna el resultado a «y0».
    y0 = (disponible_y - alto) // 2
    # Llama a «RectanguloMouse» con «x0, y0, x0 + ancho, y0 + alto» y devuelve el resultado.
    return RectanguloMouse(x0, y0, x0 + ancho, y0 + alto)
