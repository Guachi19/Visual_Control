"""Visor STL de malla alámbrica, sin dependencia OpenGL."""
import tkinter as tk
import numpy as np
from math import cos,sin
from pathlib import Path
from application.cad.stl import read_stl

# Proyecta una malla en el lienzo del prototipo.
class STLView:
    # Prepara lienzo y estado de rotación.
    def __init__(self,root,path):
        self.mesh,count=read_stl(path)
        self.window=tk.Toplevel(root)
        self.window.title("Visual Control · "+Path(path).name)
        self.window.geometry("680x510")
        self.canvas=tk.Canvas(self.window,bg="#252535",highlightthickness=0)
        self.canvas.pack(fill="both",expand=True)
        tk.Label(self.window,text=f"{count:,} triángulos · {len(self.mesh):,} visibles · Arrastra o pinza índice/pulgar izquierda · Rueda: zoom",
                 bg="#414152",fg="#FDDD37",wraplength=650,pady=7).pack(fill="x")
        self.ax=.5;self.ay=.6;self.zoom=.75;self.drag=None
        self.canvas.bind("<Configure>",lambda e:self.draw())
        self.canvas.bind("<ButtonPress-1>",lambda e:setattr(self,"drag",(e.x,e.y)))
        self.canvas.bind("<B1-Motion>",self.motion)
        self.canvas.bind("<MouseWheel>",self.wheel)
        self.canvas.bind("<Double-Button-1>",self.reset)
    @property
    # Consulta o modifica la visibilidad del visor.
    def visible(self):
        return bool(self.window.winfo_exists() and self.window.state()=="normal")
    # Restaura la vista de la malla.
    def reset(self,_=None):
        self.ax=.5;self.ay=.6;self.zoom=.75;self.draw()
    # Interpreta el desplazamiento del puntero sobre el visor.
    def motion(self,event):
        if self.drag:
            x,y=self.drag
            self.rotate((event.x-x)*.012,(event.y-y)*.012)
        self.drag=(event.x,event.y)
    # Ajusta la escala con la rueda.
    def wheel(self,event):
        self.zoom=max(.15,min(5.,self.zoom*(1.12 if event.delta>0 else 1/1.12)))
        self.draw()
    # Acumula cambios de orientación.
    def rotate(self,dx,dy):
        if self.visible:
            self.ax+=dy;self.ay+=dx;self.draw()
    # Proyecta los vértices y vuelve a trazar la geometría.
    def draw(self):
        if not self.visible:return
        c=self.canvas;w,h=c.winfo_width(),c.winfo_height()
        if min(w,h)<2:return
        a,b=self.ax,self.ay
        rx=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
        ry=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])
        p=self.mesh @ (rx @ ry).T
        order=np.argsort(p[:,:,2].mean(axis=1))
        xy=p[:,:,:2]*min(w,h)*self.zoom
        xy[:,:,0]+=w/2;xy[:,:,1]+=h/2
        c.delete("mesh")
        for i in order:
            c.create_polygon(*xy[i].ravel(),fill="",outline="#9C8BEE",width=1,tags="mesh")
