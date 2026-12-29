"""Vista rápida WebView2 para desarrollar sin instalar herramientas de Rust."""
from pathlib import Path
import sys

def meter_position(role,area,width,height):
    left,top,right,bottom=area
    return (left if role=='brightness' else max(left,right-width),
            max(top,top+(bottom-top-height)//2))


def anchor_meter(role,win):
    """WinForms puede imponer un ancho mínimo mayor que el solicitado."""
    import ctypes as c
    from ctypes import wintypes as w
    from application.desktop.keyboard_dock import work_area
    hwnd=c.c_void_p(win.native.Handle.ToInt64())
    user=c.windll.user32
    rect=w.RECT()
    if user.GetWindowRect(hwnd,c.byref(rect)):
        x,y=meter_position(role,work_area(),rect.right-rect.left,rect.bottom-rect.top)
        user.SetWindowPos(hwnd,None,x,y,0,0,0x0015)  # no redimensionar, activar ni cambiar orden


def main():
    if sys.platform!='win32':raise SystemExit('Usa Windows para el control del equipo.')
    import webview
    from app.bridge import Session
    import json
    base=Path(__file__).resolve().parents[1]/'frontend'
    template=(base/'index.html').read_text(encoding='utf-8')
    html=template.replace('<link rel="stylesheet" href="style.css">','<style>'+(base/'style.css').read_text(encoding='utf-8')+'</style>').replace('<script src="app.js"></script>','<script>'+(base/'app.js').read_text(encoding='utf-8')+'</script>')
    # El adaptador de desarrollo local usa eval para resolver las promesas de su API.
    html=html.replace("script-src 'self'", "script-src 'self' 'unsafe-eval'")
    windows={}
    active={'main'}
    ready=set()
    class Api:
        def post(self,payload):
            if payload.get('op')=='ready':ready.add(payload['role'])
            session.events.put(payload)

    def make(role):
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
                ww,hh=w,min(126,max(92,h//6))
                from application.desktop.keyboard_dock import work_area
                left,top,right,bottom=(round(v/scale) for v in work_area())
                ww=right-left
                x,y=left,max(top,bottom-hh-64)
            elif role=='shortcuts':
                ww,hh=min(680,w),76
                x,y=(w-ww)//2,12
            else:
                ww,hh=72,min(342,h-80)
                x,y=(0 if role=='brightness' else w-ww),(h-hh)//2
            win=webview.create_window('VC · '+role,width=ww,height=hh,min_size=(42,55),
                x=x,y=y,on_top=True,focus=False,frameless=True,easy_drag=False,resizable=False,**opts)
        if role!='main':
            # Las ayudas flotantes no son candidatas para Alt+Tab ni toman el foco.
            hwnd=ctypes.c_void_p(win.native.Handle.ToInt64())
            style=(u.GetWindowLongW(hwnd,-20) | 0x08000000 | 0x80) & ~0x40000
            if role in ('keyboard','navigation'):style|=0x80000
            if role=='navigation':style|=0x20  # WS_EX_TRANSPARENT, paso de clics al escritorio
            u.SetWindowLongW(hwnd,-20,style)
            u.SetWindowPos(hwnd,None,0,0,0,0,0x0037)  # marco actualizado sin mover ni activar
            if role in ('keyboard','navigation'):
                u.SetLayeredWindowAttributes(hwnd,0,209 if role=='keyboard' else 186,2)
        windows[role]=win
        return win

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
    def closing():session.closed=True
    main_win.events.closed+=closing
    def loop():
        if '--probar-clics' in sys.argv[1:]:
            session.select('mouse')
            session.dispatch({'op':'test_mouse','v':True})
        try:session.run()
        finally:
            for win in list(webview.windows):win.destroy()
    webview.start(loop,gui='edgechromium',private_mode=True)

if __name__=='__main__':main()
