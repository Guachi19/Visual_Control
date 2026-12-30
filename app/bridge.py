# Documentación original de bridge.py.
"""Estado compartido por Tauri y la vista local de desarrollo."""
# Carga json para usarlo en este ámbito.
import json
# Carga queue para usarlo en este ámbito.
import queue
# Carga sys para usarlo en este ámbito.
import sys
# Carga time para usarlo en este ámbito.
import time
# Carga webbrowser para usarlo en este ámbito.
import webbrowser
# Importa LSC_ENABLED, VERSION desde app.
from app import LSC_ENABLED, VERSION
# Importa GlobalHotkeys, Announcer desde app.platform_services.
from app.platform_services import GlobalHotkeys,Announcer
# Importa load_settings, save_settings, build_report, save_report, issue_url desde app.preferences.
from app.preferences import load_settings,save_settings,build_report,save_report,issue_url
# Importa Mode desde app.state.
from app.state import Mode
# Importa Updates desde app.updates.
from app.updates import Updates
# Importa Runtime desde application.runtime.
from application.runtime import Runtime
# Importa desktop_state, Player, open_signin desde application.desktop.lock_session.
from application.desktop.lock_session import desktop_state, Player, open_signin
# Importa Shortcut desde application.controls.
from application.controls import Shortcut
# Importa KeyboardDock, keyboard_bounds desde application.desktop.keyboard_dock.
from application.desktop.keyboard_dock import KeyboardDock, keyboard_bounds
# Importa Levels, edge, send_key, foreground desde application.desktop.system_io.
from application.desktop.system_io import Levels,edge,send_key,foreground

# Combina «('mouse', 'multimedia', 'keyboard')» y «('lsc',) if LSC_ENABLED else ()». Asigna el resultado a
# «MODES».
MODES=('mouse','multimedia','keyboard') + (('lsc',) if LSC_ENABLED else ())

# Session — Coordina interfaz, visión y acciones. Mantiene el estado compartido en un hilo de sesión.
class Session:
    # Session.__init__ — Conecta colas, configuración, cámara, teclado, audio y actualizador.
    # Parámetro deliver → función que remite datos a una ventana.
    # Puede modificar self.deliver, self.events, self.updates, self.hotkeys, self.voice, self.settings,
    # self.addresses, self.remote, self.engine, self.access, self.epoch, self.lock_active, self.player,
    # self.resume_camera, self.lost_phone, self.levels, self.hidden, self.paused, self.typing, self.closed,
    # self.mode, self.until, self.last_windows, self.keyboard, self.keyboard_rect, self.refresh, self.message,
    # self.message_until, self.files, self.cad, self.click_panel, self.testing, self.monitor,
    # self.last_shortcut, self.nav_report, self.nav_pending, self.nav_total.
    # Llamadas directas según la ruta que se tome → queue.Queue, Updates, GlobalHotkeys, Announcer,
    # load_settings, addresses, Runtime, Player, set, KeyboardDock, self.configure.
    # Al terminar normalmente devuelve None.
    def __init__(self,deliver):
        # Asigna a «self.deliver» la referencia actual de «deliver».
        self.deliver=deliver
        # Llama a «queue.Queue» sin pasar argumentos. Asigna el resultado a «self.events».
        self.events=queue.Queue()
        # Llama a «Updates» sin pasar argumentos. Asigna el resultado a «self.updates».
        self.updates=Updates()
        # Llama a «GlobalHotkeys» con «events ← self.events». Asigna el resultado a «self.hotkeys».
        self.hotkeys=GlobalHotkeys(self.events)
        # Llama a «Announcer» sin pasar argumentos. Asigna el resultado a «self.voice».
        self.voice=Announcer()
        # Llama a «load_settings» sin pasar argumentos. Asigna el resultado a «self.settings».
        self.settings=load_settings()
        # Importa addresses desde application.phone.
        from application.phone import addresses
        # Llama a «addresses» sin pasar argumentos. Asigna el resultado a «self.addresses».
        self.addresses=addresses()
        # Asigna «False» a «self.remote».
        self.remote=False
        # Llama a «Runtime» con «emit=self.events.put». Asigna el resultado a «self.engine».
        self.engine=Runtime(emit=self.events.put)
        # Asigna «'desktop'» a «self.access».
        self.access='desktop'
        # Asigna «0» a «self.epoch».
        self.epoch=0
        # Asigna «False» a «self.lock_active».
        self.lock_active=False
        # Llama a «Player» sin pasar argumentos. Asigna el resultado a «self.player».
        self.player=Player()
        # Asigna «False» a «self.resume_camera».
        self.resume_camera=False
        # Asigna «False» a «self.lost_phone».
        self.lost_phone=False
        # Deja «self.levels» sin un valor activo (None).
        self.levels=None
        # Asigna «False» a «self.hidden» y «self.paused» y «self.typing» y «self.closed».
        self.hidden=self.paused=self.typing=self.closed=False
        # Asigna «'home'» a «self.mode».
        self.mode='home'
        # Asigna «0» a «self.until».
        self.until=0
        # Construye un conjunto sin elementos. Asigna el resultado a «self.last_windows». Llamadas de esta
        # línea → set().
        self.last_windows=set()
        # Llama a «KeyboardDock» sin pasar argumentos. Asigna el resultado a «self.keyboard».
        self.keyboard=KeyboardDock()
        # Deja «self.keyboard_rect» sin un valor activo (None).
        self.keyboard_rect=None
        # Asigna «True» a «self.refresh».
        self.refresh=True
        # Asigna «''» a «self.message».
        self.message=''
        # Asigna «0» a «self.message_until».
        self.message_until=0
        # Usa «[]». Asigna el resultado a «self.files».
        self.files=[]
        # Asigna «False» a «self.cad».
        self.cad=False
        # Asigna «False» a «self.click_panel».
        self.click_panel=False
        # Asigna «False» a «self.testing».
        self.testing=False
        # Asigna «False» a «self.monitor».
        self.monitor=False
        # Deja «self.last_shortcut» sin un valor activo (None).
        self.last_shortcut=None
        # Deja «self.nav_report» sin un valor activo (None).
        self.nav_report=None
        # Deja «self.nav_pending» sin un valor activo (None).
        self.nav_pending=None
        # Asigna «0» a «self.nav_total».
        self.nav_total=0
        # Llama a «self.configure» sin pasar argumentos.
        self.configure()

    # Aplica «@property» a la declaración siguiente.
    @property
    # Session.shared — Indica cuándo pueden coexistir las herramientas ocultas sin invadir LSC, CAD o las
    # pruebas.
    # Sin argumentos explícitos además de la instancia.
    # Retornos explícitos → self.hidden and self.mode != 'lsc' and (not (self.testing or self.cad)).
    def shared(self):
        # Entrega «self.hidden and self.mode != 'lsc' and (not (self.testing or self.cad))» al código que
        # llamó a la función.
        return self.hidden and self.mode!='lsc' and not (self.testing or self.cad)

    # Aplica «@property» a la declaración siguiente.
    @property
    # Session.media_enabled — Restringe las acciones multimedia a su modo.
    # Sin argumentos explícitos además de la instancia.
    # Retornos explícitos → self.mode == 'multimedia'.
    def media_enabled(self):
        # Entrega «self.mode == 'multimedia'» al código que llamó a la función.
        return self.mode=='multimedia'

    # Session.transport — Usa teclas globales o la sesión de reproducción elegida. La generación descarta
    # órdenes atrasadas.
    # Parámetro action → acción solicitada.
    # Llamadas directas según la ruta que se tome → send_key, self.player.send, self.note.
    # Retornos explícitos → None.
    def transport(self,action):
        # Entra en esta rama si se cumple «action in ('prev', 'next', 'play') and (not self.player.source)».
        if action in ('prev','next','play') and not self.player.source:
            # Asigna «''» a «self.player.error».
            self.player.error=''
            # Llama a «send_key» con «value ← action».
            send_key(action)
            # Termina la función en este punto y devuelve None.
            return
        # El identificador de sesión evita actuar sobre otro escritorio si la orden de audio llega tarde.
        token=self.epoch
        # Prepara una función que evaluará «self.epoch == token and self.access == 'desktop' and
        # self.media_enabled and (not self.p…» cuando se invoque. Asigna el resultado a «allowed».
        allowed=lambda: (self.epoch==token and self.access=='desktop' and self.media_enabled
                         # Completa la expresión con «and not self.paused and desktop_state()=='desktop')».
                         and not self.paused and desktop_state()=='desktop')
        # Entra en esta rama si se cumple «not self.player.send(action, allowed)».
        if not self.player.send(action,allowed):
            # Llama a «self.note» con «s ← 'Reproductor ocupado. Repite el gesto.'».
            self.note('Reproductor ocupado. Repite el gesto.')

    # Session.configure — Combina modo, visibilidad y permisos antes de actualizar motor y controles físicos.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.levels, self.refresh.
    # Llamadas directas según la ruta que se tome → self.engine.configure, dict, Levels, self.levels.finish.
    # Al terminar normalmente devuelve None.
    def configure(self):
        # Llama a «self.engine.configure» con «'paused' if self.paused else 'cad' if self.ca…,
        # dict(self.settings, typing=self.typing and (n…».
        self.engine.configure('paused' if self.paused else 'cad' if self.cad else self.mode,
                              # Pasa «dict(self.settings, typing=self.typing and (not self.hidden) and …» a
                              # «self.engine.configure».
                              dict(self.settings,typing=self.typing and not self.hidden and not self.paused,
                                   # Pasa el argumento hidden = «self.hidden» a «dict».
                                   testing=self.testing,hidden=self.hidden,
                                   # Pasa el argumento epoch = «self.epoch» a «dict».
                                   desktop=self.access,lock_active=self.lock_active,epoch=self.epoch,
                                   # Pasa el argumento preview = «self.access == 'desktop' and (not
                                   # self.hidden) and (self.monitor …» a «dict».
                                   preview=self.access=='desktop' and not self.hidden and (self.monitor or (self.click_panel and not self.paused))))
        # Entra en esta rama si se cumple «self.media_enabled and self.levels is None». Llama a «Levels» sin
        # pasar argumentos. Asigna el resultado a «self.levels».
        if self.media_enabled and self.levels is None:self.levels=Levels()
        # Entra en esta rama si se cumple «self.levels and (self.paused or not self.media_enabled or
        # (self.engine.reset and self.a…».
        if self.levels and (self.paused or not self.media_enabled or (self.engine.reset and self.access=='desktop')):
            # Llama a «self.levels.finish» con «False».
            self.levels.finish(False)
        # Entra en esta rama si se cumple «self.levels». Evalúa de izquierda a derecha «self.media_enabled and
        # (not self.paused) and (self.access == 'des…» hasta el primer valor falso. Asigna el resultado a
        # «self.levels.active».
        if self.levels:self.levels.active=self.media_enabled and not self.paused and (self.access=='desktop' or self.lock_active)
        # Asigna «True» a «self.refresh».
        self.refresh=True

    # Session.note — Guarda un aviso transitorio para el siguiente refresco.
    # Parámetro s → mensaje que se mostrará en la interfaz.
    # Puede modificar self.message, self.message_until, self.refresh.
    # Llamadas directas según la ruta que se tome → time.monotonic.
    # Al terminar normalmente devuelve None.
    def note(self,s):
        # Asigna a «self.message» la referencia actual de «s».
        self.message=s
        # Combina «time.monotonic()» y «3.5». Asigna el resultado a «self.message_until».
        self.message_until=time.monotonic()+3.5
        # Asigna «True» a «self.refresh».
        self.refresh=True

    # Session.select — Cambia de modo y reconcilia teclado, cámara y ventanas flotantes.
    # Parámetro mode → modo de trabajo.
    # Puede modificar self.cad, self.click_panel, self.testing, self.mode, self.paused, self.typing,
    # self.hidden, self.until.
    # Llamadas directas según la ruta que se tome → self.keyboard.fold, time.monotonic, self.keyboard.reset,
    # self.keyboard.expand, self.transport, self.voice.announce, Mode, self.configure.
    # Retornos explícitos → None.
    def select(self,mode):
        # Entra en esta rama si se cumple «mode not in (*MODES, 'home')». Termina la función en este punto y
        # devuelve None.
        if mode not in (*MODES,'home'):return
        # Asigna «False» a «self.cad».
        self.cad=False
        # Asigna «False» a «self.click_panel».
        self.click_panel=False
        # Asigna «False» a «self.testing».
        self.testing=False
        # Asigna a «self.mode» la referencia actual de «mode».
        self.mode=mode
        # Entra en esta rama si se cumple «self.hidden and mode in ('mouse', 'multimedia') and
        # self.keyboard.active».
        if self.hidden and mode in ('mouse','multimedia') and self.keyboard.active:
            # Llama a «self.keyboard.fold» con «time.monotonic()».
            self.keyboard.fold(time.monotonic())
        # Entra en esta rama si se cumple «mode == 'keyboard' and self.hidden».
        if mode=='keyboard' and self.hidden:
            # Entra en esta rama si se cumple «not self.keyboard.active». Llama a «self.keyboard.reset» con
            # «True».
            if not self.keyboard.active:self.keyboard.reset(True)
            # Llama a «self.keyboard.expand» sin pasar argumentos.
            self.keyboard.expand()
        # Asigna «False» a «self.paused» y «self.typing».
        self.paused=self.typing=False
        # Entra en esta rama si se cumple «mode == 'multimedia' and (not self.hidden) and (sys.platform ==
        # 'win32')».
        if mode=='multimedia' and not self.hidden and sys.platform=='win32':
            # Llama a «self.transport» con «action ← 'list'».
            self.transport('list')
        # Entra en esta rama si se cumple «mode in ('home', 'lsc')». Asigna «False» a «self.hidden».
        if mode in ('home','lsc'):self.hidden=False
        # Entra en esta rama si se cumple «mode in MODES». Llama a «self.voice.announce» con «Mode(mode),
        # self.settings['feedback']».
        if mode in MODES:self.voice.announce(Mode(mode),self.settings['feedback'])
        # Combina «time.monotonic()» y «self.settings['overlay_seconds']». Asigna el resultado a «self.until».
        self.until=time.monotonic()+self.settings['overlay_seconds']
        # Llama a «self.configure» sin pasar argumentos.
        self.configure()

    # Session.command — Interpreta órdenes globales de visibilidad, pausa y selección.
    # Parámetro c → nombre de la orden de ventana, pausa o selección de modo.
    # Puede modificar self.hidden, self.typing, self.until, self.paused.
    # Llamadas directas según la ruta que se tome → self.deliver, time.monotonic, self.configure,
    # self.voice.announce, Mode, self.select, MODES.index, c.startswith.
    # Al terminar normalmente devuelve None.
    def command(self,c):
        # Entra en esta rama si se cumple «c == 'toggle_window'».
        if c=='toggle_window':
            # Invierte el valor lógico de «self.hidden». Asigna el resultado a «self.hidden».
            self.hidden=not self.hidden
            # Entra en esta rama si se cumple «self.hidden». Llama a «self.deliver» con «'main',
            # {'closeGuide': True}».
            if self.hidden:self.deliver('main',{'closeGuide':True})
            # Asigna «False» a «self.typing».
            self.typing=False
            # Combina «time.monotonic()» y «self.settings['overlay_seconds']». Asigna el resultado a
            # «self.until».
            self.until=time.monotonic()+self.settings['overlay_seconds']
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
        # Si las ramas anteriores fallaron, comprueba «c == 'pause'».
        elif c=='pause':
            # Invierte el valor lógico de «self.paused». Asigna el resultado a «self.paused».
            self.paused=not self.paused
            # Asigna «False» a «self.typing».
            self.typing=False
            # Entra en esta rama si se cumple «self.paused». Llama a «self.voice.announce» con «Mode.PAUSED,
            # self.settings['feedback']».
            if self.paused:self.voice.announce(Mode.PAUSED,self.settings['feedback'])
            # Si las ramas anteriores fallaron, comprueba «self.mode in MODES». Llama a «self.voice.announce»
            # con «Mode(self.mode), self.settings['feedback']».
            elif self.mode in MODES:self.voice.announce(Mode(self.mode),self.settings['feedback'])
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
        # Si las ramas anteriores fallaron, comprueba «c == 'cycle_next'».
        elif c=='cycle_next':
            # Llama a «self.select» con «mode ← MODES[(MODES.index(self.mode) + 1) % 4] if se…».
            self.select(MODES[(MODES.index(self.mode)+1)%4] if self.mode in MODES else 'mouse')
        # Si las ramas anteriores fallaron, comprueba «c.startswith('mode:')». Llama a «self.select» con «mode
        # ← c[5:]».
        elif c.startswith('mode:'):self.select(c[5:])

    # Session.sync_desktop — Al cambiar de escritorio invalida eventos antiguos y limita el control durante el
    # bloqueo.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.access, self.epoch, self.typing, self.nav_pending, self.nav_report,
    # self.resume_camera, self.lost_phone, self.lock_active, self.until.
    # Llamadas directas según la ruta que se tome → desktop_state, self.levels.finish, self.keyboard.reset,
    # self.engine.snapshot, self.configure, self.engine.stop, time.monotonic, self.note.
    # Retornos explícitos → None.
    def sync_desktop(self):
        # Llama a «desktop_state» sin pasar argumentos. Asigna el resultado a «access».
        access=desktop_state()
        # Entra en esta rama si se cumple «access == self.access». Termina la función en este punto y devuelve
        # None.
        if access==self.access:return
        # Asigna a «old» la referencia actual de «self.access».
        old=self.access
        # Entra en esta rama si se cumple «self.levels». Llama a «self.levels.finish» con «False».
        if self.levels:self.levels.finish(False)
        # Asigna a «self.access» la referencia actual de «access».
        self.access=access
        # Suma o incorpora «1» y actualiza «self.epoch».
        self.epoch+=1
        # Asigna «False» a «self.typing».
        self.typing=False
        # Deja «self.nav_pending» y «self.nav_report» sin un valor activo (None).
        self.nav_pending=self.nav_report=None
        # Llama a «self.keyboard.reset» con «False».
        self.keyboard.reset(False)
        # Lee de «self.engine.snapshot()» la selección «'camera'». Asigna el resultado a «camera».
        camera=self.engine.snapshot()['camera']
        # Entra en esta rama si se cumple «old == 'desktop'».
        if old=='desktop':
            # Evalúa de izquierda a derecha «not self.remote and camera in ('on', 'starting')» hasta el primer
            # valor falso. Asigna el resultado a «self.resume_camera».
            self.resume_camera=not self.remote and camera in ('on','starting')
            # Asigna a «self.lost_phone» la referencia actual de «self.remote».
            self.lost_phone=self.remote
            # Asigna «''» a «self.player.error».
            self.player.error=''
        # Evalúa de izquierda a derecha «self.settings['lock_media'] and self.mode == 'multimedia' and (ca…»
        # hasta el primer valor falso. Asigna el resultado a «eligible».
        eligible=(self.settings['lock_media'] and self.mode=='multimedia' and
                  # Completa la expresión con «camera=='on' and not (self.paused or self.testing or
                  # self.cad))».
                  camera=='on' and not (self.paused or self.testing or self.cad))
        # Evalúa de izquierda a derecha «access == 'locked' and eligible» hasta el primer valor falso. Asigna
        # el resultado a «self.lock_active».
        self.lock_active=access=='locked' and eligible
        # Llama a «self.configure» sin pasar argumentos.
        self.configure()
        # Entra en esta rama si se cumple «(access == 'disconnected' or (access != 'desktop' and (not
        # eligible))) and camera in ('…».
        if (access=='disconnected' or (access!='desktop' and not eligible)) and camera in ('on','starting'):
            # Llama a «self.engine.stop» sin pasar argumentos.
            self.engine.stop()
        # Entra en esta rama si se cumple «access == 'desktop'».
        if access=='desktop':
            # Combina «time.monotonic()» y «self.settings['overlay_seconds']». Asigna el resultado a
            # «self.until».
            self.until=time.monotonic()+self.settings['overlay_seconds']
            # Entra en esta rama si se cumple «self.player.error». Llama a «self.note» con «s ←
            # self.player.error».
            if self.player.error:self.note(self.player.error)
            # Si las ramas anteriores fallaron, comprueba «self.lost_phone and camera != 'on'». Llama a
            # «self.note» con «s ← 'Vuelve a conectar la cámara del celular.'».
            elif self.lost_phone and camera!='on':self.note('Vuelve a conectar la cámara del celular.')
            # Si las ramas anteriores fallaron, comprueba «old == 'locked'». Llama a «self.note» con «s ←
            # 'Sesión recuperada. Control activo.' if not s…».
            elif old=='locked':self.note('Sesión recuperada. Control activo.' if not self.paused else 'Sesión recuperada en pausa.')

    # Session.locked_event — Solo acepta acciones multimedia de la sesión de bloqueo vigente.
    # Parámetro event → evento que desencadenó la operación.
    # Llamadas directas según la ruta que se tome → isinstance, len, self.levels.change, self.levels.finish,
    # self.player.send.
    # Retornos explícitos → None.
    def locked_event(self,event):
        # Entra en esta rama si se cumple «not self.lock_active or not isinstance(event, tuple) or (not event)
        # or (event[-1] != se…». Termina la función en este punto y devuelve None.
        if not self.lock_active or not isinstance(event,tuple) or not event or event[-1]!=self.epoch:return
        # Entra en esta rama si se cumple «len(event) == 4 and event[0] == 'locked_level' and (event[1] in
        # ('volume', 'brightness'…».
        if len(event)==4 and event[0]=='locked_level' and event[1] in ('volume','brightness'):
            # Llama a «self.levels.change» con «event[1], event[2], relative=True».
            self.levels.change(event[1],event[2],relative=True)
        # Si las ramas anteriores fallaron, comprueba «len(event) == 3 and event[0] == 'locked_end'».
        elif len(event)==3 and event[0]=='locked_end':
            # Llama a «self.levels.finish» con «event[1]».
            self.levels.finish(event[1])
        # Si las ramas anteriores fallaron, comprueba «len(event) == 3 and event[0] == 'locked_track'».
        elif len(event)==3 and event[0]=='locked_track':
            # Asigna a «token» la referencia actual de «self.epoch».
            token=self.epoch
            # Llama a «self.player.send» con «event[1], lambda: self.lock_active and self.epoch == to…».
            # Llamadas de esta línea → desktop_state().
            self.player.send(event[1],lambda:self.lock_active and self.epoch==token and desktop_state()=='locked')

    # Session.dispatch — Distingue cadenas de atajos, tuplas del motor y mensajes de la web. Comprueba el
    # acceso antes de tocar Windows.
    # Parámetro event → evento que desencadenó la operación.
    # Puede modificar self.closed, self.typing, self.last_shortcut, self.nav_report, self.nav_pending,
    # self.until, self.refresh, self.monitor, self.click_panel, self.cad, self.testing, self.addresses,
    # self.remote, self.settings, self.files.
    # Llamadas directas según la ruta que se tome → self.sync_desktop, isinstance, event.get,
    # self.locked_event, self.command, self.configure, next, Shortcut.commands.items, dict,
    # self.engine.toggle_media, self.select, self.note, tuple, round, zip, self.keyboard.clicked,
    # time.monotonic, self.deliver, self.levels.change, self.levels.finish, self.transport, self.navigate,
    # self.updates.request, open_signin, bool, self.engine.snapshot, self.engine.start,
    # self.engine.phone.confirm, addresses, v.get, self.engine.stop, save_settings, self.keyboard.move,
    # send_key, len, pick_attachment, self.files.append, Path, build_report, webbrowser.open, issue_url,
    # save_report, self.engine.snapshot().get.
    # Retornos explícitos → None o self.command(event).
    def dispatch(self,event):
        # Antes de procesar incluso una orden ya encolada se vuelve a comprobar qué escritorio está
        # disponible.
        self.sync_desktop()
        # Entra en esta rama si se cumple «self.access != 'desktop'».
        if self.access!='desktop':
            # Entra en esta rama si se cumple «isinstance(event, dict) and event.get('op') == 'exit'». Asigna
            # «True» a «self.closed».
            if isinstance(event,dict) and event.get('op')=='exit':self.closed=True
            # Llama a «self.locked_event» con «event».
            else:self.locked_event(event)
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «isinstance(event, tuple) and event[0] in ('locked_track',
        # 'locked_level')». Termina la función en este punto y devuelve None.
        if isinstance(event,tuple) and event[0] in ('locked_track','locked_level'):return
        # Entra en esta rama si se cumple «isinstance(event, str)». Llama a «self.command» con «c ← event» y
        # devuelve el resultado.
        if isinstance(event,str):return self.command(event)
        # Entra en esta rama si se cumple «isinstance(event, tuple)».
        if isinstance(event,tuple):
            # Asigna a «(op, *args)» la referencia actual de «event».
            op,*args=event
            # Entra en esta rama si se cumple «op == 'command'».
            if op=='command':
                # Entra en esta rama si se cumple «args[0] == 'mode:lsc' and self.mode == 'lsc' and (not
                # self.hidden) and (not self.paused)».
                if args[0]=='mode:lsc' and self.mode=='lsc' and not self.hidden and not self.paused:
                    # Invierte el valor lógico de «self.typing». Asigna el resultado a «self.typing».
                    self.typing=not self.typing
                    # Llama a «self.configure» sin pasar argumentos.
                    self.configure()
                # Llama a «self.command» con «c ← args[0]».
                else:self.command(args[0])
                # Entra en esta rama si se cumple «self.monitor».
                if self.monitor:
                    # El gesto puede completarse entre dos actualizaciones de la vista.
                    # Llama a «next» con «(k for k, v in Shortcut.commands.items() if v…, None». Asigna el
                    # resultado a «key».
                    key=next((k for k,v in Shortcut.commands.items() if v==args[0]),None)
                    # Entra en esta rama si se cumple «key».
                    if key:
                        # Crea un diccionario con «key=key, mode=self.mode, paused=self.paused,
                        # hidden=self.hidden, typing=self.typing». Asigna el resultado a «self.last_shortcut».
                        self.last_shortcut=dict(key=key,mode=self.mode,paused=self.paused,
                                                # Pasa el argumento typing = «self.typing» a «dict».
                                                hidden=self.hidden,typing=self.typing)
            # Si las ramas anteriores fallaron, comprueba «op == 'enter_media' and self.shared and (not
            # self.paused) and sel…».
            elif op=='enter_media' and self.shared and not self.paused and self.keyboard.folded:
                # Llama a «self.engine.toggle_media» con «'levels'».
                self.engine.toggle_media('levels')
                # Llama a «self.select» con «mode ← 'multimedia'».
                self.select('multimedia')
                # Llama a «self.note» con «s ← 'Niveles'».
                self.note('Niveles')
            # Si las ramas anteriores fallaron, comprueba «op == 'keyboard_click' and self.keyboard.active and
            # (args[0] is n…».
            elif (op=='keyboard_click' and self.keyboard.active and args[0] is not None
                  # Continúa la expresión de Session.dispatch con «and (not self.keyboard.folded or
                  # self.settings['keyboard_auto'])):».
                  and (not self.keyboard.folded or self.settings['keyboard_auto'])):
                # Construye una tupla a partir de «(round(v * (n - 1)) for v, n in zip(*args))». Asigna el
                # resultado a «xy».
                xy=tuple(round(v*(n-1)) for v,n in zip(*args))
                # Invierte el valor lógico de «self.keyboard.folded». Asigna el resultado a «was_open».
                was_open=not self.keyboard.folded
                # Llama a «self.keyboard.clicked» con «xy, time.monotonic()».
                self.keyboard.clicked(xy,time.monotonic())
                # Entra en esta rama si se cumple «was_open and self.keyboard.folded». Llama a «self.select»
                # con «mode ← 'mouse'».
                if was_open and self.keyboard.folded:self.select('mouse')
            # Si las ramas anteriores fallaron, comprueba «op == 'stop_typing' and self.typing and (self.mode
            # == 'lsc')».
            elif op=='stop_typing' and self.typing and self.mode=='lsc':
                # Asigna «False» a «self.typing».
                self.typing=False
                # Llama a «self.configure» sin pasar argumentos.
                self.configure()
                # Llama a «self.note» con «s ← 'Escritura detenida · mouse activo'».
                self.note('Escritura detenida · mouse activo')
            # Si las ramas anteriores fallaron, comprueba «op == 'rotate' and self.cad and (not self.hidden)
            # and (not self.p…».
            elif op=='rotate' and self.cad and not self.hidden and not self.paused:
                # Llama a «self.deliver» con «'main', {'rotate': args}».
                self.deliver('main',{'rotate':args})
            # Si las ramas anteriores fallaron, comprueba «op == 'text' and self.typing and (self.mode ==
            # 'lsc') and (not se…».
            elif op=='text' and self.typing and self.mode=='lsc' and not self.paused and not self.hidden:
                # Llama a «self.deliver» con «'main', {'insert': args[0]}».
                self.deliver('main',{'insert':args[0]})
            # Si las ramas anteriores fallaron, comprueba «self.media_enabled and (not self.paused)».
            elif self.media_enabled and not self.paused:
                # Entra en esta rama si se cumple «op == 'adjust'». Llama a «self.levels.change» con «*args,
                # relative=True».
                if op=='adjust':self.levels.change(*args,relative=True)
                # Si las ramas anteriores fallaron, comprueba «op == 'level_end'».
                elif op=='level_end':
                    # Llama a «self.levels.finish» con «args[0]».
                    self.levels.finish(args[0])
                    # Llama a «self.note» con «s ← 'Nivel fijado' if args[0] else 'Ajuste cancel…».
                    self.note('Nivel fijado' if args[0] else 'Ajuste cancelado')
                # Si las ramas anteriores fallaron, comprueba «op == 'transport'». Llama a «self.transport»
                # con «action ← args[0]».
                elif op=='transport':self.transport(args[0])
                # Si las ramas anteriores fallaron, comprueba «op == 'submode'».
                elif op=='submode':
                    # Deja «self.nav_report» y «self.nav_pending» sin un valor activo (None).
                    self.nav_report=self.nav_pending=None
                    # Llama a «self.note» con «s ← {'levels': 'Niveles', 'arrows': 'Flechas', 'p…».
                    self.note({'levels':'Niveles','arrows':'Flechas','player':'Reproductor'}[args[0]])
                # Si las ramas anteriores fallaron, comprueba «op == 'navigate'». Llama a «self.navigate» con
                # «action ← args[0]».
                elif op=='navigate':self.navigate(args[0])
                # Combina «time.monotonic()» y «self.settings['overlay_seconds']». Asigna el resultado a
                # «self.until».
                self.until=time.monotonic()+self.settings['overlay_seconds']
            # Termina la función en este punto y devuelve None.
            return
        # Lee la clave «'op'» de «event». Si falta, obtiene None. Asigna el resultado a «op». Llamadas de esta
        # línea → event.get('op').
        op=event.get('op')
        # Lee la clave «'v'» de «event». Si falta, obtiene None. Asigna el resultado a «v». Llamadas de esta
        # línea → event.get('v').
        v=event.get('v')
        # Entra en esta rama si se cumple «op == 'ready'». Asigna «True» a «self.refresh».
        if op=='ready':self.refresh=True
        # Solo la ventana principal visible puede solicitar que se use el actualizador.
        elif op=='updates' and event.get('role')=='main' and not self.hidden:
            # Llama a «self.updates.request» con «v».
            self.updates.request(v)
            # Asigna «True» a «self.refresh».
            self.refresh=True
        # Si las ramas anteriores fallaron, comprueba «op == 'signin' and v in ('hello', 'voice', 'try_voice')
        # and (sys.…».
        elif op=='signin' and v in ('hello','voice','try_voice') and sys.platform=='win32':
            # Llama a «self.deliver» con «'main', {'signinStatus': open_signin(v)}».
            self.deliver('main',{'signinStatus':open_signin(v)})
        # Si las ramas anteriores fallaron, comprueba «op == 'mode'». Llama a «self.select» con «mode ← v».
        elif op=='mode':self.select(v)
        # Si las ramas anteriores fallaron, comprueba «op == 'pause'». Llama a «self.command» con «c ←
        # 'pause'».
        elif op=='pause':self.command('pause')
        # Si las ramas anteriores fallaron, comprueba «op == 'hide'». Llama a «self.command» con «c ←
        # 'toggle_window'».
        elif op=='hide':self.command('toggle_window')
        # Si las ramas anteriores fallaron, comprueba «op == 'monitor' and (not self.hidden) and (not
        # self.click_panel)».
        elif op=='monitor' and not self.hidden and not self.click_panel:
            # Convierte el resultado en verdadero o falso mediante «bool» con «v». Asigna el resultado a
            # «self.monitor».
            self.monitor=bool(v)
            # Deja «self.last_shortcut» sin un valor activo (None).
            self.last_shortcut=None
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
            # Entra en esta rama si se cumple «self.monitor and self.engine.snapshot()['camera'] in ('off',
            # 'error')».
            if self.monitor and self.engine.snapshot()['camera'] in ('off','error'):
                # Llama a «self.engine.start» sin pasar argumentos.
                self.engine.start()
        # Si las ramas anteriores fallaron, comprueba «op == 'test_mouse' and self.mode == 'mouse' and (not
        # self.hidden)…».
        elif op=='test_mouse' and self.mode=='mouse' and not self.hidden and not self.monitor:
            # Convierte el resultado en verdadero o falso mediante «bool» con «v». Asigna el resultado a
            # «self.click_panel».
            self.click_panel=bool(v)
            # Asigna «False» a «self.cad».
            self.cad=False
            # Entra en esta rama si se cumple «not self.click_panel». Asigna «False» a «self.testing».
            if not self.click_panel:self.testing=False
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
            # Entra en esta rama si se cumple «self.click_panel and self.engine.snapshot()['camera'] in
            # ('off', 'error')».
            if self.click_panel and self.engine.snapshot()['camera'] in ('off','error'):
                # Llama a «self.engine.start» sin pasar argumentos.
                self.engine.start()
        # Si las ramas anteriores fallaron, comprueba «op == 'confirm_phone' and self.remote and
        # self.engine.phone».
        elif op=='confirm_phone' and self.remote and self.engine.phone:
            # Llama a «self.engine.phone.confirm» con «v».
            self.engine.phone.confirm(v)
        # Si las ramas anteriores fallaron, comprueba «op == 'phone' and self.engine.snapshot()['camera'] in
        # ('off', 'er…».
        elif op=='phone' and self.engine.snapshot()['camera'] in ('off','error'):
            # La cámara del celular controla el mismo mouse que la webcam.
            # Importa addresses desde application.phone.
            from application.phone import addresses
            # Llama a «addresses» sin pasar argumentos. Asigna el resultado a «self.addresses».
            self.addresses=addresses()
            # Llama a «self.select» con «mode ← 'mouse'».
            self.select('mouse')
            # Evalúa la comparación «v.get('test') is True». Asigna el resultado a «self.testing».
            self.testing=v.get('test') is True
            # Asigna a «self.click_panel» la referencia actual de «self.testing».
            self.click_panel=self.testing
            # Entra en esta rama si se cumple «self.testing». Asigna «False» a «self.monitor».
            if self.testing:self.monitor=False
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
            # Llama a «self.engine.start» con «v['source']». Asigna el resultado a «self.remote».
            self.remote=self.engine.start(v['source'])
        # Si las ramas anteriores fallaron, comprueba «op == 'camera'».
        elif op=='camera':
            # Entra en esta rama si se cumple «self.engine.snapshot()['camera'] in ('off', 'error')». Llama a
            # «self.engine.start» sin pasar argumentos.
            if self.engine.snapshot()['camera'] in ('off','error'):self.engine.start()
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Asigna «False» a «self.typing» y «self.monitor» y «self.testing» y «self.click_panel».
                self.typing=self.monitor=self.testing=self.click_panel=False
                # Deja «self.last_shortcut» sin un valor activo (None).
                self.last_shortcut=None
                # Llama a «self.configure» sin pasar argumentos.
                self.configure()
                # Llama a «self.engine.stop» sin pasar argumentos.
                self.engine.stop()
        # Si las ramas anteriores fallaron, comprueba «op == 'settings'».
        elif op=='settings':
            # Llama a «save_settings» con «settings ← {**self.settings, **v}». Asigna el resultado a
            # «self.settings».
            self.settings=save_settings({**self.settings,**v})
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
        # Si las ramas anteriores fallaron, comprueba «op == 'typing' and self.mode == 'lsc' and (not
        # self.hidden) and (…».
        elif op=='typing' and self.mode=='lsc' and not self.hidden and not self.paused:
            # Convierte el resultado en verdadero o falso mediante «bool» con «v». Asigna el resultado a
            # «self.typing».
            self.typing=bool(v)
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
        # Si las ramas anteriores fallaron, comprueba «op in ('key', 'fold_keyboard', 'move_keyboard',
        # 'open_keyboard') …».
        elif op in ('key','fold_keyboard','move_keyboard','open_keyboard') and self.shared and not self.paused:
            # Entra en esta rama si se cumple «not self.keyboard.active». Termina la función en este punto y
            # devuelve None.
            if not self.keyboard.active:return
            # Entra en esta rama si se cumple «op == 'open_keyboard'».
            if op=='open_keyboard':
                # Entra en esta rama si se cumple «self.keyboard.folded». Llama a «self.select» con «mode ←
                # 'keyboard'».
                if self.keyboard.folded:self.select('keyboard')
                # Asigna «True» a «self.refresh».
                self.refresh=True
                # Termina la función en este punto y devuelve None.
                return
            # Entra en esta rama si se cumple «self.keyboard.folded». Termina la función en este punto y
            # devuelve None.
            if self.keyboard.folded:return
            # Entra en esta rama si se cumple «op == 'fold_keyboard'». Llama a «self.select» con «mode ←
            # 'mouse'».
            if op=='fold_keyboard':self.select('mouse')
            # Si las ramas anteriores fallaron, comprueba «op == 'move_keyboard'». Llama a
            # «self.keyboard.move» sin pasar argumentos.
            elif op=='move_keyboard':self.keyboard.move()
            # Llama a «send_key» con «value ← v».
            else:send_key(v)
            # Asigna «True» a «self.refresh».
            self.refresh=True
        # Si las ramas anteriores fallaron, comprueba «op == 'cad'».
        elif op=='cad':
            # Convierte el resultado en verdadero o falso mediante «bool» con «v». Asigna el resultado a
            # «self.cad».
            self.cad=bool(v)
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
        # Si las ramas anteriores fallaron, comprueba «op == 'clear_files'».
        elif op=='clear_files':
            # Usa «[]». Asigna el resultado a «self.files».
            self.files=[]
            # Llama a «self.deliver» con «'main', {'files': []}».
            self.deliver('main',{'files':[]})
        # Si las ramas anteriores fallaron, comprueba «op == 'attach'».
        elif op=='attach':
            # Importa pick_attachment desde application.desktop.system_io.
            from application.desktop.system_io import pick_attachment
            # Importa Path desde pathlib.
            from pathlib import Path
            # Entra en esta rama si se cumple «len(self.files) >= 8». Termina la función en este punto y
            # devuelve None.
            if len(self.files)>=8:return
            # Llama a «pick_attachment» sin pasar argumentos. Asigna el resultado a «selected».
            selected=pick_attachment()
            # Entra en esta rama si se cumple «selected and selected not in self.files». Agrega a «self.files»
            # el valor «selected». Llamadas de esta línea → self.files.append(selected).
            if selected and selected not in self.files:self.files.append(selected)
            # Llama a «self.deliver» con «'main', {'files': [Path(p).name for p in self.files]}».
            self.deliver('main',{'files':[Path(p).name for p in self.files]})
        # Si las ramas anteriores fallaron, comprueba «op == 'report'».
        elif op=='report':
            # Llama a «build_report» con «category ← v['category'], title ← v['title'], details ←
            # v['details'], mode ← self.mode». Asigna el resultado a «report».
            report=build_report(v['category'],v['title'],v['details'],self.mode)
            # Entra en esta rama si se cumple «v.get('github')». Llama a «webbrowser.open» con
            # «issue_url(report)».
            if v.get('github'):webbrowser.open(issue_url(report))
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Llama a «save_report» con «report, files ← self.files».
                save_report(report,self.files)
                # Usa «[]». Asigna el resultado a «self.files».
                self.files=[]
                # Llama a «self.note» con «s ← 'Borrador guardado en VisualControl/outbox.'».
                self.note('Borrador guardado en VisualControl/outbox.')
        # Si las ramas anteriores fallaron, comprueba «op == 'player_source' and self.media_enabled and (v ==
        # '' or v in…».
        elif op=='player_source' and self.media_enabled and (v=='' or v in self.player.sources):
            # Asigna a «self.player.source» la referencia actual de «v».
            self.player.source=v
            # Asigna «''» a «self.player.error».
            self.player.error=''
            # Asigna «True» a «self.refresh».
            self.refresh=True
        # Si las ramas anteriores fallaron, comprueba «op == 'multimedia' and self.media_enabled and (not
        # self.paused)».
        elif op=='multimedia' and self.media_enabled and not self.paused:
            # Entra en esta rama si se cumple «v in ('toggle', 'levels', 'arrows', 'player')».
            if v in ('toggle','levels','arrows','player'):
                # Llama a «self.levels.finish» con «False».
                self.levels.finish(False)
                # Llama a «self.engine.toggle_media» con «None if v == 'toggle' else v».
                self.engine.toggle_media(None if v=='toggle' else v)
                # Deja «self.nav_report» y «self.nav_pending» sin un valor activo (None).
                self.nav_report=self.nav_pending=None
            # Si las ramas anteriores fallaron, comprueba «v in ('prev', 'next', 'play', 'rewind', 'forward',
            # 'list')». Llama a «self.transport» con «action ← v».
            elif v in ('prev','next','play','rewind','forward','list'):self.transport(v)
            # Si las ramas anteriores fallaron, comprueba «v in ('arrow_left', 'arrow_right')». Llama a
            # «self.navigate» con «action ← v».
            elif v in ('arrow_left','arrow_right'):self.navigate(v)
            # Si las ramas anteriores fallaron, comprueba «isinstance(v, dict) and (not
            # self.engine.snapshot().get('side'))».
            elif isinstance(v,dict) and not self.engine.snapshot().get('side'):
                # Llama a «self.levels.change» con «v['key'], v['value']».
                self.levels.change(v['key'],v['value'])
            # Combina «time.monotonic()» y «self.settings['overlay_seconds']». Asigna el resultado a
            # «self.until».
            self.until=time.monotonic()+self.settings['overlay_seconds']
            # Asigna «True» a «self.refresh».
            self.refresh=True
        # Si las ramas anteriores fallaron, comprueba «op == 'exit'». Asigna «True» a «self.closed».
        elif op=='exit':self.closed=True

    # Session.navigate — Registra la ventana inicial, envía la tecla y deja pendiente una comprobación sin
    # bloquear la cámara.
    # Parámetro action → acción solicitada.
    # Puede modificar self.nav_total, self.nav_pending, self.nav_report, self.refresh.
    # Llamadas directas según la ruta que se tome → action.endswith, foreground, dict, send_key,
    # self.nav_report.update, str, time.monotonic.
    # Retornos explícitos → None.
    def navigate(self,action):
        # Evalúa la comparación «action in ('tab_left', 'tab_right', 'app_left', 'app_right')». Asigna el
        # resultado a «switching».
        switching=action in ('tab_left','tab_right','app_left','app_right')
        # Entra en esta rama si se cumple «action not in ('arrow_left', 'arrow_right') and (not (self.hidden
        # and switching))». Termina la función en este punto y devuelve None.
        if action not in ('arrow_left','arrow_right') and not (self.hidden and switching):return
        # Elige «'Left' if action.endswith('left') else 'Right'» si se cumple «not switching» y en otro caso
        # usa «action». Asigna el resultado a «key».
        key=('Left' if action.endswith('left') else 'Right') if not switching else action
        # El diagnóstico toma como referencia la ventana anterior a la combinación de teclas.
        before=foreground()
        # Suma o incorpora «1» y actualiza «self.nav_total».
        self.nav_total+=1
        # Deja «self.nav_pending» sin un valor activo (None).
        self.nav_pending=None
        # Crea un diccionario con «action=action, total=self.nav_total, result='enviando', before=before[1],
        # after=''». Asigna el resultado a «self.nav_report».
        self.nav_report=dict(action=action,total=self.nav_total,result='enviando',before=before[1],after='')
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «send_key» con «value ← key».
            send_key(key)
        # Atiende «OSError» en esta rama.
        except OSError as exc:
            # Actualiza los campos de «self.nav_report» con «result='rechazado', after=str(exc)». Llamadas de
            # esta línea → self.nav_report.update(result='rechazado', after=str(exc)).
            self.nav_report.update(result='rechazado',after=str(exc))
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Asigna «'enviado'» a «self.nav_report['result']».
            self.nav_report['result']='enviado'
            # Entra en esta rama si se cumple «switching». Usa «(before, time.monotonic() + 0.65)». Asigna el
            # resultado a «self.nav_pending».
            if switching:self.nav_pending=(before,time.monotonic()+.65)
        # Asigna «True» a «self.refresh».
        self.refresh=True

    # Session.check_navigation — Compara ventana y título después de enviar la orden. Un título distinto es
    # solo un indicio de cambio de pestaña.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.nav_pending, self.refresh.
    # Llamadas directas según la ruta que se tome → foreground, self.nav_report['action'].startswith,
    # self.nav_report.update, after[1].startswith.
    # Retornos explícitos → None.
    def check_navigation(self,now):
        # Entra en esta rama si se cumple «not self.nav_pending». Termina la función en este punto y devuelve
        # None.
        if not self.nav_pending:return
        # Asigna a «(before, deadline)» la referencia actual de «self.nav_pending».
        before,deadline=self.nav_pending
        # Llama a «foreground» sin pasar argumentos. Asigna el resultado a «after».
        after=foreground()
        # Las pestañas de un navegador comparten ventana. El título es solo un indicio.
        # Entra en esta rama si se cumple «self.nav_report['action'].startswith('tab_')».
        if self.nav_report['action'].startswith('tab_'):
            # Evalúa de izquierda a derecha «before[0] and before[0] == after[0]» hasta el primer valor falso.
            # Asigna el resultado a «same_window».
            same_window=before[0] and before[0]==after[0]
            # Entra en esta rama si se cumple «same_window and before[1] and after[1] and (before[1] !=
            # after[1])».
            if same_window and before[1] and after[1] and before[1]!=after[1]:
                # Actualiza los campos de «self.nav_report» con «result='titulo', after=after[1]». Llamadas de
                # esta línea → self.nav_report.update(result='titulo', after=after[1]).
                self.nav_report.update(result='titulo',after=after[1])
            # Si las ramas anteriores fallaron, comprueba «now >= deadline or not same_window».
            elif now>=deadline or not same_window:
                # Actualiza los campos de «self.nav_report» con «result='sin_verificar', after=after[1]».
                # Llamadas de esta línea → self.nav_report.update(result='sin_verificar', after=after[1]).
                self.nav_report.update(result='sin_verificar',after=after[1])
            # Termina la función en este punto y devuelve None.
            else:return
        # Si las ramas anteriores fallaron, comprueba «before[0] and after[0] and (before[0] != after[0])».
        elif before[0] and after[0] and before[0]!=after[0]:
            # Elige «'foco_overlay'» si se cumple «after[1].startswith(('VC · ', 'Visual Control'))» y en otro
            # caso usa «'cambio'». Asigna el resultado a «result».
            result='foco_overlay' if after[1].startswith(('VC · ','Visual Control')) else 'cambio'
            # Actualiza los campos de «self.nav_report» con «result=result, after=after[1]». Llamadas de esta
            # línea → self.nav_report.update(result=result, after=after[1]).
            self.nav_report.update(result=result,after=after[1])
        # Si las ramas anteriores fallaron, comprueba «now >= deadline».
        elif now>=deadline:
            # Actualiza los campos de «self.nav_report» con «result='sin_cambio' if before[0] and after[0]
            # else…, after=after[1]». Llamadas de esta línea → self.nav_report.update(result='sin_cambio' if
            # before[0] and after[0] else…, after=after[1]).
            self.nav_report.update(result='sin_cambio' if before[0] and after[0] else 'sin_verificar',after=after[1])
        # Termina la función en este punto y devuelve None.
        else:return
        # Deja «self.nav_pending» sin un valor activo (None).
        self.nav_pending=None
        # Asigna «True» a «self.refresh».
        self.refresh=True

    # Session.tick — Toma la instantánea, decide qué ventanas deben verse y entrega solo los datos que
    # necesita cada una.
    # Parámetro now → instante actual en segundos para comparar duraciones.
    # Puede modificar self.last_windows, self.keyboard_rect, self.refresh, self.resume_camera, self.remote,
    # self.hidden, self.typing, self.testing, self.click_panel, self.until, self.previous.
    # Llamadas directas según la ruta que se tome → self.sync_desktop, self.deliver, set,
    # self.engine.snapshot, self.engine.start, self.check_navigation, self.configure, self.levels.finish,
    # s.get, edge, self.keyboard.reset, self.keyboard.fold, self.keyboard.poll, self.select,
    # self.engine.set_keyboard_open, windows.add, windows.update, sorted, keyboard_bounds, dict,
    # self.levels.values.copy, list, self.levels.errors.values, getattr, any, getattr(self, 'previous',
    # {}).get, old.get, old.get('s', {}).get.
    # Retornos explícitos → None.
    def tick(self,now):
        # Llama a «self.sync_desktop» sin pasar argumentos.
        self.sync_desktop()
        # Entra en esta rama si se cumple «self.access != 'desktop'».
        if self.access!='desktop':
            # Entra en esta rama si se cumple «self.last_windows».
            if self.last_windows:
                # Llama a «self.deliver» con «'windows', []».
                self.deliver('windows',[])
                # Construye un conjunto sin elementos. Asigna el resultado a «self.last_windows». Llamadas de
                # esta línea → set().
                self.last_windows=set()
                # Deja «self.keyboard_rect» sin un valor activo (None).
                self.keyboard_rect=None
            # Asigna «False» a «self.refresh».
            self.refresh=False
            # Termina la función en este punto y devuelve None.
            return
        # Llama a «self.engine.snapshot» sin pasar argumentos. Asigna el resultado a «s».
        s=self.engine.snapshot()
        # Entra en esta rama si se cumple «self.resume_camera and s['camera'] != 'stopping'».
        if self.resume_camera and s['camera']!='stopping':
            # Entra en esta rama si se cumple «s['camera'] in ('off', 'error')».
            if s['camera'] in ('off','error'):
                # Entra en esta rama si se cumple «self.engine.start()». Asigna «False» a
                # «self.resume_camera».
                if self.engine.start():self.resume_camera=False
            # Asigna «False» a «self.resume_camera».
            else:self.resume_camera=False
        # Llama a «self.check_navigation» con «now».
        self.check_navigation(now)
        # Entra en esta rama si se cumple «self.remote and s['camera'] in ('off', 'error')».
        if self.remote and s['camera'] in ('off','error'):
            # Asigna «False» a «self.remote».
            self.remote=False
            # Asigna «False» a «self.hidden» y «self.typing» y «self.testing» y «self.click_panel».
            self.hidden=self.typing=self.testing=self.click_panel=False
            # Llama a «self.configure» sin pasar argumentos.
            self.configure()
        # Entra en esta rama si se cumple «self.levels and s['camera'] in ('off', 'error', 'stopping')».
        if self.levels and s['camera'] in ('off','error','stopping'):
            # Llama a «self.levels.finish» con «False».
            self.levels.finish(False)
        # Entra en esta rama si se cumple «self.shared and self.media_enabled and (not self.paused) and
        # (s.get('side') or edge())».
        if self.shared and self.media_enabled and not self.paused and (s.get('side') or edge()):
            # Combina «now» y «self.settings['overlay_seconds']». Asigna el resultado a «self.until».
            self.until=now+self.settings['overlay_seconds']
        # Evalúa de izquierda a derecha «self.shared and (not self.paused)» hasta el primer valor falso.
        # Asigna el resultado a «active».
        active=self.shared and not self.paused
        # Entra en esta rama si se cumple «active != self.keyboard.active».
        if active!=self.keyboard.active:
            # Llama a «self.keyboard.reset» con «active».
            self.keyboard.reset(active)
            # Entra en esta rama si se cumple «active and self.mode != 'keyboard'». Llama a
            # «self.keyboard.fold» con «now».
            if active and self.mode!='keyboard':self.keyboard.fold(now)
        # Evalúa de izquierda a derecha «self.media_enabled and (s.get('sub') in ('arrows', 'player') or s…»
        # hasta el primer valor falso. Asigna el resultado a «exclusive».
        exclusive=self.media_enabled and (s.get('sub') in ('arrows','player') or s.get('side') or s.get('level_hint') or s.get('pinch'))
        # Entra en esta rama si se cumple «active and (not exclusive) and (not self.keyboard.folded or
        # self.settings['keyboard_aut…».
        if active and not exclusive and (not self.keyboard.folded or self.settings['keyboard_auto']):
            # Invierte el valor lógico de «self.keyboard.folded». Asigna el resultado a «was_open».
            was_open=not self.keyboard.folded
            # Llama a «self.keyboard.poll» con «now».
            self.keyboard.poll(now)
            # Entra en esta rama si se cumple «was_open and self.keyboard.folded». Llama a «self.select» con
            # «mode ← 'mouse'».
            if was_open and self.keyboard.folded:self.select('mouse')
            # Entra en esta rama si se cumple «not self.keyboard.folded and self.mode != 'keyboard'».
            if not self.keyboard.folded and self.mode!='keyboard':
                # Llama a «self.select» con «mode ← 'keyboard'».
                self.select('keyboard')
        # Llama a «self.engine.set_keyboard_open» con «active and (not self.keyboard.folded)».
        self.engine.set_keyboard_open(active and not self.keyboard.folded)
        # Elige «set()» si se cumple «self.hidden» y en otro caso usa «{'main'}». Asigna el resultado a
        # «windows».
        windows=set() if self.hidden else {'main'}
        # Entra en esta rama si se cumple «self.hidden and (not self.paused)».
        if self.hidden and not self.paused:
            # Entra en esta rama si se cumple «active».
            if active:
                # Agrega a «windows» el valor «'keyboard'». Llamadas de esta línea → windows.add('keyboard').
                windows.add('keyboard')
                # Entra en esta rama si se cumple «self.keyboard.folded and self.media_enabled».
                if self.keyboard.folded and self.media_enabled:
                    # Agrega a «windows» el valor «'navigation'». Llamadas de esta línea →
                    # windows.add('navigation').
                    windows.add('navigation')
                    # Entra en esta rama si se cumple «now < self.until». Llama a «windows.update» con
                    # «('brightness', 'volume')».
                    if now<self.until:windows.update(('brightness','volume'))
        # Si Windows ya asignó Ctrl+Alt+V a otra aplicación, conservar una salida visible.
        # Entra en esta rama si se cumple «self.hidden and (s.get('ctrl') or not self.hotkeys.can_hide)».
        if self.hidden and (s.get('ctrl') or not self.hotkeys.can_hide):
            # Agrega a «windows» el valor «'shortcuts'». Llamadas de esta línea → windows.add('shortcuts').
            windows.add('shortcuts')
        # Entra en esta rama si se cumple «windows != self.last_windows».
        if windows!=self.last_windows:
            # Llama a «self.deliver» con «'windows', sorted(windows)».
            self.deliver('windows',sorted(windows))
            # Asigna a «self.last_windows» la referencia actual de «windows».
            self.last_windows=windows
            # Asigna «True» a «self.refresh».
            self.refresh=True
        # Entra en esta rama si se cumple «'keyboard' in windows».
        if 'keyboard' in windows:
            # Llama a «keyboard_bounds» con «area ← self.keyboard.area, side ← self.keyboard.side, folded ←
            # self.keyboard.folded». Asigna el resultado a «rect».
            rect=keyboard_bounds(self.keyboard.area,self.keyboard.side,self.keyboard.folded)
            # Entra en esta rama si se cumple «rect != self.keyboard_rect».
            if rect!=self.keyboard_rect:
                # Llama a «self.deliver» con «'keyboard_bounds', rect».
                self.deliver('keyboard_bounds',rect)
                # Asigna a «self.keyboard_rect» la referencia actual de «rect».
                self.keyboard_rect=rect
                # Asigna «True» a «self.refresh».
                self.refresh=True
        # Deja «self.keyboard_rect» sin un valor activo (None).
        else:self.keyboard_rect=None
        # Agrupa 21 entradas en un diccionario. Asigna el resultado a «state».
        state={'version':VERSION,'update':self.updates.state,'lsc_enabled':LSC_ENABLED,'folded':self.keyboard.folded,
               # Guarda en la clave «'player'» el valor «{'sources': self.player.sources, 'source':
               # self.player.source, 'e…».
               'player':{'sources':self.player.sources,'source':self.player.source,'error':self.player.error},
               # Guarda en la clave «'last_shortcut'» el valor «self.last_shortcut».
               'nav_report':dict(self.nav_report) if self.nav_report else None,'dock':self.keyboard.side,'addresses':self.addresses,'mode':self.mode,'monitor':self.monitor,'last_shortcut':self.last_shortcut,
               # Guarda en la clave «'cfg'» el valor «self.settings».
               'click_panel':self.click_panel,'testing':self.testing,'paused':self.paused,'typing':self.typing,'s':s,'cfg':self.settings,
               # Guarda en la clave «'levels'» el valor «self.levels.values.copy() if self.levels else {}».
               'hotkey':self.hotkeys.can_hide,'levels':self.levels.values.copy() if self.levels else {},
               # Guarda en la clave «'errors'» el valor «list(self.levels.errors.values()) if self.levels else
               # []».
               'errors':list(self.levels.errors.values()) if self.levels else [],
               # Guarda en la clave «'message'» el valor «self.message if now < self.message_until else ''».
               'message':self.message if now<self.message_until else ''}
        # Recorre «windows» y asigna cada elemento a «win».
        for win in windows:
            # Evalúa la comparación «state != getattr(self, 'previous', None)». Asigna el resultado a
            # «changed».
            changed=state!=getattr(self,'previous',None)
            # Entra en esta rama si se cumple «win == 'navigation'».
            if win=='navigation':
                # Llama a «any» con «(getattr(self, 'previous', {}).get(k) != stat…». Asigna el resultado a
                # «changed».
                changed=any(getattr(self,'previous',{}).get(k)!=state[k] for k in ('nav_report','s','levels','message','player'))
            # Si las ramas anteriores fallaron, comprueba «win != 'main'».
            elif win!='main':
                # Lee un atributo por su nombre mediante «getattr» con «self, 'previous', {}». Asigna el
                # resultado a «old».
                old=getattr(self,'previous',{})
                # Evalúa de izquierda a derecha «any((old.get(k) != state[k] for k in ('levels', 'folded',
                # 'dock',…» hasta el primer valor verdadero. Asigna el resultado a «changed».
                changed=any(old.get(k)!=state[k] for k in ('levels','folded','dock','message')) or any(
                    # Completa la expresión con «old.get('s',{}).get(k)!=s.get(k) for k in
                    # ('sub','side','ctrl','p…». Llamadas de esta línea → old.get('s', {}).get(k).
                    old.get('s',{}).get(k)!=s.get(k) for k in ('sub','side','ctrl','progress','candidate','accepted','letter','nav','app_chord'))
            # Entra en esta rama si se cumple «self.refresh or changed».
            if self.refresh or changed:
                # Llama a «self.deliver» con «win, state».
                self.deliver(win,state)
        # Asigna a «self.previous» la referencia actual de «state».
        self.previous=state
        # Asigna «False» a «self.refresh».
        self.refresh=False

    # Session.run — Consume eventos en serie y coordina el cierre de los servicios y una instalación
    # solicitada.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.closed.
    # Llamadas directas según la ruta que se tome → self.updates.on_start, self.settings.get, self.events.get,
    # max, time.monotonic, self.dispatch, self.note, str, self.tick, self.updates.cancel.set,
    # self.keyboard.close, self.engine.stop, self.hotkeys.close, self.voice.close.
    # Al terminar normalmente devuelve None.
    def run(self):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «self.updates.on_start» con «self.settings.get('auto_updates', True) and s…».
            self.updates.on_start(self.settings.get('auto_updates',True) and self.access=='desktop')
            # Asigna «0» a «next_tick».
            next_tick=0
            # Repite el bloque mientras se cumpla «not self.closed».
            while not self.closed:
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                try:
                    # Llama a «self.events.get» con «timeout=max(0, next_tick - time.monotonic())». Asigna el
                    # resultado a «evt».
                    evt=self.events.get(timeout=max(0,next_tick-time.monotonic()))
                    # Llama a «self.dispatch» con «event ← evt».
                    self.dispatch(evt)
                # Atiende «queue.Empty» en esta rama. Deja esta rama sin acciones adicionales.
                except queue.Empty:pass
                # Atiende «Exception» en esta rama. Llama a «self.note» con «s ← str(exc)».
                except Exception as exc:self.note(str(exc))
                # Lee segundos en un reloj que solo avanza mediante «time.monotonic». Asigna el resultado a
                # «now».
                now=time.monotonic()
                # Entra en esta rama si se cumple «now >= next_tick or self.refresh».
                if now>=next_tick or self.refresh:
                    # Entra en esta rama si se cumple «self.updates.state['status'] == 'launching'».
                    if self.updates.state['status']=='launching':
                        # Asigna «True» a «self.closed».
                        self.closed=True
                        # Abandona el bucle más cercano.
                        break
                    # Llama a «self.tick» con «now».
                    self.tick(now)
                    # Entra en esta rama si se cumple «self.keyboard.active». Combina «now» y «0.03». Asigna
                    # el resultado a «next_tick».
                    if self.keyboard.active:next_tick=now+.03
                    # Combina «now» y «0.06 if (self.mode == 'mouse' or self.monitor) and (not self.hidden)
                    # else 0.12». Asigna el resultado a «next_tick».
                    else:next_tick=now+(.06 if (self.mode=='mouse' or self.monitor) and not self.hidden else .12)
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Llama a «self.updates.cancel.set» sin pasar argumentos.
            self.updates.cancel.set()
            # Llama a «self.keyboard.close» sin pasar argumentos.
            self.keyboard.close()
            # Llama a «self.engine.stop» con «wait=True».
            self.engine.stop(wait=True)
            # Llama a «self.hotkeys.close» sin pasar argumentos.
            self.hotkeys.close()
            # Llama a «self.voice.close» sin pasar argumentos.
            self.voice.close()
            # Entra en esta rama si se cumple «self.levels». Asigna «True» a «self.levels.closed».
            if self.levels:self.levels.closed=True


# serve — Conecta el proceso Python con el anfitrión alternativo por entrada y salida estándar.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → ctypes.windll.user32.SetProcessDPIAware, Session,
# threading.Thread(target=listen, daemon=True).start, threading.Thread, session.run.
# Al terminar normalmente devuelve None.
def serve():
    # Carga threading para usarlo en este ámbito.
    import threading
    # Entra en esta rama si se cumple «sys.platform == 'win32'».
    if sys.platform=='win32':
        # Tauri recibe coordenadas físicas del monitor principal.
        # Carga ctypes para usarlo en este ámbito.
        import ctypes
        # Llama a «ctypes.windll.user32.SetProcessDPIAware» sin pasar argumentos.
        ctypes.windll.user32.SetProcessDPIAware()
    # serve.write — Serializa una respuesta junto con el destino para que el anfitrión la enrute.
    # Parámetro win → ventana de la interfaz.
    # Parámetro data → datos de entrada.
    # Llamadas directas según la ruta que se tome → print, json.dumps.
    # Al terminar normalmente devuelve None.
    def write(win,data):
        # Escribe en la salida «json.dumps([win, data], ensure_ascii=True, al…, flush=True». Llamadas de esta
        # línea → print(json.dumps([win, data], ensure_ascii=True, al…, flush=True).
        print(json.dumps([win,data],ensure_ascii=True,allow_nan=False),flush=True)
    # Llama a «Session» con «deliver ← write». Asigna el resultado a «session».
    session=Session(write)
    # serve.listen — Lee solicitudes de la entrada estándar y las coloca en la cola de la sesión.
    # Sin argumentos explícitos.
    # Llamadas directas según la ruta que se tome → session.events.put, json.loads.
    # Al terminar normalmente devuelve None.
    def listen():
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Recorre «sys.stdin» y asigna cada elemento a «line».
            for line in sys.stdin:
                # Acota las instrucciones cuyos errores tratarán las ramas siguientes. Encola el mensaje para
                # el consumidor mediante «session.events.put» con «json.loads(line)».
                try:session.events.put(json.loads(line))
                # Atiende «ValueError» en esta rama. Deja esta rama sin acciones adicionales.
                except ValueError:pass
        # Encola el mensaje para el consumidor mediante «session.events.put» con «{'op': 'exit'}».
        finally:session.events.put({'op':'exit'})
    # Llama a «threading.Thread(target=listen, daemon=True).start» sin pasar argumentos.
    threading.Thread(target=listen,daemon=True).start()
    # Llama a «session.run» sin pasar argumentos.
    session.run()

# Entra en esta rama si se cumple «__name__ == '__main__'». Llama a «serve» sin pasar argumentos.
if __name__=='__main__':serve()
