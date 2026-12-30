# Documentación original de main.py.
"""Punto de entrada temporal: ejecuta módulos existentes de forma independiente."""

# Carga argparse para usarlo en este ámbito.
import argparse
# Carga runpy para usarlo en este ámbito.
import runpy
# Carga sys para usarlo en este ámbito.
import sys

# Agrupa 9 entradas en un diccionario. Asigna el resultado a «MODOS».
MODOS = {
    # Guarda en la clave «'mouse'» el valor «('application.desktop.gestos1', 'Gestos de escritorio
    # (Windows)')».
    "mouse": ("application.desktop.gestos1", "Gestos de escritorio (Windows)"),
    # Guarda en la clave «'lsc'» el valor «('application.lsc.lsc', 'Reconocimiento LSC estático')».
    "lsc": ("application.lsc.lsc", "Reconocimiento LSC estático"),
    # Guarda en la clave «'numeros'» el valor «('application.lsc.numeros', 'Reconocimiento numérico
    # binario')».
    "numeros": ("application.lsc.numeros", "Reconocimiento numérico binario"),
    # Guarda en la clave «'letras-numeros'» el valor «('application.lsc.letras_numeros', 'Alternar LSC y
    # números')».
    "letras-numeros": ("application.lsc.letras_numeros", "Alternar LSC y números"),
    # Guarda en la clave «'capturar-lsc'» el valor «('training.capturar_lsc', 'Capturar muestras
    # etiquetadas')».
    "capturar-lsc": ("training.capturar_lsc", "Capturar muestras etiquetadas"),
    # Guarda en la clave «'entrenar-lsc'» el valor «('training.entrenar_lsc', 'Evaluar y guardar clasificador
    # LSC')».
    "entrenar-lsc": ("training.entrenar_lsc", "Evaluar y guardar clasificador LSC"),
    # Guarda en la clave «'camara'» el valor «('experiments.prueba_camara', 'Prueba de cámara')».
    "camara": ("experiments.prueba_camara", "Prueba de cámara"),
    # Guarda en la clave «'mano'» el valor «('experiments.detectar_mano', 'Prueba de una mano')».
    "mano": ("experiments.detectar_mano", "Prueba de una mano"),
    # Guarda en la clave «'dos-manos'» el valor «('experiments.detectar_dos_manos', 'Prueba de dos manos')».
    "dos-manos": ("experiments.detectar_dos_manos", "Prueba de dos manos"),
# Termina la expresión abierta en las líneas anteriores.
}


# main — Lee el modo pedido en consola y ejecuta su módulo con el contexto de entrada principal.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, '\n'.join, MODOS.items,
# parser.add_argument, parser.parse_args, parser.error, runpy.run_module.
# Retornos explícitos → 0.
def main(argv=None):
    # Llama a «argparse.ArgumentParser» con «description='Visual Control — lanzador de desarrollo',
    # formatter_class=argparse.RawDescriptionHelpFormatter, epilog='Modos:\n' + '\n'.join((f' {nombre:<17}
    # {de…». Asigna el resultado a «parser».
    parser = argparse.ArgumentParser(
        # Pasa el argumento description = «'Visual Control — lanzador de desarrollo'» a
        # «argparse.ArgumentParser».
        description="Visual Control — lanzador de desarrollo",
        # Pasa el argumento formatter_class = «argparse.RawDescriptionHelpFormatter» a
        # «argparse.ArgumentParser».
        formatter_class=argparse.RawDescriptionHelpFormatter,
        # Pasa el argumento epilog = «'Modos:\n' + '\n'.join((f' {nombre:<17} {desc}' for nombre, (_, d…» a
        # «argparse.ArgumentParser».
        epilog="Modos:\n" + "\n".join(
            # Continúa la expresión de main con «f" {nombre:<17} {desc}"».
            f"  {nombre:<17} {desc}"
            # Continúa la expresión de main con «for nombre, (_, desc) in MODOS.items()».
            for nombre, (_, desc) in MODOS.items()
        # Termina la expresión abierta en las líneas anteriores.
        ),
    # Termina la expresión abierta en las líneas anteriores.
    )
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'modo', choices=MODOS».
    parser.add_argument("modo", choices=MODOS)
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args = parser.parse_args(argv)

    # Entra en esta rama si se cumple «args.modo == 'mouse' and sys.platform != 'win32'».
    if args.modo == "mouse" and sys.platform != "win32":
        # Llama a «parser.error» con «'El control de escritorio actual usa Win32 y …».
        parser.error("El control de escritorio actual usa Win32 y requiere Windows.")

    # Solo el módulo seleccionado carga OpenCV, MediaPipe o el modelo LSC.
    # Llama a «runpy.run_module» con «MODOS[args.modo][0], run_name='__main__'».
    runpy.run_module(MODOS[args.modo][0], run_name="__main__")
    # Entrega «0» al código que llamó a la función.
    return 0


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Interrumpe el flujo y comunica «SystemExit(main())».
    raise SystemExit(main())
