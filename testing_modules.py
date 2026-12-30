"""Selector de pruebas de Visual Control: ventana Tkinter o menú de consola."""

import argparse
import os
import queue
import subprocess
import sys
import threading
from dataclasses import dataclass
from pathlib import Path

from main import MODOS

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
# Describe una prueba y si requiere cámara o modifica datos.
class Opcion:
    clave: str
    titulo: str
    argumentos: tuple[str, ...]
    descripcion: str
    camara: bool = False
    modifica: bool = False


# Los modos existentes se delegan al mismo main.py; no se duplica el motor.
# Convierte un modo del lanzador en una opción del menú.
def modo(clave, titulo, descripcion, camara=True, modifica=False):
    if clave not in MODOS:
        raise ValueError(f"Modo no registrado en main.py: {clave}")
    return Opcion(clave, titulo, ("main.py", clave), descripcion, camara, modifica)


OPCIONES = (
    modo("mouse", "Mouse y control gestual", "Mano izquierda: cursor, clics y otros gestos. Windows."),
    modo("letras-numeros", "Letras y números", "Mano derecha: alterna entre LSC y representación binaria."),
    modo("lsc", "Lengua de señas (LSC)", "Predicción de letras estáticas con el modelo actual."),
    modo("numeros", "Números binarios", "Detecta los cinco dedos como bits de 0 a 31."),
    modo("camara", "Prueba de cámara", "Abre la cámara sin detector."),
    modo("mano", "Detectar una mano", "Dibuja puntos articulares de una sola mano."),
    modo("dos-manos", "Detectar dos manos", "Dibuja ambas manos y sus lados."),
    modo("capturar-lsc", "Capturar LSC antiguo (CSV)", "Captura estática del modelo antiguo, independiente de LSC70.", modifica=True),
    modo("entrenar-lsc", "Entrenar clasificador LSC", "Evalúa y reemplaza models/lsc_knn.npz.", camara=False, modifica=True),
    Opcion("auditar-lsc", "Auditar dataset LSC", ("-m", "training.auditar_lsc"), "Comprueba filas, clases y duplicados."),
    Opcion("evaluar-lsc", "Evaluación ordinal LSC", ("-m", "training.auditar_lsc", "--holdout"), "Evalúa el último 20% de cada clase sin modificar el modelo."),
    Opcion("tests", "Pruebas automatizadas", ("-m", "unittest", "discover", "-s", "tests", "-v"), "Ejecuta las pruebas offline sin cámara."),
    Opcion("lsc70-scan", "Verificar carpeta LSC70", ("-m", "training.importers.lsc70", "--scan-only"), "Revisa las secuencias, etiquetas y participantes sin usar la cámara."),
    Opcion("lsc70-import", "Importar landmarks LSC70", ("-m", "training.importers.lsc70"), "Procesa las imágenes de LSC70AN y guarda landmarks en datasets/processed/. No modifica el modelo actual."),
    Opcion("overnight", "Entrenamiento nocturno (4 h)", ("-m", "training.overnight"), "Importa LSC70 si falta, audita y compara clasificadores; guarda resultados locales. Máximo 4 horas."),
    Opcion("lsc70-live", "Probar LSC70 entrenado en cámara", ("-m", "training.live_lsc70"), "Compara los candidatos estático y temporal de la última ejecución completa. No modifica modelos.", camara=True),
    Opcion("lsc70-correct", "Capturar correcciones LSC70", ("-m", "training.capturar_lsc70"), "Captura seis cuadros etiquetados en modo estático o temporal. Guarda solo landmarks locales.", camara=True),
    Opcion("lsc70-retrain", "Reentrenar Ridge con correcciones", ("-m", "training.retrain_lsc70"), "Reentrena con LSC70 y las nuevas capturas; preserva los modelos anteriores y valida por participante."),
    Opcion("lsc70-optimize-temporal", "Optimizar modelo temporal LSC70", ("-m", "training.optimize_temporal"), "Prueba descriptores de movimiento, ritmos y modelos no lineales. Compara G/H/J/N~/S/Z sin sustituir la base."),
)


# Acepta el identificador o el número elegido por el usuario.
def buscar_opcion(texto):
    """Admite número de menú o nombre del modo (sin distinguir mayúsculas)."""
    valor = texto.strip().lower()
    if valor.isdecimal():
        indice = int(valor) - 1
        return OPCIONES[indice] if 0 <= indice < len(OPCIONES) else None
    return next((opcion for opcion in OPCIONES if opcion.clave == valor), None)


# Construye el comando con el mismo intérprete de Python que abrió el selector.
def comando(opcion):
    # Conserva el intérprete que lanzó el selector: por ejemplo .venv.
    return [sys.executable, "-u", *opcion.argumentos]


# Prepara las variables que heredará el proceso hijo.
def entorno():
    return {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


# Formatea las opciones disponibles.
def listado():
    for i, opcion in enumerate(OPCIONES, 1):
        print(f"{i:2}. {opcion.titulo} [{opcion.clave}]")


# Ejecuta la selección desde la consola con confirmación cuando corresponde.
def menu_terminal():
    while True:
        print("\nVisual Control | Banco de pruebas")
        listado()
        print(" 0. Salir")
        try:
            texto = input("Selecciona un número o un modo: ").strip()
        except (EOFError, KeyboardInterrupt):
            return 0
        if texto.lower() in ("0", "q", "salir"):
            return 0
        opcion = buscar_opcion(texto)
        if opcion is None:
            print("Opción no válida.")
            continue
        if opcion.modifica:
            try:
                confirma = input(f"{opcion.descripcion} ¿Continuar? [s/N]: ")
            except (EOFError, KeyboardInterrupt):
                return 0
            if confirma.strip().lower() not in ("s", "si", "sí"):
                continue
        print(f"\nEjecutando {opcion.titulo}... (Q dentro de la cámara para salir).")
        try:
            resultado = subprocess.run(comando(opcion), cwd=ROOT, env=entorno(), check=False)
            print(f"Proceso terminado (código {resultado.returncode}).")
        except KeyboardInterrupt:
            print("Prueba interrumpida.")
        except OSError as exc:
            print(f"No se pudo iniciar: {exc}")


# Crea la ventana del selector y conecta el proceso hijo con el panel de salida.
def menu_grafico():
    # Importación perezosa: --list y --terminal no requieren Tkinter ni pantalla.
    import tkinter as tk
    from tkinter import messagebox, ttk

    root = tk.Tk()
    root.title("Visual Control — Banco de pruebas")
    root.geometry("920x650")
    root.minsize(690, 510)
    root.configure(bg="#111827")

    estilo = ttk.Style(root)
    estilo.theme_use("clam")
    estilo.configure("Panel.TFrame", background="#111827")
    estilo.configure("Title.TLabel", background="#111827", foreground="#F8FAFC", font=("Segoe UI", 20, "bold"))
    estilo.configure("Body.TLabel", background="#111827", foreground="#CBD5E1", font=("Segoe UI", 10))
    estilo.configure("Status.TLabel", background="#111827", foreground="#A7F3D0", font=("Segoe UI", 10))
    estilo.configure("TButton", padding=(12, 8), font=("Segoe UI", 10))
    estilo.configure("TEntry", padding=6)

    marco = ttk.Frame(root, style="Panel.TFrame", padding=18)
    marco.pack(fill="both", expand=True)
    ttk.Label(marco, text="Banco de pruebas", style="Title.TLabel").pack(anchor="w")
    ttk.Label(marco, text="Selecciona un módulo. Cada prueba se ejecuta por separado.", style="Body.TLabel").pack(anchor="w", pady=(3, 12))

    contenido = ttk.Frame(marco, style="Panel.TFrame")
    contenido.pack(fill="both", expand=True)
    # Listbox evita un panel de botones demasiado largo en pantallas pequeñas.
    lista = tk.Listbox(contenido, bg="#1E293B", fg="#F8FAFC",
                       selectbackground="#2563EB", selectforeground="white",
                       font=("Segoe UI", 10), borderwidth=0, highlightthickness=1,
                       highlightbackground="#334155", activestyle="none", exportselection=False,
                       height=len(OPCIONES), width=35)
    lista.pack(side="left", fill="y", pady=(0, 8))
    for i, opcion in enumerate(OPCIONES, 1):
        lista.insert("end", f"  {i:02d}  {opcion.titulo}")
    derecha = ttk.Frame(contenido, style="Panel.TFrame", padding=(16, 0, 0, 0))
    derecha.pack(side="left", fill="both", expand=True)
    descripcion = tk.StringVar()
    ttk.Label(derecha, textvariable=descripcion, style="Body.TLabel", wraplength=440).pack(anchor="w", pady=(2, 8))
    entrada = ttk.Entry(derecha)
    entrada.pack(fill="x")
    entrada.insert(0, "1")
    ttk.Label(derecha, text="Número o nombre del módulo · Enter para ejecutar", style="Body.TLabel").pack(anchor="w", pady=(3, 9))
    controles = ttk.Frame(derecha, style="Panel.TFrame")
    controles.pack(fill="x")
    ejecutar = ttk.Button(controles, text="Ejecutar prueba")
    ejecutar.pack(side="left")
    detener = ttk.Button(controles, text="Detener", state="disabled")
    detener.pack(side="left", padx=8)

    status = tk.StringVar(value="Listo")
    ttk.Label(derecha, textvariable=status, style="Status.TLabel").pack(anchor="w", pady=(12, 4))
    salida = tk.Text(derecha, bg="#0B1220", fg="#E2E8F0", insertbackground="white",
                     font=("Consolas", 10), borderwidth=0, highlightthickness=1,
                     highlightbackground="#334155", wrap="word", state="disabled")
    scroll = ttk.Scrollbar(derecha, command=salida.yview)
    scroll.pack(side="right", fill="y")
    salida.configure(yscrollcommand=scroll.set)
    salida.pack(side="left", fill="both", expand=True)

    eventos = queue.Queue()
    proceso = None
    modo_activo = None

    # Añade mensajes al registro de la interfaz.
    def escribir(texto):
        salida.configure(state="normal")
        salida.insert("end", texto)
        salida.see("end")
        salida.configure(state="disabled")

    # Sincroniza la prueba seleccionada y su descripción.
    def seleccionar(_evento=None):
        indices = lista.curselection()
        if indices:
            indice = indices[0]
            entrada.delete(0, "end")
            entrada.insert(0, str(indice + 1))
            descripcion.set(OPCIONES[indice].descripcion)

    # Lee la salida en otro hilo para que la ventana siga respondiendo.
    def leer_proceso(child):
        # El hilo nunca toca Tkinter; el bucle principal procesa los mensajes.
        try:
            if child.stdout is not None:
                for linea in child.stdout:
                    eventos.put(("texto", linea))
        finally:
            if child.stdout is not None:
                child.stdout.close()
            eventos.put(("fin", child.wait()))

    # Comprueba la opción y evita lanzar dos pruebas al mismo tiempo.
    def iniciar(_evento=None):
        nonlocal proceso, modo_activo
        if proceso is not None:
            return
        opcion = buscar_opcion(entrada.get())
        if opcion is None:
            status.set("Selecciona un número válido o escribe el nombre del módulo.")
            return
        if opcion.modifica and not messagebox.askyesno(
            "Confirmar cambio", f"{opcion.descripcion}\n\n¿Continuar?", parent=root
        ):
            return
        try:
            proceso = subprocess.Popen(comando(opcion), cwd=ROOT, env=entorno(),
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", bufsize=1)
        except OSError as exc:
            status.set("No se pudo iniciar la prueba.")
            escribir(f"Error: {exc}\n")
            return
        modo_activo = opcion
        escribir(f"\n--- {opcion.titulo} ---\n")
        if opcion.camara:
            escribir("Usa Q dentro de la ventana de cámara para terminar.\n")
        status.set(f"Ejecutando: {opcion.titulo}")
        ejecutar.configure(state="disabled")
        detener.configure(state="disabled" if opcion.clave in ("entrenar-lsc", "overnight") else "normal")
        threading.Thread(target=leer_proceso, args=(proceso,), daemon=True).start()

    # Solicita detener el proceso activo.
    def parar():
        if proceso is None or proceso.poll() is not None:
            return
        if modo_activo.clave in ("entrenar-lsc", "overnight"):
            return
        if messagebox.askyesno("Detener prueba", "¿Terminar el proceso? Si hay cámara, intenta primero Q en su ventana.", parent=root):
            try:
                proceso.terminate()
                status.set("Deteniendo prueba...")
            except OSError as exc:
                escribir(f"No se pudo detener: {exc}\n")

    # Consume los mensajes enviados por el lector y libera el selector al terminar.
    def revisar_eventos():
        nonlocal proceso, modo_activo
        try:
            while True:
                tipo, valor = eventos.get_nowait()
                if tipo == "texto":
                    escribir(valor)
                elif tipo == "fin":
                    escribir(f"\nProceso terminado (código {valor}).\n")
                    status.set("Prueba finalizada" if valor == 0 else f"Prueba terminada con código {valor}")
                    proceso = modo_activo = None
                    ejecutar.configure(state="normal")
                    detener.configure(state="disabled")
        except queue.Empty:
            pass
        root.after(75, revisar_eventos)

    # Coordina el cierre del hijo y la ventana.
    def cerrar():
        if proceso is not None:
            messagebox.showinfo("Prueba en ejecución", "Finaliza la prueba antes de cerrar el banco de pruebas.", parent=root)
            return
        root.destroy()

    lista.bind("<<ListboxSelect>>", seleccionar)
    lista.bind("<Double-Button-1>", lambda e: (seleccionar(), iniciar()))
    entrada.bind("<Return>", iniciar)
    ejecutar.configure(command=iniciar)
    detener.configure(command=parar)
    lista.selection_set(0)
    seleccionar()
    root.protocol("WM_DELETE_WINDOW", cerrar)
    root.after(75, revisar_eventos)
    root.mainloop()
    return 0


# Decide entre listado, consola y selector gráfico según los argumentos.
def main(argv=None):
    parser = argparse.ArgumentParser(description="Banco de pruebas de Visual Control")
    parser.add_argument("--terminal", action="store_true", help="Seleccionar pruebas en consola")
    parser.add_argument("--list", action="store_true", help="Mostrar opciones y salir")
    args = parser.parse_args(argv)
    if args.list:
        listado()
        return 0
    if args.terminal:
        return menu_terminal()
    try:
        return menu_grafico()
    except ImportError as exc:
        print(f"No se pudo abrir Tkinter ({exc}). Se usará el menú de consola.")
        return menu_terminal()
    except Exception as exc:
        # TclError cubre, por ejemplo, equipos sin una pantalla gráfica.
        if exc.__class__.__name__ != "TclError":
            raise
        print(f"No se pudo abrir la ventana ({exc}). Se usará el menú de consola.")
        return menu_terminal()


if __name__ == "__main__":
    raise SystemExit(main())
