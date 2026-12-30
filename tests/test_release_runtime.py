# Documentación original de test_release_runtime.py.
"""Pruebas offline: no mueve el cursor real ni requiere cámara."""
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa Path desde pathlib.
from pathlib import Path
# Importa SimpleNamespace como S desde types.
from types import SimpleNamespace as S
# Carga struct para usarlo en este ámbito.
import struct
# Carga numpy como np para usarlo en este ámbito.
import numpy as np
# Importa frame_samples, MouseProfile, MultimediaProfile, command_gesture, LSCProfile desde
# application.live_gestures.
from application.live_gestures import frame_samples,MouseProfile,MultimediaProfile,command_gesture,LSCProfile
# Importa Runtime desde application.runtime.
from application.runtime import Runtime
# Importa read_stl desde application.cad.stl.
from application.cad.stl import read_stl

# sample — Arma una muestra con dimensiones y canales conocidos.
# Parámetro left por defecto True → entrada simulada para la mano izquierda.
# Parámetro right por defecto False → entrada simulada para la mano derecha.
# Parámetro closed por defecto None → interviene en «if closed is not None:p[closed]=p[4]».
# Llamadas directas según la ruta que se tome → np.array, np.zeros.
# Retornos explícitos → (np.zeros((2, 63), np.float32), points, size, np.array([right, left])).
def sample(left=True,right=False,closed=None):
    # Construye un arreglo con los datos recibidos mediante «np.array» con «[640, 480]». Asigna el resultado a
    # «size».
    size=np.array([640,480])
    # Prepara una matriz inicializada en cero mediante «np.zeros» con «(2, 21, 3), np.float32». Asigna el
    # resultado a «points».
    points=np.zeros((2,21,3),np.float32)
    # Recorre «points» y asigna cada elemento a «p».
    for p in points:
        # Usa «(0.5, 0.5)». Asigna el resultado a «p[:, :2]».
        p[:,:2]=(0.5,0.5)
        # Usa «(0.45, 0.5)». Asigna el resultado a «p[5, :2]».
        p[5,:2]=(.45,.5)
        # Usa «(0.55, 0.5)». Asigna el resultado a «p[17, :2]».
        p[17,:2]=(.55,.5)
        # Usa «(0.5, 0.25)». Asigna el resultado a «p[8, :2]».
        p[8,:2]=(.5,.25)
        # Usa «(0.56, 0.3)». Asigna el resultado a «p[12, :2]».
        p[12,:2]=(.56,.30)
        # Usa «(0.6, 0.35)». Asigna el resultado a «p[16, :2]».
        p[16,:2]=(.60,.35)
        # Usa «(0.64, 0.44)». Asigna el resultado a «p[20, :2]».
        p[20,:2]=(.64,.44)
        # Usa «(0.4, 0.45)». Asigna el resultado a «p[4, :2]».
        p[4,:2]=(.40,.45)
        # Entra en esta rama si se cumple «closed is not None». Lee de «p» la selección «4». Asigna el
        # resultado a «p[closed]».
        if closed is not None:p[closed]=p[4]
    # Entrega «(np.zeros((2, 63), np.float32), points, size, np.array([right, left]))» al código que llamó a
    # la función.
    return np.zeros((2,63),np.float32),points,size,np.array([right,left])

# ReleaseRuntimeTests — Agrupa los casos que comprueban release runtime.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_mapping_and_click_latching, test_media_gates,
# test_commands_require_both_hands, test_normalized_slots, test_model_runtime_and_mode_reset,
# test_stl_local_ascii_and_binary.
class ReleaseRuntimeTests(unittest.TestCase):
    # ReleaseRuntimeTests.test_mapping_and_click_latching — Comprueba el siguiente comportamiento. Mapeo y
    # bloqueo de clic repetido.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → MouseProfile, self.assertEqual, p.update, sample, len,
    # self.assertIn, p.reset.
    # Al terminar normalmente devuelve None.
    def test_mapping_and_click_latching(self):
        # Llama a «MouseProfile» sin pasar argumentos. Asigna el resultado a «p».
        p=MouseProfile()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «p.update(sample(left=False), {}, (1920, 1080)), []».
        self.assertEqual(p.update(sample(left=False),{},(1920,1080)),[])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «p.update(sample(closed=12), {}, (1920, 1080))…, 'move'».
        self.assertEqual(p.update(sample(closed=12),{},(1920,1080))[0][0],"move")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «len(p.update(sample(), {}, (1920, 1080))), 1».
        self.assertEqual(len(p.update(sample(),{},(1920,1080))),1)
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('click', 'left'),
        # p.update(sample(closed=12), {}, (1920, 1080))».
        self.assertIn(("click","left"),p.update(sample(closed=12),{},(1920,1080)))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «len(p.update(sample(closed=12), {}, (1920, 10…, 1».
        self.assertEqual(len(p.update(sample(closed=12),{},(1920,1080))),1)
        # Llama a «p.update» con «sample(), {}, (1920, 1080)».
        p.update(sample(),{},(1920,1080))
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('click', 'right'),
        # p.update(sample(closed=16), {}, (1920, 1080))».
        self.assertIn(("click","right"),p.update(sample(closed=16),{},(1920,1080)))
        # Llama a «p.reset» sin pasar argumentos.
        p.reset()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «len(p.update(sample(closed=12), {}, (1920, 10…, 1».
        self.assertEqual(len(p.update(sample(closed=12),{},(1920,1080))),1)
    # ReleaseRuntimeTests.test_media_gates — Comprueba el siguiente comportamiento. Condiciones de entrada
    # multimedia.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → MultimediaProfile, self.assertEqual, p.update, sample.
    # Al terminar normalmente devuelve None.
    def test_media_gates(self):
        # Llama a «MultimediaProfile» sin pasar argumentos. Asigna el resultado a «p».
        p=MultimediaProfile()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «p.update(sample(closed=8), {}), []».
        self.assertEqual(p.update(sample(closed=8),{}),[])
        # Llama a «p.update» con «sample(), {}».
        p.update(sample(),{})
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «p.update(sample(closed=8), {'volume_step': 8}), [('media', 'volume_up', 8)]».
        self.assertEqual(p.update(sample(closed=8),{"volume_step":8}),[("media","volume_up",8)])
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «p.update(sample(closed=8), {}), []».
        self.assertEqual(p.update(sample(closed=8),{}),[])
        # Llama a «p.update» con «sample(), {}».
        p.update(sample(),{})
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «p.update(sample(closed=16), {}), [('media', 'play_pause', 5)]».
        self.assertEqual(p.update(sample(closed=16),{}),[("media","play_pause",5)])
    # ReleaseRuntimeTests.test_commands_require_both_hands — Comprueba el siguiente comportamiento. Atajos que
    # requieren las dos manos.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertIsNone, command_gesture, sample,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_commands_require_both_hands(self):
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con
        # «command_gesture(sample(closed=20))».
        self.assertIsNone(command_gesture(sample(closed=20)))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «command_gesture(sample(right=True, closed=20)), 'control_bimanual'».
        self.assertEqual(command_gesture(sample(right=True,closed=20)),"control_bimanual")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «command_gesture(sample(right=True, closed=8)), 'siguiente_modo'».
        self.assertEqual(command_gesture(sample(right=True,closed=8)),"siguiente_modo")
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con
        # «command_gesture(sample(right=True))».
        self.assertIsNone(command_gesture(sample(right=True)))
    # ReleaseRuntimeTests.test_normalized_slots — Comprueba el siguiente comportamiento. Canales de mano
    # normalizados.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → sample, S, frame_samples, self.assertEqual, v.tolist,
    # self.assertTrue, np.isfinite(f[1]).all, np.isfinite, self.assertAlmostEqual, float.
    # Al terminar normalmente devuelve None.
    def test_normalized_slots(self):
        # Llama a «sample» sin pasar argumentos. Asigna el resultado a «(_, p, size, _)».
        _,p,size,_=sample()
        # Recorre «p[1]» usando «(x, y, z)» para producir «S(x=x, y=y, z=z)». Asigna el resultado a «points».
        points=[S(x=x,y=y,z=z) for x,y,z in p[1]]
        # Llama a «frame_samples» con «results ← S(hand_landmarks=[points], handedness=[[S(cat…, *size».
        # Asigna el resultado a «(f, q, s, v)».
        f,q,s,v=frame_samples(S(hand_landmarks=[points],handedness=[[S(category_name="Right",score=.95)]]),*size)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «v.tolist(),
        # [False, True]».
        self.assertEqual(v.tolist(),[False,True])
        # Exige que la condición sea verdadera mediante «self.assertTrue» con «np.isfinite(f[1]).all()».
        self.assertTrue(np.isfinite(f[1]).all())
        # Comprueba igualdad numérica tolerando pequeñas diferencias mediante «self.assertAlmostEqual» con
        # «float(f[1, 15] - f[1, 51]), -1.0, places=4».
        self.assertAlmostEqual(float(f[1,15]-f[1,51]),-1.,places=4)
    # ReleaseRuntimeTests.test_model_runtime_and_mode_reset — Comprueba el siguiente comportamiento. Reinicio
    # del modelo al cambiar modo.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, np.zeros, np.savez,
    # np.ones, np.array, LSCProfile, range, p.update, sample, self.assertEqual, p.reset, self.assertIsNone,
    # Runtime, r.configure, r.stop, r.snapshot.
    # Al terminar normalmente devuelve None.
    def test_model_runtime_and_mode_reset(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as d:
            # Llama a «Path» con «d». Asigna el resultado a «root».
            root=Path(d)
            # Recorre «(('static', 63), ('temporal', 396))» y asigna cada elemento a «(route, dim)».
            for route,dim in (("static",63),("temporal",396)):
                # Prepara una matriz inicializada en cero mediante «np.zeros» con «(dim + 1, 2), np.float32».
                # Asigna el resultado a «w». Asigna «1» a «w[-1, 0]».
                w=np.zeros((dim+1,2),np.float32);w[-1,0]=1
                # Llama a «np.savez» con «root / (route + '_candidate.npz'), schema_version=1, route=route,
                # model_type='ridge', weights=w, mean=np.zeros(dim), std=np.ones(dim), classes=np.array(['a',
                # 'k'])».
                np.savez(root/(route+"_candidate.npz"),schema_version=1,route=route,model_type="ridge",
                    # Pasa el argumento classes = «np.array(['a', 'k'])» a «np.savez». Llamadas de esta línea
                    # → np.zeros(dim), np.ones(dim).
                    weights=w,mean=np.zeros(dim),std=np.ones(dim),classes=np.array(["a","k"]))
            # Llama a «LSCProfile» con «models ← root». Asigna el resultado a «p».
            p=LSCProfile(root)
            # Recorre «range(9)» y asigna cada elemento a «i». Llama a «p.update» con «sample(), i * 0.25».
            for i in range(9):p.update(sample(),i*.25)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «p.stable.label, 'a'».
            self.assertEqual(p.stable.label,"a")
            # Llama a «p.reset» sin pasar argumentos. Comprueba que el resultado sea None mediante
            # «self.assertIsNone» con «p.stable.label».
            p.reset();self.assertIsNone(p.stable.label)
        # Llama a «Runtime» sin pasar argumentos. Asigna el resultado a «r».
        r=Runtime()
        # Llama a «r.configure» con «'lsc', {'hold_ms': 450}».
        r.configure("lsc",{"hold_ms":450})
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con «r.mode,
        # 'lsc'».
        self.assertEqual(r.mode,"lsc")
        # Llama a «r.stop» sin pasar argumentos.
        r.stop()
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «r.snapshot()['camera'], 'off'».
        self.assertEqual(r.snapshot()["camera"],"off")
    # ReleaseRuntimeTests.test_stl_local_ascii_and_binary — Comprueba el siguiente comportamiento. Lectura
    # local de STL de texto y binario.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → tempfile.TemporaryDirectory, Path, p.write_text, read_stl,
    # self.assertEqual, b.write_bytes, bytes, struct.pack, np.testing.assert_allclose, self.assertRaises.
    # Al terminar normalmente devuelve None.
    def test_stl_local_ascii_and_binary(self):
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as d:
            # Forma la ruta «Path(d) / 'a.stl'». Asigna el resultado a «p».
            p=Path(d)/"a.stl"
            # Guarda texto en disco mediante «p.write_text» con «'solid t\nfacet normal 0 0 1\nouter
            # loop\nver…».
            p.write_text("solid t\nfacet normal 0 0 1\nouter loop\nvertex 0 0 0\nvertex 1 0 0\nvertex 0 1 0\nendloop\nendfacet\nendsolid t\n")
            # Llama a «read_stl» con «path ← p». Asigna el resultado a «(mesh, n)».
            mesh,n=read_stl(p)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «(mesh.shape, n), ((1, 3, 3), 1)».
            self.assertEqual((mesh.shape,n),((1,3,3),1))
            # Forma la ruta «Path(d) / 'b.stl'». Asigna el resultado a «b».
            b=Path(d)/"b.stl"
            # Guarda los bytes en disco mediante «b.write_bytes» con «bytes(80) + struct.pack('<I12fH', 1, 0,
            # 0, 1,…».
            b.write_bytes(bytes(80)+struct.pack("<I12fH",1,0,0,1,0,0,0,1,0,0,0,1,0,0))
            # Llama a «read_stl» con «path ← b». Asigna el resultado a «(vertices, n)».
            vertices,n=read_stl(b)
            # Compara arreglos con tolerancia al redondeo mediante «np.testing.assert_allclose» con «vertices,
            # mesh».
            np.testing.assert_allclose(vertices,mesh)
            # Guarda texto en disco mediante «p.write_text» con «'bad'».
            p.write_text("bad")
            # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un
            # error. Llama a «read_stl» con «path ← p».
            with self.assertRaises(ValueError):read_stl(p)
# Entra en esta rama si se cumple «__name__ == '__main__'». Llama a «unittest.main» sin pasar argumentos.
if __name__=="__main__":unittest.main()
