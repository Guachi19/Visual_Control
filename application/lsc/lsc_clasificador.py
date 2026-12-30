# Documentación original de lsc_clasificador.py.
"""Normalización de landmarks y clasificador de vecinos cercanos para LSC."""

# Carga numpy como np para usarlo en este ámbito.
import numpy as np

# Importa MODELS_DIR desde core.paths.
from core.paths import MODELS_DIR

# Usa «(5, 17)». Asigna el resultado a «INDICES_PALMA».
INDICES_PALMA = (5, 17)
# Multiplica «21» y «3». Asigna el resultado a «NUM_CARACTERISTICAS».
NUM_CARACTERISTICAS = 21 * 3
# Forma la ruta «MODELS_DIR / 'lsc_knn.npz'». Asigna el resultado a «RUTA_MODELO».
RUTA_MODELO = MODELS_DIR / "lsc_knn.npz"


# normalizar_landmarks — Expresa los 21 puntos con una referencia común para comparar manos a distintas
# escalas.
# Parámetro puntos_mano → articulaciones de la mano detectada.
# Parámetro ancho → ancho de la imagen en píxeles.
# Parámetro alto → alto de la imagen en píxeles.
# Llamadas directas según la ruta que se tome → ValueError, caracteristicas.extend, np.asarray.
# Retornos explícitos → np.asarray(caracteristicas, dtype=np.float32).
def normalizar_landmarks(puntos_mano, ancho, alto):
    # L13 · Documentación original de normalizar_landmarks.
    # L15 · Parte del texto de varias líneas iniciado en la línea 13.
    # L16 · Parte del texto de varias líneas iniciado en la línea 13.
    # L17 · Parte del texto de varias líneas iniciado en la línea 13.
    # L18 · Parte del texto de varias líneas iniciado en la línea 13.
    # L19 · Parte del texto de varias líneas iniciado en la línea 13.
    # L21 · Parte del texto de varias líneas iniciado en la línea 13.
    # L22 · Parte del texto de varias líneas iniciado en la línea 13.
    # L24 · Parte del texto de varias líneas iniciado en la línea 13.
    # L25 · Parte del texto de varias líneas iniciado en la línea 13.
    # L26 · Parte del texto de varias líneas iniciado en la línea 13.
    """Normaliza los 21 landmarks respecto a muñeca y ancho de palma.

    Args:
        puntos_mano: Secuencia de 21 puntos normalizados de MediaPipe, cada uno
            con coordenadas ``x``, ``y`` y ``z``.
        ancho: Ancho del frame en píxeles.
        alto: Alto del frame en píxeles.

    Returns:
        Vector NumPy de 63 características normalizadas.

    Raises:
        ValueError: Si no se puede calcular una escala positiva para la palma.
    """
    # Lee de «puntos_mano» la selección «0». Asigna el resultado a «muneca».
    muneca = puntos_mano[0]
    # Lee de «puntos_mano» la selección «INDICES_PALMA[0]». Asigna el resultado a «base_indice».
    base_indice = puntos_mano[INDICES_PALMA[0]]
    # Lee de «puntos_mano» la selección «INDICES_PALMA[1]». Asigna el resultado a «base_menique».
    base_menique = puntos_mano[INDICES_PALMA[1]]
    # Eleva la base al exponente en «((base_indice.x - base_menique.x) * ancho) ** 2 + ((base_indice.y -
    # base_menique.y) * a…» y «0.5». Asigna el resultado a «escala».
    escala = (
        # Continúa la expresión de normalizar_landmarks con «((base_indice.x - base_menique.x) * ancho) ** 2».
        ((base_indice.x - base_menique.x) * ancho) ** 2
        # Continúa la expresión de normalizar_landmarks con «+ ((base_indice.y - base_menique.y) * alto) **
        # 2».
        + ((base_indice.y - base_menique.y) * alto) ** 2
    # Termina la expresión abierta en las líneas anteriores.
    ) ** 0.5
    # Entra en esta rama si se cumple «escala <= 0».
    if escala <= 0:
        # Interrumpe el flujo y comunica «ValueError('No se pudo calcular el tamano de la palma')».
        raise ValueError("No se pudo calcular el tamano de la palma")

    # Usa «[]». Asigna el resultado a «caracteristicas».
    caracteristicas = []
    # Recorre «puntos_mano» y asigna cada elemento a «punto».
    for punto in puntos_mano:
        # Agrega a «caracteristicas» los elementos de «((punto.x - muneca.x) * ancho / escala, (punt…».
        # Llamadas de esta línea → caracteristicas.extend(((punto.x - muneca.x) * ancho / escala, (punt…).
        caracteristicas.extend(
            # Pasa «((punto.x - muneca.x) * ancho / escala, (punto.y - muneca.y) * al…» a
            # «caracteristicas.extend».
            (
                # Continúa la expresión de normalizar_landmarks con «(punto.x - muneca.x) * ancho / escala,».
                (punto.x - muneca.x) * ancho / escala,
                # Continúa la expresión de normalizar_landmarks con «(punto.y - muneca.y) * alto / escala,».
                (punto.y - muneca.y) * alto / escala,
                # Continúa la expresión de normalizar_landmarks con «(punto.z - muneca.z) * ancho / escala,».
                (punto.z - muneca.z) * ancho / escala,
            # Termina la expresión abierta en las líneas anteriores.
            )
        # Termina la expresión abierta en las líneas anteriores.
        )
    # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «caracteristicas,
    # dtype=np.float32» y devuelve el resultado.
    return np.asarray(caracteristicas, dtype=np.float32)


# ClasificadorLSC — Clasificador básico que necesita ejemplos etiquetados para buscar vecinos.
# Métodos definidos aquí → __init__, cargar, predecir.
class ClasificadorLSC:
    # Documentación original de ClasificadorLSC.
    """Clasificador 1-NN que compara landmarks con ejemplos etiquetados."""

    # ClasificadorLSC.__init__ — Prepara datos y etiquetas para la búsqueda.
    # Parámetro caracteristicas → valores numéricos que describen las señas.
    # Parámetro etiquetas → clases correspondientes a las muestras.
    # Puede modificar self.caracteristicas, self.etiquetas, self.normas.
    # Llamadas directas según la ruta que se tome → ValueError, len, caracteristicas.astype, etiquetas.astype,
    # np.einsum.
    # Al terminar normalmente devuelve None.
    def __init__(self, caracteristicas, etiquetas):
        # L53 · Documentación original de ClasificadorLSC.__init__.
        # L55 · Parte del texto de varias líneas iniciado en la línea 53.
        # L56 · Parte del texto de varias líneas iniciado en la línea 53.
        # L57 · Parte del texto de varias líneas iniciado en la línea 53.
        # L59 · Parte del texto de varias líneas iniciado en la línea 53.
        # L60 · Parte del texto de varias líneas iniciado en la línea 53.
        # L61 · Parte del texto de varias líneas iniciado en la línea 53.
        """Inicializa el clasificador con los ejemplos de entrenamiento.

        Args:
            caracteristicas: Matriz NumPy de forma ``(ejemplos, 63)``.
            etiquetas: Etiqueta asociada a cada fila de características.

        Raises:
            ValueError: Si la matriz no tiene 63 columnas o no hay etiquetas.
        """
        # Entra en esta rama si se cumple «caracteristicas.ndim != 2 or caracteristicas.shape[1] !=
        # NUM_CARACTERISTICAS».
        if caracteristicas.ndim != 2 or caracteristicas.shape[1] != NUM_CARACTERISTICAS:
            # Interrumpe el flujo y comunica «ValueError('El modelo no tiene 63 caracteristicas por
            # ejemplo')».
            raise ValueError("El modelo no tiene 63 caracteristicas por ejemplo")
        # Entra en esta rama si se cumple «len(caracteristicas) != len(etiquetas) or len(etiquetas) == 0».
        if len(caracteristicas) != len(etiquetas) or len(etiquetas) == 0:
            # Interrumpe el flujo y comunica «ValueError('El modelo no contiene ejemplos etiquetados')».
            raise ValueError("El modelo no contiene ejemplos etiquetados")
        # Convierte el tipo de los elementos del arreglo mediante «caracteristicas.astype» con «np.float32,
        # copy=False». Asigna el resultado a «self.caracteristicas».
        self.caracteristicas = caracteristicas.astype(np.float32, copy=False)
        # Convierte el tipo de los elementos del arreglo mediante «etiquetas.astype» con «str, copy=False».
        # Asigna el resultado a «self.etiquetas».
        self.etiquetas = etiquetas.astype(str, copy=False)
        # Llama a «np.einsum» con «'ij,ij->i', self.caracteristicas, self.caracteristicas». Asigna el
        # resultado a «self.normas».
        self.normas = np.einsum(
            # Pasa «'ij,ij->i'» a «np.einsum».
            "ij,ij->i",
            # Pasa «self.caracteristicas» a «np.einsum».
            self.caracteristicas,
            # Pasa «self.caracteristicas» a «np.einsum».
            self.caracteristicas,
        # Termina la expresión abierta en las líneas anteriores.
        )

    # Aplica «@classmethod» a la declaración siguiente.
    @classmethod
    # ClasificadorLSC.cargar — Recupera las matrices guardadas en NPZ.
    # Parámetro cls → clase que recibe la operación.
    # Parámetro ruta por defecto RUTA_MODELO → ubicación del archivo de entrada.
    # Llamadas directas según la ruta que se tome → ruta.is_file, FileNotFoundError, np.load, cls.
    # Retornos explícitos → cls(archivo['caracteristicas'], archivo['etiquetas']).
    def cargar(cls, ruta=RUTA_MODELO):
        # L76 · Documentación original de ClasificadorLSC.cargar.
        # L78 · Parte del texto de varias líneas iniciado en la línea 76.
        # L79 · Parte del texto de varias líneas iniciado en la línea 76.
        # L81 · Parte del texto de varias líneas iniciado en la línea 76.
        # L82 · Parte del texto de varias líneas iniciado en la línea 76.
        # L83 · Parte del texto de varias líneas iniciado en la línea 76.
        """Carga la matriz de ejemplos y etiquetas desde un archivo NPZ.

        Args:
            ruta: Ruta del modelo comprimido; por defecto usa ``models``.

        Raises:
            FileNotFoundError: Si no existe el modelo indicado.
        """
        # Entra en esta rama si se cumple «not ruta.is_file()».
        if not ruta.is_file():
            # Interrumpe el flujo y comunica «FileNotFoundError(f'No se encontro el modelo LSC:
            # {ruta}\nEjecuta python main.py entren…».
            raise FileNotFoundError(
                # Pasa «f'No se encontro el modelo LSC: {ruta}\nEjecuta python main.py en…» a
                # «FileNotFoundError».
                f"No se encontro el modelo LSC: {ruta}\n"
                # Continúa la expresión de ClasificadorLSC.cargar con «"Ejecuta python main.py entrenar-lsc
                # para generarlo."».
                "Ejecuta python main.py entrenar-lsc para generarlo."
            # Termina la expresión abierta en las líneas anteriores.
            )
        # Usa «np.load(ruta, allow_pickle=False)» durante el bloque y ejecuta su salida incluso si hay un
        # error.
        with np.load(ruta, allow_pickle=False) as archivo:
            # Llama a «cls» con «archivo['caracteristicas'], archivo['etiquetas']» y devuelve el resultado.
            return cls(archivo["caracteristicas"], archivo["etiquetas"])

    # ClasificadorLSC.predecir — La decisión compara los rasgos de la imagen con ejemplos almacenados. Los
    # datos de captura y de consulta deben usar la misma escala.
    # Parámetro caracteristicas → valores numéricos que describen las señas.
    # Llamadas directas según la ruta que se tome → np.asarray, ValueError, np.dot, int, np.argmin.
    # Retornos explícitos → self.etiquetas[indice].
    def predecir(self, caracteristicas):
        # L93 · Documentación original de ClasificadorLSC.predecir.
        # L95 · Parte del texto de varias líneas iniciado en la línea 93.
        # L96 · Parte del texto de varias líneas iniciado en la línea 93.
        # L98 · Parte del texto de varias líneas iniciado en la línea 93.
        # L99 · Parte del texto de varias líneas iniciado en la línea 93.
        # L101 · Parte del texto de varias líneas iniciado en la línea 93.
        # L102 · Parte del texto de varias líneas iniciado en la línea 93.
        # L103 · Parte del texto de varias líneas iniciado en la línea 93.
        """Devuelve la etiqueta del ejemplo de entrenamiento más cercano.

        Args:
            caracteristicas: Vector de 63 valores normalizados.

        Returns:
            La etiqueta del vecino más cercano.

        Raises:
            ValueError: Si el vector no tiene exactamente 63 valores.
        """
        # Interpreta los datos como un arreglo de NumPy mediante «np.asarray» con «caracteristicas,
        # dtype=np.float32». Asigna el resultado a «vector».
        vector = np.asarray(caracteristicas, dtype=np.float32)
        # Entra en esta rama si se cumple «vector.shape != (NUM_CARACTERISTICAS,)».
        if vector.shape != (NUM_CARACTERISTICAS,):
            # Interrumpe el flujo y comunica «ValueError('Se esperaban 63 caracteristicas para predecir')».
            raise ValueError("Se esperaban 63 caracteristicas para predecir")
        # Calcula la diferencia entre «self.normas + np.dot(vector, vector)» y «2 *
        # np.dot(self.caracteristicas, vector)». Asigna el resultado a «distancias».
        distancias = (
            # Continúa la expresión de ClasificadorLSC.predecir con «self.normas».
            self.normas
            # Continúa la expresión de ClasificadorLSC.predecir con «+ np.dot(vector, vector)».
            + np.dot(vector, vector)
            # Continúa la expresión de ClasificadorLSC.predecir con «- 2 * np.dot(self.caracteristicas,
            # vector)».
            - 2 * np.dot(self.caracteristicas, vector)
        # Termina la expresión abierta en las líneas anteriores.
        )
        # Convierte el valor a entero mediante «int» con «np.argmin(distancias)». Asigna el resultado a
        # «indice».
        indice = int(np.argmin(distancias))
        # Entrega «self.etiquetas[indice]» al código que llamó a la función.
        return self.etiquetas[indice]
