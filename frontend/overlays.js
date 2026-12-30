'use strict'
// Ventanas flotantes de Windows. El motor conserva el estado de los gestos.
// Construye la barra de brillo o volumen correspondiente al lado de la pantalla.
function meter(k){
 const arrows=state.s.sub==='arrows',left=k==='brightness'
 return '<section class="meter" id="'+k+'">'+icon(k)+'<b id="'+k+'Pct">—</b><div tabindex="0" role="slider" aria-valuemin="0" aria-valuemax="100" aria-label="'+(left?'Brillo':'Volumen')+'" class="rail" data-level="'+k+'"><i style="height:0"></i></div><small>'+(left?'Brillo':'Volumen')+'</small>'+(role==='main'?'':btn(arrows?'media:arrow_'+(left?'left':'right'):'media:toggle',arrows?icon(left?'back':'right') :icon('cycle'),'',arrows?'Enviar flecha':'Cambiar control multimedia')+btn('hide',brandMark(),'','Mostrar Visual Control'))+'</section>'
}

// Decide entre mostrar solo el tirador o desplegar las teclas flotantes.
function renderKeyboard(){
   $('app').dataset.folded=String(!!state.folded)
   if(state.folded){
    $('app').innerHTML=btn('open_keyboard',icon('keyboard')+'Teclado'+icon('right'),'pullTab','Mostrar teclado · V + T')
    return
   }
$('app').innerHTML='<div class="between floatbar">'+
   '<div class="row keyboardBrand">'+icon('keyboard')+'<b>Teclado</b><span id="cursorMode"></span></div>'+
   '<small id="keyboardNote">Oculta el teclado y haz clic en otro campo para escribir allí.</small>'+
   '<div class="row">'+btn('move_keyboard','<span id="dockMove">Mover arriba</span>')+
   btn('fold_keyboard',icon('hide')+'Ocultar','primary','Elegir otro campo · V + T para abrir manualmente')+
   btn('hide',brandMark()+'Volver','','Mostrar Visual Control')+'</div></div>'+deck()
}

// Construye la división de la pantalla en tercios.
function renderNavigation(){
  $('app').innerHTML='<div id="navStrip"><div class="navZones"><span>← IZQ</span><span>CENTRO</span><span>DER →</span></div><i id="navLeft" class="navDot" hidden>I</i><i id="navRight" class="navDot" hidden>D</i></div><div id="navStatus"><span id="navMode"></span><span id="navL"></span><span id="navR"></span><b id="navResult"></b><span id="navTarget"></span></div>'
}
// Prepara el indicador de progreso de los atajos.
function renderShortcuts(){
  $('app').innerHTML='<div class="row floatcmd"><span id="feedback"></span>'+btn('hide','Mostrar','primary')+'</div>'
}

// Describe qué mano está intentando cambiar el submodo.
function pinchText(pinch){
 const side=pinch.hand==='left'?'izquierda':'derecha'
 return 'Pinza '+side+' · '+(pinch.accepted?'Suelta para repetir':'Mantén')
}

// Coloca las manos y refleja el último cruce en la guía de tercios.
function updateNavigation(){
 const s=state.s,h=s.nav_hands||{},report=state.nav_report
 const pose={index:'índice',palm:'palma',fist:'puño',v:'V',other:'otra'}
 const zone={left:'izq',center:'centro',right:'der'}
 const player=s.sub==='player'&&!s.app_chord
 const levels=!player&&s.sub!=='arrows'&&!s.app_chord
 const labels=player?['ANTERIOR · −10 s','CENTRO','SIGUIENTE · +10 s']:levels?['BRILLO · I','CENTRO','VOLUMEN · D']:['←  IZQUIERDA','CENTRO','DERECHA  →']
 document.querySelectorAll('.navZones span').forEach((el,i)=>el.textContent=labels[i])
 set('navMode',s.camera!=='on'?'Cámara inactiva':s.app_chord?'V derecha · programas':s.sub==='arrows'?'Flechas · V + M para mouse':player?'Reproductor · V + M para mouse':'Niveles')
 for(const [k,id,label] of [['left','Left','I'],['right','Right','D']]){
  const hand=h[k],dot=$('nav'+id)
  dot.hidden=!hand?.point||s.camera!=='on'
  if(!dot.hidden){
   dot.style.left=clamp(hand.point[0]*100,2.4,97.6)+'%'
   dot.style.top=clamp(hand.point[1]*100,20,80)+'%'
   dot.classList.toggle('armed',hand.armed)
  }
  if(levels){
   set(k==='left'?'navL':'navR',label+' · '+(!hand?.point?'sin mano':(pose[hand.pose]||'otra')+' · '+zone[hand.zone]))
   continue
  }
  set(k==='left'?'navL':'navR',label+' · '+(!hand?.point?'sin mano':(pose[hand.pose]||'otra')+' · '+zone[hand.zone]+(hand.enabled?(hand.armed?' · lista':' · vuelve al centro'):' · inactiva')))
 }
 $('navStrip').dataset.nav=s.nav||(s.side==='brightness'?'level_left':s.side==='volume'?'level_right':'')
 const names={arrow_left:'←',arrow_right:'→',tab_left:'Pestaña ← · Ctrl + Re Pág',tab_right:'Pestaña → · Ctrl + Av Pág',app_left:'Mayús + Alt + Tab',app_right:'Alt + Tab'}
 const results={enviando:'Enviando',enviado:'Enviado',titulo:'Cambió el título',cambio:'Cambio confirmado',sin_cambio:'Enviado · sin cambio de ventana',sin_verificar:'Enviado · sin verificación',rechazado:'Windows rechazó la orden',foco_overlay:'La ayuda tomó el foco'}
 set('navResult',report?'#'+report.total+' · '+names[report.action]+' · '+results[report.result]:'Sin órdenes')
 $('navResult').dataset.result=report?.result||''
 set('navTarget',levels?'':report?.after||report?.before||'')
 if(player){
  set('navTarget',state.player?.source||'Automático')
  set('navResult',state.player?.error||transportLabel[s.nav]||'Izq · pista   /   Der · 10 s')
 }
 if(levels){
  const value=state.levels[s.side]
  const hint=s.side==='volume'?'Volumen · confirma con la izquierda':'Brillo · confirma con la derecha'
  set('navResult',s.side?(value==null?'—':value+'%')+' · '+hint:s.level_hint||state.message||'Índice y pulgar · tres dedos doblados')
 }
 if(s.pinch){
  set('navResult',pinchText(s.pinch)+' · '+s.pinch.progress+'%')
  $('navResult').dataset.result=s.pinch.accepted?'cambio':''
  set('navTarget','')
 }
}
