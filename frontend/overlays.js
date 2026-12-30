// Activa las comprobaciones de modo estricto de JavaScript en este archivo.
'use strict'
// Ventanas flotantes de Windows. El motor conserva el estado de los gestos.
// meter — Construye la barra de brillo o volumen correspondiente al lado de la pantalla.
// Parámetros → k → clave del control o de la opción.
// Llamadas posibles → icon, btn, brandMark.
// Devuelve el marcado que se inserta en la vista.
function meter(k){
 // Asocia «arrows» con «state.s.sub==='arrows'». Asocia «left» con «k==='brightness'».
 const arrows=state.s.sub==='arrows',left=k==='brightness'
 // Devuelve «'<section class="meter" id="'+k+'">'+icon(k)+'<b id="'+k+'Pct">—</b><div tabinde». Genera un
 // icono vectorial. Escoge la alternativa según «left». Operaciones icon(k) ·
 // btn(arrows?'media:arrow_'+(left?'left':'right…, arrows?icon(left?'back':'right') :icon('c…, '', arr… ·
 // icon(left?'back':'right') · icon('cycle') · btn('hide', brandMark(), '', 'Mostrar Visual Control') ·
 // brandMark().
 return '<section class="meter" id="'+k+'">'+icon(k)+'<b id="'+k+'Pct">—</b><div tabindex="0" role="slider" aria-valuemin="0" aria-valuemax="100" aria-label="'+(left?'Brillo':'Volumen')+'" class="rail" data-level="'+k+'"><i style="height:0"></i></div><small>'+(left?'Brillo':'Volumen')+'</small>'+(role==='main'?'':btn(arrows?'media:arrow_'+(left?'left':'right'):'media:toggle',arrows?icon(left?'back':'right') :icon('cycle'),'',arrows?'Enviar flecha':'Cambiar control multimedia')+btn('hide',brandMark(),'','Mostrar Visual Control'))+'</section>'
// Cierra el bloque o la expresión de meter.
}

// renderKeyboard — Decide entre mostrar solo el tirador o desplegar las teclas flotantes.
// Sin parámetros explícitos.
// Llamadas posibles → $, String, btn, icon, brandMark, deck.
// No retorna un valor explícito. Al terminar devuelve undefined.
function renderKeyboard(){
   // Actualiza «$('app').dataset.folded» a partir de «String(!!state.folded)». Operaciones $('app') ·
   // String(!!state.folded).
   $('app').dataset.folded=String(!!state.folded)
   // Evalúa «state.folded» antes de entrar en esta rama.
   if(state.folded){
    // Actualiza «$('app').innerHTML» a partir de
    // «btn('open_keyboard',icon('keyboard')+'Teclado'+icon('right'),'pullTab','Mostrar ». Construye el botón
    // con su acción. Operaciones $('app') · btn('open_keyboard', icon('keyboard')+'Teclado'+icon('right'),
    // 'pullTab', 'Mostrar teclado · V + T') · icon('keyboard') · icon('right').
    $('app').innerHTML=btn('open_keyboard',icon('keyboard')+'Teclado'+icon('right'),'pullTab','Mostrar teclado · V + T')
    // Termina la función en este punto.
    return
   // Cierra el bloque o la expresión de renderKeyboard.
   }
// Actualiza «$('app').innerHTML» a partir de «'<div class="between floatbar">'+ '<div class="row
// keyboardBrand">'+icon('keyboa». Operaciones $('app').
$('app').innerHTML='<div class="between floatbar">'+
   // Genera un icono vectorial. Operaciones icon('keyboard').
   '<div class="row keyboardBrand">'+icon('keyboard')+'<b>Teclado</b><span id="cursorMode"></span></div>'+
   // Añade al HTML del componente los elementos que se ven en esta plantilla.
   '<small id="keyboardNote">Oculta el teclado y haz clic en otro campo para escribir allí.</small>'+
   // Construye el botón con su acción. Operaciones btn('move_keyboard', '<span id="dockMove">Mover
   // arriba</span>').
   '<div class="row">'+btn('move_keyboard','<span id="dockMove">Mover arriba</span>')+
   // Construye el botón con su acción. Genera un icono vectorial. Operaciones btn('fold_keyboard',
   // icon('hide')+'Ocultar', 'primary', 'Elegir otro campo · V + T para abrir man…) · icon('hide').
   btn('fold_keyboard',icon('hide')+'Ocultar','primary','Elegir otro campo · V + T para abrir manualmente')+
   // Construye el botón con su acción. Operaciones btn('hide', brandMark()+'Volver', '', 'Mostrar Visual
   // Control') · brandMark() · deck().
   btn('hide',brandMark()+'Volver','','Mostrar Visual Control')+'</div></div>'+deck()
// Cierra el bloque o la expresión de renderKeyboard.
}

// renderNavigation — Construye la división de la pantalla en tercios.
// Sin parámetros explícitos.
// Llamadas posibles → $.
// No retorna un valor explícito. Al terminar devuelve undefined.
function renderNavigation(){
  // Actualiza «$('app').innerHTML» a partir de «'<div id="navStrip"><div class="navZones"><span>←
  // IZQ</span><span>CENTRO</span><». Operaciones $('app').
  $('app').innerHTML='<div id="navStrip"><div class="navZones"><span>← IZQ</span><span>CENTRO</span><span>DER →</span></div><i id="navLeft" class="navDot" hidden>I</i><i id="navRight" class="navDot" hidden>D</i></div><div id="navStatus"><span id="navMode"></span><span id="navL"></span><span id="navR"></span><b id="navResult"></b><span id="navTarget"></span></div>'
// Cierra el bloque o la expresión de renderNavigation.
}
// renderShortcuts — Prepara el indicador de progreso de los atajos.
// Sin parámetros explícitos.
// Llamadas posibles → $, btn.
// No retorna un valor explícito. Al terminar devuelve undefined.
function renderShortcuts(){
  // Actualiza «$('app').innerHTML» a partir de «'<div class="row floatcmd"><span
  // id="feedback"></span>'+btn('hide','Mostrar','pr». Construye el botón con su acción. Operaciones $('app') ·
  // btn('hide', 'Mostrar', 'primary').
  $('app').innerHTML='<div class="row floatcmd"><span id="feedback"></span>'+btn('hide','Mostrar','primary')+'</div>'
// Cierra el bloque o la expresión de renderShortcuts.
}

// pinchText — Describe qué mano está intentando cambiar el submodo.
// Parámetros → pinch → estado de la pinza entre dedos.
// Retornos con valor → 'Pinza '+side+' · '+(pinch.accepted?'Suelta para repetir':'Mantén').
function pinchText(pinch){
 // Asocia «side» con «pinch.hand==='left'?'izquierda':'derecha'». Escoge la alternativa según
 // «pinch.hand==='left'».
 const side=pinch.hand==='left'?'izquierda':'derecha'
 // Devuelve «'Pinza '+side+' · '+(pinch.accepted?'Suelta para repetir':'Mantén')». Escoge la alternativa según
 // «pinch.accepted».
 return 'Pinza '+side+' · '+(pinch.accepted?'Suelta para repetir':'Mantén')
// Cierra el bloque o la expresión de pinchText.
}

// updateNavigation — Coloca las manos y refleja el último cruce en la guía de tercios.
// Sin parámetros explícitos.
// Llamadas posibles → document.querySelectorAll('.navZones span').forEach, document.querySelectorAll, set, $,
// clamp, dot.classList.toggle, pinchText.
// No retorna un valor explícito. Al terminar devuelve undefined.
function updateNavigation(){
 // Asocia «s» con «state.s». Asocia «h» con «s.nav_hands||{}». Asocia «report» con «state.nav_report».
 const s=state.s,h=s.nav_hands||{},report=state.nav_report
 // Asocia «pose» con «{index:'índice',palm:'palma',fist:'puño',v:'V',other:'otra'}». Define el campo «index».
 // Define el campo «palm».
 const pose={index:'índice',palm:'palma',fist:'puño',v:'V',other:'otra'}
 // Asocia «zone» con «{left:'izq',center:'centro',right:'der'}». Define el campo «left». Define el campo
 // «center».
 const zone={left:'izq',center:'centro',right:'der'}
 // Asocia «player» con «s.sub==='player'&&!s.app_chord».
 const player=s.sub==='player'&&!s.app_chord
 // Asocia «levels» con «!player&&s.sub!=='arrows'&&!s.app_chord».
 const levels=!player&&s.sub!=='arrows'&&!s.app_chord
 // Asocia «labels» con «player?['ANTERIOR · −10 s','CENTRO','SIGUIENTE · +10 s']:levels?['BRILLO · I','C».
 // Escoge la alternativa según «player». Escoge la alternativa según «levels».
 const labels=player?['ANTERIOR · −10 s','CENTRO','SIGUIENTE · +10 s']:levels?['BRILLO · I','CENTRO','VOLUMEN · D']:['←  IZQUIERDA','CENTRO','DERECHA  →']
 // Aplica la función a cada entrada. Actualiza «el.textContent» a partir de «labels[i]». Operaciones
 // document.querySelectorAll('.navZones span').forEach(función de respuesta) ·
 // document.querySelectorAll('.navZones span').
 document.querySelectorAll('.navZones span').forEach((el,i)=>el.textContent=labels[i])
 // Actualiza el texto del indicador. Escoge la alternativa según «s.camera!=='on'». Escoge la alternativa
 // según «s.app_chord». Operaciones set('navMode', s.camera!=='on'?'Cámara inactiva':s.app_c…).
 set('navMode',s.camera!=='on'?'Cámara inactiva':s.app_chord?'V derecha · programas':s.sub==='arrows'?'Flechas · V + M para mouse':player?'Reproductor · V + M para mouse':'Niveles')
 // Recorre los elementos en el orden del bucle. Reserva el nombre «[k,id,label]».
 for(const [k,id,label] of [['left','Left','I'],['right','Right','D']]){
  // Asocia «hand» con «h[k]». Asocia «dot» con «$('nav'+id)». Operaciones $('nav'+id).
  const hand=h[k],dot=$('nav'+id)
  // Actualiza «dot.hidden» a partir de «!hand?.point||s.camera!=='on'».
  dot.hidden=!hand?.point||s.camera!=='on'
  // Evalúa «!dot.hidden» antes de entrar en esta rama.
  if(!dot.hidden){
   // Actualiza «dot.style.left» a partir de «clamp(hand.point[0]*100,2.4,97.6)+'%'». Operaciones
   // clamp(hand.point[0]*100, 2.4, 97.6).
   dot.style.left=clamp(hand.point[0]*100,2.4,97.6)+'%'
   // Actualiza «dot.style.top» a partir de «clamp(hand.point[1]*100,20,80)+'%'». Operaciones
   // clamp(hand.point[1]*100, 20, 80).
   dot.style.top=clamp(hand.point[1]*100,20,80)+'%'
   // Activa o desactiva la clase de estilo. Operaciones dot.classList.toggle('armed', hand.armed).
   dot.classList.toggle('armed',hand.armed)
  // Cierra el bloque o la expresión de updateNavigation.
  }
  // Evalúa «levels» antes de entrar en esta rama.
  if(levels){
   // Actualiza el texto del indicador. Escoge la alternativa según «k==='left'». Escoge la alternativa según
   // «!hand?.point». Operaciones set(k==='left'?'navL':'navR', label+' · '+(!hand?.point?'sin mano':(pos…).
   set(k==='left'?'navL':'navR',label+' · '+(!hand?.point?'sin mano':(pose[hand.pose]||'otra')+' · '+zone[hand.zone]))
   // Omite el resto de esta iteración y procesa el siguiente elemento.
   continue
  // Cierra el bloque o la expresión de updateNavigation.
  }
  // Actualiza el texto del indicador. Escoge la alternativa según «k==='left'». Escoge la alternativa según
  // «!hand?.point». Operaciones set(k==='left'?'navL':'navR', label+' · '+(!hand?.point?'sin mano':(pos…).
  set(k==='left'?'navL':'navR',label+' · '+(!hand?.point?'sin mano':(pose[hand.pose]||'otra')+' · '+zone[hand.zone]+(hand.enabled?(hand.armed?' · lista':' · vuelve al centro'):' · inactiva')))
 // Cierra el bloque o la expresión de updateNavigation.
 }
 // Actualiza «$('navStrip').dataset.nav» a partir de
 // «s.nav||(s.side==='brightness'?'level_left':s.side==='volume'?'level_right':'')». Escoge la alternativa
 // según «s.side==='brightness'». Operaciones $('navStrip').
 $('navStrip').dataset.nav=s.nav||(s.side==='brightness'?'level_left':s.side==='volume'?'level_right':'')
 // Asocia «names» con «{arrow_left:'←',arrow_right:'→',tab_left:'Pestaña ← · Ctrl + Re Pág',tab_right:'».
 // Define el campo «arrow_left». Define el campo «arrow_right».
 const names={arrow_left:'←',arrow_right:'→',tab_left:'Pestaña ← · Ctrl + Re Pág',tab_right:'Pestaña → · Ctrl + Av Pág',app_left:'Mayús + Alt + Tab',app_right:'Alt + Tab'}
 // Asocia «results» con «{enviando:'Enviando',enviado:'Enviado',titulo:'Cambió el título',cambio:'Cambio ».
 // Define el campo «enviando». Define el campo «enviado».
 const results={enviando:'Enviando',enviado:'Enviado',titulo:'Cambió el título',cambio:'Cambio confirmado',sin_cambio:'Enviado · sin cambio de ventana',sin_verificar:'Enviado · sin verificación',rechazado:'Windows rechazó la orden',foco_overlay:'La ayuda tomó el foco'}
 // Actualiza el texto del indicador. Escoge la alternativa según «report». Operaciones set('navResult',
 // report?'#'+report.total+' · '+names[repor…).
 set('navResult',report?'#'+report.total+' · '+names[report.action]+' · '+results[report.result]:'Sin órdenes')
 // Actualiza «$('navResult').dataset.result» a partir de «report?.result||''». Operaciones $('navResult').
 $('navResult').dataset.result=report?.result||''
 // Actualiza el texto del indicador. Escoge la alternativa según «levels». Operaciones set('navTarget',
 // levels?'':report?.after||report?.before||…).
 set('navTarget',levels?'':report?.after||report?.before||'')
 // Evalúa «player» antes de entrar en esta rama.
 if(player){
  // Actualiza el texto del indicador. Operaciones set('navTarget', state.player?.source||'Automático').
  set('navTarget',state.player?.source||'Automático')
  // Actualiza el texto del indicador. Operaciones set('navResult',
  // state.player?.error||transportLabel[s.nav…).
  set('navResult',state.player?.error||transportLabel[s.nav]||'Izq · pista   /   Der · 10 s')
 // Cierra el bloque o la expresión de updateNavigation.
 }
 // Evalúa «levels» antes de entrar en esta rama.
 if(levels){
  // Asocia «value» con «state.levels[s.side]».
  const value=state.levels[s.side]
  // Asocia «hint» con «s.side==='volume'?'Volumen · confirma con la izquierda':'Brillo · confirma con l».
  // Escoge la alternativa según «s.side==='volume'».
  const hint=s.side==='volume'?'Volumen · confirma con la izquierda':'Brillo · confirma con la derecha'
  // Actualiza el texto del indicador. Escoge la alternativa según «s.side». Escoge la alternativa según
  // «value==null». Operaciones set('navResult', s.side?(value==null?'—':value+'%')+' · '+…).
  set('navResult',s.side?(value==null?'—':value+'%')+' · '+hint:s.level_hint||state.message||'Índice y pulgar · tres dedos doblados')
 // Cierra el bloque o la expresión de updateNavigation.
 }
 // Evalúa «s.pinch» antes de entrar en esta rama.
 if(s.pinch){
  // Actualiza el texto del indicador. Operaciones set('navResult', pinchText(s.pinch)+' · '+s.pinch.progress…)
  // · pinchText(s.pinch).
  set('navResult',pinchText(s.pinch)+' · '+s.pinch.progress+'%')
  // Actualiza «$('navResult').dataset.result» a partir de «s.pinch.accepted?'cambio':''». Escoge la
  // alternativa según «s.pinch.accepted». Operaciones $('navResult').
  $('navResult').dataset.result=s.pinch.accepted?'cambio':''
  // Actualiza el texto del indicador. Operaciones set('navTarget', '').
  set('navTarget','')
 // Cierra el bloque o la expresión de updateNavigation.
 }
// Cierra el bloque o la expresión de updateNavigation.
}
