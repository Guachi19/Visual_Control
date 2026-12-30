"""Vista rápida WebView2 para desarrollar sin instalar herramientas de Rust."""
from pathlib import Path
import sys

# Calcula el borde de cada medidor y reserva espacio para la guía inferior.
def meter_position(role,area,width,height,scale=1):
    left,top,right,bottom=area
    usable=bottom-top
    # Reservar la franja de tercios y la pestaña del teclado en pantallas pequeñas.
    limit=bottom-round(244*scale)-height
    return (left if role=='brightness' else max(left,right-width),
            max(top,min(limit,top+(usable-height)//2)))


# Mide el ancho real de la ventana y compensa la escala de Windows para que quepa en el monitor.
def anchor_meter(role,win):
    """WinForms puede imponer un ancho mínimo mayor que el solicitado."""
    import ctypes as c
    from ctypes import wintypes as w
    from application.desktop.keyboard_dock import work_area
    hwnd=c.c_void_p(win.native.Handle.ToInt64())
    user=c.windll.user32
    rect=w.RECT()
    if user.GetWindowRect(hwnd,c.byref(rect)):
        scale=user.GetDpiForSystem()/96 if hasattr(user,"GetDpiForSystem") else 1
        x,y=meter_position(role,work_area(),rect.right-rect.left,rect.bottom-rect.top,scale)
        user.SetWindowPos(hwnd,None,x,y,0,0,0x0015)  # no redimensionar, activar ni cambiar orden


# Incorpora CSS, JavaScript e imágenes al HTML local. Omite el tutorial en ventanas auxiliares.
def frontend_html(base, *, include_guide=True):
    """WebView2 abre el mismo HTML que Tauri, con los recursos locales incorporados."""
    import base64
    import re
    html=(base/'index.html').read_text(encoding='utf-8')
    if not include_guide:
        # Excluir el bloque de guía evita replicar imágenes y demostraciones en cada ventana
        # flotante.
        html=re.sub(r'<!-- guide:start -->.*?<!-- guide:end -->','',html,flags=re.S)
    # Sustituye cada referencia de estilo o script por el contenido del archivo.
    def inline(match):
        path=base/(match[1] or match[2])
        tag='style' if match[1] else 'script'
        return f'<{tag}>{path.read_text(encoding="utf-8")}</{tag}>'
    html=re.sub(r'<link rel="stylesheet" href="([\w.-]+)">|<script src="([\w.-]+)"></script>',inline,html)
    logo=base64.b64encode((base/'Logo.png').read_bytes()).decode('ascii')
    html=html.replace('url("Logo.png")','url("data:image/png;base64,'+logo+'")')
    # Incrusta la foto de la seña para mostrarla sin servidor web.
    def reference(match):
        image=(base/'guide'/match[1]).read_bytes()
        return 'url("data:image/jpeg;base64,'+base64.b64encode(image).decode('ascii')+'")'
    html=re.sub(r'url\("guide/([a-z]+\.jpg)"\)',reference,html)
    # El adaptador local usa eval para resolver las promesas de su API.
    return html.replace("script-src 'self'", "script-src 'self' 'unsafe-eval'")


# Prepara la identidad de la aplicación, crea WebView2 y conecta la sesión de escritorio.
def main():
    if sys.platform!='win32':raise SystemExit('Usa Windows para el control del equipo.')
    import ctypes
    # Identidad propia antes de crear la primera ventana de Windows.
    # El identificador de Windows agrupa la aplicación bajo su propio icono.
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("com.guachi19.visualcontrol")
    import webview
    from app.bridge import Session
    import json
    base=Path(__file__).resolve().parents[1]/'frontend'
    icon=base.parent/'src-tauri'/'icons'/'VisualControl.ico'
    overlay_html=frontend_html(base,include_guide=False)
    windows={}
    active={'main'}
    ready=set()
    # Es la superficie de llamadas que Python expone a la interfaz.
    class Api:
        # Identifica la ventana lista y encola su mensaje para procesarlo fuera de la vista.
        def post(self,payload):
            if payload.get('op')=='ready':ready.add(payload['role'])
            session.events.put(payload)

    # Crea la ventana principal o una auxiliar con el papel que leerá JavaScript.
    def make(role):
        html=frontend_html(base) if role=="main" else overlay_html
        opts=dict(html=html.replace('data-role="main"',f'data-role="{role}"'),js_api=Api(),
                  background_color='#282837',text_select=True)
        if role=='main':
            win=webview.create_window('Visual Control',width=980,height=700,min_size=(680,540),**opts)
        else:
            import ctypes
            u=ctypes.windll.user32
            scale=u.GetDpiForSystem()/96 if hasattr(u,'GetDpiForSystem') else 1
            w,h=round(u.GetSystemMetrics(0)/scale),round(u.GetSystemMetrics(1)/scale)
            if role=='keyboard':
                from application.desktop.keyboard_dock import keyboard_bounds
                rect=keyboard_bounds(session.keyboard.area,session.keyboard.side,session.keyboard.folded)
                x,y,ww,hh=(round(v/scale) for v in rect)
            elif role=='navigation':
                ww,hh=w,min(156,max(108,h//6+10))
                from application.desktop.keyboard_dock import work_area
                left,top,right,bottom=(round(v/scale) for v in work_area())
                ww=right-left
                x,y=left,max(top,bottom-hh-84)
            elif role=='shortcuts':
                ww,hh=min(680,w),76
                x,y=(w-ww)//2,12
            else:
                from application.desktop.keyboard_dock import work_area
                _,top,_,bottom=work_area()
                ww,hh=116,min(510,max(260,round((bottom-top)/scale)-244))
                x,y=(0 if role=='brightness' else w-ww),(h-hh)//2
            win=webview.create_window('VC · '+role,width=ww,height=hh,min_size=(42,55),
                x=x,y=y,on_top=True,focus=False,frameless=True,easy_drag=False,resizable=False,**opts)
        if role!='main':
            # Las ayudas flotantes no son candidatas para Alt+Tab ni toman el foco.
            hwnd=ctypes.c_void_p(win.native.Handle.ToInt64())
            style=(u.GetWindowLongW(hwnd,-20) | 0x08000000 | 0x80) & ~0x40000
            if role!='shortcuts':style|=0x80000
            if role=='navigation':style|=0x20  # WS_EX_TRANSPARENT, paso de clics al escritorio
            u.SetWindowLongW(hwnd,-20,style)
            u.SetWindowPos(hwnd,None,0,0,0,0,0x0037)  # marco actualizado sin mover ni activar
            if role!='shortcuts':
                alpha={'keyboard':219,'navigation':177}.get(role,222)
                u.SetLayeredWindowAttributes(hwnd,0,alpha,2)
        windows[role]=win
        return win

    # Entrega el estado al destino y sincroniza su geometría y visibilidad.
    def deliver(role,data):
        if role=='windows':
            target=set(data)
            for name in active-target:
                if name=='keyboard':
                    import ctypes
                    handle=windows[name].native.Handle.ToInt64()
                    ctypes.windll.user32.ShowWindowAsync(ctypes.c_void_p(handle),0)
                else:windows[name].hide()
            for name in target-active:
                if name not in windows:make(name)
                elif name=='main':windows[name].show()
                else:
                    import ctypes
                    handle=windows[name].native.Handle.ToInt64()
                    ctypes.windll.user32.ShowWindowAsync(ctypes.c_void_p(handle),4)
                if name in ('volume','brightness'):anchor_meter(name,windows[name])
            active.clear()
            active.update(target)
        elif role=='keyboard_bounds' and 'keyboard' in windows:
            import ctypes
            hwnd=ctypes.c_void_p(windows['keyboard'].native.Handle.ToInt64())
            ctypes.windll.user32.SetWindowPos(hwnd,None,*data,0x0014)
        elif role in ready and role in windows:
            windows[role].run_js('window.receive('+json.dumps(data,ensure_ascii=True)+')')

    session=Session(deliver)
    main_win=make('main')
    # Asigna el icono de Visual Control al identificador nativo de la ventana.
    def apply_icon():
        # Las versiones iniciales de pywebview 6 ignoran icon en WinForms.
        from System.Drawing import Icon
        main_win.native.Icon=Icon(str(icon))
    main_win.events.before_show+=apply_icon
    # Coordina la solicitud de cierre con la sesión.
    def closing():session.closed=True
    main_win.events.closed+=closing
    # Mantiene la sesión hasta que termina y desmonta las ventanas.
    def loop():
        if '--probar-clics' in sys.argv[1:]:
            session.select('mouse')
            session.dispatch({'op':'test_mouse','v':True})
        try:session.run()
        finally:
            for win in list(webview.windows):win.destroy()
    webview.start(loop,gui='edgechromium',private_mode=True,icon=str(icon))

if __name__=='__main__':main()
