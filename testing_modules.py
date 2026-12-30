# Documentación original de testing_modules.py.
"""Selector de pruebas de Visual Control: ventana Tkinter o menú de consola."""

# Carga argparse para usarlo en este ámbito.
import argparse
# Carga os para usarlo en este ámbito.
import os
# Carga queue para usarlo en este ámbito.
import queue
# Carga subprocess para usarlo en este ámbito.
import subprocess
# Carga sys para usarlo en este ámbito.
import sys
# Carga threading para usarlo en este ámbito.
import threading
# Importa dataclass desde dataclasses.
from dataclasses import dataclass
# Importa Path desde pathlib.
from pathlib import Path

# Importa MODOS desde main.
from main import MODOS

# Asigna a «ROOT» la referencia actual de «Path(__file__).resolve().parent».
ROOT = Path(__file__).resolve().parent


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# Opcion — Describe una prueba y si requiere cámara o modifica datos.
class Opcion:
    # Declara «clave» de tipo «str».
    clave: str
    # Declara «titulo» de tipo «str».
    titulo: str
    # Declara «argumentos» de tipo «tuple[str, ...]».
    argumentos: tuple[str, ...]
    # Declara «descripcion» de tipo «str».
    descripcion: str
    # Declara «camara» de tipo «bool» con valor inicial «False».
    camara: bool = False
    # Declara «modifica» de tipo «bool» con valor inicial «False».
    modifica: bool = False


# Los modos existentes se delegan al mismo main.py; no se duplica el motor.
# modo — Convierte un modo del lanzador en una opción del menú.
# Parámetro clave → identificador del módulo.
# Parámetro titulo → nombre visible del módulo.
# Parámetro descripcion → explicación que se muestra en el selector.
# Parámetro camara por defecto True → fuente de vídeo.
# Parámetro modifica por defecto False → indica si el módulo puede modificar los datos.
# Llamadas directas según la ruta que se tome → ValueError, Opcion.
# Retornos explícitos → Opcion(clave, titulo, ('main.py', clave), descripcion, camara, modifica).
def modo(clave, titulo, descripcion, camara=True, modifica=False):
    # Entra en esta rama si se cumple «clave not in MODOS».
    if clave not in MODOS:
        # Interrumpe el flujo y comunica «ValueError(f'Modo no registrado en main.py: {clave}')».
        raise ValueError(f"Modo no registrado en main.py: {clave}")
    # Llama a «Opcion» con «clave, titulo, ('main.py', clave), descripcion, camara, modifica» y devuelve el
    # resultado.
    return Opcion(clave, titulo, ("main.py", clave), descripcion, camara, modifica)


# Usa «(modo('mouse', 'Mouse y control gestual', 'Mano izquierda: cursor, clics y otros gestos…». Asigna el
# resultado a «OPCIONES».
OPCIONES = (
    # Continúa la expresión de testing_modules.py con «modo("mouse", "Mouse y control gestual", "Mano
    # izquierda: cursor,…».
    modo("mouse", "Mouse y control gestual", "Mano izquierda: cursor, clics y otros gestos. Windows."),
    # Continúa la expresión de testing_modules.py con «modo("letras-numeros", "Letras y números", "Mano
    # derecha: alterna…».
    modo("letras-numeros", "Letras y números", "Mano derecha: alterna entre LSC y representación binaria."),
    # Continúa la expresión de testing_modules.py con «modo("lsc", "Lengua de señas (LSC)", "Predicción de
    # letras estáti…».
    modo("lsc", "Lengua de señas (LSC)", "Predicción de letras estáticas con el modelo actual."),
    # Continúa la expresión de testing_modules.py con «modo("numeros", "Números binarios", "Detecta los cinco
    # dedos como…».
    modo("numeros", "Números binarios", "Detecta los cinco dedos como bits de 0 a 31."),
    # Continúa la expresión de testing_modules.py con «modo("camara", "Prueba de cámara", "Abre la cámara sin
    # detector."…».
    modo("camara", "Prueba de cámara", "Abre la cámara sin detector."),
    # Continúa la expresión de testing_modules.py con «modo("mano", "Detectar una mano", "Dibuja puntos
    # articulares de u…».
    modo("mano", "Detectar una mano", "Dibuja puntos articulares de una sola mano."),
    # Continúa la expresión de testing_modules.py con «modo("dos-manos", "Detectar dos manos", "Dibuja ambas
    # manos y sus…».
    modo("dos-manos", "Detectar dos manos", "Dibuja ambas manos y sus lados."),
    # Completa la expresión con «modo("capturar-lsc", "Capturar LSC antiguo (CSV)", "Captura estát…».
    modo("capturar-lsc", "Capturar LSC antiguo (CSV)", "Captura estática del modelo antiguo, independiente de LSC70.", modifica=True),
    # Completa la expresión con «modo("entrenar-lsc", "Entrenar clasificador LSC", "Evalúa y reemp…».
    modo("entrenar-lsc", "Entrenar clasificador LSC", "Evalúa y reemplaza models/lsc_knn.npz.", camara=False, modifica=True),
    # Continúa la expresión de testing_modules.py con «Opcion("auditar-lsc", "Auditar dataset LSC", ("-m",
    # "training.aud…».
    Opcion("auditar-lsc", "Auditar dataset LSC", ("-m", "training.auditar_lsc"), "Comprueba filas, clases y duplicados."),
    # Continúa la expresión de testing_modules.py con «Opcion("evaluar-lsc", "Evaluación ordinal LSC", ("-m",
    # "training.…».
    Opcion("evaluar-lsc", "Evaluación ordinal LSC", ("-m", "training.auditar_lsc", "--holdout"), "Evalúa el último 20% de cada clase sin modificar el modelo."),
    # Continúa la expresión de testing_modules.py con «Opcion("tests", "Pruebas automatizadas", ("-m",
    # "unittest", "disc…».
    Opcion("tests", "Pruebas automatizadas", ("-m", "unittest", "discover", "-s", "tests", "-v"), "Ejecuta las pruebas offline sin cámara."),
    # Continúa la expresión de testing_modules.py con «Opcion("lsc70-scan", "Verificar carpeta LSC70", ("-m",
    # "training.…».
    Opcion("lsc70-scan", "Verificar carpeta LSC70", ("-m", "training.importers.lsc70", "--scan-only"), "Revisa las secuencias, etiquetas y participantes sin usar la cámara."),
    # Continúa la expresión de testing_modules.py con «Opcion("lsc70-import", "Importar landmarks LSC70",
    # ("-m", "traini…».
    Opcion("lsc70-import", "Importar landmarks LSC70", ("-m", "training.importers.lsc70"), "Procesa las imágenes de LSC70AN y guarda landmarks en datasets/processed/. No modifica el modelo actual."),
    # Continúa la expresión de testing_modules.py con «Opcion("overnight", "Entrenamiento nocturno (4 h)",
    # ("-m", "train…».
    Opcion("overnight", "Entrenamiento nocturno (4 h)", ("-m", "training.overnight"), "Importa LSC70 si falta, audita y compara clasificadores; guarda resultados locales. Máximo 4 horas."),
    # Completa la expresión con «Opcion("lsc70-live", "Probar LSC70 entrenado en cámara", ("-m", "…».
    Opcion("lsc70-live", "Probar LSC70 entrenado en cámara", ("-m", "training.live_lsc70"), "Compara los candidatos estático y temporal de la última ejecución completa. No modifica modelos.", camara=True),
    # Completa la expresión con «Opcion("lsc70-correct", "Capturar correcciones LSC70", ("-m", "tr…».
    Opcion("lsc70-correct", "Capturar correcciones LSC70", ("-m", "training.capturar_lsc70"), "Captura seis cuadros etiquetados en modo estático o temporal. Guarda solo landmarks locales.", camara=True),
    # Continúa la expresión de testing_modules.py con «Opcion("lsc70-retrain", "Reentrenar Ridge con
    # correcciones", ("-m…».
    Opcion("lsc70-retrain", "Reentrenar Ridge con correcciones", ("-m", "training.retrain_lsc70"), "Reentrena con LSC70 y las nuevas capturas; preserva los modelos anteriores y valida por participante."),
    # Continúa la expresión de testing_modules.py con «Opcion("lsc70-optimize-temporal", "Optimizar modelo
    # temporal LSC7…».
    Opcion("lsc70-optimize-temporal", "Optimizar modelo temporal LSC70", ("-m", "training.optimize_temporal"), "Prueba descriptores de movimiento, ritmos y modelos no lineales. Compara G/H/J/N~/S/Z sin sustituir la base."),
# Termina la expresión abierta en las líneas anteriores.
)


# buscar_opcion — Acepta el identificador o el número elegido por el usuario.
# Parámetro texto → cadena que se desea presentar.
# Llamadas directas según la ruta que se tome → texto.strip().lower, texto.strip, valor.isdecimal, int, len,
# next.
# Retornos explícitos → OPCIONES[indice] if 0 <= indice < len(OPCIONES) else None o next((opcion for opcion in
# OPCIONES if opcion.clave == valor), None).
def buscar_opcion(texto):
    # Documentación original de buscar_opcion.
    """Admite número de menú o nombre del modo (sin distinguir mayúsculas)."""
    # Llama a «texto.strip().lower» sin pasar argumentos. Asigna el resultado a «valor».
    valor = texto.strip().lower()
    # Entra en esta rama si se cumple «valor.isdecimal()».
    if valor.isdecimal():
        # Calcula la diferencia entre «int(valor)» y «1». Asigna el resultado a «indice».
        indice = int(valor) - 1
        # Elige «OPCIONES[indice]» si se cumple «0 <= indice < len(OPCIONES)» y en otro caso usa «None» y
        # devuelve el resultado.
        return OPCIONES[indice] if 0 <= indice < len(OPCIONES) else None
    # Llama a «next» con «(opcion for opcion in OPCIONES if opcion.clav…, None» y devuelve el resultado.
    return next((opcion for opcion in OPCIONES if opcion.clave == valor), None)


# comando — Construye el comando con el mismo intérprete de Python que abrió el selector.
# Parámetro opcion → módulo seleccionado en el menú de pruebas.
# Retornos explícitos → [sys.executable, '-u', *opcion.argumentos].
def comando(opcion):
    # Conserva el intérprete que lanzó el selector: por ejemplo .venv.
    # Entrega «[sys.executable, '-u', *opcion.argumentos]» al código que llamó a la función.
    return [sys.executable, "-u", *opcion.argumentos]


# entorno — Prepara las variables que heredará el proceso hijo.
# Sin argumentos explícitos.
# Retornos explícitos → {**os.environ, 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'}.
def entorno():
    # Entrega «{**os.environ, 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'}» al código que llamó a la
    # función.
    return {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


# listado — Formatea las opciones disponibles.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → enumerate, print.
# Al terminar normalmente devuelve None.
def listado():
    # Recorre «enumerate(OPCIONES, 1)» y asigna cada elemento a «(i, opcion)».
    for i, opcion in enumerate(OPCIONES, 1):
        # Escribe en la salida «f'{i:2}. {opcion.titulo} [{opcion.clave}]'». Llamadas de esta línea →
        # print(f'{i:2}. {opcion.titulo} [{opcion.clave}]').
        print(f"{i:2}. {opcion.titulo} [{opcion.clave}]")


# menu_terminal — Ejecuta la selección desde la consola con confirmación cuando corresponde.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → print, listado, input('Selecciona un número o un modo:
# ').strip, input, texto.lower, buscar_opcion, confirma.strip().lower, confirma.strip, subprocess.run,
# comando, entorno.
# Retornos explícitos → 0.
def menu_terminal():
    # Repite el bloque mientras se cumpla «True».
    while True:
        # Escribe en la salida «'\nVisual Control | Banco de pruebas'». Llamadas de esta línea →
        # print('\nVisual Control | Banco de pruebas').
        print("\nVisual Control | Banco de pruebas")
        # Llama a «listado» sin pasar argumentos.
        listado()
        # Escribe en la salida «' 0. Salir'». Llamadas de esta línea → print(' 0. Salir').
        print(" 0. Salir")
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «input('Selecciona un número o un modo: ').strip» sin pasar argumentos. Asigna el
            # resultado a «texto».
            texto = input("Selecciona un número o un modo: ").strip()
        # Atiende «(EOFError, KeyboardInterrupt)» en esta rama.
        except (EOFError, KeyboardInterrupt):
            # Entrega «0» al código que llamó a la función.
            return 0
        # Entra en esta rama si se cumple «texto.lower() in ('0', 'q', 'salir')».
        if texto.lower() in ("0", "q", "salir"):
            # Entrega «0» al código que llamó a la función.
            return 0
        # Llama a «buscar_opcion» con «texto». Asigna el resultado a «opcion».
        opcion = buscar_opcion(texto)
        # Entra en esta rama si se cumple «opcion is None».
        if opcion is None:
            # Escribe en la salida «'Opción no válida.'». Llamadas de esta línea → print('Opción no válida.').
            print("Opción no válida.")
            # Omite el resto de esta vuelta y pasa a la siguiente.
            continue
        # Entra en esta rama si se cumple «opcion.modifica».
        if opcion.modifica:
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Llama a «input» con «f'{opcion.descripcion} ¿Continuar? [s/N]: '». Asigna el resultado a
                # «confirma».
                confirma = input(f"{opcion.descripcion} ¿Continuar? [s/N]: ")
            # Atiende «(EOFError, KeyboardInterrupt)» en esta rama.
            except (EOFError, KeyboardInterrupt):
                # Entrega «0» al código que llamó a la función.
                return 0
            # Entra en esta rama si se cumple «confirma.strip().lower() not in ('s', 'si', 'sí')».
            if confirma.strip().lower() not in ("s", "si", "sí"):
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
        # Escribe en la salida «f'\nEjecutando {opcion.titulo}. (Q dentro d…». Llamadas de esta línea →
        # print(f'\nEjecutando {opcion.titulo}. (Q dentro d…).
        print(f"\nEjecutando {opcion.titulo}... (Q dentro de la cámara para salir).")
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «subprocess.run» con «comando(opcion), cwd=ROOT, env=entorno(), check=False». Asigna el
            # resultado a «resultado».
            resultado = subprocess.run(comando(opcion), cwd=ROOT, env=entorno(), check=False)
            # Escribe en la salida «f'Proceso terminado (código {resultado.return…». Llamadas de esta línea →
            # print(f'Proceso terminado (código {resultado.return…).
            print(f"Proceso terminado (código {resultado.returncode}).")
        # Atiende «KeyboardInterrupt» en esta rama.
        except KeyboardInterrupt:
            # Escribe en la salida «'Prueba interrumpida.'». Llamadas de esta línea → print('Prueba
            # interrumpida.').
            print("Prueba interrumpida.")
        # Atiende «OSError» en esta rama.
        except OSError as exc:
            # Escribe en la salida «f'No se pudo iniciar: {exc}'». Llamadas de esta línea → print(f'No se pudo
            # iniciar: {exc}').
            print(f"No se pudo iniciar: {exc}")


# menu_grafico — Crea la ventana del selector y conecta el proceso hijo con el panel de salida.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → tk.Tk, root.title, root.geometry, root.minsize,
# root.configure, ttk.Style, estilo.theme_use, estilo.configure, ttk.Frame, marco.pack, ttk.Label(marco,
# text='Banco de pruebas', style='Title.TLabel').pack, ttk.Label, ttk.Label(marco, text='Selecciona un módulo.
# Cada prueba se ejecuta por separado.', sty…, contenido.pack, tk.Listbox, len, lista.pack, enumerate,
# lista.insert, derecha.pack, tk.StringVar, ttk.Label(derecha, textvariable=descripcion, style='Body.TLabel',
# wraplength=440).pack, ttk.Entry, entrada.pack, entrada.insert, ttk.Label(derecha, text='Número o nombre del
# módulo · Enter para ejecutar', style='Body…, controles.pack, ttk.Button, ejecutar.pack, detener.pack,
# ttk.Label(derecha, textvariable=status, style='Status.TLabel').pack, tk.Text, ttk.Scrollbar, scroll.pack,
# salida.configure, salida.pack, queue.Queue, lista.bind, entrada.bind, ejecutar.configure, detener.configure,
# lista.selection_set, seleccionar, root.protocol, root.after, root.mainloop.
# Retornos explícitos → 0.
def menu_grafico():
    # Importación perezosa: --list y --terminal no requieren Tkinter ni pantalla.
    # Carga tkinter como tk para usarlo en este ámbito.
    import tkinter as tk
    # Importa messagebox, ttk desde tkinter.
    from tkinter import messagebox, ttk

    # Llama a «tk.Tk» sin pasar argumentos. Asigna el resultado a «root».
    root = tk.Tk()
    # Llama a «root.title» con «'Visual Control — Banco de pruebas'».
    root.title("Visual Control — Banco de pruebas")
    # Llama a «root.geometry» con «'920x650'».
    root.geometry("920x650")
    # Llama a «root.minsize» con «690, 510».
    root.minsize(690, 510)
    # Llama a «root.configure» con «bg='#111827'».
    root.configure(bg="#111827")

    # Llama a «ttk.Style» con «root». Asigna el resultado a «estilo».
    estilo = ttk.Style(root)
    # Llama a «estilo.theme_use» con «'clam'».
    estilo.theme_use("clam")
    # Llama a «estilo.configure» con «'Panel.TFrame', background='#111827'».
    estilo.configure("Panel.TFrame", background="#111827")
    # Llama a «estilo.configure» con «'Title.TLabel', background='#111827', foreground='#F8FAFC', font=('Segoe
    # UI', 20, 'bold')».
    estilo.configure("Title.TLabel", background="#111827", foreground="#F8FAFC", font=("Segoe UI", 20, "bold"))
    # Llama a «estilo.configure» con «'Body.TLabel', background='#111827', foreground='#CBD5E1', font=('Segoe
    # UI', 10)».
    estilo.configure("Body.TLabel", background="#111827", foreground="#CBD5E1", font=("Segoe UI", 10))
    # Llama a «estilo.configure» con «'Status.TLabel', background='#111827', foreground='#A7F3D0',
    # font=('Segoe UI', 10)».
    estilo.configure("Status.TLabel", background="#111827", foreground="#A7F3D0", font=("Segoe UI", 10))
    # Llama a «estilo.configure» con «'TButton', padding=(12, 8), font=('Segoe UI', 10)».
    estilo.configure("TButton", padding=(12, 8), font=("Segoe UI", 10))
    # Llama a «estilo.configure» con «'TEntry', padding=6».
    estilo.configure("TEntry", padding=6)

    # Llama a «ttk.Frame» con «root, style='Panel.TFrame', padding=18». Asigna el resultado a «marco».
    marco = ttk.Frame(root, style="Panel.TFrame", padding=18)
    # Empaqueta los campos con el formato binario indicado mediante «marco.pack» con «fill='both',
    # expand=True».
    marco.pack(fill="both", expand=True)
    # Empaqueta los campos con el formato binario indicado mediante «ttk.Label(marco, text='Banco de pruebas',
    # style='Title.TLabel').pack» con «anchor='w'».
    ttk.Label(marco, text="Banco de pruebas", style="Title.TLabel").pack(anchor="w")
    # Llama a «ttk.Label(marco, text='Selecciona un módulo. Cada prueba se ejecu…» con «anchor='w', pady=(3,
    # 12)».
    ttk.Label(marco, text="Selecciona un módulo. Cada prueba se ejecuta por separado.", style="Body.TLabel").pack(anchor="w", pady=(3, 12))

    # Llama a «ttk.Frame» con «marco, style='Panel.TFrame'». Asigna el resultado a «contenido».
    contenido = ttk.Frame(marco, style="Panel.TFrame")
    # Empaqueta los campos con el formato binario indicado mediante «contenido.pack» con «fill='both',
    # expand=True».
    contenido.pack(fill="both", expand=True)
    # Listbox evita un panel de botones demasiado largo en pantallas pequeñas.
    # Llama a «tk.Listbox» con «contenido, bg='#1E293B', fg='#F8FAFC', selectbackground='#2563EB',
    # selectforeground='white', font=('Segoe UI', 10), borderwidth=0, highlightthickness=1,
    # highlightbackground='#334155', actives…». Asigna el resultado a «lista».
    lista = tk.Listbox(contenido, bg="#1E293B", fg="#F8FAFC",
                       # Pasa el argumento selectforeground = «'white'» a «tk.Listbox».
                       selectbackground="#2563EB", selectforeground="white",
                       # Pasa el argumento highlightthickness = «1» a «tk.Listbox».
                       font=("Segoe UI", 10), borderwidth=0, highlightthickness=1,
                       # Pasa el argumento exportselection = «False» a «tk.Listbox».
                       highlightbackground="#334155", activestyle="none", exportselection=False,
                       # Pasa el argumento width = «35» a «tk.Listbox».
                       height=len(OPCIONES), width=35)
    # Empaqueta los campos con el formato binario indicado mediante «lista.pack» con «side='left', fill='y',
    # pady=(0, 8)».
    lista.pack(side="left", fill="y", pady=(0, 8))
    # Recorre «enumerate(OPCIONES, 1)» y asigna cada elemento a «(i, opcion)».
    for i, opcion in enumerate(OPCIONES, 1):
        # Llama a «lista.insert» con «'end', f' {i:02d} {opcion.titulo}'».
        lista.insert("end", f"  {i:02d}  {opcion.titulo}")
    # Llama a «ttk.Frame» con «contenido, style='Panel.TFrame', padding=(16, 0, 0, 0)». Asigna el resultado a
    # «derecha».
    derecha = ttk.Frame(contenido, style="Panel.TFrame", padding=(16, 0, 0, 0))
    # Empaqueta los campos con el formato binario indicado mediante «derecha.pack» con «side='left',
    # fill='both', expand=True».
    derecha.pack(side="left", fill="both", expand=True)
    # Llama a «tk.StringVar» sin pasar argumentos. Asigna el resultado a «descripcion».
    descripcion = tk.StringVar()
    # Empaqueta los campos con el formato binario indicado mediante «ttk.Label(derecha,
    # textvariable=descripcion, style='Body.TLabel', wraplength=440).pack» con «anchor='w', pady=(2, 8)».
    ttk.Label(derecha, textvariable=descripcion, style="Body.TLabel", wraplength=440).pack(anchor="w", pady=(2, 8))
    # Llama a «ttk.Entry» con «derecha». Asigna el resultado a «entrada».
    entrada = ttk.Entry(derecha)
    # Empaqueta los campos con el formato binario indicado mediante «entrada.pack» con «fill='x'».
    entrada.pack(fill="x")
    # Llama a «entrada.insert» con «0, '1'».
    entrada.insert(0, "1")
    # Llama a «ttk.Label(derecha, text='Número o nombre del módulo · Enter para …» con «anchor='w', pady=(3,
    # 9)».
    ttk.Label(derecha, text="Número o nombre del módulo · Enter para ejecutar", style="Body.TLabel").pack(anchor="w", pady=(3, 9))
    # Llama a «ttk.Frame» con «derecha, style='Panel.TFrame'». Asigna el resultado a «controles».
    controles = ttk.Frame(derecha, style="Panel.TFrame")
    # Empaqueta los campos con el formato binario indicado mediante «controles.pack» con «fill='x'».
    controles.pack(fill="x")
    # Llama a «ttk.Button» con «controles, text='Ejecutar prueba'». Asigna el resultado a «ejecutar».
    ejecutar = ttk.Button(controles, text="Ejecutar prueba")
    # Empaqueta los campos con el formato binario indicado mediante «ejecutar.pack» con «side='left'».
    ejecutar.pack(side="left")
    # Llama a «ttk.Button» con «controles, text='Detener', state='disabled'». Asigna el resultado a «detener».
    detener = ttk.Button(controles, text="Detener", state="disabled")
    # Empaqueta los campos con el formato binario indicado mediante «detener.pack» con «side='left', padx=8».
    detener.pack(side="left", padx=8)

    # Llama a «tk.StringVar» con «value='Listo'». Asigna el resultado a «status».
    status = tk.StringVar(value="Listo")
    # Empaqueta los campos con el formato binario indicado mediante «ttk.Label(derecha, textvariable=status,
    # style='Status.TLabel').pack» con «anchor='w', pady=(12, 4)».
    ttk.Label(derecha, textvariable=status, style="Status.TLabel").pack(anchor="w", pady=(12, 4))
    # Llama a «tk.Text» con «derecha, bg='#0B1220', fg='#E2E8F0', insertbackground='white', font=('Consolas',
    # 10), borderwidth=0, highlightthickness=1, highlightbackground='#334155', wrap='word', state='disabled'».
    # Asigna el resultado a «salida».
    salida = tk.Text(derecha, bg="#0B1220", fg="#E2E8F0", insertbackground="white",
                     # Pasa el argumento highlightthickness = «1» a «tk.Text».
                     font=("Consolas", 10), borderwidth=0, highlightthickness=1,
                     # Pasa el argumento state = «'disabled'» a «tk.Text».
                     highlightbackground="#334155", wrap="word", state="disabled")
    # Llama a «ttk.Scrollbar» con «derecha, command=salida.yview». Asigna el resultado a «scroll».
    scroll = ttk.Scrollbar(derecha, command=salida.yview)
    # Empaqueta los campos con el formato binario indicado mediante «scroll.pack» con «side='right',
    # fill='y'».
    scroll.pack(side="right", fill="y")
    # Llama a «salida.configure» con «yscrollcommand=scroll.set».
    salida.configure(yscrollcommand=scroll.set)
    # Empaqueta los campos con el formato binario indicado mediante «salida.pack» con «side='left',
    # fill='both', expand=True».
    salida.pack(side="left", fill="both", expand=True)

    # Llama a «queue.Queue» sin pasar argumentos. Asigna el resultado a «eventos».
    eventos = queue.Queue()
    # Deja «proceso» sin un valor activo (None).
    proceso = None
    # Deja «modo_activo» sin un valor activo (None).
    modo_activo = None

    # menu_grafico.escribir — Añade mensajes al registro de la interfaz.
    # Parámetro texto → cadena que se desea presentar.
    # Llamadas directas según la ruta que se tome → salida.configure, salida.insert, salida.see.
    # Al terminar normalmente devuelve None.
    def escribir(texto):
        # Llama a «salida.configure» con «state='normal'».
        salida.configure(state="normal")
        # Llama a «salida.insert» con «'end', texto».
        salida.insert("end", texto)
        # Llama a «salida.see» con «'end'».
        salida.see("end")
        # Llama a «salida.configure» con «state='disabled'».
        salida.configure(state="disabled")

    # menu_grafico.seleccionar — Sincroniza la prueba seleccionada y su descripción.
    # Parámetro _evento por defecto None → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → lista.curselection, entrada.delete, entrada.insert, str,
    # descripcion.set.
    # Al terminar normalmente devuelve None.
    def seleccionar(_evento=None):
        # Llama a «lista.curselection» sin pasar argumentos. Asigna el resultado a «indices».
        indices = lista.curselection()
        # Entra en esta rama si se cumple «indices».
        if indices:
            # Lee de «indices» la selección «0». Asigna el resultado a «indice».
            indice = indices[0]
            # Llama a «entrada.delete» con «0, 'end'».
            entrada.delete(0, "end")
            # Llama a «entrada.insert» con «0, str(indice + 1)».
            entrada.insert(0, str(indice + 1))
            # Llama a «descripcion.set» con «OPCIONES[indice].descripcion».
            descripcion.set(OPCIONES[indice].descripcion)

    # menu_grafico.leer_proceso — Lee la salida en otro hilo para que la ventana siga respondiendo.
    # Parámetro child → proceso iniciado para ejecutar el módulo.
    # Llamadas directas según la ruta que se tome → eventos.put, child.stdout.close, child.wait.
    # Al terminar normalmente devuelve None.
    def leer_proceso(child):
        # El hilo nunca toca Tkinter; el bucle principal procesa los mensajes.
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Entra en esta rama si se cumple «child.stdout is not None».
            if child.stdout is not None:
                # Recorre «child.stdout» y asigna cada elemento a «linea».
                for linea in child.stdout:
                    # Encola el mensaje para el consumidor mediante «eventos.put» con «('texto', linea)».
                    eventos.put(("texto", linea))
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Entra en esta rama si se cumple «child.stdout is not None».
            if child.stdout is not None:
                # Llama a «child.stdout.close» sin pasar argumentos.
                child.stdout.close()
            # Encola el mensaje para el consumidor mediante «eventos.put» con «('fin', child.wait())».
            eventos.put(("fin", child.wait()))

    # menu_grafico.iniciar — Comprueba la opción y evita lanzar dos pruebas al mismo tiempo.
    # Parámetro _evento por defecto None → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → buscar_opcion, entrada.get, status.set,
    # messagebox.askyesno, subprocess.Popen, comando, entorno, escribir, ejecutar.configure,
    # detener.configure, threading.Thread(target=leer_proceso, args=(proceso,), daemon=True).start,
    # threading.Thread.
    # Retornos explícitos → None.
    def iniciar(_evento=None):
        # Permite actualizar las variables de la función envolvente.
        nonlocal proceso, modo_activo
        # Entra en esta rama si se cumple «proceso is not None».
        if proceso is not None:
            # Termina la función en este punto y devuelve None.
            return
        # Llama a «buscar_opcion» con «texto ← entrada.get()». Asigna el resultado a «opcion».
        opcion = buscar_opcion(entrada.get())
        # Entra en esta rama si se cumple «opcion is None».
        if opcion is None:
            # Llama a «status.set» con «'Selecciona un número válido o escribe el nom…».
            status.set("Selecciona un número válido o escribe el nombre del módulo.")
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «opcion.modifica and (not messagebox.askyesno('Confirmar cambio',
        # f'{opcion.descripcion}…».
        if opcion.modifica and not messagebox.askyesno(
            # Pasa el argumento parent = «root» a «messagebox.askyesno».
            "Confirmar cambio", f"{opcion.descripcion}\n\n¿Continuar?", parent=root
        # Termina la expresión abierta en las líneas anteriores y sigue con el bloque.
        ):
            # Termina la función en este punto y devuelve None.
            return
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «subprocess.Popen» con «comando(opcion), cwd=ROOT, env=entorno(),
            # stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace',
            # bufsize=1». Asigna el resultado a «proceso».
            proceso = subprocess.Popen(comando(opcion), cwd=ROOT, env=entorno(),
                # Pasa el argumento stderr = «subprocess.STDOUT» a «subprocess.Popen».
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                # Pasa el argumento bufsize = «1» a «subprocess.Popen».
                text=True, encoding="utf-8", errors="replace", bufsize=1)
        # Atiende «OSError» en esta rama.
        except OSError as exc:
            # Llama a «status.set» con «'No se pudo iniciar la prueba.'».
            status.set("No se pudo iniciar la prueba.")
            # Llama a «escribir» con «texto ← f'Error: {exc}\n'».
            escribir(f"Error: {exc}\n")
            # Termina la función en este punto y devuelve None.
            return
        # Asigna a «modo_activo» la referencia actual de «opcion».
        modo_activo = opcion
        # Llama a «escribir» con «texto ← f'\n--- {opcion.titulo} ---\n'».
        escribir(f"\n--- {opcion.titulo} ---\n")
        # Entra en esta rama si se cumple «opcion.camara».
        if opcion.camara:
            # Llama a «escribir» con «texto ← 'Usa Q dentro de la ventana de cámara para te…».
            escribir("Usa Q dentro de la ventana de cámara para terminar.\n")
        # Llama a «status.set» con «f'Ejecutando: {opcion.titulo}'».
        status.set(f"Ejecutando: {opcion.titulo}")
        # Llama a «ejecutar.configure» con «state='disabled'».
        ejecutar.configure(state="disabled")
        # Llama a «detener.configure» con «state='disabled' if opcion.clave in ('entrenar-ls…».
        detener.configure(state="disabled" if opcion.clave in ("entrenar-lsc", "overnight") else "normal")
        # Llama a «threading.Thread(target=leer_proceso, args=(proceso,), daemon=Tru…» sin pasar argumentos.
        threading.Thread(target=leer_proceso, args=(proceso,), daemon=True).start()

    # menu_grafico.parar — Solicita detener el proceso activo.
    # Sin argumentos explícitos.
    # Llamadas directas según la ruta que se tome → proceso.poll, messagebox.askyesno, proceso.terminate,
    # status.set, escribir.
    # Retornos explícitos → None.
    def parar():
        # Entra en esta rama si se cumple «proceso is None or proceso.poll() is not None».
        if proceso is None or proceso.poll() is not None:
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «modo_activo.clave in ('entrenar-lsc', 'overnight')».
        if modo_activo.clave in ("entrenar-lsc", "overnight"):
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «messagebox.askyesno('Detener prueba', '¿Terminar el proceso? Si hay
        # cámara, intenta pri…».
        if messagebox.askyesno("Detener prueba", "¿Terminar el proceso? Si hay cámara, intenta primero Q en su ventana.", parent=root):
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Llama a «proceso.terminate» sin pasar argumentos.
                proceso.terminate()
                # Llama a «status.set» con «'Deteniendo prueba...'».
                status.set("Deteniendo prueba...")
            # Atiende «OSError» en esta rama.
            except OSError as exc:
                # Llama a «escribir» con «texto ← f'No se pudo detener: {exc}\n'».
                escribir(f"No se pudo detener: {exc}\n")

    # menu_grafico.revisar_eventos — Consume los mensajes enviados por el lector y libera el selector al
    # terminar.
    # Sin argumentos explícitos.
    # Llamadas directas según la ruta que se tome → eventos.get_nowait, escribir, status.set,
    # ejecutar.configure, detener.configure, root.after.
    # Al terminar normalmente devuelve None.
    def revisar_eventos():
        # Permite actualizar las variables de la función envolvente.
        nonlocal proceso, modo_activo
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Repite el bloque mientras se cumpla «True».
            while True:
                # Extrae un elemento de la cola sin esperar mediante «eventos.get_nowait». Asigna el resultado
                # a «(tipo, valor)».
                tipo, valor = eventos.get_nowait()
                # Entra en esta rama si se cumple «tipo == 'texto'».
                if tipo == "texto":
                    # Llama a «escribir» con «texto ← valor».
                    escribir(valor)
                # Si las ramas anteriores fallaron, comprueba «tipo == 'fin'».
                elif tipo == "fin":
                    # Llama a «escribir» con «texto ← f'\nProceso terminado (código {valor}).\n'».
                    escribir(f"\nProceso terminado (código {valor}).\n")
                    # Llama a «status.set» con «'Prueba finalizada' if valor == 0 else f'Prue…».
                    status.set("Prueba finalizada" if valor == 0 else f"Prueba terminada con código {valor}")
                    # Deja «proceso» y «modo_activo» sin un valor activo (None).
                    proceso = modo_activo = None
                    # Llama a «ejecutar.configure» con «state='normal'».
                    ejecutar.configure(state="normal")
                    # Llama a «detener.configure» con «state='disabled'».
                    detener.configure(state="disabled")
        # Atiende «queue.Empty» en esta rama.
        except queue.Empty:
            # Deja esta rama sin acciones adicionales.
            pass
        # Llama a «root.after» con «75, revisar_eventos».
        root.after(75, revisar_eventos)

    # menu_grafico.cerrar — Coordina el cierre del hijo y la ventana.
    # Sin argumentos explícitos.
    # Llamadas directas según la ruta que se tome → messagebox.showinfo, root.destroy.
    # Retornos explícitos → None.
    def cerrar():
        # Entra en esta rama si se cumple «proceso is not None».
        if proceso is not None:
            # Llama a «messagebox.showinfo» con «'Prueba en ejecución', 'Finaliza la prueba antes de cerrar el
            # banco …, parent=root».
            messagebox.showinfo("Prueba en ejecución", "Finaliza la prueba antes de cerrar el banco de pruebas.", parent=root)
            # Termina la función en este punto y devuelve None.
            return
        # Llama a «root.destroy» sin pasar argumentos.
        root.destroy()

    # Llama a «lista.bind» con «'<<ListboxSelect>>', seleccionar».
    lista.bind("<<ListboxSelect>>", seleccionar)
    # Llama a «lista.bind» con «'<Double-Button-1>', lambda e: (seleccionar(), iniciar())».
    lista.bind("<Double-Button-1>", lambda e: (seleccionar(), iniciar()))
    # Llama a «entrada.bind» con «'<Return>', iniciar».
    entrada.bind("<Return>", iniciar)
    # Llama a «ejecutar.configure» con «command=iniciar».
    ejecutar.configure(command=iniciar)
    # Llama a «detener.configure» con «command=parar».
    detener.configure(command=parar)
    # Llama a «lista.selection_set» con «0».
    lista.selection_set(0)
    # Llama a «seleccionar» sin pasar argumentos.
    seleccionar()
    # Llama a «root.protocol» con «'WM_DELETE_WINDOW', cerrar».
    root.protocol("WM_DELETE_WINDOW", cerrar)
    # Llama a «root.after» con «75, revisar_eventos».
    root.after(75, revisar_eventos)
    # Llama a «root.mainloop» sin pasar argumentos.
    root.mainloop()
    # Entrega «0» al código que llamó a la función.
    return 0


# main — Decide entre listado, consola y selector gráfico según los argumentos.
# Parámetro argv por defecto None → argumentos de consola, sin el ejecutable.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, listado, menu_terminal, menu_grafico, print.
# Retornos explícitos → 0 o menu_terminal() o menu_grafico().
def main(argv=None):
    # Llama a «argparse.ArgumentParser» con «description='Banco de pruebas de Visual Control'». Asigna el
    # resultado a «parser».
    parser = argparse.ArgumentParser(description="Banco de pruebas de Visual Control")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--terminal', action='store_true', help='Seleccionar pruebas en consola'».
    parser.add_argument("--terminal", action="store_true", help="Seleccionar pruebas en consola")
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--list', action='store_true', help='Mostrar opciones y salir'».
    parser.add_argument("--list", action="store_true", help="Mostrar opciones y salir")
    # Lee y valida las opciones de consola mediante «parser.parse_args» con «argv». Asigna el resultado a
    # «args».
    args = parser.parse_args(argv)
    # Entra en esta rama si se cumple «args.list».
    if args.list:
        # Llama a «listado» sin pasar argumentos.
        listado()
        # Entrega «0» al código que llamó a la función.
        return 0
    # Entra en esta rama si se cumple «args.terminal».
    if args.terminal:
        # Llama a «menu_terminal» sin pasar argumentos y devuelve el resultado.
        return menu_terminal()
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Llama a «menu_grafico» sin pasar argumentos y devuelve el resultado.
        return menu_grafico()
    # Atiende «ImportError» en esta rama.
    except ImportError as exc:
        # Escribe en la salida «f'No se pudo abrir Tkinter ({exc}). Se usará …». Llamadas de esta línea →
        # print(f'No se pudo abrir Tkinter ({exc}). Se usará …).
        print(f"No se pudo abrir Tkinter ({exc}). Se usará el menú de consola.")
        # Llama a «menu_terminal» sin pasar argumentos y devuelve el resultado.
        return menu_terminal()
    # Atiende «Exception» en esta rama.
    except Exception as exc:
        # TclError cubre, por ejemplo, equipos sin una pantalla gráfica.
        # Entra en esta rama si se cumple «exc.__class__.__name__ != 'TclError'».
        if exc.__class__.__name__ != "TclError":
            # Vuelve a propagar el error recibido.
            raise
        # Escribe en la salida «f'No se pudo abrir la ventana ({exc}). Se usa…». Llamadas de esta línea →
        # print(f'No se pudo abrir la ventana ({exc}). Se usa…).
        print(f"No se pudo abrir la ventana ({exc}). Se usará el menú de consola.")
        # Llama a «menu_terminal» sin pasar argumentos y devuelve el resultado.
        return menu_terminal()


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Interrumpe el flujo y comunica «SystemExit(main())».
    raise SystemExit(main())
