'use strict'
// Misma distribución para la vista de prueba y la ventana sin foco.
function key(v,label=v,style='',cls=''){
 return '<button type="button" data-key="'+encodeURIComponent(v)+'" class="'+cls+'" style="'+style+'">'+label.replaceAll('&','&amp;').replaceAll('<','&lt;')+'</button>'
}
let symbolsPage=false,shift=false,sample=''
function deck(){
 const row=a=>'<div class="keyrow">'+a.join('')+'</div>'
 const ks=s=>[...s].map(c=>key(shift?c.toUpperCase():c))
 const special=(v,t,w=1.5)=>key(v,t,'flex:'+w,'special')
 return '<div class="keydeck"><div class="qwerty">'+
 row(ks(symbolsPage?'1234567890':'qwertyuiop'))+
 row(ks(symbolsPage?'@#$%&*+-/=':'asdfghjklñ'))+
 row([key('shift','Mayús','flex:1.6',shift?'on':'special'),...ks(symbolsPage?'!?¿¡()_':'zxcvbnm'),special('Backspace','⌫',1.6)])+
 row([special('numbers',symbolsPage?'ABC':'123'),special('F11','F11',1.25),key(','),special(' ','Espacio',4.5),key('.'),special('Enter','Enter',1.5)])+
 '</div></div>'
}
function keyboard(){
 return title('Teclado','En oculto, pulsa la pestaña inferior o arrástrala hacia arriba.',btn('hide','Usar en Windows','primary'))+
 '<div class="keyboardPrefs">'+check('keyboard_auto','Abrir al hacer clic en un campo de texto')+mouseModes()+'</div>'+'<textarea id="sample" class="preview" placeholder="Escribe aquí…" aria-label="Campo de prueba"></textarea>'+deck()+'<div class="notice" id="lastkey">F11 se envía desde el teclado flotante. Mayús cambia la siguiente letra.</div>'
}
function press(v){
 if(v==='shift'||v==='numbers'){if(v==='shift')shift=!shift;else symbolsPage=!symbolsPage;document.querySelector('.keydeck').outerHTML=deck();return}
 if(role==='keyboard'){send('key',v)}
 else{
  const t=$('sample')
  t.focus()
  let a=t.selectionStart,b=t.selectionEnd
  if(v==='Backspace'&&a===b)a=Math.max(0,a-1)
  if(v==='Delete'&&a===b)b=Math.min(t.value.length,b+1)
  const pos={Home:0,End:t.value.length,Left:Math.max(0,a-1),Right:Math.min(t.value.length,b+1),Up:0,Down:t.value.length}
  if(v in pos)t.setSelectionRange(pos[v],pos[v])
  else if(v.length===1||['Enter','Tab','Backspace','Delete'].includes(v))
   t.setRangeText(v==='Enter'?'\n':v==='Tab'?'\t':v.length===1?v:'',a,b,'end')
  sample=t.value;if(state.monitor)set('liveDetail',sample.slice(-45));set('lastkey','Última tecla · '+(v===' '?'Espacio':v))
 }
 if(shift&&v.length===1){shift=false;document.querySelector('.keydeck').outerHTML=deck()}
}
