"""Vista rápida WebView2 para desarrollar sin instalar herramientas de Rust."""
from pathlib import Path
import sys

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
                ww,hh=min(680,w-12),min(238,h-64)
                x,y=(w-ww)//2,h-hh-56
            elif role=='shortcuts':
                ww,hh=min(680,w),76
                x,y=(w-ww)//2,12
            else:
                ww,hh=62,min(342,h-80)
                x,y=(0 if role=='brightness' else w-ww),(h-hh)//2
            win=webview.create_window('VC · '+role,width=ww,height=hh,min_size=(42,55),
                x=x,y=y,on_top=True,focus=False,frameless=True,easy_drag=False,resizable=False,**opts)
        windows[role]=win
        return win

    def deliver(role,data):
        if role=='windows':
            target=set(data)
            for name in active-target:windows[name].hide()
            for name in target-active:
                if name not in windows:make(name)
                elif name=='main':windows[name].show()
                else:
                    import ctypes
                    handle=windows[name].native.Handle.ToInt64()
                    ctypes.windll.user32.ShowWindowAsync(ctypes.c_void_p(handle),4)
            active.clear()
            active.update(target)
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
