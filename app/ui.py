"""Interfaz de Visual Control conectada al motor de cámara local."""
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser

from app.icons import load_icons
from app.platform_services import Announcer, GlobalHotkeys, HOTKEYS
from app.preferences import (CATEGORIES, DEFAULTS, data_dir, load_settings, save_settings,
                             build_report, save_report, issue_url)
from app.state import Controller, GestureGate, Mode, MODES
from application.runtime import Runtime
from app.stl_view import STLView

PURPLE = "#9C8BEE"
DARK = "#414152"
MENU = "#68687D"
YELLOW = "#FDDD37"
SHADOW = "#921F17"
INK = "#252535"
LIGHT = "#FBF9FF"
MUTED = "#E1DDFA"
PANEL = "#EFEAFF"
FONT = "Segoe UI"
VERSION = "0.1.0-rc.1"
PAGES = ("Modos", "Configuración", "Comunidad")


# Interfaz histórica de Tkinter. La distribución actual entra por app/__main__.py.
class VisualControl:
    # Conecta widgets, estado y servicios del prototipo.
    def __init__(self, root):
        self.root = root
        self.controller = Controller()
        self.settings = load_settings()
        self.gesture_gate = GestureGate(self.settings['hold_ms'])
        self.events = queue.Queue()
        self.runtime = Runtime(command_callback=self.post_gesture_command,
                               cad_callback=lambda x,y: self.events.put(("cad_rotate",x,y)))
        self.runtime.configure(self.controller.mode.value,self.settings)
        self.composition = tk.StringVar(root,value="")
        self.stl = None
        self.speaking = False
        self.hotkeys = GlobalHotkeys(self.events)
        self.announcer = Announcer(root.bell)
        self.icons = load_icons(root)
        self.cards = {}
        self.card_shells = {}
        self.navigation = {}
        self.page = ""
        self.closed = False
        self.report_files = []
        root.title("Visual Control")
        root.configure(bg=PURPLE)
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        width, height = min(1140, max(700, sw - 65)), min(750, max(480, sh - 95))
        root.geometry(f"{width}x{height}+{max(0, (sw-width)//2)}+{max(0,(sh-height)//2-20)}")
        root.minsize(min(700, width), min(450, height))
        root.protocol("WM_DELETE_WINDOW", self.close_window)
        # Icons in the native taskbar/window. The brand is drawn separately.
        root.iconphoto(True, self.icons["dark", "eye"])
        self._style()
        self._layout()
        self.show_page("Modos")
        self.root.after(120, self._poll)
        self.update_status()

    # Aplica la paleta y tipografías del prototipo.
    def _style(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("VC.TCombobox", fieldbackground=LIGHT, background=MENU,
                        foreground=INK, arrowcolor=YELLOW, padding=7, bordercolor=PANEL)
        style.map("VC.TCombobox", fieldbackground=[("readonly", LIGHT)],
                  foreground=[("readonly", INK)], selectbackground=[("readonly", LIGHT)],
                  selectforeground=[("readonly", INK)])
        style.configure("VC.Vertical.TScrollbar", background=MENU, troughcolor=PURPLE,
                        arrowcolor=YELLOW, bordercolor=PURPLE)

    # Crea una etiqueta reutilizando el estilo común.
    def label(self, parent, text="", size=11, fg=INK, bg=PURPLE, bold=False, **kw):
        return tk.Label(parent, text=text, font=(FONT, size, "bold" if bold else "normal"),
                        fg=fg, bg=bg, anchor="w", **kw)

    # Crea un botón y asocia su acción.
    def button(self, parent, text, command, *, icon=None, primary=False, bg=None, **kw):
        bg = bg or (DARK if primary else MENU)
        cfg = dict(text=text, command=command, font=(FONT, 11, "bold"), bg=bg,
                   fg=YELLOW, activebackground=DARK, activeforeground=YELLOW,
                   relief="flat", bd=0, padx=12, pady=8, cursor="hand2",
                   highlightthickness=1, highlightbackground=bg, highlightcolor=YELLOW,
                   takefocus=True)
        if icon:
            cfg.update(image=self.icons["yellow", icon], compound="left")
        cfg.update(kw)
        return tk.Button(parent, **cfg)

    # Distribuye las zonas de navegación y contenido.
    def _layout(self):
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        sidebar = tk.Frame(self.root, bg=DARK, width=212, padx=15, pady=20)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        sidebar.pack_propagate(False)
        brand = tk.Frame(sidebar, bg=DARK)
        brand.pack(fill="x", pady=(0, 26))
        mark = tk.Canvas(brand, bg=DARK, height=52, width=52, highlightthickness=0)
        mark.pack(side="left")
        # Marca original: un ojo con nodos de seguimiento en un marco violeta.
        mark.create_oval(2, 2, 50, 50, fill=PURPLE, outline="")
        mark.create_line(10, 26, 18, 17, 26, 14, 34, 17, 42, 26, 34, 35, 26, 38,
                         18, 35, 10, 26, fill=DARK, width=2, joinstyle="round")
        mark.create_oval(21, 21, 31, 31, fill=DARK, outline="")
        mark.create_oval(24, 24, 28, 28, fill=YELLOW, outline="")
        titles = tk.Frame(brand, bg=DARK)
        titles.pack(side="left", padx=(8, 0))
        self.label(titles, "Visual", 16, LIGHT, DARK, True).pack(anchor="w")
        self.label(titles, "Control", 16, YELLOW, DARK, True).pack(anchor="w")
        for name, icon in zip(PAGES, ("chevrons-right", "settings", "message-square")):
            button = self.button(sidebar, name, lambda n=name: self.show_page(n),
                                 icon=icon, anchor="w", pady=10)
            button.pack(fill="x", pady=4)
            self.navigation[name] = button
        footer = tk.Frame(sidebar, bg=DARK)
        footer.pack(side="bottom", fill="x")
        self.label(footer, "ACCESO RÁPIDO", 9, MUTED, DARK, True).pack(anchor="w")
        self.label(footer, "Ctrl + Alt + V", 11, YELLOW, DARK, True).pack(anchor="w", pady=(4,0))
        self.label(footer, "Mostrar / ocultar", 10, LIGHT, DARK).pack(anchor="w")
        self.label(footer, "Ctrl + Alt + N", 11, YELLOW, DARK, True).pack(anchor="w", pady=(10,0))
        self.label(footer, "Cambiar de modo", 10, LIGHT, DARK).pack(anchor="w")
        self.label(footer, "Ctrl + Alt + 0", 11, YELLOW, DARK, True).pack(anchor="w", pady=(10,0))
        self.label(footer, "Pausar / reanudar", 10, LIGHT, DARK).pack(anchor="w")
        self.button(footer, "Salir", self.quit, icon="power", bg=SHADOW, anchor="w").pack(fill="x", pady=(18, 8))
        self.label(footer, VERSION, 9, MUTED, DARK).pack(anchor="w")

        self.workspace = tk.Frame(self.root, bg=PURPLE, padx=22, pady=16)
        self.workspace.grid(row=0, column=1, sticky="nsew")
        self.workspace.columnconfigure(0, weight=1)
        self.workspace.rowconfigure(2, weight=1)
        header = tk.Frame(self.workspace, bg=PURPLE)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 13))
        header.columnconfigure(0, weight=1)
        self.heading = self.label(header, "Control central", 24, INK, PURPLE, True)
        self.heading.grid(row=0, column=0, sticky="w")
        self.hide_button = self.button(header, "Ocultar", self.toggle_window, icon="eye-off", primary=True)
        self.hide_button.grid(row=0, column=1, sticky="e")

        self.status_panel = tk.Frame(self.workspace, bg=DARK, padx=12, pady=10)
        self.status_panel.grid(row=1, column=0, sticky="ew", pady=(0, 11))
        self.status_panel.columnconfigure(1, weight=1)
        self.status_icon = tk.Label(self.status_panel, bg=DARK)
        self.status_icon.grid(row=0, column=0, rowspan=2, padx=(0, 10))
        self.status_title = self.label(self.status_panel, "", 13, YELLOW, DARK, True)
        self.status_title.grid(row=0, column=1, sticky="w")
        self.status_text = self.label(self.status_panel, "", 10, LIGHT, DARK, wraplength=360, justify="left")
        self.status_text.grid(row=1, column=1, sticky="w")
        self.pause_button = self.button(self.status_panel, "Pausar", self.toggle_pause, pady=6)
        self.pause_button.grid(row=0, column=2, rowspan=2, padx=(6, 0))
        self.camera_button = self.button(self.status_panel, "Iniciar cámara", self.toggle_camera, pady=6)
        self.camera_button.grid(row=0, column=3, rowspan=2, padx=(6,0))

        viewport = tk.Frame(self.workspace, bg=PURPLE)
        viewport.grid(row=2, column=0, sticky="nsew")
        viewport.columnconfigure(0, weight=1)
        viewport.rowconfigure(0, weight=1)
        self.canvas = tk.Canvas(viewport, bg=PURPLE, highlightthickness=0, bd=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(viewport, orient="vertical", command=self.canvas.yview,
                                  style="VC.Vertical.TScrollbar")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.content = tk.Frame(self.canvas, bg=PURPLE)
        self.content_id = self.canvas.create_window(0, 0, anchor="nw", window=self.content)
        self.content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._resize_content)
        self.root.bind("<MouseWheel>", self._wheel, add="+")
        self.root.bind("<Button-4>", self._wheel, add="+")
        self.root.bind("<Button-5>", self._wheel, add="+")
        self.hint = self.label(self.workspace, "", 9, INK, PURPLE, wraplength=540, justify="left")
        self.hint.grid(row=3, column=0, sticky="w", pady=(6, 0))

    # Traduce la rueda en desplazamiento del contenido.
    def _wheel(self, event):
        if isinstance(event.widget, (tk.Text, tk.Scale, ttk.Combobox)):
            return
        if hasattr(event, "num") and event.num in (4, 5):
            steps = -1 if event.num == 4 else 1
        else:
            steps = -int(event.delta / 120) if abs(event.delta) >= 120 else (-1 if event.delta > 0 else 1)
        self.canvas.yview_scroll(steps, "units")

    # Sincroniza las dimensiones del contenido y del área desplazable.
    def _resize_content(self, event):
        self.canvas.itemconfigure(self.content_id, width=event.width)
        if self.page == "Modos" and hasattr(self, "mode_grid"):
            self._arrange_cards(event.width)
        if self.page == "Configuración" and hasattr(self, "settings_grid"):
            self._arrange_settings(event.width)

    # Selecciona la página visible.
    def show_page(self, name):
        if name == self.page:
            return
        self.page = name
        for child in self.content.winfo_children():
            child.destroy()
        self.cards.clear()
        self.card_shells.clear()
        self.canvas.yview_moveto(0)
        for page, button in self.navigation.items():
            button.configure(bg=PURPLE if page == name else MENU,
                             fg=INK if page == name else YELLOW,
                             image=self.icons["dark" if page == name else "yellow",
                                              {"Modos":"chevrons-right","Configuración":"settings","Comunidad":"message-square"}[page]])
        self.heading.configure(text={"Modos": "Control central", "Configuración":"Configuración",
                                     "Comunidad":"Centro de reportes"}[name])
        if name == "Modos":
            self._modes_page()
        elif name == "Configuración":
            self._settings_page()
        else:
            self._reports_page()
        self.update_status()

    # Construye las tarjetas de modos y sus controles.
    def _modes_page(self):
        self.label(self.content, "Elige cómo quieres interactuar", 13, INK, PURPLE, True).pack(anchor="w")
        self.label(self.content, "Un único modo seleccionado a la vez.", 10).pack(anchor="w", pady=(3, 12))
        self.mode_grid = tk.Frame(self.content, bg=PURPLE)
        self.mode_grid.pack(fill="x")
        for mode, info in MODES.items():
            shadow = tk.Frame(self.mode_grid, bg=SHADOW)
            card = tk.Frame(shadow, bg=DARK, padx=12, pady=12, highlightthickness=2,
                            highlightbackground=DARK)
            card.pack(fill="both", expand=True, padx=(0, 3), pady=(0, 3))
            self.card_shells[mode] = shadow
            top = tk.Frame(card, bg=DARK)
            top.pack(fill="x")
            tk.Label(top, image=self.icons["yellow", info.icon], bg=DARK).pack(side="left")
            key = self.label(top, "ALT+CTRL+" + info.key, 8, MUTED, DARK, True)
            key.pack(side="right")
            self.label(card, info.title, 15, YELLOW, DARK, True).pack(anchor="w", pady=(10, 3))
            self.label(card, info.subtitle, 10, LIGHT, DARK, wraplength=190, justify="left").pack(anchor="w")
            button = self.button(card, "Seleccionar", lambda m=mode: self.select_mode(m), pady=7)
            button.pack(fill="x", pady=(13, 0))
            self.cards[mode] = (card, button)
        self._arrange_cards(max(self.canvas.winfo_width(), 700))
        quick = tk.Frame(self.content, bg=PANEL, padx=14, pady=12)
        quick.pack(fill="x", pady=(14, 0))
        self.label(quick, "Control sin ventana", 13, INK, PANEL, True).pack(anchor="w")
        self.label(quick, "Ctrl + Alt + V muestra u oculta la app. Ctrl + Alt + N recorre los modos.",
                   10, INK, PANEL, wraplength=540, justify="left").pack(anchor="w", pady=(5, 2))
        self.label(quick, "Con cámara activa: pinza pulgar/meñique con ambas manos para mostrar/ocultar; pulgar/índice con ambas manos para cambiar de modo.",
                   10, INK, PANEL, wraplength=540, justify="left").pack(anchor="w")

        self.tools_panel = tk.Frame(self.content,bg=PANEL,padx=14,pady=12)
        self.tools_panel.pack(fill="x",pady=(12,0),before=quick)
        self.lsc_panel = tk.Frame(self.tools_panel,bg=PANEL)
        self.label(self.lsc_panel,"Composición de texto LSC",13,INK,PANEL,True).pack(anchor="w")
        self.prediction = self.label(self.lsc_panel,"Esperando cámara",11,INK,PANEL,True,wraplength=480)
        self.prediction.pack(anchor="w",pady=5)
        entry=tk.Entry(self.lsc_panel,textvariable=self.composition,font=(FONT,12),bg=LIGHT,fg=INK)
        entry.pack(fill="x",ipady=5,pady=(0,6))
        self.label(self.lsc_panel,"Confirma cada letra manualmente; el número es binario de cinco dedos, no LSC.",10,INK,PANEL,wraplength=480).pack(anchor="w")
        for i,items in enumerate((("Añadir letra","Añadir estática","Añadir número"),("Espacio","Borrar","Copiar","Leer"))):
            row=tk.Frame(self.lsc_panel,bg=PANEL)
            row.pack(fill="x",pady=(5,0))
            fn={"Añadir letra":lambda:self.append_prediction("letter"),"Añadir estática":lambda:self.append_prediction("static"),
                "Añadir número":lambda:self.append_prediction("number"),"Espacio":lambda:self.composition.set(self.composition.get()+" "),
                "Borrar":lambda:self.composition.set(self.composition.get()[:-1]),"Copiar":self.copy_composition,"Leer":self.speak_composition}
            for item in items:self.button(row,item,fn[item],padx=7,pady=5).pack(side="left",padx=(0,4))
        self.cad_panel=tk.Frame(self.tools_panel,bg=PANEL)
        self.label(self.cad_panel,"Visor STL local",13,INK,PANEL,True).pack(anchor="w")
        self.label(self.cad_panel,"Abre una malla y gira con la pinza índice/pulgar de la mano izquierda.",10,INK,PANEL,wraplength=480).pack(anchor="w",pady=4)
        self.button(self.cad_panel,"Abrir STL",self.open_stl).pack(anchor="w")
        self.help_panel=tk.Frame(self.tools_panel,bg=PANEL)
        self.mode_help=self.label(self.help_panel,"",10,INK,PANEL,wraplength=490,justify="left")
        self.mode_help.pack(anchor="w")
        self._refresh_tools()

    # Ajusta las herramientas al modo activo.
    def _refresh_tools(self):
        if self.page!="Modos":return
        for panel in (self.lsc_panel,self.cad_panel,self.help_panel):panel.pack_forget()
        mode=self.controller.mode
        if mode in (Mode.LSC,Mode.KEYBOARD):self.lsc_panel.pack(fill="x")
        elif mode==Mode.CAD:self.cad_panel.pack(fill="x")
        else:
            self.help_panel.pack(fill="x")
            self.mode_help.configure(text={
                Mode.MOUSE:"Mano izquierda: índice para mover; pinza pulgar/medio para clic izquierdo, pulgar/anular para clic derecho, pulgar/índice para desplazar.",
                Mode.MULTIMEDIA:"Mano izquierda: pinza pulgar/índice sube volumen, pulgar/medio baja, pulgar/anular reproduce o pausa. Suelta la pinza entre acciones.",
                Mode.PAUSED:"Reposo: la cámara continúa reconociendo comandos bimanuales, sin mover el cursor ni cambiar volumen."}[mode])

    # Añade la predicción al texto compuesto.
    def append_prediction(self,key):
        if self.controller.mode not in (Mode.LSC,Mode.KEYBOARD):return
        snapshot=self.runtime.snapshot()
        value=snapshot.get(key)
        if snapshot["camera"]=="on" and value is not None and snapshot["hands"]:
            self.composition.set(self.composition.get()+str(value).upper())
        else:self.hint.configure(text="Todavía no hay una predicción disponible.")

    # Envía la composición al portapapeles.
    def copy_composition(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.composition.get())
        self.hint.configure(text="Texto copiado al portapapeles.")

    # Solicita la lectura de la composición completa.
    def speak_composition(self):
        text=self.composition.get().strip()
        if not text or self.speaking:return
        if sys.platform!="win32":
            self.hint.configure(text="La lectura por voz requiere Windows.");return
        self.speaking=True
        # Entrega el texto al servicio de voz.
        def speak():
            script=("[Console]::InputEncoding=[Text.Encoding]::UTF8; "
                    "Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                    "try { $s.SelectVoiceByHints([System.Speech.Synthesis.VoiceGender]::NotSet, "
                    "[System.Speech.Synthesis.VoiceAge]::NotSet,0,[Globalization.CultureInfo]::GetCultureInfo('es-CO')) } catch {}; "
                    "$s.Speak([Console]::In.ReadToEnd()); $s.Dispose()")
            try:
                subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-Command",script],
                              input=text,encoding="utf-8",timeout=45,check=True,creationflags=0x08000000)
                self.events.put(("speech_done","Lectura finalizada."))
            except (OSError,subprocess.SubprocessError):
                self.events.put(("speech_done","No se pudo leer con la voz de Windows."))
        threading.Thread(target=speak,daemon=True).start()

    # Carga la malla elegida y la entrega al visor.
    def open_stl(self):
        path=filedialog.askopenfilename(parent=self.root,filetypes=[("Malla STL","*.stl")])
        if not path:return
        try:
            view=STLView(self.root,path)
            if self.stl and self.stl.window.winfo_exists():self.stl.window.destroy()
            self.stl=view
            self.select_mode(Mode.CAD)
        except (OSError,ValueError) as exc:messagebox.showerror("Visor STL",str(exc),parent=self.root)

    # Solicita iniciar o detener la cámara.
    def toggle_camera(self):
        state=self.runtime.snapshot()["camera"]
        if state in ("on","starting"):self.runtime.stop()
        elif state!="stopping":
            self.gesture_gate=GestureGate(self.settings["hold_ms"])
            self.runtime.start()
        self._refresh_runtime()

    # Refleja los datos recientes del motor en los controles.
    def _refresh_runtime(self):
        status=self.runtime.snapshot()
        camera=status["camera"]
        detail=status["detail"]
        if camera=="on":detail+=f" · {status['hands']} mano(s) · {status['fps']:.0f} FPS"
        self.status_text.configure(text=detail)
        self.camera_button.configure(text={"off":"Iniciar cámara","error":"Reintentar cámara",
                "starting":"Cancelar","stopping":"Deteniendo…","on":"Detener cámara"}[camera],
                state="disabled" if camera=="stopping" else "normal")
        if self.page=="Modos" and self.controller.mode in (Mode.KEYBOARD,Mode.LSC):
            number=status["number"]
            self.prediction.configure(text=f"Estable: {str(status['letter'] or '—').upper()} · Estática: {str(status['static'] or '—').upper()} · Número: {number if number is not None else '—'}")

    # Redistribuye tarjetas según el ancho.
    def _arrange_cards(self, width):
        columns = 3 if width >= 780 else 2 if width >= 520 else 1
        if getattr(self, "card_columns", None) == columns and all(shell.winfo_manager() for shell in self.card_shells.values()):
            return
        self.card_columns = columns
        for c in range(3):
            self.mode_grid.columnconfigure(c, weight=1 if c < columns else 0, uniform="mode" if c < columns else "")
        for i, shell in enumerate(self.card_shells.values()):
            shell.grid(row=i//columns, column=i%columns, sticky="nsew", padx=(0, 8), pady=(0, 8))

    # Crea un bloque de ajustes con su título.
    def _section(self, parent, title, description):
        card = tk.Frame(parent, bg=DARK, padx=14, pady=12)
        self.label(card, title, 15, YELLOW, DARK, True).pack(anchor="w", pady=(0, 3))
        self.label(card, description, 10, LIGHT, DARK, wraplength=300, justify="left").pack(anchor="w", pady=(0, 7))
        return card

    # Vincula una lista de opciones a la preferencia correspondiente.
    def _combobox(self, parent, text, key, labels):
        self.label(parent, text, 10, LIGHT, DARK, True).pack(anchor="w", pady=(8, 3))
        mapping = dict(labels)
        var = tk.StringVar(value=next((label for label, value in labels if value == self.settings[key]), labels[0][0]))
        combo = ttk.Combobox(parent, textvariable=var, values=list(mapping), state="readonly", style="VC.TCombobox")
        combo.pack(fill="x")
        self.setting_readers[key] = lambda: mapping[var.get()]

    # Asocia una escala al número que modifica.
    def _slider(self, parent, label, key, lo, hi, resolution=.05, unit=""):
        row = tk.Frame(parent, bg=DARK)
        row.pack(fill="x", pady=(9, 0))
        self.label(row, label, 10, LIGHT, DARK, True).pack(side="left")
        var = tk.DoubleVar(value=self.settings[key])
        value_label = self.label(row, "", 10, YELLOW, DARK, True)
        value_label.pack(side="right")
        # Refleja el valor del deslizador en pantalla.
        def refresh(*_):
            v = var.get()
            value_label.configure(text=f"{v:.0f}{unit}" if resolution >= 1 else f"{v:.2f}{unit}")
        var.trace_add("write", refresh)
        refresh()
        scale = tk.Scale(parent, from_=lo, to=hi, resolution=resolution, variable=var,
                         orient="horizontal", showvalue=False, bg=DARK, fg=LIGHT,
                         troughcolor=MENU, activebackground=YELLOW, highlightthickness=0,
                         bd=0, sliderrelief="flat", sliderlength=20, takefocus=True)
        scale.pack(fill="x")
        self.setting_readers[key] = var.get

    # Vincula una casilla a una preferencia booleana.
    def _check(self, parent, text, key):
        var = tk.BooleanVar(value=self.settings[key])
        tk.Checkbutton(parent, text=text, variable=var, bg=DARK, fg=LIGHT,
                       activebackground=DARK, activeforeground=YELLOW, selectcolor=MENU,
                       font=(FONT, 10), anchor="w", wraplength=280, justify="left",
                       highlightthickness=0, takefocus=True).pack(fill="x", pady=4)
        self.setting_readers[key] = var.get

    # Construye la pantalla de preferencias.
    def _settings_page(self):
        self.label(self.content, "Personaliza tu experiencia", 13, INK, PURPLE, True).pack(anchor="w", pady=(0, 3))
        self.label(self.content, "Se guardan en este equipo y se aplican al motor al guardar.",
                   10, wraplength=560, justify="left").pack(anchor="w", pady=(0, 10))
        self.setting_readers = {}
        self.settings_grid = tk.Frame(self.content, bg=PURPLE)
        self.settings_grid.pack(fill="x")
        mouse = self._section(self.settings_grid, "Mouse", "Ajustes de control del cursor")
        self._combobox(mouse, "Entrada", "mouse_backend", [("Mouse normal", "normal"), ("Windows Ink (previsto)", "ink")])
        self._slider(mouse, "Sensibilidad", "mouse_sensitivity", .5, 2.5)
        self._slider(mouse, "Fracción del área útil", "mouse_area", .35, .9)
        self._slider(mouse, "Suavizado", "mouse_smoothing", 0, .95)
        gestures = self._section(self.settings_grid, "Gestos y LSC", "Reduce activaciones involuntarias")
        self._slider(gestures, "Confianza LSC (previsto)", "lsc_confidence", .5, .99, .01)
        self._slider(gestures, "Confirmación", "hold_ms", 150, 1200, 50, " ms")
        media = self._section(self.settings_grid, "Multimedia y 3D", "Incrementos por acción discreta")
        self._slider(media, "Volumen", "volume_step", 1, 20, 1, "%")
        self._slider(media, "Sensibilidad CAD", "cad_step", 1, 20, 1, "°")
        system = self._section(self.settings_grid, "Sistema", "Avisos y gestión de la ventana")
        self._combobox(system, "Aviso al cambiar de modo", "feedback", [
            ("Tono diferente por modo", "tone"), ("Voz del sistema (Windows)", "voice"), ("Silencio", "silent")])
        self._check(system, "Ocultar al cerrar la ventana", "close_hides")
        self._check(system, "Sugerir modo según app (previsto)", "context_suggestions")
        self.setting_cards = (mouse, gestures, media, system)
        self._arrange_settings(max(self.canvas.winfo_width(), 680))
        actions = tk.Frame(self.content, bg=PURPLE)
        actions.pack(fill="x", pady=(10, 0))
        self.button(actions, "Guardar cambios", self.save_preferences, primary=True).pack(side="left", padx=(0, 8))
        self.button(actions, "Restablecer ajustes", self.reset_preferences).pack(side="left")

    # Adapta las secciones de configuración al espacio.
    def _arrange_settings(self, width):
        columns = 2 if width >= 610 else 1
        for c in range(2):
            self.settings_grid.columnconfigure(c, weight=1 if c < columns else 0,
                                               uniform="settings" if c < columns else "")
        for i, card in enumerate(self.setting_cards):
            card.grid(row=i//columns, column=i%columns, sticky="nsew", padx=(0, 8), pady=(0, 8))

    # Valida y guarda los valores actuales.
    def save_preferences(self):
        try:
            self.settings = save_settings({k: reader() for k, reader in self.setting_readers.items()})
            self.gesture_gate = GestureGate(self.settings["hold_ms"])
            self.runtime.configure(self.controller.mode.value,self.settings)
        except (OSError, ValueError, tk.TclError) as exc:
            messagebox.showerror("Configuración", str(exc), parent=self.root)
            return
        self.hint.configure(text="Configuración guardada en este equipo.")

    # Recupera los ajustes iniciales.
    def reset_preferences(self):
        if not messagebox.askyesno("Restablecer", "¿Volver a la configuración de fábrica?", parent=self.root):
            return
        try:
            self.settings = save_settings(DEFAULTS)
            self.gesture_gate = GestureGate(self.settings['hold_ms'])
            self.runtime.configure(self.controller.mode.value,self.settings)
        except OSError as exc:
            messagebox.showerror("Configuración", str(exc), parent=self.root)
            return
        self.page = ""
        self.show_page("Configuración")
        self.hint.configure(text="Configuración restablecida.")

    # Construye el formulario de comentarios.
    def _reports_page(self):
        form = tk.Frame(self.content, bg=DARK, padx=15, pady=14)
        form.pack(fill="x")
        self.label(form, "Cuéntanos qué podemos mejorar", 16, YELLOW, DARK, True).pack(anchor="w")
        self.label(form, "Reseñas, correcciones, ideas, datos de entrenamiento y problemas.",
                   10, LIGHT, DARK, wraplength=450, justify="left").pack(anchor="w", pady=(3, 9))
        self.report_category = tk.StringVar(value=CATEGORIES[0])
        self.label(form, "Categoría", 10, LIGHT, DARK, True).pack(anchor="w")
        ttk.Combobox(form, values=CATEGORIES, textvariable=self.report_category, state="readonly",
                     style="VC.TCombobox").pack(fill="x", pady=(3, 8))
        self.label(form, "Título", 10, LIGHT, DARK, True).pack(anchor="w")
        self.report_title = tk.Entry(form, font=(FONT, 11), bd=0, bg=LIGHT, fg=INK, insertbackground=INK)
        self.report_title.pack(fill="x", ipady=6, pady=(3, 8))
        self.label(form, "¿Qué ocurrió o qué propones?", 10, LIGHT, DARK, True).pack(anchor="w")
        self.report_details = tk.Text(form, height=5, wrap="word", font=(FONT, 11), bd=0, bg=LIGHT,
                                      fg=INK, insertbackground=INK, padx=7, pady=6, undo=True)
        self.report_details.pack(fill="x", pady=(3, 8))
        self.rating = tk.StringVar(value="Sin valoración")
        self.label(form, "Valoración (opcional)", 10, LIGHT, DARK, True).pack(anchor="w")
        ttk.Combobox(form, values=("Sin valoración", "1", "2", "3", "4", "5"),
                     textvariable=self.rating, state="readonly", style="VC.TCombobox").pack(fill="x", pady=(3, 8))
        self.report_files = []
        attachments = tk.Frame(form, bg=DARK)
        attachments.pack(fill="x")
        self.button(attachments, "Adjuntar", self.choose_attachments).pack(side="left", padx=(0, 6))
        self.button(attachments, "Quitar", self.clear_attachments, pady=8).pack(side="left")
        self.attach_label = self.label(form, "Sin adjuntos", 10, LIGHT, DARK, wraplength=460, justify="left")
        self.attach_label.pack(anchor="w", pady=(6, 3))
        self.label(form, "Los archivos se guardan solamente en tu equipo. No se envían automáticamente.",
                   10, LIGHT, DARK, wraplength=460, justify="left").pack(anchor="w", pady=(4, 10))
        actions = tk.Frame(self.content, bg=PURPLE)
        actions.pack(fill="x", pady=(10, 0))
        self.button(actions, "Guardar borrador", self.save_report_draft, primary=True).pack(side="left", padx=(0, 8))
        self.button(actions, "Abrir en GitHub", self.open_issue).pack(side="left")
        self.button(self.content, "Abrir carpeta de borradores", self.open_outbox, bg=MENU).pack(anchor="w", pady=(8, 0))

    # Recoge rutas de archivos elegidos por el usuario.
    def choose_attachments(self):
        files = filedialog.askopenfilenames(parent=self.root, title="Selecciona material que tengas permiso de compartir")
        if files:
            self.report_files = list(dict.fromkeys((*self.report_files, *files)))[:8]
            from pathlib import Path
            self.attach_label.configure(text=" · ".join(Path(p).name for p in self.report_files))

    # Vacía la selección de adjuntos.
    def clear_attachments(self):
        self.report_files = []
        self.attach_label.configure(text="Sin adjuntos")

    # Reúne los datos del reporte actual.
    def _report(self):
        rating = self.rating.get()
        return build_report(self.report_category.get(), self.report_title.get(),
                            self.report_details.get("1.0", "end-1c"), self.controller.mode.value,
                            int(rating) if rating.isdecimal() else None)

    # Guarda un borrador de forma local.
    def save_report_draft(self):
        try:
            folder = save_report(self._report(), self.report_files)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Reporte", str(exc), parent=self.root)
            return
        messagebox.showinfo("Borrador guardado", f"Guardado localmente:\n{folder}\n\n"
                            "Todavía no se ha enviado.", parent=self.root)

    # Prepara el formulario externo de reporte.
    def open_issue(self):
        try:
            report = self._report()
        except ValueError as exc:
            messagebox.showerror("Reporte", str(exc), parent=self.root)
            return
        if not messagebox.askyesno("Abrir GitHub", "Se abrirá un borrador de issue con el título y el texto. "
                                   "Podrá ser público si lo publicas. No se adjuntarán archivos. "
                                   "Revisa que no haya datos privados. ¿Continuar?", parent=self.root):
            return
        try:
            if not webbrowser.open(issue_url(report)):
                raise OSError("No se encontró un navegador predeterminado.")
        except OSError as exc:
            messagebox.showerror("GitHub", str(exc), parent=self.root)

    # Abre el directorio de borradores.
    def open_outbox(self):
        folder = data_dir() / "outbox"
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if sys.platform == "win32":
                os.startfile(folder)
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(folder)])
        except OSError as exc:
            messagebox.showerror("Borradores", str(exc), parent=self.root)

    # Solicita la transición al modo indicado.
    def select_mode(self, mode):
        self.handle_event("mode:" + mode.value)

    # Alterna la ejecución con el estado de pausa.
    def toggle_pause(self):
        self.handle_event("pause")

    # Pasa un comando del detector a la cola del hilo gráfico.
    def post_gesture_command(self, command, monotonic_time):
        """Recibe un comando reconocido desde el hilo de cámara."""
        action = self.gesture_gate.observe(command, monotonic_time)
        if action:
            self.events.put(action)

    # Resuelve el evento y actualiza los controles afectados.
    def handle_event(self, action):
        """Despacha eventos en el hilo de la interfaz."""
        if isinstance(action,tuple):
            if action[0]=="cad_rotate" and self.controller.mode==Mode.CAD and not self.controller.hidden and self.stl:
                self.stl.rotate(*action[1:])
            elif action[0]=="speech_done":
                self.speaking=False
                if not self.controller.hidden:self.hint.configure(text=action[1])
            return
        if action == "toggle_window":
            self.toggle_window()
            return
        if self.controller.dispatch(action):
            self.runtime.configure(self.controller.mode.value,self.settings)
            self.announcer.announce(self.controller.mode, self.settings["feedback"])
            # No reconstruir ni refrescar widgets ocultos; solo estado y sonido.
            if not self.controller.hidden:
                self.update_status()

    # Muestra el estado actual de la sesión.
    def update_status(self):
        mode = self.controller.mode
        info = MODES[mode]
        self.status_icon.configure(image=self.icons["yellow", info.icon])
        self.status_title.configure(text="Modo seleccionado: " + info.title)
        self._refresh_runtime()
        self._refresh_tools()
        self.pause_button.configure(text="Reanudar" if mode == Mode.PAUSED else "Pausar")
        for m, (card, button) in self.cards.items():
            selected = mode == m
            card.configure(highlightbackground=YELLOW if selected else DARK)
            button.configure(text="Seleccionado" if selected else "Seleccionar",
                             bg=PURPLE if selected else MENU, fg=INK if selected else YELLOW)
        self.hide_button.configure(text="Ocultar" if self.hotkeys.can_hide else "Minimizar")
        if self.hotkeys.can_hide:
            self.hint.configure(text="Atajos globales activos · Puedes detener la cámara en cualquier momento.")
        else:
            self.hint.configure(text="Modo local · Sin atajo global de recuperación, se minimiza en lugar de ocultarse.")

    # Cambia entre ventana visible y oculta.
    def toggle_window(self):
        if self.controller.hidden:
            self.controller.dispatch("toggle_window")
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
            if self.stl and self.stl.window.winfo_exists() and getattr(self,"stl_was_visible",False):self.stl.window.deiconify()
            self.update_status()
        elif self.hotkeys.can_hide:
            self.controller.dispatch("toggle_window")
            if self.stl and self.stl.window.winfo_exists():
                self.stl_was_visible=self.stl.visible
                self.stl.window.withdraw()
            self.root.withdraw()
        else:
            self.root.iconify()

    # Decide cómo responder al cierre solicitado.
    def close_window(self):
        if self.settings["close_hides"]:
            self.toggle_window()
        else:
            self.quit()

    # Procesa eventos pendientes sin bloquear el bucle de Tk.
    def _poll(self):
        if self.closed:
            return
        for _ in range(32):
            try:
                action = self.events.get_nowait()
            except queue.Empty:
                break
            self.handle_event(action)
        if not self.controller.hidden:
            registered = self.hotkeys.can_hide
            if getattr(self, "_last_registered", None) != registered:
                self._last_registered = registered
                self.update_status()
            self._refresh_runtime()
        self.root.after(180 if not self.controller.hidden else 300, self._poll)

    # Cierra servicios y destruye la ventana.
    def quit(self):
        self.closed = True
        self.runtime.stop(wait=True)
        self.hotkeys.close()
        self.announcer.close()
        self.root.destroy()


# Configura el arranque del prototipo.
def main():
    root = tk.Tk()
    app = VisualControl(root)
    # En sistemas sin atajos globales, atajos locales; sin duplicar eventos de Windows.
    # Atiende una solicitud local del lanzador.
    def local(action, registered_id):
        # Conecta los eventos del prototipo con la interfaz.
        def event(_):
            if registered_id not in app.hotkeys.registered:
                app.handle_event(action)
            return "break"
        return event
    for registered_id, (key, action) in HOTKEYS.items():
        root.bind(f"<Control-Alt-KeyPress-{key.lower()}>", local(action, registered_id))
        if key.isalpha():
            root.bind(f"<Control-Alt-KeyPress-{key.upper()}>", local(action, registered_id))
    root.mainloop()


if __name__ == "__main__":
    main()
