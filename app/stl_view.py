# Documentación original de stl_view.py.
"""Visor STL de malla alámbrica, sin dependencia OpenGL."""
# Carga tkinter como tk para usarlo en este ámbito.
import tkinter as tk
# Carga numpy como np para usarlo en este ámbito.
import numpy as np
# Importa cos, sin desde math.
from math import cos,sin
# Importa Path desde pathlib.
from pathlib import Path
# Importa read_stl desde application.cad.stl.
from application.cad.stl import read_stl

# STLView — Proyecta una malla en el lienzo del prototipo.
# Métodos definidos aquí → __init__, visible, reset, motion, wheel, rotate, draw.
class STLView:
    # STLView.__init__ — Prepara lienzo y estado de rotación.
    # Parámetro root → raíz desde la que se resuelven los recursos.
    # Parámetro path → ruta en el sistema de archivos.
    # Puede modificar self.mesh, self.window, self.canvas, self.ax, self.ay, self.zoom, self.drag.
    # Llamadas directas según la ruta que se tome → read_stl, tk.Toplevel, self.window.title, Path,
    # self.window.geometry, tk.Canvas, self.canvas.pack, tk.Label(self.window, text=f'{count:,} triángulos ·
    # {len(self.mesh):,} visibles · Arras…, tk.Label, len, self.canvas.bind.
    # Al terminar normalmente devuelve None.
    def __init__(self,root,path):
        # Llama a «read_stl» con «path». Asigna el resultado a «(self.mesh, count)».
        self.mesh,count=read_stl(path)
        # Llama a «tk.Toplevel» con «root». Asigna el resultado a «self.window».
        self.window=tk.Toplevel(root)
        # Llama a «self.window.title» con «'Visual Control · ' + Path(path).name».
        self.window.title("Visual Control · "+Path(path).name)
        # Llama a «self.window.geometry» con «'680x510'».
        self.window.geometry("680x510")
        # Llama a «tk.Canvas» con «self.window, bg='#252535', highlightthickness=0». Asigna el resultado a
        # «self.canvas».
        self.canvas=tk.Canvas(self.window,bg="#252535",highlightthickness=0)
        # Empaqueta los campos con el formato binario indicado mediante «self.canvas.pack» con «fill='both',
        # expand=True».
        self.canvas.pack(fill="both",expand=True)
        # Llama a «tk.Label(self.window, text=f'{count:,} triángulos · {len(self.mes…» con «fill='x'».
        tk.Label(self.window,text=f"{count:,} triángulos · {len(self.mesh):,} visibles · Arrastra o pinza índice/pulgar izquierda · Rueda: zoom",
                 # Pasa el argumento pady = «7» a «tk.Label».
                 bg="#414152",fg="#FDDD37",wraplength=650,pady=7).pack(fill="x")
        # Asigna «0.5» a «self.ax». Asigna «0.6» a «self.ay». Asigna «0.75» a «self.zoom». Deja «self.drag»
        # sin un valor activo (None).
        self.ax=.5;self.ay=.6;self.zoom=.75;self.drag=None
        # Llama a «self.canvas.bind» con «'<Configure>', lambda e: self.draw()».
        self.canvas.bind("<Configure>",lambda e:self.draw())
        # Llama a «self.canvas.bind» con «'<ButtonPress-1>', lambda e: setattr(self, 'drag', (e.x, e.y))».
        self.canvas.bind("<ButtonPress-1>",lambda e:setattr(self,"drag",(e.x,e.y)))
        # Llama a «self.canvas.bind» con «'<B1-Motion>', self.motion».
        self.canvas.bind("<B1-Motion>",self.motion)
        # Llama a «self.canvas.bind» con «'<MouseWheel>', self.wheel».
        self.canvas.bind("<MouseWheel>",self.wheel)
        # Llama a «self.canvas.bind» con «'<Double-Button-1>', self.reset».
        self.canvas.bind("<Double-Button-1>",self.reset)
    # Aplica «@property» a la declaración siguiente.
    @property
    # STLView.visible — Consulta o modifica la visibilidad del visor.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → bool, self.window.winfo_exists, self.window.state.
    # Retornos explícitos → bool(self.window.winfo_exists() and self.window.state() == 'normal').
    def visible(self):
        # Convierte el resultado en verdadero o falso mediante «bool» con «self.window.winfo_exists() and
        # self.window.st…» y devuelve el resultado. Llamadas de esta línea → self.window.state().
        return bool(self.window.winfo_exists() and self.window.state()=="normal")
    # STLView.reset — Restaura la vista de la malla.
    # Parámetro _ por defecto None → se acepta para mantener la firma de la llamada.
    # Puede modificar self.ax, self.ay, self.zoom.
    # Llamadas directas según la ruta que se tome → self.draw.
    # Al terminar normalmente devuelve None.
    def reset(self,_=None):
        # Asigna «0.5» a «self.ax». Asigna «0.6» a «self.ay». Asigna «0.75» a «self.zoom». Llama a «self.draw»
        # sin pasar argumentos.
        self.ax=.5;self.ay=.6;self.zoom=.75;self.draw()
    # STLView.motion — Interpreta el desplazamiento del puntero sobre el visor.
    # Parámetro event → evento que desencadenó la operación.
    # Puede modificar self.drag.
    # Llamadas directas según la ruta que se tome → self.rotate.
    # Al terminar normalmente devuelve None.
    def motion(self,event):
        # Entra en esta rama si se cumple «self.drag».
        if self.drag:
            # Asigna a «(x, y)» la referencia actual de «self.drag».
            x,y=self.drag
            # Llama a «self.rotate» con «dx ← (event.x - x) * 0.012, dy ← (event.y - y) * 0.012».
            self.rotate((event.x-x)*.012,(event.y-y)*.012)
        # Usa «(event.x, event.y)». Asigna el resultado a «self.drag».
        self.drag=(event.x,event.y)
    # STLView.wheel — Ajusta la escala con la rueda.
    # Parámetro event → evento que desencadenó la operación.
    # Puede modificar self.zoom.
    # Llamadas directas según la ruta que se tome → max, min, self.draw.
    # Al terminar normalmente devuelve None.
    def wheel(self,event):
        # Selecciona el máximo de «0.15, min(5.0, self.zoom * (1.12 if event.delta > 0…». Asigna el resultado
        # a «self.zoom».
        self.zoom=max(.15,min(5.,self.zoom*(1.12 if event.delta>0 else 1/1.12)))
        # Llama a «self.draw» sin pasar argumentos.
        self.draw()
    # STLView.rotate — Acumula cambios de orientación.
    # Parámetro dx → cambio horizontal.
    # Parámetro dy → cambio vertical.
    # Puede modificar self.ax, self.ay.
    # Llamadas directas según la ruta que se tome → self.draw.
    # Al terminar normalmente devuelve None.
    def rotate(self,dx,dy):
        # Entra en esta rama si se cumple «self.visible».
        if self.visible:
            # Suma o incorpora «dy» y actualiza «self.ax». Suma o incorpora «dx» y actualiza «self.ay». Llama
            # a «self.draw» sin pasar argumentos.
            self.ax+=dy;self.ay+=dx;self.draw()
    # STLView.draw — Proyecta los vértices y vuelve a trazar la geometría.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → c.winfo_width, c.winfo_height, min, np.array, cos, sin,
    # np.argsort, p[:, :, 2].mean, c.delete, c.create_polygon, xy[i].ravel.
    # Retornos explícitos → None.
    def draw(self):
        # Entra en esta rama si se cumple «not self.visible». Termina la función en este punto y devuelve
        # None.
        if not self.visible:return
        # Asigna a «c» la referencia actual de «self.canvas». Usa «(c.winfo_width(), c.winfo_height())».
        # Asigna el resultado a «(w, h)».
        c=self.canvas;w,h=c.winfo_width(),c.winfo_height()
        # Entra en esta rama si se cumple «min(w, h) < 2». Termina la función en este punto y devuelve None.
        if min(w,h)<2:return
        # Usa «(self.ax, self.ay)». Asigna el resultado a «(a, b)».
        a,b=self.ax,self.ay
        # Construye un arreglo con los datos recibidos mediante «np.array» con «[[1, 0, 0], [0, cos(a),
        # -sin(a)], [0, sin(a),…». Asigna el resultado a «rx».
        rx=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
        # Construye un arreglo con los datos recibidos mediante «np.array» con «[[cos(b), 0, sin(b)], [0, 1,
        # 0], [-sin(b), 0,…». Asigna el resultado a «ry».
        ry=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])
        # Calcula el producto matricial de «self.mesh» por «(rx @ ry).T». Asigna el resultado a «p».
        p=self.mesh @ (rx @ ry).T
        # Llama a «np.argsort» con «p[:, :, 2].mean(axis=1)». Asigna el resultado a «order».
        order=np.argsort(p[:,:,2].mean(axis=1))
        # Multiplica «p[:, :, :2] * min(w, h)» y «self.zoom». Asigna el resultado a «xy».
        xy=p[:,:,:2]*min(w,h)*self.zoom
        # Suma o incorpora «w / 2» y actualiza «xy[:, :, 0]». Suma o incorpora «h / 2» y actualiza «xy[:, :,
        # 1]».
        xy[:,:,0]+=w/2;xy[:,:,1]+=h/2
        # Llama a «c.delete» con «'mesh'».
        c.delete("mesh")
        # Recorre «order» y asigna cada elemento a «i».
        for i in order:
            # Llama a «c.create_polygon» con «*xy[i].ravel(), fill='', outline='#9C8BEE', width=1,
            # tags='mesh'».
            c.create_polygon(*xy[i].ravel(),fill="",outline="#9C8BEE",width=1,tags="mesh")
