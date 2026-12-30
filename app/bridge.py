"""Estado compartido por Tauri y la vista local de desarrollo."""
import json
import queue
import sys
import time
import webbrowser
from app import LSC_ENABLED, VERSION
from app.platform_services import GlobalHotkeys,Announcer
from app.preferences import load_settings,save_settings,build_report,save_report,issue_url
from app.state import Mode
from app.updates import Updates
from application.runtime import Runtime
from application.desktop.lock_session import desktop_state, Player, open_signin
from application.controls import Shortcut
from application.desktop.keyboard_dock import KeyboardDock, keyboard_bounds
from application.desktop.system_io import Levels,edge,send_key,foreground

MODES=('mouse','multimedia','keyboard') + (('lsc',) if LSC_ENABLED else ())

# Coordina interfaz, visión y acciones. Mantiene el estado compartido en un hilo de sesión.
class Session:
    # Conecta colas, configuración, cámara, teclado, audio y actualizador.
    def __init__(self,deliver):
        self.deliver=deliver
        self.events=queue.Queue()
        self.updates=Updates()
        self.hotkeys=GlobalHotkeys(self.events)
        self.voice=Announcer()
        self.settings=load_settings()
        from application.phone import addresses
        self.addresses=addresses()
        self.remote=False
        self.engine=Runtime(emit=self.events.put)
        self.access='desktop'
        self.epoch=0
        self.lock_active=False
        self.player=Player()
        self.resume_camera=False
        self.lost_phone=False
        self.levels=None
        self.hidden=self.paused=self.typing=self.closed=False
        self.mode='home'
        self.until=0
        self.last_windows=set()
        self.keyboard=KeyboardDock()
        self.keyboard_rect=None
        self.refresh=True
        self.message=''
        self.message_until=0
        self.files=[]
        self.cad=False
        self.click_panel=False
        self.testing=False
        self.monitor=False
        self.last_shortcut=None
        self.nav_report=None
        self.nav_pending=None
        self.nav_total=0
        self.configure()

    @property
    # Indica cuándo pueden coexistir las herramientas ocultas sin invadir LSC, CAD o las
    # pruebas.
    def shared(self):
        return self.hidden and self.mode!='lsc' and not (self.testing or self.cad)

    @property
    # Restringe las acciones multimedia a su modo.
    def media_enabled(self):
        return self.mode=='multimedia'

    # Usa teclas globales o la sesión de reproducción elegida. La generación descarta órdenes
    # atrasadas.
    def transport(self,action):
        if action in ('prev','next','play') and not self.player.source:
            self.player.error=''
            send_key(action)
            return
        # El identificador de sesión evita actuar sobre otro escritorio si la orden de audio
        # llega tarde.
        token=self.epoch
        allowed=lambda: (self.epoch==token and self.access=='desktop' and self.media_enabled
                         and not self.paused and desktop_state()=='desktop')
        if not self.player.send(action,allowed):
            self.note('Reproductor ocupado. Repite el gesto.')

    # Combina modo, visibilidad y permisos antes de actualizar motor y controles físicos.
    def configure(self):
        self.engine.configure('paused' if self.paused else 'cad' if self.cad else self.mode,
                              dict(self.settings,typing=self.typing and not self.hidden and not self.paused,
                                   testing=self.testing,hidden=self.hidden,
                                   desktop=self.access,lock_active=self.lock_active,epoch=self.epoch,
                                   preview=self.access=='desktop' and not self.hidden and (self.monitor or (self.click_panel and not self.paused))))
        if self.media_enabled and self.levels is None:self.levels=Levels()
        if self.levels and (self.paused or not self.media_enabled or (self.engine.reset and self.access=='desktop')):
            self.levels.finish(False)
        if self.levels:self.levels.active=self.media_enabled and not self.paused and (self.access=='desktop' or self.lock_active)
        self.refresh=True

    # Guarda un aviso transitorio para el siguiente refresco.
    def note(self,s):
        self.message=s
        self.message_until=time.monotonic()+3.5
        self.refresh=True

    # Cambia de modo y reconcilia teclado, cámara y ventanas flotantes.
    def select(self,mode):
        if mode not in (*MODES,'home'):return
        self.cad=False
        self.click_panel=False
        self.testing=False
        self.mode=mode
        if self.hidden and mode in ('mouse','multimedia') and self.keyboard.active:
            self.keyboard.fold(time.monotonic())
        if mode=='keyboard' and self.hidden:
            if not self.keyboard.active:self.keyboard.reset(True)
            self.keyboard.expand()
        self.paused=self.typing=False
        if mode=='multimedia' and not self.hidden and sys.platform=='win32':
            self.transport('list')
        if mode in ('home','lsc'):self.hidden=False
        if mode in MODES:self.voice.announce(Mode(mode),self.settings['feedback'])
        self.until=time.monotonic()+self.settings['overlay_seconds']
        self.configure()

    # Interpreta órdenes globales de visibilidad, pausa y selección.
    def command(self,c):
        if c=='toggle_window':
            self.hidden=not self.hidden
            if self.hidden:self.deliver('main',{'closeGuide':True})
            self.typing=False
            self.until=time.monotonic()+self.settings['overlay_seconds']
            self.configure()
        elif c=='pause':
            self.paused=not self.paused
            self.typing=False
            if self.paused:self.voice.announce(Mode.PAUSED,self.settings['feedback'])
            elif self.mode in MODES:self.voice.announce(Mode(self.mode),self.settings['feedback'])
            self.configure()
        elif c=='cycle_next':
            self.select(MODES[(MODES.index(self.mode)+1)%4] if self.mode in MODES else 'mouse')
        elif c.startswith('mode:'):self.select(c[5:])

    # Al cambiar de escritorio invalida eventos antiguos y limita el control durante el bloqueo.
    def sync_desktop(self):
        access=desktop_state()
        if access==self.access:return
        old=self.access
        if self.levels:self.levels.finish(False)
        self.access=access
        self.epoch+=1
        self.typing=False
        self.nav_pending=self.nav_report=None
        self.keyboard.reset(False)
        camera=self.engine.snapshot()['camera']
        if old=='desktop':
            self.resume_camera=not self.remote and camera in ('on','starting')
            self.lost_phone=self.remote
            self.player.error=''
        eligible=(self.settings['lock_media'] and self.mode=='multimedia' and
                  camera=='on' and not (self.paused or self.testing or self.cad))
        self.lock_active=access=='locked' and eligible
        self.configure()
        if (access=='disconnected' or (access!='desktop' and not eligible)) and camera in ('on','starting'):
            self.engine.stop()
        if access=='desktop':
            self.until=time.monotonic()+self.settings['overlay_seconds']
            if self.player.error:self.note(self.player.error)
            elif self.lost_phone and camera!='on':self.note('Vuelve a conectar la cámara del celular.')
            elif old=='locked':self.note('Sesión recuperada. Control activo.' if not self.paused else 'Sesión recuperada en pausa.')

    # Solo acepta acciones multimedia de la sesión de bloqueo vigente.
    def locked_event(self,event):
        if not self.lock_active or not isinstance(event,tuple) or not event or event[-1]!=self.epoch:return
        if len(event)==4 and event[0]=='locked_level' and event[1] in ('volume','brightness'):
            self.levels.change(event[1],event[2],relative=True)
        elif len(event)==3 and event[0]=='locked_end':
            self.levels.finish(event[1])
        elif len(event)==3 and event[0]=='locked_track':
            token=self.epoch
            self.player.send(event[1],lambda:self.lock_active and self.epoch==token and desktop_state()=='locked')

    # Distingue cadenas de atajos, tuplas del motor y mensajes de la web. Comprueba el acceso
    # antes de tocar Windows.
    def dispatch(self,event):
        # Antes de procesar incluso una orden ya encolada se vuelve a comprobar qué escritorio
        # está disponible.
        self.sync_desktop()
        if self.access!='desktop':
            if isinstance(event,dict) and event.get('op')=='exit':self.closed=True
            else:self.locked_event(event)
            return
        if isinstance(event,tuple) and event[0] in ('locked_track','locked_level'):return
        if isinstance(event,str):return self.command(event)
        if isinstance(event,tuple):
            op,*args=event
            if op=='command':
                if args[0]=='mode:lsc' and self.mode=='lsc' and not self.hidden and not self.paused:
                    self.typing=not self.typing
                    self.configure()
                else:self.command(args[0])
                if self.monitor:
                    # El gesto puede completarse entre dos actualizaciones de la vista.
                    key=next((k for k,v in Shortcut.commands.items() if v==args[0]),None)
                    if key:
                        self.last_shortcut=dict(key=key,mode=self.mode,paused=self.paused,
                                                hidden=self.hidden,typing=self.typing)
            elif op=='enter_media' and self.shared and not self.paused and self.keyboard.folded:
                self.engine.toggle_media('levels')
                self.select('multimedia')
                self.note('Niveles')
            elif (op=='keyboard_click' and self.keyboard.active and args[0] is not None
                  and (not self.keyboard.folded or self.settings['keyboard_auto'])):
                xy=tuple(round(v*(n-1)) for v,n in zip(*args))
                was_open=not self.keyboard.folded
                self.keyboard.clicked(xy,time.monotonic())
                if was_open and self.keyboard.folded:self.select('mouse')
            elif op=='stop_typing' and self.typing and self.mode=='lsc':
                self.typing=False
                self.configure()
                self.note('Escritura detenida · mouse activo')
            elif op=='rotate' and self.cad and not self.hidden and not self.paused:
                self.deliver('main',{'rotate':args})
            elif op=='text' and self.typing and self.mode=='lsc' and not self.paused and not self.hidden:
                self.deliver('main',{'insert':args[0]})
            elif self.media_enabled and not self.paused:
                if op=='adjust':self.levels.change(*args,relative=True)
                elif op=='level_end':
                    self.levels.finish(args[0])
                    self.note('Nivel fijado' if args[0] else 'Ajuste cancelado')
                elif op=='transport':self.transport(args[0])
                elif op=='submode':
                    self.nav_report=self.nav_pending=None
                    self.note({'levels':'Niveles','arrows':'Flechas','player':'Reproductor'}[args[0]])
                elif op=='navigate':self.navigate(args[0])
                self.until=time.monotonic()+self.settings['overlay_seconds']
            return
        op=event.get('op')
        v=event.get('v')
        if op=='ready':self.refresh=True
        # Solo la ventana principal visible puede solicitar que se use el actualizador.
        elif op=='updates' and event.get('role')=='main' and not self.hidden:
            self.updates.request(v)
            self.refresh=True
        elif op=='signin' and v in ('hello','voice','try_voice') and sys.platform=='win32':
            self.deliver('main',{'signinStatus':open_signin(v)})
        elif op=='mode':self.select(v)
        elif op=='pause':self.command('pause')
        elif op=='hide':self.command('toggle_window')
        elif op=='monitor' and not self.hidden and not self.click_panel:
            self.monitor=bool(v)
            self.last_shortcut=None
            self.configure()
            if self.monitor and self.engine.snapshot()['camera'] in ('off','error'):
                self.engine.start()
        elif op=='test_mouse' and self.mode=='mouse' and not self.hidden and not self.monitor:
            self.click_panel=bool(v)
            self.cad=False
            if not self.click_panel:self.testing=False
            self.configure()
            if self.click_panel and self.engine.snapshot()['camera'] in ('off','error'):
                self.engine.start()
        elif op=='confirm_phone' and self.remote and self.engine.phone:
            self.engine.phone.confirm(v)
        elif op=='phone' and self.engine.snapshot()['camera'] in ('off','error'):
            # La cámara del celular controla el mismo mouse que la webcam.
            from application.phone import addresses
            self.addresses=addresses()
            self.select('mouse')
            self.testing=v.get('test') is True
            self.click_panel=self.testing
            if self.testing:self.monitor=False
            self.configure()
            self.remote=self.engine.start(v['source'])
        elif op=='camera':
            if self.engine.snapshot()['camera'] in ('off','error'):self.engine.start()
            else:
                self.typing=self.monitor=self.testing=self.click_panel=False
                self.last_shortcut=None
                self.configure()
                self.engine.stop()
        elif op=='settings':
            self.settings=save_settings({**self.settings,**v})
            self.configure()
        elif op=='typing' and self.mode=='lsc' and not self.hidden and not self.paused:
            self.typing=bool(v)
            self.configure()
        elif op in ('key','fold_keyboard','move_keyboard','open_keyboard') and self.shared and not self.paused:
            if not self.keyboard.active:return
            if op=='open_keyboard':
                if self.keyboard.folded:self.select('keyboard')
                self.refresh=True
                return
            if self.keyboard.folded:return
            if op=='fold_keyboard':self.select('mouse')
            elif op=='move_keyboard':self.keyboard.move()
            else:send_key(v)
            self.refresh=True
        elif op=='cad':
            self.cad=bool(v)
            self.configure()
        elif op=='clear_files':
            self.files=[]
            self.deliver('main',{'files':[]})
        elif op=='attach':
            from application.desktop.system_io import pick_attachment
            from pathlib import Path
            if len(self.files)>=8:return
            selected=pick_attachment()
            if selected and selected not in self.files:self.files.append(selected)
            self.deliver('main',{'files':[Path(p).name for p in self.files]})
        elif op=='report':
            report=build_report(v['category'],v['title'],v['details'],self.mode)
            if v.get('github'):webbrowser.open(issue_url(report))
            else:
                save_report(report,self.files)
                self.files=[]
                self.note('Borrador guardado en VisualControl/outbox.')
        elif op=='player_source' and self.media_enabled and (v=='' or v in self.player.sources):
            self.player.source=v
            self.player.error=''
            self.refresh=True
        elif op=='multimedia' and self.media_enabled and not self.paused:
            if v in ('toggle','levels','arrows','player'):
                self.levels.finish(False)
                self.engine.toggle_media(None if v=='toggle' else v)
                self.nav_report=self.nav_pending=None
            elif v in ('prev','next','play','rewind','forward','list'):self.transport(v)
            elif v in ('arrow_left','arrow_right'):self.navigate(v)
            elif isinstance(v,dict) and not self.engine.snapshot().get('side'):
                self.levels.change(v['key'],v['value'])
            self.until=time.monotonic()+self.settings['overlay_seconds']
            self.refresh=True
        elif op=='exit':self.closed=True

    # Registra la ventana inicial, envía la tecla y deja pendiente una comprobación sin bloquear
    # la cámara.
    def navigate(self,action):
        switching=action in ('tab_left','tab_right','app_left','app_right')
        if action not in ('arrow_left','arrow_right') and not (self.hidden and switching):return
        key=('Left' if action.endswith('left') else 'Right') if not switching else action
        # El diagnóstico toma como referencia la ventana anterior a la combinación de teclas.
        before=foreground()
        self.nav_total+=1
        self.nav_pending=None
        self.nav_report=dict(action=action,total=self.nav_total,result='enviando',before=before[1],after='')
        try:
            send_key(key)
        except OSError as exc:
            self.nav_report.update(result='rechazado',after=str(exc))
        else:
            self.nav_report['result']='enviado'
            if switching:self.nav_pending=(before,time.monotonic()+.65)
        self.refresh=True

    # Compara ventana y título después de enviar la orden. Un título distinto es solo un indicio
    # de cambio de pestaña.
    def check_navigation(self,now):
        if not self.nav_pending:return
        before,deadline=self.nav_pending
        after=foreground()
        # Dos pestañas pueden compartir el mismo identificador de ventana. Un título que cambia
        # aporta evidencia, pero no garantiza por sí solo qué pestaña quedó activa.
        # Las pestañas de un navegador comparten ventana. El título es solo un indicio.
        if self.nav_report['action'].startswith('tab_'):
            same_window=before[0] and before[0]==after[0]
            if same_window and before[1] and after[1] and before[1]!=after[1]:
                self.nav_report.update(result='titulo',after=after[1])
            elif now>=deadline or not same_window:
                self.nav_report.update(result='sin_verificar',after=after[1])
            else:return
        elif before[0] and after[0] and before[0]!=after[0]:
            result='foco_overlay' if after[1].startswith(('VC · ','Visual Control')) else 'cambio'
            self.nav_report.update(result=result,after=after[1])
        elif now>=deadline:
            self.nav_report.update(result='sin_cambio' if before[0] and after[0] else 'sin_verificar',after=after[1])
        else:return
        self.nav_pending=None
        self.refresh=True

    # Toma la instantánea, decide qué ventanas deben verse y entrega solo los datos que necesita
    # cada una.
    def tick(self,now):
        self.sync_desktop()
        if self.access!='desktop':
            if self.last_windows:
                self.deliver('windows',[])
                self.last_windows=set()
                self.keyboard_rect=None
            self.refresh=False
            return
        s=self.engine.snapshot()
        if self.resume_camera and s['camera']!='stopping':
            if s['camera'] in ('off','error'):
                if self.engine.start():self.resume_camera=False
            else:self.resume_camera=False
        self.check_navigation(now)
        if self.remote and s['camera'] in ('off','error'):
            self.remote=False
            self.hidden=self.typing=self.testing=self.click_panel=False
            self.configure()
        if self.levels and s['camera'] in ('off','error','stopping'):
            self.levels.finish(False)
        if self.shared and self.media_enabled and not self.paused and (s.get('side') or edge()):
            self.until=now+self.settings['overlay_seconds']
        active=self.shared and not self.paused
        if active!=self.keyboard.active:
            self.keyboard.reset(active)
            if active and self.mode!='keyboard':self.keyboard.fold(now)
        exclusive=self.media_enabled and (s.get('sub') in ('arrows','player') or s.get('side') or s.get('level_hint') or s.get('pinch'))
        if active and not exclusive and (not self.keyboard.folded or self.settings['keyboard_auto']):
            was_open=not self.keyboard.folded
            self.keyboard.poll(now)
            if was_open and self.keyboard.folded:self.select('mouse')
            if not self.keyboard.folded and self.mode!='keyboard':
                self.select('keyboard')
        self.engine.set_keyboard_open(active and not self.keyboard.folded)
        windows=set() if self.hidden else {'main'}
        if self.hidden and not self.paused:
            if active:
                windows.add('keyboard')
                if self.keyboard.folded and self.media_enabled:
                    windows.add('navigation')
                    if now<self.until:windows.update(('brightness','volume'))
        # Si Windows ya asignó Ctrl+Alt+V a otra aplicación, conservar una salida visible.
        if self.hidden and (s.get('ctrl') or not self.hotkeys.can_hide):
            windows.add('shortcuts')
        if windows!=self.last_windows:
            self.deliver('windows',sorted(windows))
            self.last_windows=windows
            self.refresh=True
        if 'keyboard' in windows:
            rect=keyboard_bounds(self.keyboard.area,self.keyboard.side,self.keyboard.folded)
            if rect!=self.keyboard_rect:
                self.deliver('keyboard_bounds',rect)
                self.keyboard_rect=rect
                self.refresh=True
        else:self.keyboard_rect=None
        state={'version':VERSION,'update':self.updates.state,'lsc_enabled':LSC_ENABLED,'folded':self.keyboard.folded,
               'player':{'sources':self.player.sources,'source':self.player.source,'error':self.player.error},
               'nav_report':dict(self.nav_report) if self.nav_report else None,'dock':self.keyboard.side,'addresses':self.addresses,'mode':self.mode,'monitor':self.monitor,'last_shortcut':self.last_shortcut,
               'click_panel':self.click_panel,'testing':self.testing,'paused':self.paused,'typing':self.typing,'s':s,'cfg':self.settings,
               'hotkey':self.hotkeys.can_hide,'levels':self.levels.values.copy() if self.levels else {},
               'errors':list(self.levels.errors.values()) if self.levels else [],
               'message':self.message if now<self.message_until else ''}
        for win in windows:
            changed=state!=getattr(self,'previous',None)
            if win=='navigation':
                changed=any(getattr(self,'previous',{}).get(k)!=state[k] for k in ('nav_report','s','levels','message','player'))
            elif win!='main':
                old=getattr(self,'previous',{})
                changed=any(old.get(k)!=state[k] for k in ('levels','folded','dock','message')) or any(
                    old.get('s',{}).get(k)!=s.get(k) for k in ('sub','side','ctrl','progress','candidate','accepted','letter','nav','app_chord'))
            if self.refresh or changed:
                self.deliver(win,state)
        self.previous=state
        self.refresh=False

    # Consume eventos en serie y coordina el cierre de los servicios y una instalación
    # solicitada.
    def run(self):
        try:
            self.updates.on_start(self.settings.get('auto_updates',True) and self.access=='desktop')
            next_tick=0
            while not self.closed:
                try:
                    evt=self.events.get(timeout=max(0,next_tick-time.monotonic()))
                    self.dispatch(evt)
                except queue.Empty:pass
                except Exception as exc:self.note(str(exc))
                now=time.monotonic()
                if now>=next_tick or self.refresh:
                    if self.updates.state['status']=='launching':
                        self.closed=True
                        break
                    self.tick(now)
                    if self.keyboard.active:next_tick=now+.03
                    else:next_tick=now+(.06 if (self.mode=='mouse' or self.monitor) and not self.hidden else .12)
        finally:
            self.updates.cancel.set()
            self.keyboard.close()
            self.engine.stop(wait=True)
            self.hotkeys.close()
            self.voice.close()
            if self.levels:self.levels.closed=True


# Conecta el proceso Python con el anfitrión alternativo por entrada y salida estándar.
def serve():
    import threading
    if sys.platform=='win32':
        # Tauri recibe coordenadas físicas del monitor principal.
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    # Serializa una respuesta junto con el destino para que el anfitrión la enrute.
    def write(win,data):
        print(json.dumps([win,data],ensure_ascii=True,allow_nan=False),flush=True)
    session=Session(write)
    # Lee solicitudes de la entrada estándar y las coloca en la cola de la sesión.
    def listen():
        try:
            for line in sys.stdin:
                try:session.events.put(json.loads(line))
                except ValueError:pass
        finally:session.events.put({'op':'exit'})
    threading.Thread(target=listen,daemon=True).start()
    session.run()

if __name__=='__main__':serve()
