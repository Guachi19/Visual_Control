"""Pruebas offline: no mueve el cursor real ni requiere cámara."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace as S
import struct
import numpy as np
from application.live_gestures import frame_samples,MouseProfile,MultimediaProfile,command_gesture,LSCProfile
from application.runtime import Runtime
from application.cad.stl import read_stl

# Arma una muestra con dimensiones y canales conocidos.
def sample(left=True,right=False,closed=None):
    size=np.array([640,480])
    points=np.zeros((2,21,3),np.float32)
    for p in points:
        p[:,:2]=(0.5,0.5)
        p[5,:2]=(.45,.5)
        p[17,:2]=(.55,.5)
        p[8,:2]=(.5,.25)
        p[12,:2]=(.56,.30)
        p[16,:2]=(.60,.35)
        p[20,:2]=(.64,.44)
        p[4,:2]=(.40,.45)
        if closed is not None:p[closed]=p[4]
    return np.zeros((2,63),np.float32),points,size,np.array([right,left])

# Agrupa los casos que comprueban release runtime.
class ReleaseRuntimeTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Mapeo y bloqueo de clic repetido.
    def test_mapping_and_click_latching(self):
        p=MouseProfile()
        self.assertEqual(p.update(sample(left=False),{},(1920,1080)),[])
        self.assertEqual(p.update(sample(closed=12),{},(1920,1080))[0][0],"move")
        self.assertEqual(len(p.update(sample(),{},(1920,1080))),1)
        self.assertIn(("click","left"),p.update(sample(closed=12),{},(1920,1080)))
        self.assertEqual(len(p.update(sample(closed=12),{},(1920,1080))),1)
        p.update(sample(),{},(1920,1080))
        self.assertIn(("click","right"),p.update(sample(closed=16),{},(1920,1080)))
        p.reset()
        self.assertEqual(len(p.update(sample(closed=12),{},(1920,1080))),1)
    # Comprueba el siguiente comportamiento. Condiciones de entrada multimedia.
    def test_media_gates(self):
        p=MultimediaProfile()
        self.assertEqual(p.update(sample(closed=8),{}),[])
        p.update(sample(),{})
        self.assertEqual(p.update(sample(closed=8),{"volume_step":8}),[("media","volume_up",8)])
        self.assertEqual(p.update(sample(closed=8),{}),[])
        p.update(sample(),{})
        self.assertEqual(p.update(sample(closed=16),{}),[("media","play_pause",5)])
    # Comprueba el siguiente comportamiento. Atajos que requieren las dos manos.
    def test_commands_require_both_hands(self):
        self.assertIsNone(command_gesture(sample(closed=20)))
        self.assertEqual(command_gesture(sample(right=True,closed=20)),"control_bimanual")
        self.assertEqual(command_gesture(sample(right=True,closed=8)),"siguiente_modo")
        self.assertIsNone(command_gesture(sample(right=True)))
    # Comprueba el siguiente comportamiento. Canales de mano normalizados.
    def test_normalized_slots(self):
        _,p,size,_=sample()
        points=[S(x=x,y=y,z=z) for x,y,z in p[1]]
        f,q,s,v=frame_samples(S(hand_landmarks=[points],handedness=[[S(category_name="Right",score=.95)]]),*size)
        self.assertEqual(v.tolist(),[False,True])
        self.assertTrue(np.isfinite(f[1]).all())
        self.assertAlmostEqual(float(f[1,15]-f[1,51]),-1.,places=4)
    # Comprueba el siguiente comportamiento. Reinicio del modelo al cambiar modo.
    def test_model_runtime_and_mode_reset(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for route,dim in (("static",63),("temporal",396)):
                w=np.zeros((dim+1,2),np.float32);w[-1,0]=1
                np.savez(root/(route+"_candidate.npz"),schema_version=1,route=route,model_type="ridge",
                    weights=w,mean=np.zeros(dim),std=np.ones(dim),classes=np.array(["a","k"]))
            p=LSCProfile(root)
            for i in range(9):p.update(sample(),i*.25)
            self.assertEqual(p.stable.label,"a")
            p.reset();self.assertIsNone(p.stable.label)
        r=Runtime()
        r.configure("lsc",{"hold_ms":450})
        self.assertEqual(r.mode,"lsc")
        r.stop()
        self.assertEqual(r.snapshot()["camera"],"off")
    # Comprueba el siguiente comportamiento. Lectura local de STL de texto y binario.
    def test_stl_local_ascii_and_binary(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.stl"
            p.write_text("solid t\nfacet normal 0 0 1\nouter loop\nvertex 0 0 0\nvertex 1 0 0\nvertex 0 1 0\nendloop\nendfacet\nendsolid t\n")
            mesh,n=read_stl(p)
            self.assertEqual((mesh.shape,n),((1,3,3),1))
            b=Path(d)/"b.stl"
            b.write_bytes(bytes(80)+struct.pack("<I12fH",1,0,0,1,0,0,0,1,0,0,0,1,0,0))
            vertices,n=read_stl(b)
            np.testing.assert_allclose(vertices,mesh)
            p.write_text("bad")
            with self.assertRaises(ValueError):read_stl(p)
if __name__=="__main__":unittest.main()
