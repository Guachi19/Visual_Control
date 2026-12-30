"""Máquinas de estado independientes de Windows y de la interfaz."""
import numpy as np
from application.desktop.mouse_mapping import calcular_area_mouse
from application.live_gestures import pinch_ratios, hand_slots

def bounds(size, screen, cfg):
    w,h = map(int,size)
    r = calcular_area_mouse(w,h,*screen,cfg['mouse_area'])
    return ((w-r.ancho)*cfg['area_x'], (h-r.alto)*cfg['area_y'], r.ancho, r.alto)


class Pointer:
    def __init__(self):
        self.last = self.pos = self.scroll = None
        self.armed = False
        self.down = None

    def press_button(self, button):
        self.down = button
        self.armed = False
        return [('down',)] if button == 'left' else [('down','right')]

    def lift_button(self):
        button, self.down = self.down, None
        if not button:return []
        return [('up',)] if button == 'left' else [('up','right')]

    def release(self):
        self.armed = False
        self.last = self.scroll = None
        return self.lift_button()

    def move(self,point,screen,cfg):
        gain = cfg['mouse_sensitivity']
        absolute = cfg['mouse_backend'] in ('tablet','ink')
        if absolute:
            # Tableta: cada punto del rectángulo corresponde a un punto del monitor.
            goal = point
        elif self.pos is None:
            goal = point
        elif self.last is None:
            goal = self.pos
        else:
            goal = self.target+(point-self.last)*gain
        reentered = self.last is None
        self.last = point
        self.target = np.clip(goal,0,1)
        if self.pos is None or (absolute and reentered):self.pos = self.target
        lag = cfg['mouse_smoothing']/(1+10*np.linalg.norm(self.target-self.pos))
        self.pos = self.pos*lag + self.target*(1-lag)
        return [('move',*map(int,np.rint(self.pos*(np.array(screen)-1))))]

    def update(self, hand, size, screen, cfg, *, mouse=True, wheel=True):
        if hand is None:
            return self.release()
        x,y,w,h = bounds(size,screen,cfg)
        point = (hand[8,:2]*size-[x,y])/[w,h]
        r = pinch_ratios(hand,size)
        if not np.isfinite(point).all() or np.any(point<0) or np.any(point>1) or r[3]<.24:
            return self.release()
        left,right = {'middle_ring':(1,2),'index_middle':(0,1),'ring_middle':(2,1)}[cfg['clicks']]
        if wheel and left!=0 and r[0]<.24 and min(r[1:3])>.38 and not self.down:
            self.last = None
            self.armed = False
            if self.scroll is None: self.scroll = point[1]
            if abs(point[1]-self.scroll)>.045:
                step = 1 if point[1]<self.scroll else -1
                self.scroll = point[1]
                return [('scroll',step)]
            return []
        self.scroll = None
        result = self.move(point,screen,cfg)
        if not mouse:
            return self.release()+result
        if self.down:
            if r[left if self.down=='left' else right]>.40:
                result+=self.lift_button()
        if min(r[left],r[right])>.42:
            self.armed = True
        if self.armed and not self.down and (r[left]<.28) != (r[right]<.28):
            result+=self.press_button('left' if r[left]<.28 else 'right')
        return result


def extended_fingers(hand,size):
    """Usa la base, la articulación media y la punta del MISMO dedo."""
    if hand is None: return None
    p=hand[:,:2]*size
    radius=np.linalg.norm(p[5]-p[17])
    if radius<4 or not np.isfinite(p).all():return None
    # MCP, PIP y TIP. Los índices de la punta menos cuatro pertenecen a otro dedo.
    straight=[]
    for base,pip,tip in ((5,6,8),(9,10,12),(13,14,16),(17,18,20)):
        a,b=p[pip]-p[base],p[tip]-p[pip]
        reach=np.linalg.norm(p[tip]-p[0])-np.linalg.norm(p[pip]-p[0])
        straight.append(bool(np.dot(a,b)>.25*np.linalg.norm(a)*np.linalg.norm(b)
                             and reach>.085*radius))
    return straight


def pose(hand,size):
    straight=extended_fingers(hand,size)
    if straight is None:return None
    p=hand[:,:2]*size
    radius=np.linalg.norm(p[5]-p[17])
    if straight==[True,True,False,False] and np.linalg.norm(p[8]-p[12])>.30*radius:
        return 'v'
    if all(straight) or straight==[True,True,True,False]:return 'palm'
    if not any(straight):return 'fist'
    return 'other'


class Hold:
    def __init__(self):
        self.label = None
        self.since = 0

    def get(self,label,now,delay):
        if label != self.label: self.label,self.since = label,now
        return label if now-self.since>=delay else None


def palm_center(hand):
    # Centro entre la muñeca y los nudillos, independiente de las puntas.
    return .35*hand[0,:2]+.65*hand[[5,9,13,17],:2].mean(axis=0)


class FistClick:
    def __init__(self):
        self.hold=Hold()
        self.ready=False

    def update(self,shape,now):
        if shape is None:
            self.ready=False
        stable=self.hold.get(shape,now,.085)
        if stable=='palm':
            self.ready=True
        if stable=='fist' and self.ready:
            self.ready=False
            return True
        return False


class PalmPointer(Pointer):
    def __init__(self):
        super().__init__()
        self.reset_buttons()

    def reset_buttons(self):
        self.buttons=(FistClick(),FistClick())
        self.grip_origin=None
        self.opening=None

    def release(self):
        self.reset_buttons()
        return super().release()

    def track(self,left,shapes,size,screen,cfg,now,wheel):
        if left is None or shapes[0] is None:
            return self.release()
        x,y,w,h=bounds(size,screen,cfg)
        point=(palm_center(left)*size-[x,y])/[w,h]
        if not np.isfinite(point).all() or np.any(point<0) or np.any(point>1):
            return self.release()
        a,b=shapes
        scale=size[0]/640
        if self.down:
            shape=a if self.down=='left' else b
            if shape is None:return self.release()
            if shape!='fist':
                # Tolerar un fotograma de postura ambigua. La palma suelta enseguida.
                if self.opening is None:self.opening=now
                if shape!='palm' and now-self.opening<.09:return []
                # A pocos FPS el destino puede verse por primera vez al abrir.
                # Entregar ese movimiento antes de soltar, sin amplificar el temblor.
                result=[]
                if self.last is not None and np.linalg.norm((point-self.last)*[w,h])>=5*scale:
                    result=self.move(point,screen,dict(cfg,mouse_smoothing=0))
                result+=self.lift_button()
                self.reset_buttons()
                for detector,current in zip(self.buttons,shapes):
                    detector.update(current,now)
                # Retomar aquí sin mover el cursor por el cambio de forma de la mano.
                self.last=point
                self.target=self.pos.copy()
                return result
            self.opening=None
        else:
            if wheel and a!='fist':
                r=pinch_ratios(left,size)
                if r[0]<.24 and min(r[1:])>.38:
                    self.last=None
                    self.reset_buttons()
                    if self.scroll is None:self.scroll=point[1]
                    if abs(point[1]-self.scroll)>.045:
                        step=1 if point[1]<self.scroll else -1
                        self.scroll=point[1]
                        return [('scroll',step)]
                    return []
            self.scroll=None
            primary,secondary=[det.update(shape,now) for det,shape in zip(self.buttons,shapes)]
            if a=='fist' and b=='fist':
                self.reset_buttons()
                return []
            if (primary or secondary) and self.pos is not None:
                # Presionar en el punto de mira y filtrar el temblor inicial del puño.
                self.last=self.grip_origin=point
                self.target=self.pos.copy()
                return self.press_button('left' if primary else 'right')
            if a=='fist':return []
        # Umbral inicial para evitar arrastres al hacer clic. Dibujo conserva el trazo fino.
        if self.grip_origin is not None:
            if cfg['mouse_backend']!='ink' and np.linalg.norm((point-self.grip_origin)*[w,h])<5*scale:
                return []
            self.grip_origin=None
        if self.last is not None and np.linalg.norm((point-self.last)*[w,h])<2.2*scale:
            point=self.last
        return self.move(point,screen,cfg)


class Shortcut:
    commands={'m':'mode:mouse','d':'mode:multimedia','t':'mode:keyboard','l':'mode:lsc',
              'p':'pause','v':'toggle_window'}

    def __init__(self):
        self.latched=False
        self.release_at=None
        self.clear()

    def clear(self):
        self.candidate=None
        self.since=self.last_match=None
        self.matches=0
        self.progress=0

    def update(self,control,letter,now,delay):
        # Una pérdida breve de landmarks no obliga a empezar desde cero.
        if control!='v':
            if self.release_at is None:self.release_at=now
            if now-self.release_at>=.18:
                self.latched=False
                self.clear()
            return None
        if self.release_at is not None and now-self.release_at>=.18:
            self.latched=False
            self.clear()
        self.release_at=None
        if self.latched:return None
        if self.candidate and letter!=self.candidate:
            if now-self.last_match<.10:return None
            self.clear()
        if letter not in self.commands:return None
        if not self.candidate:
            self.candidate=letter
            self.since=now
        self.last_match=now
        self.matches+=1
        self.progress=min(100,round(100*(now-self.since)/delay))
        if now-self.since>=delay and self.matches>=2:
            self.latched=True
            return self.commands[letter]
        return None


class Writer:
    def __init__(self):
        self.control = Hold()
        self.last = self.lost = None
        self.word = False
        self.closed = False

    def update(self,pose_name,letter,seen,now):
        stable = self.control.get(pose_name,now,.16)
        if stable=='palm':
            space = self.closed and self.word
            self.closed = self.word = False
            self.last = None
            return ' ' if space else None
        if stable!='fist': return None
        self.closed = True
        if not seen:
            if self.lost is None: self.lost = now
            if now-self.lost>.65: self.last=None
            return None
        self.lost=None
        if not letter:
            self.last=None
        elif letter!=self.last:
            self.last=letter
            self.word=True
            return letter


class Thirds:
    """Una orden al salir del tercio central, con confirmación y rearme."""
    def __init__(self):
        self.gate=Hold()
        self.armed=False

    def status(self,hand,shape,enabled):
        if hand is None:return dict(point=None,pose=None,zone=None,armed=False,enabled=enabled)
        point=palm_center(hand)
        x=float(point[0])
        return dict(point=point.round(4).tolist(),pose=shape,
                    zone='left' if x<1/3 else 'right' if x>2/3 else 'center',
                    armed=self.armed and enabled,enabled=enabled)

    def update(self,hand,now):
        if hand is None:
            self.gate=Hold()
            self.armed=False
            return None
        x=float(palm_center(hand)[0])
        zone='left' if x<1/3 else 'right' if x>2/3 else 'center'
        stable=self.gate.get(zone,now,.12)
        if stable=='center':
            self.armed=True
        elif stable and self.armed:
            self.armed=False
            return stable
        return None


class SwitchPinch:
    """Una transición por contacto, aun cuando se ven las dos manos."""
    HOLD=.14
    GAP=.095
    RELEASE=.56

    def __init__(self):
        self.clear()

    def clear(self):
        self.hand=None
        self.started=self.last_seen=None
        self.latched=False
        self.feedback=None

    @staticmethod
    def measure(hand,size,central):
        if hand is None:return None
        p=hand[:,:2]*size
        # Si la palma gira, el ancho de los nudillos se acorta en la imagen.
        scale=max(np.linalg.norm(p[5]-p[17]),.8*np.linalg.norm(p[0]-p[9]))
        if scale<5 or not np.isfinite(scale):return None
        gap=float(np.linalg.norm(p[4]-p[20])/scale)
        if gap>SwitchPinch.RELEASE:return (gap,False)
        if central and not 1/3<=palm_center(hand)[0]<=2/3:return (gap,False)
        other=np.linalg.norm(p[[8,12,16]]-p[4],axis=1)/scale
        # Distinguir la punta del meñique de las pinzas del mouse y de niveles.
        clear=min(other[:2])>max(.32,gap+.06) and other[2]+.04>gap
        if not clear:return gap,False
        fingers=extended_fingers(hand,size)
        if not fingers or sum(fingers[:3])<2:return gap,False
        return gap,pose(hand,size)!='v'

    def update(self,left,right,size,now,central=False):
        readings={side:self.measure(hand,size,central)
                  for side,hand in [('right',right),('left',left)]}
        if self.latched:
            # La otra mano abierta no debe rearmar una pinza que sigue cerrada.
            held=[side for side,m in readings.items() if m and m[0]<=self.RELEASE and m[1]]
            if not held and readings[self.hand] and readings[self.hand][0]<=self.RELEASE:
                # Una pinza índice-pulgar o un puño no retienen el cambio de modo.
                if now-self.last_seen<=self.GAP:return False
            if held:
                if self.hand not in held:self.hand=held[0]
                self.last_seen=now
                self.feedback=dict(hand=self.hand,progress=100,accepted=True)
                return False
            if readings[self.hand] is None and now-self.last_seen<.35:return False
            self.clear()
        candidates=[side for side,m in readings.items()
                    if m and m[1] and m[0]<=(.47 if self.hand==side else .39)]
        if not candidates:
            if self.hand and now-self.last_seen<=self.GAP:
                m=readings[self.hand]
                if m is None or m[0]<self.RELEASE:return False
            if self.hand:self.clear()
            return False
        if self.hand not in candidates:
            self.hand=candidates[0]
            self.started=now
        self.last_seen=now
        progress=min(100,round((now-self.started)*100/self.HOLD))
        self.latched=now-self.started>=self.HOLD
        self.feedback=dict(hand=self.hand,progress=progress,accepted=self.latched)
        return self.latched


class Media:
    """Al separar yemas, fija el lado de inicio hasta salir del ajuste."""
    MODES=('levels','arrows','player')

    def __init__(self,sub='levels'):
        self.pinch=SwitchPinch()
        self.select(sub)

    @property
    def arrows(self):
        return self.sub=='arrows'

    @arrows.setter
    def arrows(self,value):
        self.select('arrows' if value else 'levels')

    def select(self,sub=None):
        if sub is None:sub=self.MODES[(self.MODES.index(self.sub)+1)%len(self.MODES)]
        if sub not in self.MODES:return
        self.sub=sub
        self.reset_levels()
        self.reset_navigation()

    def reset_navigation(self):
        self.left=Thirds()
        self.right=Thirds()
        self.context=None
        self.last_nav=None
        self.nav_at=0
        self.play_until=None
        self.play_hold=Hold()

    def navigation(self,left,right,left_pose,right_pose,hidden,now):
        chord=hidden and right_pose=='v' and left_pose=='palm'
        context=(self.sub,hidden,chord)
        if self.context!=context:
            self.reset_navigation()
            self.context=context
        player=self.sub=='player' and not chord
        use_left=left_pose=='palm'
        use_right=right_pose=='palm' and not chord and (player or hidden)
        left_dir=self.left.update(left if use_left else None,now)
        right_dir=self.right.update(right if use_right else None,now)
        event=None
        if chord and left_dir:
            event=('navigate','app_'+left_dir)
        elif player:
            if left_dir:
                event=('transport','prev' if left_dir=='left' else 'next')
            elif right_dir:
                event=('transport','rewind' if right_dir=='left' else 'forward')
            # Una mano tarda varios fotogramas en pasar de palma abierta a puño.
            centered=left is not None and 1/3<=palm_center(left)[0]<=2/3
            if event or not centered:
                self.play_until=None
            elif self.left.armed:
                self.play_until=now+.55
            ready=self.play_until is not None and now<=self.play_until
            if self.play_hold.get('fist' if ready and left_pose=='fist' else None,now,.12):
                event=('transport','play')
                self.play_until=None
        elif right_dir:
            event=('navigate','tab_'+right_dir)
        elif left_dir:
            event=('navigate','arrow_'+left_dir)
        if event:
            self.last_nav,self.nav_at=event[1],now
            return [event]
        return []

    def diagnostic(self,left,right,left_pose,right_pose,hidden,chord):
        return dict(left=self.left.status(left,left_pose,self.sub!='levels' or chord),
                    right=self.right.status(right,right_pose,(self.sub=='player' or hidden and self.arrows) and not chord),
                    chord=chord)

    def flash(self,now):
        return self.last_nav if now-self.nav_at<.8 else None

    def reset_levels(self):
        self.side=None
        self.gate=Hold()
        self.confirm=FistClick()
        self.last=self.filtered=None
        self.lost=None
        self.wait_release=None
        self.candidates={}
        self.hint=None
        self.busy=False

    def _aperture(self,hand,size,left):
        if hand is None:return None
        x=palm_center(hand)[0]
        # Un pequeño margen evita cortar un ajuste por temblores en el borde.
        margin=.045 if self.side==('brightness' if left else 'volume') else 0
        if not (0<=x<1/3+margin if left else 2/3-margin<x<=1):return None
        # Índice libre, medio/anular/meñique recogidos. Un puño no es un nivel cero.
        fingers=extended_fingers(hand,size)
        if not fingers:return None
        if any(fingers[1:]):
            if not self.side or sum(fingers[1:])>1 or not fingers[0]:return None
            # Una lectura aislada del meñique no debería cancelar el ajuste.
            if fingers[1]:return None
        if not fingers[0]:
            # Admitir el índice curvo durante una pinza si la punta sobresale del nudillo.
            p=hand[:,:2]*size
            reach=np.linalg.norm(p[8]-p[0])-np.linalg.norm(p[5]-p[0])
            if reach<.18*np.linalg.norm(p[5]-p[17]):return None
        p=hand[:,:2]*size
        scale=max(np.linalg.norm(p[5]-p[17]),.8*np.linalg.norm(p[0]-p[9]))
        return float(np.linalg.norm(p[4]-p[8])/scale)

    def switch(self,right,size,now,*,left=None,central=True):
        changed=self.pinch.update(left,right,size,now,central)
        self.busy=self.pinch.hand is not None
        return changed

    def update(self,left,right,size,now,step,*,allow_toggle=True):
        self.busy=False
        self.hint=None
        if self.side is None and allow_toggle:
            if self.switch(right,size,now,left=left,central=False):
                self.select()
                self.busy=True
                return [('submode',self.sub)]
            if self.busy:
                self.candidates.clear()
                return []
        if self.sub!='levels':return []
        a=self._aperture(left,size,True)
        b=self._aperture(right,size,False)
        if self.side is None:
            gaps={'brightness':a,'volume':b}
            if self.wait_release:
                # Bloquea solo la mano que acaba de confirmar hasta soltar la postura.
                if gaps[self.wait_release] is None:
                    if self.gate.get('free',now,.12):self.wait_release=None
                else:
                    self.gate.get(None,now,0)
                    gaps[self.wait_release]=None
                    self.busy=True
                    self.hint='Abre la mano que regulaba para repetir'
            for name,value in gaps.items():
                if value is None:
                    self.candidates.pop(name,None)
                else:
                    self.candidates.setdefault(name,(now,value))
            if not self.candidates:return []
            self.busy=True
            zone=min(self.candidates,key=lambda key:self.candidates[key][0])
            if len(self.candidates)==2 and self.candidates['brightness'][0]==self.candidates['volume'][0]:
                # Si entran juntas, el primer movimiento de apertura elige el nivel.
                movement={k:abs(gaps[k]-start) for k,(_,start) in self.candidates.items()}
                if abs(movement['volume']-movement['brightness'])<.08:
                    self.hint='Mueve solo la pinza que quieres ajustar'
                    return []
                zone=max(movement,key=movement.get)
            self.hint='Mantén la izquierda · brillo' if zone=='brightness' else 'Mantén la derecha · volumen'
            if now-self.candidates[zone][0]<.18:return []
            self.hint=None
            self.side=zone
            self.confirm=FistClick()
            self.filtered=self.last=gaps[zone]
            self.confirm.update(pose(right if zone=='brightness' else left,size),now)
            return [('overlay',)]
        self.busy=True
        gap,other=(a,right) if self.side=='brightness' else (b,left)
        shape=pose(other,size)
        if self.confirm.update(shape,now):
            finished=self.side
            self.reset_levels()
            self.wait_release=finished
            self.busy=True
            return [('level_end',True)]
        if gap is None:
            if self.lost is None:self.lost=now
            if now-self.lost>=.55:
                self.reset_levels()
                self.busy=True
                return [('level_end',False)]
            return []
        if self.lost is not None or shape=='fist':
            # Reanclar tras una pérdida breve. Nunca interpretar el clic como descenso.
            self.last=self.filtered=gap
            self.lost=None
            return []
        self.filtered=.55*gap+.45*self.filtered
        delta=self.filtered-self.last
        if abs(delta)>=.085:
            n=int(delta/.075)
            self.last+=n*.075
            return [('adjust',self.side,n*step)]
        return []

class Engine:
    def __init__(self,models):
        self.models=models
        self.pointer=PalmPointer()
        self.media=Media()
        self.keys=Shortcut()
        self.writer=Writer()
        self.lsc=None
        self.shortcut_model=None
        self.legacy_shortcut=None
        self.shortcut_error=''
        self.error=''
        self.mode=None
        self.command=None
        self.was_control=False

    def reset(self,mode):
        actions=self.pointer.release()
        self.pointer=PalmPointer()
        self.writer=Writer()
        pinch=self.media.pinch
        self.media=Media(self.media.sub)
        if pinch.latched and mode=='multimedia' and self.mode in ('mouse','home','keyboard','multimedia'):
            self.media.pinch=pinch
        self.mode=mode
        self.writing=False
        self.capturing=False
        self.gate_lost=None
        self.exit_since=None
        self.rotation=None
        if self.lsc: self.lsc.reset()
        return actions

    def step(self,sample,now,screen,cfg,mode):
        from application.live_gestures import LSCProfile
        f,p,size,valid=sample
        # MediaPipe recibe imagen espejo. Mantener los slots originales del entrenamiento.
        left,right=hand_slots(cfg.get('swap_hands',False))
        main,other=(right,left) if cfg['dominant']=='right' else (left,right)
        hand=p[main] if valid[main] else None
        aux=p[other] if valid[other] else None
        writing=mode=='lsc' and bool(cfg.get('typing'))
        palm=cfg.get('pointer_mode','palm')=='palm'
        control=pose(aux,size)
        if writing and control not in ('fist','palm'):
            control=None
        # Durante la escritura la mano que deletrea pertenece solo al alfabeto.
        main_pose=('sign' if hand is not None else None) if writing else pose(hand,size)
        pointer_hand=(p[left] if valid[left] else None) if palm else hand
        point=None
        if pointer_hand is not None and not writing:
            point=(palm_center(pointer_hand) if palm else pointer_hand[8,:2]).tolist()
        actions=[]
        if mode!=self.mode or writing!=self.writing:
            actions+=self.reset(mode)
            self.writing=writing
        data=dict(ctrl=control=='v' and not cfg.get('testing'),control=control,main_pose=main_pose,
                  letter=None,static=None,sub=self.media.sub,side=None,
                  detail='',point=point,
                  size=size.tolist(),screen=list(screen),cursor=None)
        if writing and control=='palm' and hand is None:
            if self.exit_since is None:self.exit_since=now
            elapsed=now-self.exit_since
            data['exit_progress']=min(100,round(elapsed*50))
            if elapsed>=2:
                actions.append(('stop_typing',))
                self.exit_since=None
        else:
            self.exit_since=None
        media_mode=mode=='multimedia'
        hidden=bool(cfg.get('hidden'))
        left_hand=p[left] if valid[left] else None
        right_hand=p[right] if valid[right] else None
        left_pose,right_pose=(control,main_pose) if main==right else (main_pose,control)
        media_chord=media_mode and hidden and right_pose=='v' and left_pose=='palm' and not self.media.side
        if media_mode:
            data['nav_hands']=self.media.diagnostic(left_hand,right_hand,left_pose,right_pose,hidden,media_chord)
        if control=='v' and not cfg.get('testing') and not media_chord and not (media_mode and self.media.side):
            actions+=self.pointer.release()
            if not self.was_control:
                self.writer=Writer()
                self.media=Media(self.media.sub)
                if self.lsc:self.lsc.reset()
            self.was_control=True
            # Atajos de una postura. El estabilizador temporal se reserva para escritura.
            self.command=None
            if data['main_pose']=='v':
                self.command='v'
            elif hand is not None:
                if self.shortcut_model is None and self.legacy_shortcut is None and now>=getattr(self,'shortcut_retry',0):
                    from application.lsc.lsc70_inference import Candidate
                    try:
                        self.shortcut_model=(self.lsc.static if self.lsc else
                                             Candidate(self.models/'static_candidate.npz','static'))
                        self.shortcut_error=''
                    except FileNotFoundError:
                        from application.lsc.lsc_clasificador import ClasificadorLSC
                        try:
                            self.legacy_shortcut=ClasificadorLSC.cargar(self.models.parent/'lsc_knn.npz')
                            self.shortcut_error='Atajos con el modelo básico KNN'
                        except (ValueError,OSError,KeyError):
                            self.shortcut_retry=now+3
                            self.shortcut_error='Falta el modelo de atajos.'
                    except (ValueError,OSError,KeyError):
                        self.shortcut_retry=now+3
                        self.shortcut_error='Para los atajos con letras falta el modelo estático LSC70.'
                if self.shortcut_model is not None or self.legacy_shortcut is not None:
                    x=f[main].copy()
                    if main==1:x[::3]*=-1
                    label=(self.shortcut_model.predict(x).label if self.shortcut_model is not None
                           else self.legacy_shortcut.predecir(x)).casefold()
                    if label in self.keys.commands and label!='v':
                        self.command=label
                    data['candidate']=label
            data.update(detail=self.shortcut_error if self.command!='v' else '',letter=self.command)
            cmd=self.keys.update(control,self.command,now,cfg['hold_ms']/1000)
            data.update(progress=self.keys.progress,accepted=self.keys.latched)
            if cmd:actions.append(('command',cmd))
            return data,actions
        self.keys.update(None,None,now,0)
        if self.was_control:
            self.was_control=False
            if self.lsc:self.lsc.reset()
            self.cooldown=now+.25
        if now<getattr(self,'cooldown',0):return data,actions
        if (hidden and mode in ('home','mouse','keyboard') and
                not cfg.get('keyboard_open') and not cfg.get('testing')):
            if self.media.switch(right_hand,size,now):
                actions.append(('enter_media',))
            if self.media.busy:
                actions+=self.pointer.release()
                return data,actions
        if media_mode:
            if not media_chord:
                actions+=self.media.update(left_hand,right_hand,size,now,cfg['volume_step'])
                if self.media.busy:
                    actions+=self.pointer.release()
                    self.media.reset_navigation()
                    data.update(ctrl=False,sub=self.media.sub,pinch=self.media.pinch.feedback,
                                side=self.media.side,level_hint=self.media.hint,nav_hands=self.media.diagnostic(
                                    left_hand,right_hand,left_pose,right_pose,hidden,False))
                    return data,actions
            # El panel visible siempre conserva el puntero. En oculto una sola
            # máquina consume las palmas y los puños por cada fotograma.
            if hidden and (self.media.sub!='levels' or media_chord):
                actions+=self.pointer.release()
                actions+=self.media.navigation(left_hand,right_hand,left_pose,right_pose,hidden,now)
                data.update(ctrl=False,sub=self.media.sub,side=None,
                            nav=self.media.flash(now),app_chord=media_chord,
                            nav_hands=self.media.diagnostic(left_hand,right_hand,left_pose,right_pose,hidden,media_chord),
                            cursor=self.pointer.pos.tolist() if self.pointer.pos is not None else None)
                return data,actions
            self.media.reset_navigation()
        if mode in ('mouse','keyboard','multimedia','home') or (mode=='lsc' and not writing):
            wheel=mode in ('mouse','home','multimedia','keyboard')
            if palm:
                shapes=(control,main_pose) if main==right else (main_pose,control)
                actions+=self.pointer.track(pointer_hand,shapes,size,screen,cfg,now,wheel)
            else:
                actions+=self.pointer.update(hand,size,screen,cfg,wheel=wheel)
            data['pressed']=self.pointer.down
            if self.pointer.pos is not None:data['cursor']=self.pointer.pos.tolist()
            if mode=='multimedia':
                data.update(sub=self.media.sub,side=self.media.side)
        elif mode=='cad':
            if hand is not None and pinch_ratios(hand,size)[0]<.30:
                point=hand[8,:2].copy()
                if self.rotation is not None:
                    dx,dy=point-self.rotation
                    if max(abs(dx),abs(dy))<.18:
                        actions.append(('rotate',float(dx)*cfg['cad_step'],float(dy)*cfg['cad_step']))
                self.rotation=point
            else:self.rotation=None
        if mode=='lsc':
            if self.lsc is None and now>=getattr(self,'retry_at',0):
                try:
                    self.lsc=LSCProfile(self.models)
                    self.error=''
                except (ValueError,OSError,KeyError) as exc:
                    missing=[k+'_candidate.npz' for k in ('static','temporal')
                             if not (self.models/(k+'_candidate.npz')).is_file()]
                    self.error=('Falta en models/lsc70/ '+', '.join(missing)) if missing else 'Modelo LSC70 inválido · '+str(exc)
                    self.retry_at=now+4
            data['detail']=self.error
            if self.lsc:
                mask=valid.copy()
                mask[other]=False
                if writing:
                    # Empezar limpio al cerrar la mano, sin reiniciar por un
                    # fotograma perdido o por una apertura sin confirmar.
                    if control=='fist':
                        if not self.capturing:
                            self.lsc.reset()
                        self.capturing=True
                        self.gate_lost=None
                    else:
                        if self.gate_lost is None:self.gate_lost=now
                        if now-self.gate_lost>=(.16 if control=='palm' else .65):
                            self.capturing=False
                letter=self.lsc.update((f,p,size,mask),now)
                data.update(letter=letter,static=self.lsc.static_label,
                            route=getattr(self.lsc,'route',None),
                            model_source=getattr(self.lsc,'source',None),
                            frames=sum(int(row[3][main]) for row in getattr(self.lsc,'samples',())))
                if cfg.get('typing'):
                    typed=self.writer.update(control,letter,hand is not None,now)
                    if typed:
                        actions.append(('text',typed))
                        # Abrir la palma cierra una palabra. No reutilizar su última letra.
                        if typed==' ':
                            self.capturing=False
                            self.lsc.reset()
        return data,actions
