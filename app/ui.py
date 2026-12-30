# Documentación original de ui.py.
"""Interfaz de Visual Control conectada al motor de cámara local."""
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
# Carga tkinter como tk para usarlo en este ámbito.
import tkinter as tk
# Importa ttk, filedialog, messagebox desde tkinter.
from tkinter import ttk, filedialog, messagebox
# Carga webbrowser para usarlo en este ámbito.
import webbrowser

# Importa load_icons desde app.icons.
from app.icons import load_icons
# Importa Announcer, GlobalHotkeys, HOTKEYS desde app.platform_services.
from app.platform_services import Announcer, GlobalHotkeys, HOTKEYS
# Importa CATEGORIES, DEFAULTS, data_dir, load_settings, save_settings, build_report, save_report, issue_url
# desde app.preferences.
from app.preferences import (CATEGORIES, DEFAULTS, data_dir, load_settings, save_settings,
                             # Continúa la expresión de ui.py con «build_report, save_report, issue_url)».
                             build_report, save_report, issue_url)
# Importa Controller, GestureGate, Mode, MODES desde app.state.
from app.state import Controller, GestureGate, Mode, MODES
# Importa Runtime desde application.runtime.
from application.runtime import Runtime
# Importa STLView desde app.stl_view.
from app.stl_view import STLView

# Asigna «'#9C8BEE'» a «PURPLE».
PURPLE = "#9C8BEE"
# Asigna «'#414152'» a «DARK».
DARK = "#414152"
# Asigna «'#68687D'» a «MENU».
MENU = "#68687D"
# Asigna «'#FDDD37'» a «YELLOW».
YELLOW = "#FDDD37"
# Asigna «'#921F17'» a «SHADOW».
SHADOW = "#921F17"
# Asigna «'#252535'» a «INK».
INK = "#252535"
# Asigna «'#FBF9FF'» a «LIGHT».
LIGHT = "#FBF9FF"
# Asigna «'#E1DDFA'» a «MUTED».
MUTED = "#E1DDFA"
# Asigna «'#EFEAFF'» a «PANEL».
PANEL = "#EFEAFF"
# Asigna «'Segoe UI'» a «FONT».
FONT = "Segoe UI"
# Asigna «'0.1.0-rc.1'» a «VERSION».
VERSION = "0.1.0-rc.1"
# Usa «('Modos', 'Configuración', 'Comunidad')». Asigna el resultado a «PAGES».
PAGES = ("Modos", "Configuración", "Comunidad")


# VisualControl — Interfaz histórica de Tkinter. La distribución actual entra por app/__main__.py.
class VisualControl:
    # VisualControl.__init__ — Conecta widgets, estado y servicios del prototipo.
    # Parámetro root → raíz desde la que se resuelven los recursos.
    # Puede modificar self.root, self.controller, self.settings, self.gesture_gate, self.events, self.runtime,
    # self.composition, self.stl, self.speaking, self.hotkeys, self.announcer, self.icons, self.cards,
    # self.card_shells, self.navigation, self.page, self.closed, self.report_files.
    # Llamadas directas según la ruta que se tome → Controller, load_settings, GestureGate, queue.Queue,
    # Runtime, self.runtime.configure, tk.StringVar, GlobalHotkeys, Announcer, load_icons, root.title,
    # root.configure, root.winfo_screenwidth, root.winfo_screenheight, min, max, root.geometry, root.minsize,
    # root.protocol, root.iconphoto, self._style, self._layout, self.show_page, self.root.after,
    # self.update_status.
    # Al terminar normalmente devuelve None.
    def __init__(self, root):
        # Asigna a «self.root» la referencia actual de «root».
        self.root = root
        # Llama a «Controller» sin pasar argumentos. Asigna el resultado a «self.controller».
        self.controller = Controller()
        # Llama a «load_settings» sin pasar argumentos. Asigna el resultado a «self.settings».
        self.settings = load_settings()
        # Llama a «GestureGate» con «hold_ms ← self.settings['hold_ms']». Asigna el resultado a
        # «self.gesture_gate».
        self.gesture_gate = GestureGate(self.settings['hold_ms'])
        # Llama a «queue.Queue» sin pasar argumentos. Asigna el resultado a «self.events».
        self.events = queue.Queue()
        # Llama a «Runtime» con «command_callback=self.post_gesture_command, cad_callback=lambda x, y:
        # self.events.put(('cad_rotate',…». Asigna el resultado a «self.runtime».
        self.runtime = Runtime(command_callback=self.post_gesture_command,
                               # Pasa el argumento cad_callback = «lambda x, y: self.events.put(('cad_rotate',
                               # x, y))» a «Runtime».
                               cad_callback=lambda x,y: self.events.put(("cad_rotate",x,y)))
        # Llama a «self.runtime.configure» con «self.controller.mode.value, self.settings».
        self.runtime.configure(self.controller.mode.value,self.settings)
        # Llama a «tk.StringVar» con «root, value=''». Asigna el resultado a «self.composition».
        self.composition = tk.StringVar(root,value="")
        # Deja «self.stl» sin un valor activo (None).
        self.stl = None
        # Asigna «False» a «self.speaking».
        self.speaking = False
        # Llama a «GlobalHotkeys» con «events ← self.events». Asigna el resultado a «self.hotkeys».
        self.hotkeys = GlobalHotkeys(self.events)
        # Llama a «Announcer» con «fallback_bell ← root.bell». Asigna el resultado a «self.announcer».
        self.announcer = Announcer(root.bell)
        # Llama a «load_icons» con «master ← root». Asigna el resultado a «self.icons».
        self.icons = load_icons(root)
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.cards».
        self.cards = {}
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.card_shells».
        self.card_shells = {}
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.navigation».
        self.navigation = {}
        # Asigna «''» a «self.page».
        self.page = ""
        # Asigna «False» a «self.closed».
        self.closed = False
        # Usa «[]». Asigna el resultado a «self.report_files».
        self.report_files = []
        # Llama a «root.title» con «'Visual Control'».
        root.title("Visual Control")
        # Llama a «root.configure» con «bg=PURPLE».
        root.configure(bg=PURPLE)
        # Usa «(root.winfo_screenwidth(), root.winfo_screenheight())». Asigna el resultado a «(sw, sh)».
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        # Usa «(min(1140, max(700, sw - 65)), min(750, max(480, sh - 95)))». Asigna el resultado a «(width,
        # height)».
        width, height = min(1140, max(700, sw - 65)), min(750, max(480, sh - 95))
        # Llama a «root.geometry» con «f'{width}x{height}+{max(0, (sw - width) // 2)…».
        root.geometry(f"{width}x{height}+{max(0, (sw-width)//2)}+{max(0,(sh-height)//2-20)}")
        # Llama a «root.minsize» con «min(700, width), min(450, height)».
        root.minsize(min(700, width), min(450, height))
        # Llama a «root.protocol» con «'WM_DELETE_WINDOW', self.close_window».
        root.protocol("WM_DELETE_WINDOW", self.close_window)
        # Icons in the native taskbar/window. The brand is drawn separately.
        # Llama a «root.iconphoto» con «True, self.icons['dark', 'eye']».
        root.iconphoto(True, self.icons["dark", "eye"])
        # Llama a «self._style» sin pasar argumentos.
        self._style()
        # Llama a «self._layout» sin pasar argumentos.
        self._layout()
        # Llama a «self.show_page» con «name ← 'Modos'».
        self.show_page("Modos")
        # Llama a «self.root.after» con «120, self._poll».
        self.root.after(120, self._poll)
        # Llama a «self.update_status» sin pasar argumentos.
        self.update_status()

    # VisualControl._style — Aplica la paleta y tipografías del prototipo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → ttk.Style, style.theme_use, style.configure, style.map.
    # Al terminar normalmente devuelve None.
    def _style(self):
        # Llama a «ttk.Style» con «self.root». Asigna el resultado a «style».
        style = ttk.Style(self.root)
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «style.theme_use» con «'clam'».
            style.theme_use("clam")
        # Atiende «tk.TclError» en esta rama.
        except tk.TclError:
            # Deja esta rama sin acciones adicionales.
            pass
        # Llama a «style.configure» con «'VC.TCombobox', fieldbackground=LIGHT, background=MENU,
        # foreground=INK, arrowcolor=YELLOW, padding=7, bordercolor=PANEL».
        style.configure("VC.TCombobox", fieldbackground=LIGHT, background=MENU,
                        # Pasa el argumento bordercolor = «PANEL» a «style.configure».
                        foreground=INK, arrowcolor=YELLOW, padding=7, bordercolor=PANEL)
        # Llama a «style.map» con «'VC.TCombobox', fieldbackground=[('readonly', LIGHT)],
        # foreground=[('readonly', INK)], selectbackground=[('readonly', LIGHT)],
        # selectforeground=[('readonly', INK)]».
        style.map("VC.TCombobox", fieldbackground=[("readonly", LIGHT)],
                  # Pasa el argumento selectbackground = «[('readonly', LIGHT)]» a «style.map».
                  foreground=[("readonly", INK)], selectbackground=[("readonly", LIGHT)],
                  # Pasa el argumento selectforeground = «[('readonly', INK)]» a «style.map».
                  selectforeground=[("readonly", INK)])
        # Llama a «style.configure» con «'VC.Vertical.TScrollbar', background=MENU, troughcolor=PURPLE,
        # arrowcolor=YELLOW, bordercolor=PURPLE».
        style.configure("VC.Vertical.TScrollbar", background=MENU, troughcolor=PURPLE,
                        # Pasa el argumento bordercolor = «PURPLE» a «style.configure».
                        arrowcolor=YELLOW, bordercolor=PURPLE)

    # VisualControl.label — Crea una etiqueta reutilizando el estilo común.
    # Parámetro parent → contenedor de la interfaz.
    # Parámetro text por defecto '' → texto que se muestra o procesa.
    # Parámetro size por defecto 11 → dimensiones de la imagen en píxeles (ancho, alto).
    # Parámetro fg por defecto INK → color del texto.
    # Parámetro bg por defecto PURPLE → color del fondo.
    # Parámetro bold por defecto False → activa la negrita.
    # Parámetro kw → opciones del componente.
    # Llamadas directas según la ruta que se tome → tk.Label.
    # Retornos explícitos → tk.Label(parent, text=text, font=(FONT, size, 'bold' if bold else 'normal'),
    # fg=fg, bg=…
    def label(self, parent, text="", size=11, fg=INK, bg=PURPLE, bold=False, **kw):
        # Llama a «tk.Label» con «parent, text=text, font=(FONT, size, 'bold' if bold else 'normal'), fg=fg,
        # bg=bg, anchor='w', **kw» y devuelve el resultado.
        return tk.Label(parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
                        # Pasa «**kw» a «tk.Label».
                        fg=fg, bg=bg, anchor="w", **kw)

    # VisualControl.button — Crea un botón y asocia su acción.
    # Parámetro parent → contenedor de la interfaz.
    # Parámetro text → texto que se muestra o procesa.
    # Parámetro command → orden que se va a ejecutar.
    # Parámetro icon por defecto None → icono del control.
    # Parámetro primary por defecto False → indica si es la acción principal.
    # Parámetro bg por defecto None → color del fondo.
    # Parámetro kw → opciones del componente.
    # Llamadas directas según la ruta que se tome → dict, cfg.update, tk.Button.
    # Retornos explícitos → tk.Button(parent, **cfg).
    def button(self, parent, text, command, *, icon=None, primary=False, bg=None, **kw):
        # Evalúa de izquierda a derecha «bg or (DARK if primary else MENU)» hasta el primer valor verdadero.
        # Asigna el resultado a «bg».
        bg = bg or (DARK if primary else MENU)
        # Crea un diccionario con «text=text, command=command, font=(FONT, 11, 'bold'), bg=bg, fg=YELLOW,
        # activebackground=DARK, activeforeground=YELLOW, relief='flat', bd=0, padx=12, pady=8,
        # cursor='hand2', highli…». Asigna el resultado a «cfg».
        cfg = dict(text=text, command=command, font=(FONT, 11, "bold"), bg=bg,
                   # Pasa el argumento activeforeground = «YELLOW» a «dict».
                   fg=YELLOW, activebackground=DARK, activeforeground=YELLOW,
                   # Pasa el argumento cursor = «'hand2'» a «dict».
                   relief="flat", bd=0, padx=12, pady=8, cursor="hand2",
                   # Pasa el argumento highlightcolor = «YELLOW» a «dict».
                   highlightthickness=1, highlightbackground=bg, highlightcolor=YELLOW,
                   # Pasa el argumento takefocus = «True» a «dict».
                   takefocus=True)
        # Entra en esta rama si se cumple «icon».
        if icon:
            # Actualiza los campos de «cfg» con «image=self.icons['yellow', icon], compound='left'». Llamadas
            # de esta línea → cfg.update(image=self.icons['yellow', icon], compound='left').
            cfg.update(image=self.icons["yellow", icon], compound="left")
        # Llama a «cfg.update» con «kw».
        cfg.update(kw)
        # Llama a «tk.Button» con «parent, **cfg» y devuelve el resultado.
        return tk.Button(parent, **cfg)

    # VisualControl._layout — Distribuye las zonas de navegación y contenido.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.workspace, self.heading, self.hide_button, self.status_panel, self.status_icon,
    # self.status_title, self.status_text, self.pause_button, self.camera_button, self.canvas, self.content,
    # self.content_id, self.hint.
    # Llamadas directas según la ruta que se tome → self.root.grid_rowconfigure,
    # self.root.grid_columnconfigure, tk.Frame, sidebar.grid, sidebar.grid_propagate, sidebar.pack_propagate,
    # brand.pack, tk.Canvas, mark.pack, mark.create_oval, mark.create_line, titles.pack, self.label(titles,
    # 'Visual', 16, LIGHT, DARK, True).pack, self.label, self.label(titles, 'Control', 16, YELLOW, DARK,
    # True).pack, zip, self.button, button.pack, footer.pack, self.label(footer, 'ACCESO RÁPIDO', 9, MUTED,
    # DARK, True).pack, self.label(footer, 'Ctrl + Alt + V', 11, YELLOW, DARK, True).pack, self.label(footer,
    # 'Mostrar / ocultar', 10, LIGHT, DARK).pack, self.label(footer, 'Ctrl + Alt + N', 11, YELLOW, DARK,
    # True).pack, self.label(footer, 'Cambiar de modo', 10, LIGHT, DARK).pack, self.label(footer, 'Ctrl + Alt
    # + 0', 11, YELLOW, DARK, True).pack, self.label(footer, 'Pausar / reanudar', 10, LIGHT, DARK).pack,
    # self.button(footer, 'Salir', self.quit, icon='power', bg=SHADOW, anchor='w').pack, self.label(footer,
    # VERSION, 9, MUTED, DARK).pack, self.workspace.grid, self.workspace.columnconfigure,
    # self.workspace.rowconfigure, header.grid, header.columnconfigure, self.heading.grid,
    # self.hide_button.grid, self.status_panel.grid, self.status_panel.columnconfigure, tk.Label,
    # self.status_icon.grid, self.status_title.grid, self.status_text.grid, self.pause_button.grid,
    # self.camera_button.grid, viewport.grid, viewport.columnconfigure, viewport.rowconfigure,
    # self.canvas.grid, ttk.Scrollbar, scrollbar.grid, self.canvas.configure, self.canvas.create_window,
    # self.content.bind, self.canvas.bind, self.root.bind, self.hint.grid.
    # Al terminar normalmente devuelve None.
    def _layout(self):
        # Llama a «self.root.grid_rowconfigure» con «0, weight=1».
        self.root.grid_rowconfigure(0, weight=1)
        # Llama a «self.root.grid_columnconfigure» con «1, weight=1».
        self.root.grid_columnconfigure(1, weight=1)
        # Llama a «tk.Frame» con «self.root, bg=DARK, width=212, padx=15, pady=20». Asigna el resultado a
        # «sidebar».
        sidebar = tk.Frame(self.root, bg=DARK, width=212, padx=15, pady=20)
        # Llama a «sidebar.grid» con «row=0, column=0, sticky='ns'».
        sidebar.grid(row=0, column=0, sticky="ns")
        # Llama a «sidebar.grid_propagate» con «False».
        sidebar.grid_propagate(False)
        # Llama a «sidebar.pack_propagate» con «False».
        sidebar.pack_propagate(False)
        # Llama a «tk.Frame» con «sidebar, bg=DARK». Asigna el resultado a «brand».
        brand = tk.Frame(sidebar, bg=DARK)
        # Empaqueta los campos con el formato binario indicado mediante «brand.pack» con «fill='x', pady=(0,
        # 26)».
        brand.pack(fill="x", pady=(0, 26))
        # Llama a «tk.Canvas» con «brand, bg=DARK, height=52, width=52, highlightthickness=0». Asigna el
        # resultado a «mark».
        mark = tk.Canvas(brand, bg=DARK, height=52, width=52, highlightthickness=0)
        # Empaqueta los campos con el formato binario indicado mediante «mark.pack» con «side='left'».
        mark.pack(side="left")
        # Marca original: un ojo con nodos de seguimiento en un marco violeta.
        # Llama a «mark.create_oval» con «2, 2, 50, 50, fill=PURPLE, outline=''».
        mark.create_oval(2, 2, 50, 50, fill=PURPLE, outline="")
        # Llama a «mark.create_line» con «10, 26, 18, 17, 26, 14, 34, 17, 42, 26, 34, 35, 26, 38, 18, 35, 10,
        # 26, fill=DARK, width=2, joinstyle='round'».
        mark.create_line(10, 26, 18, 17, 26, 14, 34, 17, 42, 26, 34, 35, 26, 38,
                         # Pasa el argumento joinstyle = «'round'» a «mark.create_line».
                         18, 35, 10, 26, fill=DARK, width=2, joinstyle="round")
        # Llama a «mark.create_oval» con «21, 21, 31, 31, fill=DARK, outline=''».
        mark.create_oval(21, 21, 31, 31, fill=DARK, outline="")
        # Llama a «mark.create_oval» con «24, 24, 28, 28, fill=YELLOW, outline=''».
        mark.create_oval(24, 24, 28, 28, fill=YELLOW, outline="")
        # Llama a «tk.Frame» con «brand, bg=DARK». Asigna el resultado a «titles».
        titles = tk.Frame(brand, bg=DARK)
        # Empaqueta los campos con el formato binario indicado mediante «titles.pack» con «side='left',
        # padx=(8, 0)».
        titles.pack(side="left", padx=(8, 0))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(titles, 'Visual', 16,
        # LIGHT, DARK, True).pack» con «anchor='w'».
        self.label(titles, "Visual", 16, LIGHT, DARK, True).pack(anchor="w")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(titles, 'Control', 16,
        # YELLOW, DARK, True).pack» con «anchor='w'».
        self.label(titles, "Control", 16, YELLOW, DARK, True).pack(anchor="w")
        # Recorre «zip(PAGES, ('chevrons-right', 'settings', 'message-square'))» y asigna cada elemento a
        # «(name, icon)».
        for name, icon in zip(PAGES, ("chevrons-right", "settings", "message-square")):
            # Llama a «self.button» con «parent ← sidebar, text ← name, command ← lambda n=name:
            # self.show_page(n), icon=icon, anchor='w', pady=10». Asigna el resultado a «button».
            button = self.button(sidebar, name, lambda n=name: self.show_page(n),
                                 # Pasa el argumento pady = «10» a «self.button».
                                 icon=icon, anchor="w", pady=10)
            # Empaqueta los campos con el formato binario indicado mediante «button.pack» con «fill='x',
            # pady=4».
            button.pack(fill="x", pady=4)
            # Asigna a «self.navigation[name]» la referencia actual de «button».
            self.navigation[name] = button
        # Llama a «tk.Frame» con «sidebar, bg=DARK». Asigna el resultado a «footer».
        footer = tk.Frame(sidebar, bg=DARK)
        # Empaqueta los campos con el formato binario indicado mediante «footer.pack» con «side='bottom',
        # fill='x'».
        footer.pack(side="bottom", fill="x")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, 'ACCESO RÁPIDO',
        # 9, MUTED, DARK, True).pack» con «anchor='w'».
        self.label(footer, "ACCESO RÁPIDO", 9, MUTED, DARK, True).pack(anchor="w")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, 'Ctrl + Alt + V',
        # 11, YELLOW, DARK, True).pack» con «anchor='w', pady=(4, 0)».
        self.label(footer, "Ctrl + Alt + V", 11, YELLOW, DARK, True).pack(anchor="w", pady=(4,0))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, 'Mostrar /
        # ocultar', 10, LIGHT, DARK).pack» con «anchor='w'».
        self.label(footer, "Mostrar / ocultar", 10, LIGHT, DARK).pack(anchor="w")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, 'Ctrl + Alt + N',
        # 11, YELLOW, DARK, True).pack» con «anchor='w', pady=(10, 0)».
        self.label(footer, "Ctrl + Alt + N", 11, YELLOW, DARK, True).pack(anchor="w", pady=(10,0))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, 'Cambiar de modo',
        # 10, LIGHT, DARK).pack» con «anchor='w'».
        self.label(footer, "Cambiar de modo", 10, LIGHT, DARK).pack(anchor="w")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, 'Ctrl + Alt + 0',
        # 11, YELLOW, DARK, True).pack» con «anchor='w', pady=(10, 0)».
        self.label(footer, "Ctrl + Alt + 0", 11, YELLOW, DARK, True).pack(anchor="w", pady=(10,0))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, 'Pausar /
        # reanudar', 10, LIGHT, DARK).pack» con «anchor='w'».
        self.label(footer, "Pausar / reanudar", 10, LIGHT, DARK).pack(anchor="w")
        # Empaqueta los campos con el formato binario indicado mediante «self.button(footer, 'Salir',
        # self.quit, icon='power', bg=SHADOW, anchor='w').pack» con «fill='x', pady=(18, 8)».
        self.button(footer, "Salir", self.quit, icon="power", bg=SHADOW, anchor="w").pack(fill="x", pady=(18, 8))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(footer, VERSION, 9, MUTED,
        # DARK).pack» con «anchor='w'».
        self.label(footer, VERSION, 9, MUTED, DARK).pack(anchor="w")

        # Llama a «tk.Frame» con «self.root, bg=PURPLE, padx=22, pady=16». Asigna el resultado a
        # «self.workspace».
        self.workspace = tk.Frame(self.root, bg=PURPLE, padx=22, pady=16)
        # Llama a «self.workspace.grid» con «row=0, column=1, sticky='nsew'».
        self.workspace.grid(row=0, column=1, sticky="nsew")
        # Llama a «self.workspace.columnconfigure» con «0, weight=1».
        self.workspace.columnconfigure(0, weight=1)
        # Llama a «self.workspace.rowconfigure» con «2, weight=1».
        self.workspace.rowconfigure(2, weight=1)
        # Llama a «tk.Frame» con «self.workspace, bg=PURPLE». Asigna el resultado a «header».
        header = tk.Frame(self.workspace, bg=PURPLE)
        # Llama a «header.grid» con «row=0, column=0, sticky='ew', pady=(0, 13)».
        header.grid(row=0, column=0, sticky="ew", pady=(0, 13))
        # Llama a «header.columnconfigure» con «0, weight=1».
        header.columnconfigure(0, weight=1)
        # Llama a «self.label» con «parent ← header, text ← 'Control central', size ← 24, fg ← INK, bg ←
        # PURPLE, bold ← True». Asigna el resultado a «self.heading».
        self.heading = self.label(header, "Control central", 24, INK, PURPLE, True)
        # Llama a «self.heading.grid» con «row=0, column=0, sticky='w'».
        self.heading.grid(row=0, column=0, sticky="w")
        # Llama a «self.button» con «parent ← header, text ← 'Ocultar', command ← self.toggle_window,
        # icon='eye-off', primary=True». Asigna el resultado a «self.hide_button».
        self.hide_button = self.button(header, "Ocultar", self.toggle_window, icon="eye-off", primary=True)
        # Llama a «self.hide_button.grid» con «row=0, column=1, sticky='e'».
        self.hide_button.grid(row=0, column=1, sticky="e")

        # Llama a «tk.Frame» con «self.workspace, bg=DARK, padx=12, pady=10». Asigna el resultado a
        # «self.status_panel».
        self.status_panel = tk.Frame(self.workspace, bg=DARK, padx=12, pady=10)
        # Llama a «self.status_panel.grid» con «row=1, column=0, sticky='ew', pady=(0, 11)».
        self.status_panel.grid(row=1, column=0, sticky="ew", pady=(0, 11))
        # Llama a «self.status_panel.columnconfigure» con «1, weight=1».
        self.status_panel.columnconfigure(1, weight=1)
        # Llama a «tk.Label» con «self.status_panel, bg=DARK». Asigna el resultado a «self.status_icon».
        self.status_icon = tk.Label(self.status_panel, bg=DARK)
        # Llama a «self.status_icon.grid» con «row=0, column=0, rowspan=2, padx=(0, 10)».
        self.status_icon.grid(row=0, column=0, rowspan=2, padx=(0, 10))
        # Llama a «self.label» con «parent ← self.status_panel, text ← '', size ← 13, fg ← YELLOW, bg ← DARK,
        # bold ← True». Asigna el resultado a «self.status_title».
        self.status_title = self.label(self.status_panel, "", 13, YELLOW, DARK, True)
        # Llama a «self.status_title.grid» con «row=0, column=1, sticky='w'».
        self.status_title.grid(row=0, column=1, sticky="w")
        # Llama a «self.label» con «parent ← self.status_panel, text ← '', size ← 10, fg ← LIGHT, bg ← DARK,
        # wraplength=360, justify='left'». Asigna el resultado a «self.status_text».
        self.status_text = self.label(self.status_panel, "", 10, LIGHT, DARK, wraplength=360, justify="left")
        # Llama a «self.status_text.grid» con «row=1, column=1, sticky='w'».
        self.status_text.grid(row=1, column=1, sticky="w")
        # Llama a «self.button» con «parent ← self.status_panel, text ← 'Pausar', command ← self.toggle_pause,
        # pady=6». Asigna el resultado a «self.pause_button».
        self.pause_button = self.button(self.status_panel, "Pausar", self.toggle_pause, pady=6)
        # Llama a «self.pause_button.grid» con «row=0, column=2, rowspan=2, padx=(6, 0)».
        self.pause_button.grid(row=0, column=2, rowspan=2, padx=(6, 0))
        # Llama a «self.button» con «parent ← self.status_panel, text ← 'Iniciar cámara', command ←
        # self.toggle_camera, pady=6». Asigna el resultado a «self.camera_button».
        self.camera_button = self.button(self.status_panel, "Iniciar cámara", self.toggle_camera, pady=6)
        # Llama a «self.camera_button.grid» con «row=0, column=3, rowspan=2, padx=(6, 0)».
        self.camera_button.grid(row=0, column=3, rowspan=2, padx=(6,0))

        # Llama a «tk.Frame» con «self.workspace, bg=PURPLE». Asigna el resultado a «viewport».
        viewport = tk.Frame(self.workspace, bg=PURPLE)
        # Llama a «viewport.grid» con «row=2, column=0, sticky='nsew'».
        viewport.grid(row=2, column=0, sticky="nsew")
        # Llama a «viewport.columnconfigure» con «0, weight=1».
        viewport.columnconfigure(0, weight=1)
        # Llama a «viewport.rowconfigure» con «0, weight=1».
        viewport.rowconfigure(0, weight=1)
        # Llama a «tk.Canvas» con «viewport, bg=PURPLE, highlightthickness=0, bd=0». Asigna el resultado a
        # «self.canvas».
        self.canvas = tk.Canvas(viewport, bg=PURPLE, highlightthickness=0, bd=0)
        # Llama a «self.canvas.grid» con «row=0, column=0, sticky='nsew'».
        self.canvas.grid(row=0, column=0, sticky="nsew")
        # Llama a «ttk.Scrollbar» con «viewport, orient='vertical', command=self.canvas.yview,
        # style='VC.Vertical.TScrollbar'». Asigna el resultado a «scrollbar».
        scrollbar = ttk.Scrollbar(viewport, orient="vertical", command=self.canvas.yview,
                                  # Pasa el argumento style = «'VC.Vertical.TScrollbar'» a «ttk.Scrollbar».
                                  style="VC.Vertical.TScrollbar")
        # Llama a «scrollbar.grid» con «row=0, column=1, sticky='ns'».
        scrollbar.grid(row=0, column=1, sticky="ns")
        # Llama a «self.canvas.configure» con «yscrollcommand=scrollbar.set».
        self.canvas.configure(yscrollcommand=scrollbar.set)
        # Llama a «tk.Frame» con «self.canvas, bg=PURPLE». Asigna el resultado a «self.content».
        self.content = tk.Frame(self.canvas, bg=PURPLE)
        # Llama a «self.canvas.create_window» con «0, 0, anchor='nw', window=self.content». Asigna el
        # resultado a «self.content_id».
        self.content_id = self.canvas.create_window(0, 0, anchor="nw", window=self.content)
        # Llama a «self.content.bind» con «'<Configure>', lambda e: self.canvas.configure(scrollregion=…».
        # Llamadas de esta línea → self.canvas.bbox('all').
        self.content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        # Llama a «self.canvas.bind» con «'<Configure>', self._resize_content».
        self.canvas.bind("<Configure>", self._resize_content)
        # Llama a «self.root.bind» con «'<MouseWheel>', self._wheel, add='+'».
        self.root.bind("<MouseWheel>", self._wheel, add="+")
        # Llama a «self.root.bind» con «'<Button-4>', self._wheel, add='+'».
        self.root.bind("<Button-4>", self._wheel, add="+")
        # Llama a «self.root.bind» con «'<Button-5>', self._wheel, add='+'».
        self.root.bind("<Button-5>", self._wheel, add="+")
        # Llama a «self.label» con «parent ← self.workspace, text ← '', size ← 9, fg ← INK, bg ← PURPLE,
        # wraplength=540, justify='left'». Asigna el resultado a «self.hint».
        self.hint = self.label(self.workspace, "", 9, INK, PURPLE, wraplength=540, justify="left")
        # Llama a «self.hint.grid» con «row=3, column=0, sticky='w', pady=(6, 0)».
        self.hint.grid(row=3, column=0, sticky="w", pady=(6, 0))

    # VisualControl._wheel — Traduce la rueda en desplazamiento del contenido.
    # Parámetro event → evento que desencadenó la operación.
    # Llamadas directas según la ruta que se tome → isinstance, hasattr, abs, int, self.canvas.yview_scroll.
    # Retornos explícitos → None.
    def _wheel(self, event):
        # Entra en esta rama si se cumple «isinstance(event.widget, (tk.Text, tk.Scale, ttk.Combobox))».
        if isinstance(event.widget, (tk.Text, tk.Scale, ttk.Combobox)):
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «hasattr(event, 'num') and event.num in (4, 5)».
        if hasattr(event, "num") and event.num in (4, 5):
            # Elige «-1» si se cumple «event.num == 4» y en otro caso usa «1». Asigna el resultado a «steps».
            steps = -1 if event.num == 4 else 1
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Elige «-int(event.delta / 120)» si se cumple «abs(event.delta) >= 120» y en otro caso usa «-1 if
            # event.delta > 0 else 1». Asigna el resultado a «steps».
            steps = -int(event.delta / 120) if abs(event.delta) >= 120 else (-1 if event.delta > 0 else 1)
        # Llama a «self.canvas.yview_scroll» con «steps, 'units'».
        self.canvas.yview_scroll(steps, "units")

    # VisualControl._resize_content — Sincroniza las dimensiones del contenido y del área desplazable.
    # Parámetro event → evento que desencadenó la operación.
    # Llamadas directas según la ruta que se tome → self.canvas.itemconfigure, hasattr, self._arrange_cards,
    # self._arrange_settings.
    # Al terminar normalmente devuelve None.
    def _resize_content(self, event):
        # Llama a «self.canvas.itemconfigure» con «self.content_id, width=event.width».
        self.canvas.itemconfigure(self.content_id, width=event.width)
        # Entra en esta rama si se cumple «self.page == 'Modos' and hasattr(self, 'mode_grid')».
        if self.page == "Modos" and hasattr(self, "mode_grid"):
            # Llama a «self._arrange_cards» con «width ← event.width».
            self._arrange_cards(event.width)
        # Entra en esta rama si se cumple «self.page == 'Configuración' and hasattr(self, 'settings_grid')».
        if self.page == "Configuración" and hasattr(self, "settings_grid"):
            # Llama a «self._arrange_settings» con «width ← event.width».
            self._arrange_settings(event.width)

    # VisualControl.show_page — Selecciona la página visible.
    # Parámetro name → nombre que identifica el elemento.
    # Puede modificar self.page.
    # Llamadas directas según la ruta que se tome → self.content.winfo_children, child.destroy,
    # self.cards.clear, self.card_shells.clear, self.canvas.yview_moveto, self.navigation.items,
    # button.configure, self.heading.configure, self._modes_page, self._settings_page, self._reports_page,
    # self.update_status.
    # Retornos explícitos → None.
    def show_page(self, name):
        # Entra en esta rama si se cumple «name == self.page».
        if name == self.page:
            # Termina la función en este punto y devuelve None.
            return
        # Asigna a «self.page» la referencia actual de «name».
        self.page = name
        # Recorre «self.content.winfo_children()» y asigna cada elemento a «child».
        for child in self.content.winfo_children():
            # Llama a «child.destroy» sin pasar argumentos.
            child.destroy()
        # Llama a «self.cards.clear» sin pasar argumentos.
        self.cards.clear()
        # Llama a «self.card_shells.clear» sin pasar argumentos.
        self.card_shells.clear()
        # Llama a «self.canvas.yview_moveto» con «0».
        self.canvas.yview_moveto(0)
        # Recorre «self.navigation.items()» y asigna cada elemento a «(page, button)».
        for page, button in self.navigation.items():
            # Llama a «button.configure» con «bg=PURPLE if page == name else MENU, fg=INK if page == name else
            # YELLOW, image=self.icons['dark' if page == name else 'yel…».
            button.configure(bg=PURPLE if page == name else MENU,
                             # Pasa el argumento fg = «INK if page == name else YELLOW» a «button.configure».
                             fg=INK if page == name else YELLOW,
                             # Pasa el argumento image = «self.icons['dark' if page == name else 'yellow',
                             # {'Modos': 'chevr…» a «button.configure».
                             image=self.icons["dark" if page == name else "yellow",
                                              # Continúa la expresión de VisualControl.show_page con
                                              # «{"Modos":"chevrons-right","Configuración":"settings","Comunidad":…».
                                              {"Modos":"chevrons-right","Configuración":"settings","Comunidad":"message-square"}[page]])
        # Llama a «self.heading.configure» con «text={'Modos': 'Control central', 'Configuración…».
        self.heading.configure(text={"Modos": "Control central", "Configuración":"Configuración",
                                     # Guarda en la clave «'Comunidad'» el valor «'Centro de reportes'».
                                     "Comunidad":"Centro de reportes"}[name])
        # Entra en esta rama si se cumple «name == 'Modos'».
        if name == "Modos":
            # Llama a «self._modes_page» sin pasar argumentos.
            self._modes_page()
        # Si las ramas anteriores fallaron, comprueba «name == 'Configuración'».
        elif name == "Configuración":
            # Llama a «self._settings_page» sin pasar argumentos.
            self._settings_page()
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «self._reports_page» sin pasar argumentos.
            self._reports_page()
        # Llama a «self.update_status» sin pasar argumentos.
        self.update_status()

    # VisualControl._modes_page — Construye las tarjetas de modos y sus controles.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.mode_grid, self.tools_panel, self.lsc_panel, self.prediction, self.cad_panel,
    # self.help_panel, self.mode_help.
    # Llamadas directas según la ruta que se tome → self.label(self.content, 'Elige cómo quieres interactuar',
    # 13, INK, PURPLE, True).pack, self.label, self.label(self.content, 'Un único modo seleccionado a la
    # vez.', 10).pack, tk.Frame, self.mode_grid.pack, MODES.items, card.pack, top.pack, tk.Label(top,
    # image=self.icons['yellow', info.icon], bg=DARK).pack, tk.Label, key.pack, self.label(card, info.title,
    # 15, YELLOW, DARK, True).pack, self.label(card, info.subtitle, 10, LIGHT, DARK, wraplength=190,
    # justify='left').pack, self.button, button.pack, self._arrange_cards, max, self.canvas.winfo_width,
    # quick.pack, self.label(quick, 'Control sin ventana', 13, INK, PANEL, True).pack, self.label(quick, 'Ctrl
    # + Alt + V muestra u oculta la app. Ctrl + Alt + N recorre los m…, self.label(quick, 'Con cámara activa:
    # pinza pulgar/meñique con ambas manos para mostrar…, self.tools_panel.pack, self.label(self.lsc_panel,
    # 'Composición de texto LSC', 13, INK, PANEL, True).pack, self.prediction.pack, tk.Entry, entry.pack,
    # self.label(self.lsc_panel, 'Confirma cada letra manualmente; el número es binario de ci…, enumerate,
    # row.pack, self.button(row, item, fn[item], padx=7, pady=5).pack, self.label(self.cad_panel, 'Visor STL
    # local', 13, INK, PANEL, True).pack, self.label(self.cad_panel, 'Abre una malla y gira con la pinza
    # índice/pulgar de la mano…, self.button(self.cad_panel, 'Abrir STL', self.open_stl).pack,
    # self.mode_help.pack, self._refresh_tools.
    # Al terminar normalmente devuelve None.
    def _modes_page(self):
        # Empaqueta los campos con el formato binario indicado mediante «self.label(self.content, 'Elige cómo
        # quieres interactuar', 13, INK, PURPLE, True).pack» con «anchor='w'».
        self.label(self.content, "Elige cómo quieres interactuar", 13, INK, PURPLE, True).pack(anchor="w")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(self.content, 'Un único
        # modo seleccionado a la vez.', 10).pack» con «anchor='w', pady=(3, 12)».
        self.label(self.content, "Un único modo seleccionado a la vez.", 10).pack(anchor="w", pady=(3, 12))
        # Llama a «tk.Frame» con «self.content, bg=PURPLE». Asigna el resultado a «self.mode_grid».
        self.mode_grid = tk.Frame(self.content, bg=PURPLE)
        # Empaqueta los campos con el formato binario indicado mediante «self.mode_grid.pack» con «fill='x'».
        self.mode_grid.pack(fill="x")
        # Recorre «MODES.items()» y asigna cada elemento a «(mode, info)».
        for mode, info in MODES.items():
            # Llama a «tk.Frame» con «self.mode_grid, bg=SHADOW». Asigna el resultado a «shadow».
            shadow = tk.Frame(self.mode_grid, bg=SHADOW)
            # Llama a «tk.Frame» con «shadow, bg=DARK, padx=12, pady=12, highlightthickness=2,
            # highlightbackground=DARK». Asigna el resultado a «card».
            card = tk.Frame(shadow, bg=DARK, padx=12, pady=12, highlightthickness=2,
                            # Pasa el argumento highlightbackground = «DARK» a «tk.Frame».
                            highlightbackground=DARK)
            # Empaqueta los campos con el formato binario indicado mediante «card.pack» con «fill='both',
            # expand=True, padx=(0, 3), pady=(0, 3)».
            card.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))
            # Asigna a «self.card_shells[mode]» la referencia actual de «shadow».
            self.card_shells[mode] = shadow
            # Llama a «tk.Frame» con «card, bg=DARK». Asigna el resultado a «top».
            top = tk.Frame(card, bg=DARK)
            # Empaqueta los campos con el formato binario indicado mediante «top.pack» con «fill='x'».
            top.pack(fill="x")
            # Empaqueta los campos con el formato binario indicado mediante «tk.Label(top,
            # image=self.icons['yellow', info.icon], bg=DARK).pack» con «side='left'».
            tk.Label(top, image=self.icons["yellow", info.icon], bg=DARK).pack(side="left")
            # Llama a «self.label» con «parent ← top, text ← 'ALT+CTRL+' + info.key, size ← 8, fg ← MUTED, bg
            # ← DARK, bold ← True». Asigna el resultado a «key».
            key = self.label(top, "ALT+CTRL+" + info.key, 8, MUTED, DARK, True)
            # Empaqueta los campos con el formato binario indicado mediante «key.pack» con «side='right'».
            key.pack(side="right")
            # Empaqueta los campos con el formato binario indicado mediante «self.label(card, info.title, 15,
            # YELLOW, DARK, True).pack» con «anchor='w', pady=(10, 3)».
            self.label(card, info.title, 15, YELLOW, DARK, True).pack(anchor="w", pady=(10, 3))
            # Empaqueta los campos con el formato binario indicado mediante «self.label(card, info.subtitle,
            # 10, LIGHT, DARK, wraplength=190, justify='left').pack» con «anchor='w'».
            self.label(card, info.subtitle, 10, LIGHT, DARK, wraplength=190, justify="left").pack(anchor="w")
            # Llama a «self.button» con «parent ← card, text ← 'Seleccionar', command ← lambda m=mode:
            # self.select_mode(m), pady=7». Asigna el resultado a «button».
            button = self.button(card, "Seleccionar", lambda m=mode: self.select_mode(m), pady=7)
            # Empaqueta los campos con el formato binario indicado mediante «button.pack» con «fill='x',
            # pady=(13, 0)».
            button.pack(fill="x", pady=(13, 0))
            # Usa «(card, button)». Asigna el resultado a «self.cards[mode]».
            self.cards[mode] = (card, button)
        # Llama a «self._arrange_cards» con «width ← max(self.canvas.winfo_width(), 700)».
        self._arrange_cards(max(self.canvas.winfo_width(), 700))
        # Llama a «tk.Frame» con «self.content, bg=PANEL, padx=14, pady=12». Asigna el resultado a «quick».
        quick = tk.Frame(self.content, bg=PANEL, padx=14, pady=12)
        # Empaqueta los campos con el formato binario indicado mediante «quick.pack» con «fill='x', pady=(14,
        # 0)».
        quick.pack(fill="x", pady=(14, 0))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(quick, 'Control sin
        # ventana', 13, INK, PANEL, True).pack» con «anchor='w'».
        self.label(quick, "Control sin ventana", 13, INK, PANEL, True).pack(anchor="w")
        # Llama a «self.label(quick, 'Ctrl + Alt + V muestra u oculta la app. Ctrl +…» con «anchor='w',
        # pady=(5, 2)».
        self.label(quick, "Ctrl + Alt + V muestra u oculta la app. Ctrl + Alt + N recorre los modos.",
                   # Pasa el argumento justify = «'left'» a «self.label».
                   10, INK, PANEL, wraplength=540, justify="left").pack(anchor="w", pady=(5, 2))
        # Llama a «self.label(quick, 'Con cámara activa: pinza pulgar/meñique con am…» con «anchor='w'».
        self.label(quick, "Con cámara activa: pinza pulgar/meñique con ambas manos para mostrar/ocultar; pulgar/índice con ambas manos para cambiar de modo.",
                   # Pasa el argumento justify = «'left'» a «self.label».
                   10, INK, PANEL, wraplength=540, justify="left").pack(anchor="w")

        # Llama a «tk.Frame» con «self.content, bg=PANEL, padx=14, pady=12». Asigna el resultado a
        # «self.tools_panel».
        self.tools_panel = tk.Frame(self.content,bg=PANEL,padx=14,pady=12)
        # Empaqueta los campos con el formato binario indicado mediante «self.tools_panel.pack» con «fill='x',
        # pady=(12, 0), before=quick».
        self.tools_panel.pack(fill="x",pady=(12,0),before=quick)
        # Llama a «tk.Frame» con «self.tools_panel, bg=PANEL». Asigna el resultado a «self.lsc_panel».
        self.lsc_panel = tk.Frame(self.tools_panel,bg=PANEL)
        # Empaqueta los campos con el formato binario indicado mediante «self.label(self.lsc_panel,
        # 'Composición de texto LSC', 13, INK, PANEL, True).pack» con «anchor='w'».
        self.label(self.lsc_panel,"Composición de texto LSC",13,INK,PANEL,True).pack(anchor="w")
        # Llama a «self.label» con «parent ← self.lsc_panel, text ← 'Esperando cámara', size ← 11, fg ← INK,
        # bg ← PANEL, bold ← True, wraplength=480». Asigna el resultado a «self.prediction».
        self.prediction = self.label(self.lsc_panel,"Esperando cámara",11,INK,PANEL,True,wraplength=480)
        # Empaqueta los campos con el formato binario indicado mediante «self.prediction.pack» con
        # «anchor='w', pady=5».
        self.prediction.pack(anchor="w",pady=5)
        # Llama a «tk.Entry» con «self.lsc_panel, textvariable=self.composition, font=(FONT, 12), bg=LIGHT,
        # fg=INK». Asigna el resultado a «entry».
        entry=tk.Entry(self.lsc_panel,textvariable=self.composition,font=(FONT,12),bg=LIGHT,fg=INK)
        # Empaqueta los campos con el formato binario indicado mediante «entry.pack» con «fill='x', ipady=5,
        # pady=(0, 6)».
        entry.pack(fill="x",ipady=5,pady=(0,6))
        # Llama a «self.label(self.lsc_panel, 'Confirma cada letra manualmente; el n…» con «anchor='w'».
        self.label(self.lsc_panel,"Confirma cada letra manualmente; el número es binario de cinco dedos, no LSC.",10,INK,PANEL,wraplength=480).pack(anchor="w")
        # Recorre «enumerate((('Añadir letra', 'Añadir estática', 'Añadir número'), ('Espacio', 'Borrar', …» y
        # asigna cada elemento a «(i, items)».
        for i,items in enumerate((("Añadir letra","Añadir estática","Añadir número"),("Espacio","Borrar","Copiar","Leer"))):
            # Llama a «tk.Frame» con «self.lsc_panel, bg=PANEL». Asigna el resultado a «row».
            row=tk.Frame(self.lsc_panel,bg=PANEL)
            # Empaqueta los campos con el formato binario indicado mediante «row.pack» con «fill='x', pady=(5,
            # 0)».
            row.pack(fill="x",pady=(5,0))
            # Agrupa 7 entradas en un diccionario. Asigna el resultado a «fn». Llamadas de esta línea →
            # self.append_prediction(key ← 'letter'), self.append_prediction(key ← 'static').
            fn={"Añadir letra":lambda:self.append_prediction("letter"),"Añadir estática":lambda:self.append_prediction("static"),
                # Guarda en la clave «'Espacio'» el valor «lambda: self.composition.set(self.composition.get()
                # + ' ')». Llamadas de esta línea → self.append_prediction(key ← 'number').
                "Añadir número":lambda:self.append_prediction("number"),"Espacio":lambda:self.composition.set(self.composition.get()+" "),
                # Guarda en la clave «'Leer'» el valor «self.speak_composition». Llamadas de esta línea →
                # self.composition.set(self.composition.get()[:-1]), self.composition.get().
                "Borrar":lambda:self.composition.set(self.composition.get()[:-1]),"Copiar":self.copy_composition,"Leer":self.speak_composition}
            # Recorre «items» y asigna cada elemento a «item». Empaqueta los campos con el formato binario
            # indicado mediante «self.button(row, item, fn[item], padx=7, pady=5).pack» con «side='left',
            # padx=(0, 4)».
            for item in items:self.button(row,item,fn[item],padx=7,pady=5).pack(side="left",padx=(0,4))
        # Llama a «tk.Frame» con «self.tools_panel, bg=PANEL». Asigna el resultado a «self.cad_panel».
        self.cad_panel=tk.Frame(self.tools_panel,bg=PANEL)
        # Empaqueta los campos con el formato binario indicado mediante «self.label(self.cad_panel, 'Visor STL
        # local', 13, INK, PANEL, True).pack» con «anchor='w'».
        self.label(self.cad_panel,"Visor STL local",13,INK,PANEL,True).pack(anchor="w")
        # Llama a «self.label(self.cad_panel, 'Abre una malla y gira con la pinza ín…» con «anchor='w',
        # pady=4».
        self.label(self.cad_panel,"Abre una malla y gira con la pinza índice/pulgar de la mano izquierda.",10,INK,PANEL,wraplength=480).pack(anchor="w",pady=4)
        # Empaqueta los campos con el formato binario indicado mediante «self.button(self.cad_panel, 'Abrir
        # STL', self.open_stl).pack» con «anchor='w'».
        self.button(self.cad_panel,"Abrir STL",self.open_stl).pack(anchor="w")
        # Llama a «tk.Frame» con «self.tools_panel, bg=PANEL». Asigna el resultado a «self.help_panel».
        self.help_panel=tk.Frame(self.tools_panel,bg=PANEL)
        # Llama a «self.label» con «parent ← self.help_panel, text ← '', size ← 10, fg ← INK, bg ← PANEL,
        # wraplength=490, justify='left'». Asigna el resultado a «self.mode_help».
        self.mode_help=self.label(self.help_panel,"",10,INK,PANEL,wraplength=490,justify="left")
        # Empaqueta los campos con el formato binario indicado mediante «self.mode_help.pack» con
        # «anchor='w'».
        self.mode_help.pack(anchor="w")
        # Llama a «self._refresh_tools» sin pasar argumentos.
        self._refresh_tools()

    # VisualControl._refresh_tools — Ajusta las herramientas al modo activo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → panel.pack_forget, self.lsc_panel.pack,
    # self.cad_panel.pack, self.help_panel.pack, self.mode_help.configure.
    # Retornos explícitos → None.
    def _refresh_tools(self):
        # Entra en esta rama si se cumple «self.page != 'Modos'». Termina la función en este punto y devuelve
        # None.
        if self.page!="Modos":return
        # Recorre «(self.lsc_panel, self.cad_panel, self.help_panel)» y asigna cada elemento a «panel». Llama
        # a «panel.pack_forget» sin pasar argumentos.
        for panel in (self.lsc_panel,self.cad_panel,self.help_panel):panel.pack_forget()
        # Asigna a «mode» la referencia actual de «self.controller.mode».
        mode=self.controller.mode
        # Entra en esta rama si se cumple «mode in (Mode.LSC, Mode.KEYBOARD)». Empaqueta los campos con el
        # formato binario indicado mediante «self.lsc_panel.pack» con «fill='x'».
        if mode in (Mode.LSC,Mode.KEYBOARD):self.lsc_panel.pack(fill="x")
        # Si las ramas anteriores fallaron, comprueba «mode == Mode.CAD». Empaqueta los campos con el formato
        # binario indicado mediante «self.cad_panel.pack» con «fill='x'».
        elif mode==Mode.CAD:self.cad_panel.pack(fill="x")
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Empaqueta los campos con el formato binario indicado mediante «self.help_panel.pack» con
            # «fill='x'».
            self.help_panel.pack(fill="x")
            # Llama a «self.mode_help.configure» con «text={Mode.MOUSE: 'Mano izquierda: índice para m…».
            self.mode_help.configure(text={
                # Guarda en la clave «Mode.MOUSE» el valor «'Mano izquierda: índice para mover; pinza
                # pulgar/medio para clic …».
                Mode.MOUSE:"Mano izquierda: índice para mover; pinza pulgar/medio para clic izquierdo, pulgar/anular para clic derecho, pulgar/índice para desplazar.",
                # Guarda en la clave «Mode.MULTIMEDIA» el valor «'Mano izquierda: pinza pulgar/índice sube
                # volumen, pulgar/medio b…».
                Mode.MULTIMEDIA:"Mano izquierda: pinza pulgar/índice sube volumen, pulgar/medio baja, pulgar/anular reproduce o pausa. Suelta la pinza entre acciones.",
                # Guarda en la clave «Mode.PAUSED» el valor «'Reposo: la cámara continúa reconociendo comandos
                # bimanuales, sin…».
                Mode.PAUSED:"Reposo: la cámara continúa reconociendo comandos bimanuales, sin mover el cursor ni cambiar volumen."}[mode])

    # VisualControl.append_prediction — Añade la predicción al texto compuesto.
    # Parámetro key → identificador de la tecla o del campo.
    # Llamadas directas según la ruta que se tome → self.runtime.snapshot, snapshot.get, self.composition.set,
    # self.composition.get, str(value).upper, str, self.hint.configure.
    # Retornos explícitos → None.
    def append_prediction(self,key):
        # Entra en esta rama si se cumple «self.controller.mode not in (Mode.LSC, Mode.KEYBOARD)». Termina la
        # función en este punto y devuelve None.
        if self.controller.mode not in (Mode.LSC,Mode.KEYBOARD):return
        # Llama a «self.runtime.snapshot» sin pasar argumentos. Asigna el resultado a «snapshot».
        snapshot=self.runtime.snapshot()
        # Llama a «snapshot.get» con «key». Asigna el resultado a «value».
        value=snapshot.get(key)
        # Entra en esta rama si se cumple «snapshot['camera'] == 'on' and value is not None and
        # snapshot['hands']».
        if snapshot["camera"]=="on" and value is not None and snapshot["hands"]:
            # Llama a «self.composition.set» con «self.composition.get() + str(value).upper()».
            self.composition.set(self.composition.get()+str(value).upper())
        # Llama a «self.hint.configure» con «text='Todavía no hay una predicción disponible.'».
        else:self.hint.configure(text="Todavía no hay una predicción disponible.")

    # VisualControl.copy_composition — Envía la composición al portapapeles.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.root.clipboard_clear, self.root.clipboard_append,
    # self.composition.get, self.hint.configure.
    # Al terminar normalmente devuelve None.
    def copy_composition(self):
        # Llama a «self.root.clipboard_clear» sin pasar argumentos.
        self.root.clipboard_clear()
        # Llama a «self.root.clipboard_append» con «self.composition.get()».
        self.root.clipboard_append(self.composition.get())
        # Llama a «self.hint.configure» con «text='Texto copiado al portapapeles.'».
        self.hint.configure(text="Texto copiado al portapapeles.")

    # VisualControl.speak_composition — Solicita la lectura de la composición completa.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.speaking.
    # Llamadas directas según la ruta que se tome → self.composition.get().strip, self.composition.get,
    # self.hint.configure, threading.Thread(target=speak, daemon=True).start, threading.Thread.
    # Retornos explícitos → None.
    def speak_composition(self):
        # Llama a «self.composition.get().strip» sin pasar argumentos. Asigna el resultado a «text».
        text=self.composition.get().strip()
        # Entra en esta rama si se cumple «not text or self.speaking». Termina la función en este punto y
        # devuelve None.
        if not text or self.speaking:return
        # Entra en esta rama si se cumple «sys.platform != 'win32'».
        if sys.platform!="win32":
            # Llama a «self.hint.configure» con «text='La lectura por voz requiere Windows.'». Termina la
            # función en este punto y devuelve None.
            self.hint.configure(text="La lectura por voz requiere Windows.");return
        # Asigna «True» a «self.speaking».
        self.speaking=True
        # VisualControl.speak_composition.speak — Entrega el texto al servicio de voz.
        # Sin argumentos explícitos.
        # Llamadas directas según la ruta que se tome → subprocess.run, self.events.put.
        # Al terminar normalmente devuelve None.
        def speak():
            # Asigna «"[Console]::InputEncoding=[Text.Encoding]::UTF8; Add-Type -AssemblyName System.Speech;
            # …» a «script».
            script=("[Console]::InputEncoding=[Text.Encoding]::UTF8; "
                    # Completa la expresión con «"Add-Type -AssemblyName System.Speech; $s=New-Object
                    # System.Speec…».
                    "Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                    # Continúa la expresión de VisualControl.speak_composition.speak con «"try {
                    # $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender…».
                    "try { $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::NotSet, "
                    # Continúa la expresión de VisualControl.speak_composition.speak con
                    # «"[System.Speech.Synthesis.VoiceAge]::NotSet,0,[Globalization.Cult…».
                    "[System.Speech.Synthesis.VoiceAge]::NotSet,0,[Globalization.CultureInfo]::GetCultureInfo('es-CO')) } catch {}; "
                    # Continúa la expresión de VisualControl.speak_composition.speak con
                    # «"$s.Speak([Console]::In.ReadToEnd()); $s.Dispose()")».
                    "$s.Speak([Console]::In.ReadToEnd()); $s.Dispose()")
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Llama a «subprocess.run» con «['powershell.exe', '-NoProfile', '-NonInterac…, input=text,
                # encoding='utf-8', timeout=45, check=True, creationflags=134217728».
                subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",script],
                              # Pasa el argumento creationflags = «134217728» a «subprocess.run».
                              input=text,encoding="utf-8",timeout=45,check=True,creationflags=0x08000000)
                # Encola el mensaje para el consumidor mediante «self.events.put» con «('speech_done',
                # 'Lectura finalizada.')».
                self.events.put(("speech_done","Lectura finalizada."))
            # Atiende «(OSError, subprocess.SubprocessError)» en esta rama.
            except (OSError,subprocess.SubprocessError):
                # Encola el mensaje para el consumidor mediante «self.events.put» con «('speech_done', 'No se
                # pudo leer con la voz d…».
                self.events.put(("speech_done","No se pudo leer con la voz de Windows."))
        # Llama a «threading.Thread(target=speak, daemon=True).start» sin pasar argumentos.
        threading.Thread(target=speak,daemon=True).start()

    # VisualControl.open_stl — Carga la malla elegida y la entrega al visor.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.stl.
    # Llamadas directas según la ruta que se tome → filedialog.askopenfilename, STLView,
    # self.stl.window.winfo_exists, self.stl.window.destroy, self.select_mode, messagebox.showerror, str.
    # Retornos explícitos → None.
    def open_stl(self):
        # Llama a «filedialog.askopenfilename» con «parent=self.root, filetypes=[('Malla STL', '*.stl')]».
        # Asigna el resultado a «path».
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("Malla STL","*.stl")])
        # Entra en esta rama si se cumple «not path». Termina la función en este punto y devuelve None.
        if not path:return
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «STLView» con «root ← self.root, path». Asigna el resultado a «view».
            view=STLView(self.root,path)
            # Entra en esta rama si se cumple «self.stl and self.stl.window.winfo_exists()». Llama a
            # «self.stl.window.destroy» sin pasar argumentos.
            if self.stl and self.stl.window.winfo_exists():self.stl.window.destroy()
            # Asigna a «self.stl» la referencia actual de «view».
            self.stl=view
            # Llama a «self.select_mode» con «mode ← Mode.CAD».
            self.select_mode(Mode.CAD)
        # Atiende «(OSError, ValueError)» en esta rama. Llama a «messagebox.showerror» con «'Visor STL',
        # str(exc), parent=self.root».
        except (OSError,ValueError) as exc:messagebox.showerror("Visor STL",str(exc),parent=self.root)

    # VisualControl.toggle_camera — Solicita iniciar o detener la cámara.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.gesture_gate.
    # Llamadas directas según la ruta que se tome → self.runtime.snapshot, self.runtime.stop, GestureGate,
    # self.runtime.start, self._refresh_runtime.
    # Al terminar normalmente devuelve None.
    def toggle_camera(self):
        # Lee de «self.runtime.snapshot()» la selección «'camera'». Asigna el resultado a «state».
        state=self.runtime.snapshot()["camera"]
        # Entra en esta rama si se cumple «state in ('on', 'starting')». Llama a «self.runtime.stop» sin pasar
        # argumentos.
        if state in ("on","starting"):self.runtime.stop()
        # Si las ramas anteriores fallaron, comprueba «state != 'stopping'».
        elif state!="stopping":
            # Llama a «GestureGate» con «hold_ms ← self.settings['hold_ms']». Asigna el resultado a
            # «self.gesture_gate».
            self.gesture_gate=GestureGate(self.settings["hold_ms"])
            # Llama a «self.runtime.start» sin pasar argumentos.
            self.runtime.start()
        # Llama a «self._refresh_runtime» sin pasar argumentos.
        self._refresh_runtime()

    # VisualControl._refresh_runtime — Refleja los datos recientes del motor en los controles.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.runtime.snapshot, self.status_text.configure,
    # self.camera_button.configure, self.prediction.configure, str(status['letter'] or '—').upper, str,
    # str(status['static'] or '—').upper.
    # Al terminar normalmente devuelve None.
    def _refresh_runtime(self):
        # Llama a «self.runtime.snapshot» sin pasar argumentos. Asigna el resultado a «status».
        status=self.runtime.snapshot()
        # Lee de «status» la selección «'camera'». Asigna el resultado a «camera».
        camera=status["camera"]
        # Lee de «status» la selección «'detail'». Asigna el resultado a «detail».
        detail=status["detail"]
        # Entra en esta rama si se cumple «camera == 'on'». Suma o incorpora «f" · {status['hands']} mano(s) ·
        # {status['fps']:.0f} FPS"» y actualiza «detail».
        if camera=="on":detail+=f" · {status['hands']} mano(s) · {status['fps']:.0f} FPS"
        # Llama a «self.status_text.configure» con «text=detail».
        self.status_text.configure(text=detail)
        # Llama a «self.camera_button.configure» con «text={'off': 'Iniciar cámara', 'error': 'Reinten…,
        # state='disabled' if camera == 'stopping' else 'no…».
        self.camera_button.configure(text={"off":"Iniciar cámara","error":"Reintentar cámara",
                # Guarda en la clave «'on'» el valor «'Detener cámara'».
                "starting":"Cancelar","stopping":"Deteniendo…","on":"Detener cámara"}[camera],
                # Pasa el argumento state = «'disabled' if camera == 'stopping' else 'normal'» a
                # «self.camera_button.configure».
                state="disabled" if camera=="stopping" else "normal")
        # Entra en esta rama si se cumple «self.page == 'Modos' and self.controller.mode in (Mode.KEYBOARD,
        # Mode.LSC)».
        if self.page=="Modos" and self.controller.mode in (Mode.KEYBOARD,Mode.LSC):
            # Lee de «status» la selección «'number'». Asigna el resultado a «number».
            number=status["number"]
            # Llama a «self.prediction.configure» con «text=f"Estable: {str(status['letter'] or '—').up…».
            # Llamadas de esta línea → str(status['letter'] or '—').upper(), str(status['static'] or
            # '—').upper().
            self.prediction.configure(text=f"Estable: {str(status['letter'] or '—').upper()} · Estática: {str(status['static'] or '—').upper()} · Número: {number if number is not None else '—'}")

    # VisualControl._arrange_cards — Redistribuye tarjetas según el ancho.
    # Parámetro width → ancho en píxeles.
    # Puede modificar self.card_columns.
    # Llamadas directas según la ruta que se tome → getattr, all, shell.winfo_manager,
    # self.card_shells.values, range, self.mode_grid.columnconfigure, enumerate, shell.grid.
    # Retornos explícitos → None.
    def _arrange_cards(self, width):
        # Elige «3» si se cumple «width >= 780» y en otro caso usa «2 if width >= 520 else 1». Asigna el
        # resultado a «columns».
        columns = 3 if width >= 780 else 2 if width >= 520 else 1
        # Entra en esta rama si se cumple «getattr(self, 'card_columns', None) == columns and
        # all((shell.winfo_manager() for shell…». Llamadas de esta línea → self.card_shells.values().
        if getattr(self, "card_columns", None) == columns and all(shell.winfo_manager() for shell in self.card_shells.values()):
            # Termina la función en este punto y devuelve None.
            return
        # Asigna a «self.card_columns» la referencia actual de «columns».
        self.card_columns = columns
        # Recorre «range(3)» y asigna cada elemento a «c».
        for c in range(3):
            # Llama a «self.mode_grid.columnconfigure» con «c, weight=1 if c < columns else 0, uniform='mode'
            # if c < columns else ''».
            self.mode_grid.columnconfigure(c, weight=1 if c < columns else 0, uniform="mode" if c < columns else "")
        # Recorre «enumerate(self.card_shells.values())» y asigna cada elemento a «(i, shell)».
        for i, shell in enumerate(self.card_shells.values()):
            # Llama a «shell.grid» con «row=i // columns, column=i % columns, sticky='nsew', padx=(0, 8),
            # pady=(0, 8)».
            shell.grid(row=i//columns, column=i%columns, sticky="nsew", padx=(0, 8), pady=(0, 8))

    # VisualControl._section — Crea un bloque de ajustes con su título.
    # Parámetro parent → contenedor de la interfaz.
    # Parámetro title → título que se muestra.
    # Parámetro description → explicación de la sección.
    # Llamadas directas según la ruta que se tome → tk.Frame, self.label(card, title, 15, YELLOW, DARK,
    # True).pack, self.label, self.label(card, description, 10, LIGHT, DARK, wraplength=300,
    # justify='left').pack.
    # Retornos explícitos → card.
    def _section(self, parent, title, description):
        # Llama a «tk.Frame» con «parent, bg=DARK, padx=14, pady=12». Asigna el resultado a «card».
        card = tk.Frame(parent, bg=DARK, padx=14, pady=12)
        # Empaqueta los campos con el formato binario indicado mediante «self.label(card, title, 15, YELLOW,
        # DARK, True).pack» con «anchor='w', pady=(0, 3)».
        self.label(card, title, 15, YELLOW, DARK, True).pack(anchor="w", pady=(0, 3))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(card, description, 10,
        # LIGHT, DARK, wraplength=300, justify='left').pack» con «anchor='w', pady=(0, 7)».
        self.label(card, description, 10, LIGHT, DARK, wraplength=300, justify="left").pack(anchor="w", pady=(0, 7))
        # Entrega «card» al código que llamó a la función.
        return card

    # VisualControl._combobox — Vincula una lista de opciones a la preferencia correspondiente.
    # Parámetro parent → contenedor de la interfaz.
    # Parámetro text → texto que se muestra o procesa.
    # Parámetro key → identificador de la tecla o del campo.
    # Parámetro labels → etiquetas asociadas a los datos.
    # Llamadas directas según la ruta que se tome → self.label(parent, text, 10, LIGHT, DARK, True).pack,
    # self.label, dict, tk.StringVar, next, ttk.Combobox, list, combo.pack.
    # Al terminar normalmente devuelve None.
    def _combobox(self, parent, text, key, labels):
        # Empaqueta los campos con el formato binario indicado mediante «self.label(parent, text, 10, LIGHT,
        # DARK, True).pack» con «anchor='w', pady=(8, 3)».
        self.label(parent, text, 10, LIGHT, DARK, True).pack(anchor="w", pady=(8, 3))
        # Crea un diccionario con «labels». Asigna el resultado a «mapping».
        mapping = dict(labels)
        # Llama a «tk.StringVar» con «value=next((label for label, value in labels if v…». Asigna el resultado
        # a «var».
        var = tk.StringVar(value=next((label for label, value in labels if value == self.settings[key]), labels[0][0]))
        # Llama a «ttk.Combobox» con «parent, textvariable=var, values=list(mapping), state='readonly',
        # style='VC.TCombobox'». Asigna el resultado a «combo».
        combo = ttk.Combobox(parent, textvariable=var, values=list(mapping), state="readonly", style="VC.TCombobox")
        # Empaqueta los campos con el formato binario indicado mediante «combo.pack» con «fill='x'».
        combo.pack(fill="x")
        # Prepara una función que evaluará «mapping[var.get()]» cuando se invoque. Asigna el resultado a
        # «self.setting_readers[key]».
        self.setting_readers[key] = lambda: mapping[var.get()]

    # VisualControl._slider — Asocia una escala al número que modifica.
    # Parámetro parent → contenedor de la interfaz.
    # Parámetro label → etiqueta asociada al elemento.
    # Parámetro key → identificador de la tecla o del campo.
    # Parámetro lo → límite inferior.
    # Parámetro hi → límite superior.
    # Parámetro resolution por defecto 0.05 → incremento mínimo del control.
    # Parámetro unit por defecto '' → se acepta para mantener la firma de la llamada.
    # Llamadas directas según la ruta que se tome → tk.Frame, row.pack, self.label(row, label, 10, LIGHT,
    # DARK, True).pack, self.label, tk.DoubleVar, value_label.pack, var.trace_add, refresh, tk.Scale,
    # scale.pack.
    # Al terminar normalmente devuelve None.
    def _slider(self, parent, label, key, lo, hi, resolution=.05, unit=""):
        # Llama a «tk.Frame» con «parent, bg=DARK». Asigna el resultado a «row».
        row = tk.Frame(parent, bg=DARK)
        # Empaqueta los campos con el formato binario indicado mediante «row.pack» con «fill='x', pady=(9,
        # 0)».
        row.pack(fill="x", pady=(9, 0))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(row, label, 10, LIGHT,
        # DARK, True).pack» con «side='left'».
        self.label(row, label, 10, LIGHT, DARK, True).pack(side="left")
        # Llama a «tk.DoubleVar» con «value=self.settings[key]». Asigna el resultado a «var».
        var = tk.DoubleVar(value=self.settings[key])
        # Llama a «self.label» con «parent ← row, text ← '', size ← 10, fg ← YELLOW, bg ← DARK, bold ← True».
        # Asigna el resultado a «value_label».
        value_label = self.label(row, "", 10, YELLOW, DARK, True)
        # Empaqueta los campos con el formato binario indicado mediante «value_label.pack» con «side='right'».
        value_label.pack(side="right")
        # VisualControl._slider.refresh — Refleja el valor del deslizador en pantalla.
        # Parámetro _ → se acepta para mantener la firma de la llamada.
        # Llamadas directas según la ruta que se tome → var.get, value_label.configure.
        # Al terminar normalmente devuelve None.
        def refresh(*_):
            # Llama a «var.get» sin pasar argumentos. Asigna el resultado a «v».
            v = var.get()
            # Llama a «value_label.configure» con «text=f'{v:.0f}{unit}' if resolution >= 1 else f'…».
            value_label.configure(text=f"{v:.0f}{unit}" if resolution >= 1 else f"{v:.2f}{unit}")
        # Llama a «var.trace_add» con «'write', refresh».
        var.trace_add("write", refresh)
        # Llama a «refresh» sin pasar argumentos.
        refresh()
        # Llama a «tk.Scale» con «parent, from_=lo, to=hi, resolution=resolution, variable=var,
        # orient='horizontal', showvalue=False, bg=DARK, fg=LIGHT, troughcolor=MENU, activebackground=YELLOW,
        # highlightthickness=0, bd=0, s…». Asigna el resultado a «scale».
        scale = tk.Scale(parent, from_=lo, to=hi, resolution=resolution, variable=var,
                         # Pasa el argumento fg = «LIGHT» a «tk.Scale».
                         orient="horizontal", showvalue=False, bg=DARK, fg=LIGHT,
                         # Pasa el argumento highlightthickness = «0» a «tk.Scale».
                         troughcolor=MENU, activebackground=YELLOW, highlightthickness=0,
                         # Pasa el argumento takefocus = «True» a «tk.Scale».
                         bd=0, sliderrelief="flat", sliderlength=20, takefocus=True)
        # Empaqueta los campos con el formato binario indicado mediante «scale.pack» con «fill='x'».
        scale.pack(fill="x")
        # Asigna a «self.setting_readers[key]» la referencia actual de «var.get».
        self.setting_readers[key] = var.get

    # VisualControl._check — Vincula una casilla a una preferencia booleana.
    # Parámetro parent → contenedor de la interfaz.
    # Parámetro text → texto que se muestra o procesa.
    # Parámetro key → identificador de la tecla o del campo.
    # Llamadas directas según la ruta que se tome → tk.BooleanVar, tk.Checkbutton(parent, text=text,
    # variable=var, bg=DARK, fg=LIGHT, activebackground=DAR…, tk.Checkbutton.
    # Al terminar normalmente devuelve None.
    def _check(self, parent, text, key):
        # Llama a «tk.BooleanVar» con «value=self.settings[key]». Asigna el resultado a «var».
        var = tk.BooleanVar(value=self.settings[key])
        # Llama a «tk.Checkbutton(parent, text=text, variable=var, bg=DARK, fg=LIGHT…» con «fill='x', pady=4».
        tk.Checkbutton(parent, text=text, variable=var, bg=DARK, fg=LIGHT,
                       # Pasa el argumento selectcolor = «MENU» a «tk.Checkbutton».
                       activebackground=DARK, activeforeground=YELLOW, selectcolor=MENU,
                       # Pasa el argumento justify = «'left'» a «tk.Checkbutton».
                       font=(FONT, 10), anchor="w", wraplength=280, justify="left",
                       # Pasa el argumento takefocus = «True» a «tk.Checkbutton».
                       highlightthickness=0, takefocus=True).pack(fill="x", pady=4)
        # Asigna a «self.setting_readers[key]» la referencia actual de «var.get».
        self.setting_readers[key] = var.get

    # VisualControl._settings_page — Construye la pantalla de preferencias.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.setting_readers, self.settings_grid, self.setting_cards.
    # Llamadas directas según la ruta que se tome → self.label(self.content, 'Personaliza tu experiencia', 13,
    # INK, PURPLE, True).pack, self.label, self.label(self.content, 'Se guardan en este equipo y se aplican al
    # motor al guardar.',…, tk.Frame, self.settings_grid.pack, self._section, self._combobox, self._slider,
    # self._check, self._arrange_settings, max, self.canvas.winfo_width, actions.pack, self.button(actions,
    # 'Guardar cambios', self.save_preferences, primary=True).pack, self.button, self.button(actions,
    # 'Restablecer ajustes', self.reset_preferences).pack.
    # Al terminar normalmente devuelve None.
    def _settings_page(self):
        # Empaqueta los campos con el formato binario indicado mediante «self.label(self.content, 'Personaliza
        # tu experiencia', 13, INK, PURPLE, True).pack» con «anchor='w', pady=(0, 3)».
        self.label(self.content, "Personaliza tu experiencia", 13, INK, PURPLE, True).pack(anchor="w", pady=(0, 3))
        # Llama a «self.label(self.content, 'Se guardan en este equipo y se aplican …» con «anchor='w',
        # pady=(0, 10)».
        self.label(self.content, "Se guardan en este equipo y se aplican al motor al guardar.",
                   # Pasa el argumento justify = «'left'» a «self.label».
                   10, wraplength=560, justify="left").pack(anchor="w", pady=(0, 10))
        # Agrupa 0 entradas en un diccionario. Asigna el resultado a «self.setting_readers».
        self.setting_readers = {}
        # Llama a «tk.Frame» con «self.content, bg=PURPLE». Asigna el resultado a «self.settings_grid».
        self.settings_grid = tk.Frame(self.content, bg=PURPLE)
        # Empaqueta los campos con el formato binario indicado mediante «self.settings_grid.pack» con
        # «fill='x'».
        self.settings_grid.pack(fill="x")
        # Llama a «self._section» con «parent ← self.settings_grid, title ← 'Mouse', description ← 'Ajustes de
        # control del cursor'». Asigna el resultado a «mouse».
        mouse = self._section(self.settings_grid, "Mouse", "Ajustes de control del cursor")
        # Llama a «self._combobox» con «parent ← mouse, text ← 'Entrada', key ← 'mouse_backend', labels ←
        # [('Mouse normal', 'normal'), ('Windows Ink (p…».
        self._combobox(mouse, "Entrada", "mouse_backend", [("Mouse normal", "normal"), ("Windows Ink (previsto)", "ink")])
        # Llama a «self._slider» con «parent ← mouse, label ← 'Sensibilidad', key ← 'mouse_sensitivity', lo ←
        # 0.5, hi ← 2.5».
        self._slider(mouse, "Sensibilidad", "mouse_sensitivity", .5, 2.5)
        # Llama a «self._slider» con «parent ← mouse, label ← 'Fracción del área útil', key ← 'mouse_area', lo
        # ← 0.35, hi ← 0.9».
        self._slider(mouse, "Fracción del área útil", "mouse_area", .35, .9)
        # Llama a «self._slider» con «parent ← mouse, label ← 'Suavizado', key ← 'mouse_smoothing', lo ← 0, hi
        # ← 0.95».
        self._slider(mouse, "Suavizado", "mouse_smoothing", 0, .95)
        # Llama a «self._section» con «parent ← self.settings_grid, title ← 'Gestos y LSC', description ←
        # 'Reduce activaciones involuntarias'». Asigna el resultado a «gestures».
        gestures = self._section(self.settings_grid, "Gestos y LSC", "Reduce activaciones involuntarias")
        # Llama a «self._slider» con «parent ← gestures, label ← 'Confianza LSC (previsto)', key ←
        # 'lsc_confidence', lo ← 0.5, hi ← 0.99, resolution ← 0.01».
        self._slider(gestures, "Confianza LSC (previsto)", "lsc_confidence", .5, .99, .01)
        # Llama a «self._slider» con «parent ← gestures, label ← 'Confirmación', key ← 'hold_ms', lo ← 150, hi
        # ← 1200, resolution ← 50, unit ← ' ms'».
        self._slider(gestures, "Confirmación", "hold_ms", 150, 1200, 50, " ms")
        # Llama a «self._section» con «parent ← self.settings_grid, title ← 'Multimedia y 3D', description ←
        # 'Incrementos por acción discreta'». Asigna el resultado a «media».
        media = self._section(self.settings_grid, "Multimedia y 3D", "Incrementos por acción discreta")
        # Llama a «self._slider» con «parent ← media, label ← 'Volumen', key ← 'volume_step', lo ← 1, hi ← 20,
        # resolution ← 1, unit ← '%'».
        self._slider(media, "Volumen", "volume_step", 1, 20, 1, "%")
        # Llama a «self._slider» con «parent ← media, label ← 'Sensibilidad CAD', key ← 'cad_step', lo ← 1, hi
        # ← 20, resolution ← 1, unit ← '°'».
        self._slider(media, "Sensibilidad CAD", "cad_step", 1, 20, 1, "°")
        # Llama a «self._section» con «parent ← self.settings_grid, title ← 'Sistema', description ← 'Avisos y
        # gestión de la ventana'». Asigna el resultado a «system».
        system = self._section(self.settings_grid, "Sistema", "Avisos y gestión de la ventana")
        # Llama a «self._combobox» con «parent ← system, text ← 'Aviso al cambiar de modo', key ← 'feedback',
        # labels ← [('Tono diferente por modo', 'tone'), ('Voz d…».
        self._combobox(system, "Aviso al cambiar de modo", "feedback", [
            # Continúa la expresión de VisualControl._settings_page con «("Tono diferente por modo", "tone"),
            # ("Voz del sistema (Windows)"…».
            ("Tono diferente por modo", "tone"), ("Voz del sistema (Windows)", "voice"), ("Silencio", "silent")])
        # Llama a «self._check» con «parent ← system, text ← 'Ocultar al cerrar la ventana', key ←
        # 'close_hides'».
        self._check(system, "Ocultar al cerrar la ventana", "close_hides")
        # Llama a «self._check» con «parent ← system, text ← 'Sugerir modo según app (previsto)', key ←
        # 'context_suggestions'».
        self._check(system, "Sugerir modo según app (previsto)", "context_suggestions")
        # Usa «(mouse, gestures, media, system)». Asigna el resultado a «self.setting_cards».
        self.setting_cards = (mouse, gestures, media, system)
        # Llama a «self._arrange_settings» con «width ← max(self.canvas.winfo_width(), 680)».
        self._arrange_settings(max(self.canvas.winfo_width(), 680))
        # Llama a «tk.Frame» con «self.content, bg=PURPLE». Asigna el resultado a «actions».
        actions = tk.Frame(self.content, bg=PURPLE)
        # Empaqueta los campos con el formato binario indicado mediante «actions.pack» con «fill='x',
        # pady=(10, 0)».
        actions.pack(fill="x", pady=(10, 0))
        # Empaqueta los campos con el formato binario indicado mediante «self.button(actions, 'Guardar
        # cambios', self.save_preferences, primary=True).pack» con «side='left', padx=(0, 8)».
        self.button(actions, "Guardar cambios", self.save_preferences, primary=True).pack(side="left", padx=(0, 8))
        # Empaqueta los campos con el formato binario indicado mediante «self.button(actions, 'Restablecer
        # ajustes', self.reset_preferences).pack» con «side='left'».
        self.button(actions, "Restablecer ajustes", self.reset_preferences).pack(side="left")

    # VisualControl._arrange_settings — Adapta las secciones de configuración al espacio.
    # Parámetro width → ancho en píxeles.
    # Llamadas directas según la ruta que se tome → range, self.settings_grid.columnconfigure, enumerate,
    # card.grid.
    # Al terminar normalmente devuelve None.
    def _arrange_settings(self, width):
        # Elige «2» si se cumple «width >= 610» y en otro caso usa «1». Asigna el resultado a «columns».
        columns = 2 if width >= 610 else 1
        # Recorre «range(2)» y asigna cada elemento a «c».
        for c in range(2):
            # Llama a «self.settings_grid.columnconfigure» con «c, weight=1 if c < columns else 0,
            # uniform='settings' if c < columns else ''».
            self.settings_grid.columnconfigure(c, weight=1 if c < columns else 0,
                                               # Pasa el argumento uniform = «'settings' if c < columns else ''» a
                                               # «self.settings_grid.columnconfigure».
                                               uniform="settings" if c < columns else "")
        # Recorre «enumerate(self.setting_cards)» y asigna cada elemento a «(i, card)».
        for i, card in enumerate(self.setting_cards):
            # Llama a «card.grid» con «row=i // columns, column=i % columns, sticky='nsew', padx=(0, 8),
            # pady=(0, 8)».
            card.grid(row=i//columns, column=i%columns, sticky="nsew", padx=(0, 8), pady=(0, 8))

    # VisualControl.save_preferences — Valida y guarda los valores actuales.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.settings, self.gesture_gate.
    # Llamadas directas según la ruta que se tome → save_settings, reader, self.setting_readers.items,
    # GestureGate, self.runtime.configure, messagebox.showerror, str, self.hint.configure.
    # Retornos explícitos → None.
    def save_preferences(self):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «save_settings» con «settings ← {k: reader() for k, reader in self.setting_re…». Asigna
            # el resultado a «self.settings». Llamadas de esta línea → self.setting_readers.items().
            self.settings = save_settings({k: reader() for k, reader in self.setting_readers.items()})
            # Llama a «GestureGate» con «hold_ms ← self.settings['hold_ms']». Asigna el resultado a
            # «self.gesture_gate».
            self.gesture_gate = GestureGate(self.settings["hold_ms"])
            # Llama a «self.runtime.configure» con «self.controller.mode.value, self.settings».
            self.runtime.configure(self.controller.mode.value,self.settings)
        # Atiende «(OSError, ValueError, tk.TclError)» en esta rama.
        except (OSError, ValueError, tk.TclError) as exc:
            # Llama a «messagebox.showerror» con «'Configuración', str(exc), parent=self.root».
            messagebox.showerror("Configuración", str(exc), parent=self.root)
            # Termina la función en este punto y devuelve None.
            return
        # Llama a «self.hint.configure» con «text='Configuración guardada en este equipo.'».
        self.hint.configure(text="Configuración guardada en este equipo.")

    # VisualControl.reset_preferences — Recupera los ajustes iniciales.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.settings, self.gesture_gate, self.page.
    # Llamadas directas según la ruta que se tome → messagebox.askyesno, save_settings, GestureGate,
    # self.runtime.configure, messagebox.showerror, str, self.show_page, self.hint.configure.
    # Retornos explícitos → None.
    def reset_preferences(self):
        # Entra en esta rama si se cumple «not messagebox.askyesno('Restablecer', '¿Volver a la configuración
        # de fábrica?', parent…».
        if not messagebox.askyesno("Restablecer", "¿Volver a la configuración de fábrica?", parent=self.root):
            # Termina la función en este punto y devuelve None.
            return
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «save_settings» con «settings ← DEFAULTS». Asigna el resultado a «self.settings».
            self.settings = save_settings(DEFAULTS)
            # Llama a «GestureGate» con «hold_ms ← self.settings['hold_ms']». Asigna el resultado a
            # «self.gesture_gate».
            self.gesture_gate = GestureGate(self.settings['hold_ms'])
            # Llama a «self.runtime.configure» con «self.controller.mode.value, self.settings».
            self.runtime.configure(self.controller.mode.value,self.settings)
        # Atiende «OSError» en esta rama.
        except OSError as exc:
            # Llama a «messagebox.showerror» con «'Configuración', str(exc), parent=self.root».
            messagebox.showerror("Configuración", str(exc), parent=self.root)
            # Termina la función en este punto y devuelve None.
            return
        # Asigna «''» a «self.page».
        self.page = ""
        # Llama a «self.show_page» con «name ← 'Configuración'».
        self.show_page("Configuración")
        # Llama a «self.hint.configure» con «text='Configuración restablecida.'».
        self.hint.configure(text="Configuración restablecida.")

    # VisualControl._reports_page — Construye el formulario de comentarios.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.report_category, self.report_title, self.report_details, self.rating,
    # self.report_files, self.attach_label.
    # Llamadas directas según la ruta que se tome → tk.Frame, form.pack, self.label(form, 'Cuéntanos qué
    # podemos mejorar', 16, YELLOW, DARK, True).pack, self.label, self.label(form, 'Reseñas, correcciones,
    # ideas, datos de entrenamiento y problemas.', 1…, tk.StringVar, self.label(form, 'Categoría', 10, LIGHT,
    # DARK, True).pack, ttk.Combobox(form, values=CATEGORIES, textvariable=self.report_category,
    # state='readonl…, ttk.Combobox, self.label(form, 'Título', 10, LIGHT, DARK, True).pack, tk.Entry,
    # self.report_title.pack, self.label(form, '¿Qué ocurrió o qué propones?', 10, LIGHT, DARK, True).pack,
    # tk.Text, self.report_details.pack, self.label(form, 'Valoración (opcional)', 10, LIGHT, DARK,
    # True).pack, ttk.Combobox(form, values=('Sin valoración', '1', '2', '3', '4', '5'), textvariable=sel…,
    # attachments.pack, self.button(attachments, 'Adjuntar', self.choose_attachments).pack, self.button,
    # self.button(attachments, 'Quitar', self.clear_attachments, pady=8).pack, self.attach_label.pack,
    # self.label(form, 'Los archivos se guardan solamente en tu equipo. No se envían automáti…, actions.pack,
    # self.button(actions, 'Guardar borrador', self.save_report_draft, primary=True).pack,
    # self.button(actions, 'Abrir en GitHub', self.open_issue).pack, self.button(self.content, 'Abrir carpeta
    # de borradores', self.open_outbox, bg=MENU).pack.
    # Al terminar normalmente devuelve None.
    def _reports_page(self):
        # Llama a «tk.Frame» con «self.content, bg=DARK, padx=15, pady=14». Asigna el resultado a «form».
        form = tk.Frame(self.content, bg=DARK, padx=15, pady=14)
        # Empaqueta los campos con el formato binario indicado mediante «form.pack» con «fill='x'».
        form.pack(fill="x")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(form, 'Cuéntanos qué
        # podemos mejorar', 16, YELLOW, DARK, True).pack» con «anchor='w'».
        self.label(form, "Cuéntanos qué podemos mejorar", 16, YELLOW, DARK, True).pack(anchor="w")
        # Llama a «self.label(form, 'Reseñas, correcciones, ideas, datos de entrenam…» con «anchor='w',
        # pady=(3, 9)».
        self.label(form, "Reseñas, correcciones, ideas, datos de entrenamiento y problemas.",
                   # Pasa el argumento justify = «'left'» a «self.label».
                   10, LIGHT, DARK, wraplength=450, justify="left").pack(anchor="w", pady=(3, 9))
        # Llama a «tk.StringVar» con «value=CATEGORIES[0]». Asigna el resultado a «self.report_category».
        self.report_category = tk.StringVar(value=CATEGORIES[0])
        # Empaqueta los campos con el formato binario indicado mediante «self.label(form, 'Categoría', 10,
        # LIGHT, DARK, True).pack» con «anchor='w'».
        self.label(form, "Categoría", 10, LIGHT, DARK, True).pack(anchor="w")
        # Llama a «ttk.Combobox(form, values=CATEGORIES, textvariable=self.report_ca…» con «fill='x', pady=(3,
        # 8)».
        ttk.Combobox(form, values=CATEGORIES, textvariable=self.report_category, state="readonly",
                     # Pasa el argumento style = «'VC.TCombobox'» a «ttk.Combobox».
                     style="VC.TCombobox").pack(fill="x", pady=(3, 8))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(form, 'Título', 10, LIGHT,
        # DARK, True).pack» con «anchor='w'».
        self.label(form, "Título", 10, LIGHT, DARK, True).pack(anchor="w")
        # Llama a «tk.Entry» con «form, font=(FONT, 11), bd=0, bg=LIGHT, fg=INK, insertbackground=INK». Asigna
        # el resultado a «self.report_title».
        self.report_title = tk.Entry(form, font=(FONT, 11), bd=0, bg=LIGHT, fg=INK, insertbackground=INK)
        # Empaqueta los campos con el formato binario indicado mediante «self.report_title.pack» con
        # «fill='x', ipady=6, pady=(3, 8)».
        self.report_title.pack(fill="x", ipady=6, pady=(3, 8))
        # Empaqueta los campos con el formato binario indicado mediante «self.label(form, '¿Qué ocurrió o qué
        # propones?', 10, LIGHT, DARK, True).pack» con «anchor='w'».
        self.label(form, "¿Qué ocurrió o qué propones?", 10, LIGHT, DARK, True).pack(anchor="w")
        # Llama a «tk.Text» con «form, height=5, wrap='word', font=(FONT, 11), bd=0, bg=LIGHT, fg=INK,
        # insertbackground=INK, padx=7, pady=6, undo=True». Asigna el resultado a «self.report_details».
        self.report_details = tk.Text(form, height=5, wrap="word", font=(FONT, 11), bd=0, bg=LIGHT,
                                      # Pasa el argumento undo = «True» a «tk.Text».
                                      fg=INK, insertbackground=INK, padx=7, pady=6, undo=True)
        # Empaqueta los campos con el formato binario indicado mediante «self.report_details.pack» con
        # «fill='x', pady=(3, 8)».
        self.report_details.pack(fill="x", pady=(3, 8))
        # Llama a «tk.StringVar» con «value='Sin valoración'». Asigna el resultado a «self.rating».
        self.rating = tk.StringVar(value="Sin valoración")
        # Empaqueta los campos con el formato binario indicado mediante «self.label(form, 'Valoración
        # (opcional)', 10, LIGHT, DARK, True).pack» con «anchor='w'».
        self.label(form, "Valoración (opcional)", 10, LIGHT, DARK, True).pack(anchor="w")
        # Llama a «ttk.Combobox(form, values=('Sin valoración', '1', '2', '3', '4', …» con «fill='x', pady=(3,
        # 8)».
        ttk.Combobox(form, values=("Sin valoración", "1", "2", "3", "4", "5"),
                     # Pasa el argumento style = «'VC.TCombobox'» a «ttk.Combobox».
                     textvariable=self.rating, state="readonly", style="VC.TCombobox").pack(fill="x", pady=(3, 8))
        # Usa «[]». Asigna el resultado a «self.report_files».
        self.report_files = []
        # Llama a «tk.Frame» con «form, bg=DARK». Asigna el resultado a «attachments».
        attachments = tk.Frame(form, bg=DARK)
        # Empaqueta los campos con el formato binario indicado mediante «attachments.pack» con «fill='x'».
        attachments.pack(fill="x")
        # Empaqueta los campos con el formato binario indicado mediante «self.button(attachments, 'Adjuntar',
        # self.choose_attachments).pack» con «side='left', padx=(0, 6)».
        self.button(attachments, "Adjuntar", self.choose_attachments).pack(side="left", padx=(0, 6))
        # Empaqueta los campos con el formato binario indicado mediante «self.button(attachments, 'Quitar',
        # self.clear_attachments, pady=8).pack» con «side='left'».
        self.button(attachments, "Quitar", self.clear_attachments, pady=8).pack(side="left")
        # Llama a «self.label» con «parent ← form, text ← 'Sin adjuntos', size ← 10, fg ← LIGHT, bg ← DARK,
        # wraplength=460, justify='left'». Asigna el resultado a «self.attach_label».
        self.attach_label = self.label(form, "Sin adjuntos", 10, LIGHT, DARK, wraplength=460, justify="left")
        # Empaqueta los campos con el formato binario indicado mediante «self.attach_label.pack» con
        # «anchor='w', pady=(6, 3)».
        self.attach_label.pack(anchor="w", pady=(6, 3))
        # Llama a «self.label(form, 'Los archivos se guardan solamente en tu equipo.…» con «anchor='w',
        # pady=(4, 10)».
        self.label(form, "Los archivos se guardan solamente en tu equipo. No se envían automáticamente.",
                   # Pasa el argumento justify = «'left'» a «self.label».
                   10, LIGHT, DARK, wraplength=460, justify="left").pack(anchor="w", pady=(4, 10))
        # Llama a «tk.Frame» con «self.content, bg=PURPLE». Asigna el resultado a «actions».
        actions = tk.Frame(self.content, bg=PURPLE)
        # Empaqueta los campos con el formato binario indicado mediante «actions.pack» con «fill='x',
        # pady=(10, 0)».
        actions.pack(fill="x", pady=(10, 0))
        # Empaqueta los campos con el formato binario indicado mediante «self.button(actions, 'Guardar
        # borrador', self.save_report_draft, primary=True).pack» con «side='left', padx=(0, 8)».
        self.button(actions, "Guardar borrador", self.save_report_draft, primary=True).pack(side="left", padx=(0, 8))
        # Empaqueta los campos con el formato binario indicado mediante «self.button(actions, 'Abrir en
        # GitHub', self.open_issue).pack» con «side='left'».
        self.button(actions, "Abrir en GitHub", self.open_issue).pack(side="left")
        # Empaqueta los campos con el formato binario indicado mediante «self.button(self.content, 'Abrir
        # carpeta de borradores', self.open_outbox, bg=MENU).pack» con «anchor='w', pady=(8, 0)».
        self.button(self.content, "Abrir carpeta de borradores", self.open_outbox, bg=MENU).pack(anchor="w", pady=(8, 0))

    # VisualControl.choose_attachments — Recoge rutas de archivos elegidos por el usuario.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.report_files.
    # Llamadas directas según la ruta que se tome → filedialog.askopenfilenames, list, dict.fromkeys,
    # self.attach_label.configure, ' · '.join, Path.
    # Al terminar normalmente devuelve None.
    def choose_attachments(self):
        # Llama a «filedialog.askopenfilenames» con «parent=self.root, title='Selecciona material que tengas
        # permiso de …». Asigna el resultado a «files».
        files = filedialog.askopenfilenames(parent=self.root, title="Selecciona material que tengas permiso de compartir")
        # Entra en esta rama si se cumple «files».
        if files:
            # Lee de «list(dict.fromkeys((*self.report_files, *files)))» la selección «:8». Asigna el
            # resultado a «self.report_files».
            self.report_files = list(dict.fromkeys((*self.report_files, *files)))[:8]
            # Importa Path desde pathlib.
            from pathlib import Path
            # Llama a «self.attach_label.configure» con «text=' · '.join((Path(p).name for p in self.repo…».
            self.attach_label.configure(text=" · ".join(Path(p).name for p in self.report_files))

    # VisualControl.clear_attachments — Vacía la selección de adjuntos.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.report_files.
    # Llamadas directas según la ruta que se tome → self.attach_label.configure.
    # Al terminar normalmente devuelve None.
    def clear_attachments(self):
        # Usa «[]». Asigna el resultado a «self.report_files».
        self.report_files = []
        # Llama a «self.attach_label.configure» con «text='Sin adjuntos'».
        self.attach_label.configure(text="Sin adjuntos")

    # VisualControl._report — Reúne los datos del reporte actual.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.rating.get, build_report, self.report_category.get,
    # self.report_title.get, self.report_details.get, rating.isdecimal, int.
    # Retornos explícitos → build_report(self.report_category.get(), self.report_title.get(),
    # self.report_details.g…
    def _report(self):
        # Llama a «self.rating.get» sin pasar argumentos. Asigna el resultado a «rating».
        rating = self.rating.get()
        # Llama a «build_report» con «category ← self.report_category.get(), title ← self.report_title.get(),
        # details ← self.report_details.get('1.0', 'end-1c'), mode ← self.controller.mode.value, rating ←
        # int(rating) if rating.i…» y devuelve el resultado.
        return build_report(self.report_category.get(), self.report_title.get(),
                            # Pasa «self.controller.mode.value» a «build_report». Llamadas de esta línea →
                            # self.report_details.get('1.0', 'end-1c').
                            self.report_details.get("1.0", "end-1c"), self.controller.mode.value,
                            # Pasa «int(rating) if rating.isdecimal() else None» a «build_report».
                            int(rating) if rating.isdecimal() else None)

    # VisualControl.save_report_draft — Guarda un borrador de forma local.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → save_report, self._report, messagebox.showerror, str,
    # messagebox.showinfo.
    # Retornos explícitos → None.
    def save_report_draft(self):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «save_report» con «report ← self._report(), files ← self.report_files». Asigna el
            # resultado a «folder».
            folder = save_report(self._report(), self.report_files)
        # Atiende «(OSError, ValueError)» en esta rama.
        except (OSError, ValueError) as exc:
            # Llama a «messagebox.showerror» con «'Reporte', str(exc), parent=self.root».
            messagebox.showerror("Reporte", str(exc), parent=self.root)
            # Termina la función en este punto y devuelve None.
            return
        # Llama a «messagebox.showinfo» con «'Borrador guardado', f'Guardado localmente:\n{folder}\n\nTodavía
        # n…, parent=self.root».
        messagebox.showinfo("Borrador guardado", f"Guardado localmente:\n{folder}\n\n"
                            # Pasa el argumento parent = «self.root» a «messagebox.showinfo».
                            "Todavía no se ha enviado.", parent=self.root)

    # VisualControl.open_issue — Prepara el formulario externo de reporte.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self._report, messagebox.showerror, str,
    # messagebox.askyesno, webbrowser.open, issue_url, OSError.
    # Retornos explícitos → None.
    def open_issue(self):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «self._report» sin pasar argumentos. Asigna el resultado a «report».
            report = self._report()
        # Atiende «ValueError» en esta rama.
        except ValueError as exc:
            # Llama a «messagebox.showerror» con «'Reporte', str(exc), parent=self.root».
            messagebox.showerror("Reporte", str(exc), parent=self.root)
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «not messagebox.askyesno('Abrir GitHub', 'Se abrirá un borrador de
        # issue con el título y…».
        if not messagebox.askyesno("Abrir GitHub", "Se abrirá un borrador de issue con el título y el texto. "
                                   # Continúa la expresión de VisualControl.open_issue con «"Podrá ser público
                                   # si lo publicas. No se adjuntarán archivos. "».
                                   "Podrá ser público si lo publicas. No se adjuntarán archivos. "
                                   # Pasa el argumento parent = «self.root» a «messagebox.askyesno».
                                   "Revisa que no haya datos privados. ¿Continuar?", parent=self.root):
            # Termina la función en este punto y devuelve None.
            return
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Entra en esta rama si se cumple «not webbrowser.open(issue_url(report))».
            if not webbrowser.open(issue_url(report)):
                # Interrumpe el flujo y comunica «OSError('No se encontró un navegador predeterminado.')».
                raise OSError("No se encontró un navegador predeterminado.")
        # Atiende «OSError» en esta rama.
        except OSError as exc:
            # Llama a «messagebox.showerror» con «'GitHub', str(exc), parent=self.root».
            messagebox.showerror("GitHub", str(exc), parent=self.root)

    # VisualControl.open_outbox — Abre el directorio de borradores.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → data_dir, folder.mkdir, os.startfile, subprocess.Popen,
    # str, messagebox.showerror.
    # Al terminar normalmente devuelve None.
    def open_outbox(self):
        # Forma la ruta «data_dir() / 'outbox'». Asigna el resultado a «folder».
        folder = data_dir() / "outbox"
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Crea el directorio que recibirá los archivos mediante «folder.mkdir» con «parents=True,
            # exist_ok=True».
            folder.mkdir(parents=True, exist_ok=True)
            # Entra en esta rama si se cumple «sys.platform == 'win32'».
            if sys.platform == "win32":
                # Llama a «os.startfile» con «folder».
                os.startfile(folder)
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Llama a «subprocess.Popen» con «['open' if sys.platform == 'darwin' else 'xdg…».
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(folder)])
        # Atiende «OSError» en esta rama.
        except OSError as exc:
            # Llama a «messagebox.showerror» con «'Borradores', str(exc), parent=self.root».
            messagebox.showerror("Borradores", str(exc), parent=self.root)

    # VisualControl.select_mode — Solicita la transición al modo indicado.
    # Parámetro mode → modo de trabajo.
    # Llamadas directas según la ruta que se tome → self.handle_event.
    # Al terminar normalmente devuelve None.
    def select_mode(self, mode):
        # Llama a «self.handle_event» con «action ← 'mode:' + mode.value».
        self.handle_event("mode:" + mode.value)

    # VisualControl.toggle_pause — Alterna la ejecución con el estado de pausa.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.handle_event.
    # Al terminar normalmente devuelve None.
    def toggle_pause(self):
        # Llama a «self.handle_event» con «action ← 'pause'».
        self.handle_event("pause")

    # VisualControl.post_gesture_command — Pasa un comando del detector a la cola del hilo gráfico.
    # Parámetro command → orden que se va a ejecutar.
    # Parámetro monotonic_time → instante de la orden según el reloj monotónico.
    # Llamadas directas según la ruta que se tome → self.gesture_gate.observe, self.events.put.
    # Al terminar normalmente devuelve None.
    def post_gesture_command(self, command, monotonic_time):
        # Documentación original de VisualControl.post_gesture_command.
        """Recibe un comando reconocido desde el hilo de cámara."""
        # Llama a «self.gesture_gate.observe» con «command, monotonic_time». Asigna el resultado a «action».
        action = self.gesture_gate.observe(command, monotonic_time)
        # Entra en esta rama si se cumple «action».
        if action:
            # Encola el mensaje para el consumidor mediante «self.events.put» con «action».
            self.events.put(action)

    # VisualControl.handle_event — Resuelve el evento y actualiza los controles afectados.
    # Parámetro action → acción solicitada.
    # Puede modificar self.speaking.
    # Llamadas directas según la ruta que se tome → isinstance, self.stl.rotate, self.hint.configure,
    # self.toggle_window, self.controller.dispatch, self.runtime.configure, self.announcer.announce,
    # self.update_status.
    # Retornos explícitos → None.
    def handle_event(self, action):
        # Documentación original de VisualControl.handle_event.
        """Despacha eventos en el hilo de la interfaz."""
        # Entra en esta rama si se cumple «isinstance(action, tuple)».
        if isinstance(action,tuple):
            # Entra en esta rama si se cumple «action[0] == 'cad_rotate' and self.controller.mode == Mode.CAD
            # and (not self.controller…».
            if action[0]=="cad_rotate" and self.controller.mode==Mode.CAD and not self.controller.hidden and self.stl:
                # Llama a «self.stl.rotate» con «*action[1:]».
                self.stl.rotate(*action[1:])
            # Si las ramas anteriores fallaron, comprueba «action[0] == 'speech_done'».
            elif action[0]=="speech_done":
                # Asigna «False» a «self.speaking».
                self.speaking=False
                # Entra en esta rama si se cumple «not self.controller.hidden». Llama a «self.hint.configure»
                # con «text=action[1]».
                if not self.controller.hidden:self.hint.configure(text=action[1])
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «action == 'toggle_window'».
        if action == "toggle_window":
            # Llama a «self.toggle_window» sin pasar argumentos.
            self.toggle_window()
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «self.controller.dispatch(action)».
        if self.controller.dispatch(action):
            # Llama a «self.runtime.configure» con «self.controller.mode.value, self.settings».
            self.runtime.configure(self.controller.mode.value,self.settings)
            # Llama a «self.announcer.announce» con «self.controller.mode, self.settings['feedback']».
            self.announcer.announce(self.controller.mode, self.settings["feedback"])
            # No reconstruir ni refrescar widgets ocultos; solo estado y sonido.
            # Entra en esta rama si se cumple «not self.controller.hidden».
            if not self.controller.hidden:
                # Llama a «self.update_status» sin pasar argumentos.
                self.update_status()

    # VisualControl.update_status — Muestra el estado actual de la sesión.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.status_icon.configure, self.status_title.configure,
    # self._refresh_runtime, self._refresh_tools, self.pause_button.configure, self.cards.items,
    # card.configure, button.configure, self.hide_button.configure, self.hint.configure.
    # Al terminar normalmente devuelve None.
    def update_status(self):
        # Asigna a «mode» la referencia actual de «self.controller.mode».
        mode = self.controller.mode
        # Lee de «MODES» la selección «mode». Asigna el resultado a «info».
        info = MODES[mode]
        # Llama a «self.status_icon.configure» con «image=self.icons['yellow', info.icon]».
        self.status_icon.configure(image=self.icons["yellow", info.icon])
        # Llama a «self.status_title.configure» con «text='Modo seleccionado: ' + info.title».
        self.status_title.configure(text="Modo seleccionado: " + info.title)
        # Llama a «self._refresh_runtime» sin pasar argumentos.
        self._refresh_runtime()
        # Llama a «self._refresh_tools» sin pasar argumentos.
        self._refresh_tools()
        # Llama a «self.pause_button.configure» con «text='Reanudar' if mode == Mode.PAUSED else 'Pau…».
        self.pause_button.configure(text="Reanudar" if mode == Mode.PAUSED else "Pausar")
        # Recorre «self.cards.items()» y asigna cada elemento a «(m, (card, button))».
        for m, (card, button) in self.cards.items():
            # Evalúa la comparación «mode == m». Asigna el resultado a «selected».
            selected = mode == m
            # Llama a «card.configure» con «highlightbackground=YELLOW if selected else DARK».
            card.configure(highlightbackground=YELLOW if selected else DARK)
            # Llama a «button.configure» con «text='Seleccionado' if selected else 'Selecciona…, bg=PURPLE if
            # selected else MENU, fg=INK if selected else YELLOW».
            button.configure(text="Seleccionado" if selected else "Seleccionar",
                             # Pasa el argumento fg = «INK if selected else YELLOW» a «button.configure».
                             bg=PURPLE if selected else MENU, fg=INK if selected else YELLOW)
        # Llama a «self.hide_button.configure» con «text='Ocultar' if self.hotkeys.can_hide else 'Mi…».
        self.hide_button.configure(text="Ocultar" if self.hotkeys.can_hide else "Minimizar")
        # Entra en esta rama si se cumple «self.hotkeys.can_hide».
        if self.hotkeys.can_hide:
            # Llama a «self.hint.configure» con «text='Atajos globales activos · Puedes detener l…».
            self.hint.configure(text="Atajos globales activos · Puedes detener la cámara en cualquier momento.")
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «self.hint.configure» con «text='Modo local · Sin atajo global de recuperac…».
            self.hint.configure(text="Modo local · Sin atajo global de recuperación, se minimiza en lugar de ocultarse.")

    # VisualControl.toggle_window — Cambia entre ventana visible y oculta.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.stl_was_visible.
    # Llamadas directas según la ruta que se tome → self.controller.dispatch, self.root.deiconify,
    # self.root.lift, self.root.focus_force, self.stl.window.winfo_exists, getattr, self.stl.window.deiconify,
    # self.update_status, self.stl.window.withdraw, self.root.withdraw, self.root.iconify.
    # Al terminar normalmente devuelve None.
    def toggle_window(self):
        # Entra en esta rama si se cumple «self.controller.hidden».
        if self.controller.hidden:
            # Llama a «self.controller.dispatch» con «'toggle_window'».
            self.controller.dispatch("toggle_window")
            # Llama a «self.root.deiconify» sin pasar argumentos.
            self.root.deiconify()
            # Llama a «self.root.lift» sin pasar argumentos.
            self.root.lift()
            # Llama a «self.root.focus_force» sin pasar argumentos.
            self.root.focus_force()
            # Entra en esta rama si se cumple «self.stl and self.stl.window.winfo_exists() and getattr(self,
            # 'stl_was_visible', False)». Llama a «self.stl.window.deiconify» sin pasar argumentos.
            if self.stl and self.stl.window.winfo_exists() and getattr(self,"stl_was_visible",False):self.stl.window.deiconify()
            # Llama a «self.update_status» sin pasar argumentos.
            self.update_status()
        # Si las ramas anteriores fallaron, comprueba «self.hotkeys.can_hide».
        elif self.hotkeys.can_hide:
            # Llama a «self.controller.dispatch» con «'toggle_window'».
            self.controller.dispatch("toggle_window")
            # Entra en esta rama si se cumple «self.stl and self.stl.window.winfo_exists()».
            if self.stl and self.stl.window.winfo_exists():
                # Asigna a «self.stl_was_visible» la referencia actual de «self.stl.visible».
                self.stl_was_visible=self.stl.visible
                # Llama a «self.stl.window.withdraw» sin pasar argumentos.
                self.stl.window.withdraw()
            # Llama a «self.root.withdraw» sin pasar argumentos.
            self.root.withdraw()
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «self.root.iconify» sin pasar argumentos.
            self.root.iconify()

    # VisualControl.close_window — Decide cómo responder al cierre solicitado.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.toggle_window, self.quit.
    # Al terminar normalmente devuelve None.
    def close_window(self):
        # Entra en esta rama si se cumple «self.settings['close_hides']».
        if self.settings["close_hides"]:
            # Llama a «self.toggle_window» sin pasar argumentos.
            self.toggle_window()
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Llama a «self.quit» sin pasar argumentos.
            self.quit()

    # VisualControl._poll — Procesa eventos pendientes sin bloquear el bucle de Tk.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self._last_registered.
    # Llamadas directas según la ruta que se tome → range, self.events.get_nowait, self.handle_event, getattr,
    # self.update_status, self._refresh_runtime, self.root.after.
    # Retornos explícitos → None.
    def _poll(self):
        # Entra en esta rama si se cumple «self.closed».
        if self.closed:
            # Termina la función en este punto y devuelve None.
            return
        # Recorre «range(32)» y asigna cada elemento a «_».
        for _ in range(32):
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Extrae un elemento de la cola sin esperar mediante «self.events.get_nowait». Asigna el
                # resultado a «action».
                action = self.events.get_nowait()
            # Atiende «queue.Empty» en esta rama.
            except queue.Empty:
                # Abandona el bucle más cercano.
                break
            # Llama a «self.handle_event» con «action».
            self.handle_event(action)
        # Entra en esta rama si se cumple «not self.controller.hidden».
        if not self.controller.hidden:
            # Asigna a «registered» la referencia actual de «self.hotkeys.can_hide».
            registered = self.hotkeys.can_hide
            # Entra en esta rama si se cumple «getattr(self, '_last_registered', None) != registered».
            if getattr(self, "_last_registered", None) != registered:
                # Asigna a «self._last_registered» la referencia actual de «registered».
                self._last_registered = registered
                # Llama a «self.update_status» sin pasar argumentos.
                self.update_status()
            # Llama a «self._refresh_runtime» sin pasar argumentos.
            self._refresh_runtime()
        # Llama a «self.root.after» con «180 if not self.controller.hidden else 300, self._poll».
        self.root.after(180 if not self.controller.hidden else 300, self._poll)

    # VisualControl.quit — Cierra servicios y destruye la ventana.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.closed.
    # Llamadas directas según la ruta que se tome → self.runtime.stop, self.hotkeys.close,
    # self.announcer.close, self.root.destroy.
    # Al terminar normalmente devuelve None.
    def quit(self):
        # Asigna «True» a «self.closed».
        self.closed = True
        # Llama a «self.runtime.stop» con «wait=True».
        self.runtime.stop(wait=True)
        # Llama a «self.hotkeys.close» sin pasar argumentos.
        self.hotkeys.close()
        # Llama a «self.announcer.close» sin pasar argumentos.
        self.announcer.close()
        # Llama a «self.root.destroy» sin pasar argumentos.
        self.root.destroy()


# main — Configura el arranque del prototipo.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → tk.Tk, VisualControl, HOTKEYS.items, root.bind, key.lower,
# local, key.isalpha, key.upper, root.mainloop.
# Al terminar normalmente devuelve None.
def main():
    # Llama a «tk.Tk» sin pasar argumentos. Asigna el resultado a «root».
    root = tk.Tk()
    # Llama a «VisualControl» con «root». Asigna el resultado a «app».
    app = VisualControl(root)
    # En sistemas sin atajos globales, atajos locales; sin duplicar eventos de Windows.
    # main.local — Atiende una solicitud local del lanzador.
    # Parámetro action → se acepta para mantener la firma de la llamada.
    # Parámetro registered_id → se acepta para mantener la firma de la llamada.
    # Retornos explícitos → event.
    def local(action, registered_id):
        # main.local.event — Conecta los eventos del prototipo con la interfaz.
        # Parámetro _ → se acepta para mantener la firma de la llamada.
        # Llamadas directas según la ruta que se tome → app.handle_event.
        # Retornos explícitos → 'break'.
        def event(_):
            # Entra en esta rama si se cumple «registered_id not in app.hotkeys.registered».
            if registered_id not in app.hotkeys.registered:
                # Llama a «app.handle_event» con «action».
                app.handle_event(action)
            # Entrega «'break'» al código que llamó a la función.
            return "break"
        # Entrega «event» al código que llamó a la función.
        return event
    # Recorre «HOTKEYS.items()» y asigna cada elemento a «(registered_id, (key, action))».
    for registered_id, (key, action) in HOTKEYS.items():
        # Llama a «root.bind» con «f'<Control-Alt-KeyPress-{key.lower()}>', local(action, registered_id)».
        root.bind(f"<Control-Alt-KeyPress-{key.lower()}>", local(action, registered_id))
        # Entra en esta rama si se cumple «key.isalpha()».
        if key.isalpha():
            # Llama a «root.bind» con «f'<Control-Alt-KeyPress-{key.upper()}>', local(action, registered_id)».
            root.bind(f"<Control-Alt-KeyPress-{key.upper()}>", local(action, registered_id))
    # Llama a «root.mainloop» sin pasar argumentos.
    root.mainloop()


# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__ == "__main__":
    # Llama a «main» sin pasar argumentos.
    main()
