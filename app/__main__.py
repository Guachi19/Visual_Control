# Documentación original de __main__.py.
"""Vista rápida WebView2 para desarrollar sin instalar herramientas de Rust."""
# Importa Path desde pathlib.
from pathlib import Path
# Carga sys para usarlo en este ámbito.
import sys

# meter_position — Calcula el borde de cada medidor y reserva espacio para la guía inferior.
# Parámetro role → identificador de la ventana.
# Parámetro area → rectángulo de trabajo del monitor.
# Parámetro width → ancho en píxeles.
# Parámetro height → alto en píxeles.
# Parámetro scale por defecto 1 → factor de escala del monitor.
# Llamadas directas según la ruta que se tome → round, max, min.
# Retornos explícitos → (left if role == 'brightness' else max(left, right - width), max(top, min(limit, top +
# …
def meter_position(role,area,width,height,scale=1):
    # Asigna a «(left, top, right, bottom)» la referencia actual de «area».
    left,top,right,bottom=area
    # Calcula la diferencia entre «bottom» y «top». Asigna el resultado a «usable».
    usable=bottom-top
    # Reservar la franja de tercios y la pestaña del teclado en pantallas pequeñas.
    # Calcula la diferencia entre «bottom - round(244 * scale)» y «height». Asigna el resultado a «limit».
    limit=bottom-round(244*scale)-height
    # Entrega «(left if role == 'brightness' else max(left, right - width), max(top, min(limit, top + …» al
    # código que llamó a la función.
    return (left if role=='brightness' else max(left,right-width),
            # Continúa la expresión de meter_position con «max(top,min(limit,top+(usable-height)//2)))».
            max(top,min(limit,top+(usable-height)//2)))


# anchor_meter — Mide el ancho real de la ventana y compensa la escala de Windows para que quepa en el
# monitor.
# Parámetro role → identificador de la ventana.
# Parámetro win → ventana de la interfaz.
# Llamadas directas según la ruta que se tome → c.c_void_p, win.native.Handle.ToInt64, w.RECT,
# user.GetWindowRect, c.byref, hasattr, user.GetDpiForSystem, meter_position, work_area, user.SetWindowPos.
# Al terminar normalmente devuelve None.
def anchor_meter(role,win):
    # Documentación original de anchor_meter.
    """WinForms puede imponer un ancho mínimo mayor que el solicitado."""
    # Carga ctypes como c para usarlo en este ámbito.
    import ctypes as c
    # Importa wintypes como w desde ctypes.
    from ctypes import wintypes as w
    # Importa work_area desde application.desktop.keyboard_dock.
    from application.desktop.keyboard_dock import work_area
    # Llama a «c.c_void_p» con «win.native.Handle.ToInt64()». Asigna el resultado a «hwnd».
    hwnd=c.c_void_p(win.native.Handle.ToInt64())
    # Asigna a «user» la referencia actual de «c.windll.user32».
    user=c.windll.user32
    # Llama a «w.RECT» sin pasar argumentos. Asigna el resultado a «rect».
    rect=w.RECT()
    # Entra en esta rama si se cumple «user.GetWindowRect(hwnd, c.byref(rect))».
    if user.GetWindowRect(hwnd,c.byref(rect)):
        # Elige «user.GetDpiForSystem() / 96» si se cumple «hasattr(user, 'GetDpiForSystem')» y en otro caso
        # usa «1». Asigna el resultado a «scale».
        scale=user.GetDpiForSystem()/96 if hasattr(user,"GetDpiForSystem") else 1
        # Llama a «meter_position» con «role, area ← work_area(), width ← rect.right - rect.left, height ←
        # rect.bottom - rect.top, scale». Asigna el resultado a «(x, y)».
        x,y=meter_position(role,work_area(),rect.right-rect.left,rect.bottom-rect.top,scale)
        # Llama a «user.SetWindowPos» con «hwnd, None, x, y, 0, 0, 21».
        user.SetWindowPos(hwnd,None,x,y,0,0,0x0015)  # no redimensionar, activar ni cambiar orden


# frontend_html — Incorpora CSS, JavaScript e imágenes al HTML local. Omite el tutorial en ventanas
# auxiliares.
# Parámetro base → directorio de la interfaz web.
# Parámetro include_guide por defecto True → incluye el tutorial en el HTML generado.
# Llamadas directas según la ruta que se tome → (base / 'index.html').read_text, re.sub,
# base64.b64encode((base / 'Logo.png').read_bytes()).decode, base64.b64encode, (base / 'Logo.png').read_bytes,
# html.replace.
# Retornos explícitos → html.replace("script-src 'self'", "script-src 'self' 'unsafe-eval'").
def frontend_html(base, *, include_guide=True):
    # Documentación original de frontend_html.
    """WebView2 abre el mismo HTML que Tauri, con los recursos locales incorporados."""
    # Carga base64 para usarlo en este ámbito.
    import base64
    # Carga re para usarlo en este ámbito.
    import re
    # Lee el archivo como texto mediante «(base / 'index.html').read_text» con «encoding='utf-8'». Asigna el
    # resultado a «html».
    html=(base/'index.html').read_text(encoding='utf-8')
    # Entra en esta rama si se cumple «not include_guide».
    if not include_guide:
        # Excluir el bloque de guía evita replicar imágenes y demostraciones en cada ventana flotante.
        html=re.sub(r'<!-- guide:start -->.*?<!-- guide:end -->','',html,flags=re.S)
    # frontend_html.inline — Sustituye cada referencia de estilo o script por el contenido del archivo.
    # Parámetro match → coincidencia con una referencia a un recurso local.
    # Llamadas directas según la ruta que se tome → path.read_text.
    # Retornos explícitos → f"<{tag}>{path.read_text(encoding='utf-8')}</{tag}>".
    def inline(match):
        # Forma la ruta «base / (match[1] or match[2])». Asigna el resultado a «path».
        path=base/(match[1] or match[2])
        # Elige «'style'» si se cumple «match[1]» y en otro caso usa «'script'». Asigna el resultado a «tag».
        tag='style' if match[1] else 'script'
        # Entrega «f"<{tag}>{path.read_text(encoding='utf-8')}</{tag}>"» al código que llamó a la función.
        return f'<{tag}>{path.read_text(encoding="utf-8")}</{tag}>'
    # Llama a «re.sub» con «'<link rel="stylesheet" href="([\\w.-]+)">|<s…, inline, html». Asigna el resultado
    # a «html».
    html=re.sub(r'<link rel="stylesheet" href="([\w.-]+)">|<script src="([\w.-]+)"></script>',inline,html)
    # Decodifica el contenido mediante «base64.b64encode((base / 'Logo.png').read_bytes()).decode» con
    # «'ascii'». Asigna el resultado a «logo».
    logo=base64.b64encode((base/'Logo.png').read_bytes()).decode('ascii')
    # Llama a «html.replace» con «'url("Logo.png")', 'url("data:image/png;base64,' + logo + '")'». Asigna el
    # resultado a «html».
    html=html.replace('url("Logo.png")','url("data:image/png;base64,'+logo+'")')
    # frontend_html.reference — Incrusta la foto de la seña para mostrarla sin servidor web.
    # Parámetro match → coincidencia con una referencia a un recurso local.
    # Llamadas directas según la ruta que se tome → (base / 'guide' / match[1]).read_bytes,
    # base64.b64encode(image).decode, base64.b64encode.
    # Retornos explícitos → 'url("data:image/jpeg;base64,' + base64.b64encode(image).decode('ascii') + '")'.
    def reference(match):
        # Lee el archivo como bytes mediante «(base / 'guide' / match[1]).read_bytes». Asigna el resultado a
        # «image».
        image=(base/'guide'/match[1]).read_bytes()
        # Entrega «'url("data:image/jpeg;base64,' + base64.b64encode(image).decode('ascii') + '")'» al código
        # que llamó a la función.
        return 'url("data:image/jpeg;base64,'+base64.b64encode(image).decode('ascii')+'")'
    # Llama a «re.sub» con «'url\\("guide/([a-z]+\\.jpg)"\\)', reference, html». Asigna el resultado a «html».
    html=re.sub(r'url\("guide/([a-z]+\.jpg)"\)',reference,html)
    # El adaptador local usa eval para resolver las promesas de su API.
    # Llama a «html.replace» con «"script-src 'self'", "script-src 'self' 'unsafe-eval'"» y devuelve el
    # resultado.
    return html.replace("script-src 'self'", "script-src 'self' 'unsafe-eval'")


# main — Prepara la identidad de la aplicación, crea WebView2 y conecta la sesión de escritorio.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → SystemExit,
# ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID, Path(__file__).resolve, Path, frontend_html,
# set, Session, make, webview.start, str.
# Al terminar normalmente devuelve None.
def main():
    # Entra en esta rama si se cumple «sys.platform != 'win32'». Interrumpe el flujo y comunica
    # «SystemExit('Usa Windows para el control del equipo.')».
    if sys.platform!='win32':raise SystemExit('Usa Windows para el control del equipo.')
    # Carga ctypes para usarlo en este ámbito.
    import ctypes
    # Identidad propia antes de crear la primera ventana de Windows.
    # El identificador de Windows agrupa la aplicación bajo su propio icono.
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("com.guachi19.visualcontrol")
    # Carga webview para usarlo en este ámbito.
    import webview
    # Importa Session desde app.bridge.
    from app.bridge import Session
    # Carga json para usarlo en este ámbito.
    import json
    # Forma la ruta «Path(__file__).resolve().parents[1] / 'frontend'». Asigna el resultado a «base».
    base=Path(__file__).resolve().parents[1]/'frontend'
    # Forma la ruta «base.parent / 'src-tauri' / 'icons' / 'VisualControl.ico'». Asigna el resultado a «icon».
    icon=base.parent/'src-tauri'/'icons'/'VisualControl.ico'
    # Llama a «frontend_html» con «base, include_guide=False». Asigna el resultado a «overlay_html».
    overlay_html=frontend_html(base,include_guide=False)
    # Agrupa 0 entradas en un diccionario. Asigna el resultado a «windows».
    windows={}
    # Usa «{'main'}». Asigna el resultado a «active».
    active={'main'}
    # Construye un conjunto sin elementos. Asigna el resultado a «ready». Llamadas de esta línea → set().
    ready=set()
    # main.Api — Es la superficie de llamadas que Python expone a la interfaz.
    # Métodos definidos aquí → post.
    class Api:
        # main.Api.post — Identifica la ventana lista y encola su mensaje para procesarlo fuera de la vista.
        # Parámetro payload → mensaje de la interfaz para el motor.
        # Llamadas directas según la ruta que se tome → payload.get, ready.add, session.events.put.
        # Al terminar normalmente devuelve None.
        def post(self,payload):
            # Entra en esta rama si se cumple «payload.get('op') == 'ready'». Agrega a «ready» el valor
            # «payload['role']». Llamadas de esta línea → ready.add(payload['role']).
            if payload.get('op')=='ready':ready.add(payload['role'])
            # Encola el mensaje para el consumidor mediante «session.events.put» con «payload».
            session.events.put(payload)

    # main.make — Crea la ventana principal o una auxiliar con el papel que leerá JavaScript.
    # Parámetro role → identificador de la ventana.
    # Llamadas directas según la ruta que se tome → frontend_html, dict, html.replace, Api,
    # webview.create_window, hasattr, u.GetDpiForSystem, round, u.GetSystemMetrics, keyboard_bounds, min, max,
    # work_area, ctypes.c_void_p, win.native.Handle.ToInt64, u.GetWindowLongW, u.SetWindowLongW,
    # u.SetWindowPos, {'keyboard': 219, 'navigation': 177}.get, u.SetLayeredWindowAttributes.
    # Retornos explícitos → win.
    def make(role):
        # Elige «frontend_html(base)» si se cumple «role == 'main'» y en otro caso usa «overlay_html». Asigna
        # el resultado a «html».
        html=frontend_html(base) if role=="main" else overlay_html
        # Crea un diccionario con «html=html.replace('data-role="main"', f'data-rol…, js_api=Api(),
        # background_color='#282837', text_select=True». Asigna el resultado a «opts».
        opts=dict(html=html.replace('data-role="main"',f'data-role="{role}"'),js_api=Api(),
                  # Pasa el argumento text_select = «True» a «dict».
                  background_color='#282837',text_select=True)
        # Entra en esta rama si se cumple «role == 'main'».
        if role=='main':
            # Llama a «webview.create_window» con «'Visual Control', width=980, height=700, min_size=(680,
            # 540), **opts». Asigna el resultado a «win».
            win=webview.create_window('Visual Control',width=980,height=700,min_size=(680,540),**opts)
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Carga ctypes para usarlo en este ámbito.
            import ctypes
            # Asigna a «u» la referencia actual de «ctypes.windll.user32».
            u=ctypes.windll.user32
            # Elige «u.GetDpiForSystem() / 96» si se cumple «hasattr(u, 'GetDpiForSystem')» y en otro caso usa
            # «1». Asigna el resultado a «scale».
            scale=u.GetDpiForSystem()/96 if hasattr(u,'GetDpiForSystem') else 1
            # Usa «(round(u.GetSystemMetrics(0) / scale), round(u.GetSystemMetrics(1) / scale))». Asigna el
            # resultado a «(w, h)».
            w,h=round(u.GetSystemMetrics(0)/scale),round(u.GetSystemMetrics(1)/scale)
            # Entra en esta rama si se cumple «role == 'keyboard'».
            if role=='keyboard':
                # Importa keyboard_bounds desde application.desktop.keyboard_dock.
                from application.desktop.keyboard_dock import keyboard_bounds
                # Llama a «keyboard_bounds» con «area ← session.keyboard.area, side ← session.keyboard.side,
                # folded ← session.keyboard.folded». Asigna el resultado a «rect».
                rect=keyboard_bounds(session.keyboard.area,session.keyboard.side,session.keyboard.folded)
                # Recorre «rect» usando «v» para producir «round(v / scale)». Asigna el resultado a «(x, y,
                # ww, hh)».
                x,y,ww,hh=(round(v/scale) for v in rect)
            # Si las ramas anteriores fallaron, comprueba «role == 'navigation'».
            elif role=='navigation':
                # Usa «(w, min(156, max(108, h // 6 + 10)))». Asigna el resultado a «(ww, hh)».
                ww,hh=w,min(156,max(108,h//6+10))
                # Importa work_area desde application.desktop.keyboard_dock.
                from application.desktop.keyboard_dock import work_area
                # Recorre «work_area()» usando «v» para producir «round(v / scale)». Asigna el resultado a
                # «(left, top, right, bottom)».
                left,top,right,bottom=(round(v/scale) for v in work_area())
                # Calcula la diferencia entre «right» y «left». Asigna el resultado a «ww».
                ww=right-left
                # Usa «(left, max(top, bottom - hh - 84))». Asigna el resultado a «(x, y)».
                x,y=left,max(top,bottom-hh-84)
            # Si las ramas anteriores fallaron, comprueba «role == 'shortcuts'».
            elif role=='shortcuts':
                # Usa «(min(680, w), 76)». Asigna el resultado a «(ww, hh)».
                ww,hh=min(680,w),76
                # Usa «((w - ww) // 2, 12)». Asigna el resultado a «(x, y)».
                x,y=(w-ww)//2,12
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Importa work_area desde application.desktop.keyboard_dock.
                from application.desktop.keyboard_dock import work_area
                # Llama a «work_area» sin pasar argumentos. Asigna el resultado a «(_, top, _, bottom)».
                _,top,_,bottom=work_area()
                # Usa «(116, min(510, max(260, round((bottom - top) / scale) - 244)))». Asigna el resultado a
                # «(ww, hh)».
                ww,hh=116,min(510,max(260,round((bottom-top)/scale)-244))
                # Usa «(0 if role == 'brightness' else w - ww, (h - hh) // 2)». Asigna el resultado a «(x,
                # y)».
                x,y=(0 if role=='brightness' else w-ww),(h-hh)//2
            # Llama a «webview.create_window» con «'VC · ' + role, width=ww, height=hh, min_size=(42, 55),
            # x=x, y=y, on_top=True, focus=False, frameless=True, easy_drag=False, resizable=False, **opts».
            # Asigna el resultado a «win».
            win=webview.create_window('VC · '+role,width=ww,height=hh,min_size=(42,55),
                # Pasa «**opts» a «webview.create_window».
                x=x,y=y,on_top=True,focus=False,frameless=True,easy_drag=False,resizable=False,**opts)
        # Entra en esta rama si se cumple «role != 'main'».
        if role!='main':
            # Las ayudas flotantes no son candidatas para Alt+Tab ni toman el foco.
            # Llama a «ctypes.c_void_p» con «win.native.Handle.ToInt64()». Asigna el resultado a «hwnd».
            hwnd=ctypes.c_void_p(win.native.Handle.ToInt64())
            # Opera con «u.GetWindowLongW(hwnd, -20) | 134217728 | 128» y «~262144». Asigna el resultado a
            # «style».
            style=(u.GetWindowLongW(hwnd,-20) | 0x08000000 | 0x80) & ~0x40000
            # Entra en esta rama si se cumple «role != 'shortcuts'». Aplica BitOr con «524288» y actualiza
            # «style».
            if role!='shortcuts':style|=0x80000
            # Entra en esta rama si se cumple «role == 'navigation'». Aplica BitOr con «32» y actualiza
            # «style».
            if role=='navigation':style|=0x20  # WS_EX_TRANSPARENT, paso de clics al escritorio
            # Llama a «u.SetWindowLongW» con «hwnd, -20, style».
            u.SetWindowLongW(hwnd,-20,style)
            # Llama a «u.SetWindowPos» con «hwnd, None, 0, 0, 0, 0, 55».
            u.SetWindowPos(hwnd,None,0,0,0,0,0x0037)  # marco actualizado sin mover ni activar
            # Entra en esta rama si se cumple «role != 'shortcuts'».
            if role!='shortcuts':
                # Llama a «{'keyboard': 219, 'navigation': 177}.get» con «role, 222». Asigna el resultado a
                # «alpha».
                alpha={'keyboard':219,'navigation':177}.get(role,222)
                # Llama a «u.SetLayeredWindowAttributes» con «hwnd, 0, alpha, 2».
                u.SetLayeredWindowAttributes(hwnd,0,alpha,2)
        # Asigna a «windows[role]» la referencia actual de «win».
        windows[role]=win
        # Entrega «win» al código que llamó a la función.
        return win

    # main.deliver — Entrega el estado al destino y sincroniza su geometría y visibilidad.
    # Parámetro role → identificador de la ventana.
    # Parámetro data → datos de entrada.
    # Llamadas directas según la ruta que se tome → set, windows[name].native.Handle.ToInt64,
    # ctypes.windll.user32.ShowWindowAsync, ctypes.c_void_p, windows[name].hide, make, windows[name].show,
    # anchor_meter, active.clear, active.update, windows['keyboard'].native.Handle.ToInt64,
    # ctypes.windll.user32.SetWindowPos, windows[role].run_js, json.dumps.
    # Al terminar normalmente devuelve None.
    def deliver(role,data):
        # Entra en esta rama si se cumple «role == 'windows'».
        if role=='windows':
            # Construye un conjunto a partir de «data». Asigna el resultado a «target». Llamadas de esta línea
            # → set(data).
            target=set(data)
            # Recorre «active - target» y asigna cada elemento a «name».
            for name in active-target:
                # Entra en esta rama si se cumple «name == 'keyboard'».
                if name=='keyboard':
                    # Carga ctypes para usarlo en este ámbito.
                    import ctypes
                    # Llama a «windows[name].native.Handle.ToInt64» sin pasar argumentos. Asigna el resultado
                    # a «handle».
                    handle=windows[name].native.Handle.ToInt64()
                    # Llama a «ctypes.windll.user32.ShowWindowAsync» con «ctypes.c_void_p(handle), 0».
                    ctypes.windll.user32.ShowWindowAsync(ctypes.c_void_p(handle),0)
                # Llama a «windows[name].hide» sin pasar argumentos.
                else:windows[name].hide()
            # Recorre «target - active» y asigna cada elemento a «name».
            for name in target-active:
                # Entra en esta rama si se cumple «name not in windows». Llama a «make» con «role ← name».
                if name not in windows:make(name)
                # Si las ramas anteriores fallaron, comprueba «name == 'main'». Llama a «windows[name].show»
                # sin pasar argumentos.
                elif name=='main':windows[name].show()
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Carga ctypes para usarlo en este ámbito.
                    import ctypes
                    # Llama a «windows[name].native.Handle.ToInt64» sin pasar argumentos. Asigna el resultado
                    # a «handle».
                    handle=windows[name].native.Handle.ToInt64()
                    # Llama a «ctypes.windll.user32.ShowWindowAsync» con «ctypes.c_void_p(handle), 4».
                    ctypes.windll.user32.ShowWindowAsync(ctypes.c_void_p(handle),4)
                # Entra en esta rama si se cumple «name in ('volume', 'brightness')». Llama a «anchor_meter»
                # con «role ← name, win ← windows[name]».
                if name in ('volume','brightness'):anchor_meter(name,windows[name])
            # Llama a «active.clear» sin pasar argumentos.
            active.clear()
            # Llama a «active.update» con «target».
            active.update(target)
        # Si las ramas anteriores fallaron, comprueba «role == 'keyboard_bounds' and 'keyboard' in windows».
        elif role=='keyboard_bounds' and 'keyboard' in windows:
            # Carga ctypes para usarlo en este ámbito.
            import ctypes
            # Llama a «ctypes.c_void_p» con «windows['keyboard'].native.Handle.ToInt64()». Asigna el resultado
            # a «hwnd».
            hwnd=ctypes.c_void_p(windows['keyboard'].native.Handle.ToInt64())
            # Llama a «ctypes.windll.user32.SetWindowPos» con «hwnd, None, *data, 20».
            ctypes.windll.user32.SetWindowPos(hwnd,None,*data,0x0014)
        # Si las ramas anteriores fallaron, comprueba «role in ready and role in windows».
        elif role in ready and role in windows:
            # Llama a «windows[role].run_js» con «'window.receive(' + json.dumps(data, ensure_a…».
            windows[role].run_js('window.receive('+json.dumps(data,ensure_ascii=True)+')')

    # Llama a «Session» con «deliver». Asigna el resultado a «session».
    session=Session(deliver)
    # Llama a «make» con «role ← 'main'». Asigna el resultado a «main_win».
    main_win=make('main')
    # main.apply_icon — Asigna el icono de Visual Control al identificador nativo de la ventana.
    # Sin argumentos explícitos.
    # Llamadas directas según la ruta que se tome → Icon, str.
    # Al terminar normalmente devuelve None.
    def apply_icon():
        # Las versiones iniciales de pywebview 6 ignoran icon en WinForms.
        # Importa Icon desde System.Drawing.
        from System.Drawing import Icon
        # Llama a «Icon» con «str(icon)». Asigna el resultado a «main_win.native.Icon».
        main_win.native.Icon=Icon(str(icon))
    # Suma o incorpora «apply_icon» y actualiza «main_win.events.before_show».
    main_win.events.before_show+=apply_icon
    # main.closing — Coordina la solicitud de cierre con la sesión.
    # Sin argumentos explícitos.
    # Al terminar normalmente devuelve None.
    def closing():session.closed=True
    # Suma o incorpora «closing» y actualiza «main_win.events.closed».
    main_win.events.closed+=closing
    # main.loop — Mantiene la sesión hasta que termina y desmonta las ventanas.
    # Sin argumentos explícitos.
    # Llamadas directas según la ruta que se tome → session.select, session.dispatch, session.run, list,
    # win.destroy.
    # Al terminar normalmente devuelve None.
    def loop():
        # Entra en esta rama si se cumple «'--probar-clics' in sys.argv[1:]».
        if '--probar-clics' in sys.argv[1:]:
            # Llama a «session.select» con «'mouse'».
            session.select('mouse')
            # Llama a «session.dispatch» con «{'op': 'test_mouse', 'v': True}».
            session.dispatch({'op':'test_mouse','v':True})
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes. Llama a «session.run» sin pasar
        # argumentos.
        try:session.run()
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Recorre «list(webview.windows)» y asigna cada elemento a «win». Llama a «win.destroy» sin pasar
            # argumentos.
            for win in list(webview.windows):win.destroy()
    # Llama a «webview.start» con «loop, gui='edgechromium', private_mode=True, icon=str(icon)».
    webview.start(loop,gui='edgechromium',private_mode=True,icon=str(icon))

# Entra en esta rama si se cumple «__name__ == '__main__'». Llama a «main» sin pasar argumentos.
if __name__=='__main__':main()
