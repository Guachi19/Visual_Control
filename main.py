"""Punto de entrada temporal: ejecuta módulos existentes de forma independiente."""

import argparse
import runpy
import sys

MODOS = {
    "mouse": ("application.desktop.gestos1", "Gestos de escritorio (Windows)"),
    "lsc": ("application.lsc.lsc", "Reconocimiento LSC estático"),
    "numeros": ("application.lsc.numeros", "Reconocimiento numérico binario"),
    "letras-numeros": ("application.lsc.letras_numeros", "Alternar LSC y números"),
    "capturar-lsc": ("training.capturar_lsc", "Capturar muestras etiquetadas"),
    "entrenar-lsc": ("training.entrenar_lsc", "Evaluar y guardar clasificador LSC"),
    "camara": ("experiments.prueba_camara", "Prueba de cámara"),
    "mano": ("experiments.detectar_mano", "Prueba de una mano"),
    "dos-manos": ("experiments.detectar_dos_manos", "Prueba de dos manos"),
}


# Lee el modo pedido en consola y ejecuta su módulo con el contexto de entrada principal.
def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Visual Control — lanzador de desarrollo",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Modos:\n" + "\n".join(
            f"  {nombre:<17} {desc}"
            for nombre, (_, desc) in MODOS.items()
        ),
    )
    parser.add_argument("modo", choices=MODOS)
    args = parser.parse_args(argv)

    if args.modo == "mouse" and sys.platform != "win32":
        parser.error("El control de escritorio actual usa Win32 y requiere Windows.")

    # Solo el módulo seleccionado carga OpenCV, MediaPipe o el modelo LSC.
    runpy.run_module(MODOS[args.modo][0], run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
