# Documentación original de test_updates.py.
"""Pruebas sin Internet, instalador real ni acceso a la cámara."""
# Carga hashlib para usarlo en este ámbito.
import hashlib
# Importa BytesIO desde io.
from io import BytesIO
# Carga json para usarlo en este ámbito.
import json
# Importa Path desde pathlib.
from pathlib import Path
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga threading para usarlo en este ámbito.
import threading
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa patch desde unittest.mock.
from unittest.mock import patch

# Importa updates desde app.
from app import updates
# Importa frontend_html desde app.__main__.
from app.__main__ import frontend_html

# Lee de «Path(__file__).resolve().parents» la selección «1». Asigna el resultado a «ROOT».
ROOT = Path(__file__).resolve().parents[1]
# Asigna «b'solo una prueba'» a «DATA».
DATA = b"solo una prueba"
# Crea un diccionario con «version='0.1.10', url='https://example.org/Instalar.exe', size=len(DATA),
# sha256=hashlib.sha256(DATA).hexdigest()». Asigna el resultado a «ITEM».
ITEM = dict(version="0.1.10", url="https://example.org/Instalar.exe",
            # Pasa el argumento sha256 = «hashlib.sha256(DATA).hexdigest()» a «dict».
            size=len(DATA), sha256=hashlib.sha256(DATA).hexdigest())


# Response — Define el objeto de prueba Response.
# Hereda de BytesIO.
# Métodos definidos aquí → geturl.
class Response(BytesIO):
    # Response.geturl — Simula la dirección final comunicada por el servidor.
    # Sin argumentos explícitos además de la instancia.
    # Retornos explícitos → updates.FEED.
    def geturl(self):
        # Entrega «updates.FEED» al código que llamó a la función.
        return updates.FEED


# UpdateTests — Agrupa los casos que comprueban updates.
# Hereda de unittest.TestCase.
class UpdateTests(unittest.TestCase):
    # UpdateTests.latest — Consulta el catálogo simulado con una versión inicial conocida.
    # Parámetro item → interviene en «payload = json.dumps({"schema": 1, "windows": item}).encode()».
    # Parámetro current → versión instalada.
    # Llamadas directas según la ruta que se tome → json.dumps({'schema': 1, 'windows': item}).encode,
    # json.dumps, patch.object, Response, updates.latest.
    # Retornos explícitos → updates.latest(current).
    def latest(self, item, current):
        # Codifica el mensaje en bytes mediante «json.dumps({'schema': 1, 'windows': item}).encode». Asigna el
        # resultado a «payload».
        payload = json.dumps({"schema": 1, "windows": item}).encode()
        # Usa «patch.object(updates, 'fetch', return_value=Response(payload))» durante el bloque y ejecuta su
        # salida incluso si hay un error.
        with patch.object(updates, "fetch", return_value=Response(payload)):
            # Llama a «updates.latest» con «current» y devuelve el resultado.
            return updates.latest(current)

    # UpdateTests.test_only_newer — Comprueba el siguiente comportamiento. Solo versiones posteriores.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertIsNone, self.latest, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_only_newer(self):
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «self.latest(None, '0.1.0')».
        self.assertIsNone(self.latest(None, "0.1.0"))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «self.latest(ITEM, '0.1.10')».
        self.assertIsNone(self.latest(ITEM, "0.1.10"))
        # Comprueba que el resultado sea None mediante «self.assertIsNone» con «self.latest(ITEM, '0.2.0')».
        self.assertIsNone(self.latest(ITEM, "0.2.0"))
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «self.latest(ITEM, '0.1.9').version, '0.1.10'».
        self.assertEqual(self.latest(ITEM, "0.1.9").version, "0.1.10")

    # UpdateTests.test_reject_bad_catalog — Comprueba el siguiente comportamiento. Rechazo de catálogo
    # inválido.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → dict, self.assertRaises, self.latest.
    # Al terminar normalmente devuelve None.
    def test_reject_bad_catalog(self):
        # Recorre «[dict(url='http://example.org/file'), dict(url='file:///tmp/test'), dict(sha256='x'), d…» y
        # asigna cada elemento a «bad».
        for bad in [dict(url="http://example.org/file"), dict(url="file:///tmp/test"),
                    # Ejecuta «dict» dentro de UpdateTests.test_reject_bad_catalog.
                    dict(sha256="x"), dict(version="1.0.2-beta"), dict(size=0)]:
            # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un
            # error.
            with self.assertRaises(ValueError):
                # Llama a «self.latest» con «item ← dict(ITEM, **bad), current ← '0.0.1'».
                self.latest(dict(ITEM, **bad), "0.0.1")

    # UpdateTests.test_download_requires_exact_content — Comprueba el siguiente comportamiento. Comprobación
    # del archivo descargado.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → updates.Release, tempfile.TemporaryDirectory, Path, len,
    # patch.object, Response, self.assertRaises, updates.download, threading.Event, self.assertEqual, list,
    # root.iterdir, path.read_bytes.
    # Al terminar normalmente devuelve None.
    def test_download_requires_exact_content(self):
        # Llama a «updates.Release» con «**ITEM». Asigna el resultado a «release».
        release = updates.Release(**ITEM)
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        with tempfile.TemporaryDirectory() as folder:
            # Llama a «Path» con «folder». Asigna el resultado a «root».
            root = Path(folder)
            # Recorre «(DATA[:-1], DATA + b'x', b'x' * len(DATA))» y asigna cada elemento a «data».
            for data in (DATA[:-1], DATA+b"x", b"x"*len(DATA)):
                # Usa «patch.object(updates, 'fetch', return_value=Response(data))» durante el bloque y
                # ejecuta su salida incluso si hay un error.
                with patch.object(updates, "fetch", return_value=Response(data)):
                    # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay
                    # un error.
                    with self.assertRaises(ValueError):
                        # Llama a «updates.download» con «release, root, lambda p: None, threading.Event()».
                        updates.download(release, root, lambda p: None, threading.Event())
                    # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                    # «list(root.iterdir()), []».
                    self.assertEqual(list(root.iterdir()), [])
            # Usa «patch.object(updates, 'fetch', return_value=Response(DATA))» durante el bloque y ejecuta su
            # salida incluso si hay un error.
            with patch.object(updates, "fetch", return_value=Response(DATA)):
                # Llama a «updates.download» con «release, root, lambda p: None, threading.Event()». Asigna el
                # resultado a «path».
                path = updates.download(release, root, lambda p: None, threading.Event())
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «path.read_bytes(), DATA».
                self.assertEqual(path.read_bytes(), DATA)

    # UpdateTests.test_install_is_explicit — Comprueba el siguiente comportamiento. Instalación explícita.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → updates.Updates, updates.Release,
    # tempfile.TemporaryDirectory, patch.object, Response, Path, threading.Event, threading.Thread,
    # thread.start, self.assertTrue, ready.wait, service.request, launch.assert_not_called, thread.join,
    # launch.assert_called_once, self.assertEqual, service.cancel.set.
    # Al terminar normalmente devuelve None.
    def test_install_is_explicit(self):
        # Llama a «updates.Updates» sin pasar argumentos. Asigna el resultado a «service».
        service = updates.Updates()
        # Llama a «updates.Release» con «**ITEM». Asigna el resultado a «service.release».
        service.release = updates.Release(**ITEM)
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        # Llamadas de esta línea → patch.object(updates, 'fetch', return_value=Response(DATA)).
        with tempfile.TemporaryDirectory() as folder, patch.object(
                # Pasa el argumento return_value = «Response(DATA)» a «patch.object».
                updates, "fetch", return_value=Response(DATA)), patch.object(updates, "launch") as launch:
            # Llama a «Path» con «folder». Asigna el resultado a «service.folder».
            service.folder = Path(folder)
            # Llama a «threading.Event» sin pasar argumentos. Asigna el resultado a «ready».
            ready = threading.Event()
            # Asigna a «publish» la referencia actual de «service.publish».
            publish = service.publish
            # UpdateTests.test_install_is_explicit.signal — Introduce una señal de prueba y observa la
            # respuesta del actualizador.
            # Parámetro status → estado comunicado por el motor.
            # Parámetro extra → campos adicionales.
            # Llamadas directas según la ruta que se tome → publish, ready.set.
            # Al terminar normalmente devuelve None.
            def signal(status, **extra):
                # Llama a «publish» con «status, **extra».
                publish(status, **extra)
                # Entra en esta rama si se cumple «status == 'ready'».
                if status == "ready":
                    # Llama a «ready.set» sin pasar argumentos.
                    ready.set()
            # Asigna a «service.publish» la referencia actual de «signal».
            service.publish = signal
            # Prepara un hilo para ejecutar el trabajo por separado mediante «threading.Thread» con
            # «target=service._work, args=('download',), daemon=True». Asigna el resultado a «thread».
            thread = threading.Thread(target=service._work, args=("download",), daemon=True)
            # Llama a «thread.start» sin pasar argumentos.
            thread.start()
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Exige que la condición sea verdadera mediante «self.assertTrue» con «ready.wait(3)».
                self.assertTrue(ready.wait(3))
                # Llama a «service.request» con «'later'».
                service.request("later")
                # Llama a «launch.assert_not_called» sin pasar argumentos.
                launch.assert_not_called()
                # Llama a «service.request» con «'install'».
                service.request("install")
                # Une los fragmentos de «3» con el separador «thread». Llamadas de esta línea →
                # thread.join(3).
                thread.join(3)
                # Llama a «launch.assert_called_once» sin pasar argumentos.
                launch.assert_called_once()
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «service.state['status'], 'launching'».
                self.assertEqual(service.state["status"], "launching")
            # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
            finally:
                # Llama a «service.cancel.set» sin pasar argumentos.
                service.cancel.set()
                # Une los fragmentos de «1» con el separador «thread». Llamadas de esta línea →
                # thread.join(1).
                thread.join(1)

    # UpdateTests.test_offline — Comprueba el siguiente comportamiento. Arranque sin red.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → updates.Updates, patch.object, service._work,
    # self.assertEqual, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_offline(self):
        # Llama a «updates.Updates» sin pasar argumentos. Asigna el resultado a «service».
        service = updates.Updates()
        # Usa «patch.object(updates, 'fetch', side_effect=TimeoutError)» durante el bloque y ejecuta su salida
        # incluso si hay un error.
        with patch.object(updates, "fetch", side_effect=TimeoutError):
            # Llama a «service._work» con «'manual'».
            service._work("manual")
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «service.state['status'], 'offline'».
        self.assertEqual(service.state["status"], "offline")
        # Exige que la condición sea falsa mediante «self.assertFalse» con «service.busy».
        self.assertFalse(service.busy)

    # UpdateTests.test_inline_guide_only_on_main — Comprueba el siguiente comportamiento. Guía incluida solo
    # en la ventana principal.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → frontend_html, self.assertEqual, full.count,
    # self.assertNotIn, self.assertIn.
    # Al terminar normalmente devuelve None.
    def test_inline_guide_only_on_main(self):
        # Forma la ruta «ROOT / 'frontend'». Asigna el resultado a «base».
        base = ROOT / "frontend"
        # Llama a «frontend_html» con «base». Asigna el resultado a «full».
        full = frontend_html(base)
        # Llama a «frontend_html» con «base, include_guide=False». Asigna el resultado a «small».
        small = frontend_html(base, include_guide=False)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «full.count('data:image/jpeg;base64,'), 8».
        self.assertEqual(full.count("data:image/jpeg;base64,"), 8)
        # Llama a «self.assertNotIn» con «'url("guide/', full».
        self.assertNotIn('url("guide/', full)
        # Llama a «self.assertNotIn» con «'data:image/jpeg;base64,', small».
        self.assertNotIn("data:image/jpeg;base64,", small)
        # Llama a «self.assertNotIn» con «'function openGestureGuide', small».
        self.assertNotIn("function openGestureGuide", small)
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'function
        # openGestureGuide', full».
        self.assertIn("function openGestureGuide", full)
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «'Modo oculto', full».
        self.assertIn("Modo oculto", full)

    # UpdateTests.test_auto_check_online_only_once — Comprueba el siguiente comportamiento. Una consulta
    # automática por sesión.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → updates.Updates, tempfile.TemporaryDirectory,
    # patch.object, Path, service.on_start, online.assert_called_once, latest.assert_called_once,
    # self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_auto_check_online_only_once(self):
        # Llama a «updates.Updates» sin pasar argumentos. Asigna el resultado a «service».
        service = updates.Updates()
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        # Llamadas de esta línea → patch.object(updates, 'internet_available', return_value=True).
        with tempfile.TemporaryDirectory() as folder, patch.object(
                # Pasa el argumento return_value = «True» a «patch.object».
                updates, "internet_available", return_value=True) as online, patch.object(
                # Pasa el argumento return_value = «None» a «patch.object».
                updates, "latest", return_value=None) as latest, patch.object(
                # Pasa «'Thread'» a «patch.object».
                updates.threading, "Thread") as thread:
            # Llama a «Path» con «folder». Asigna el resultado a «service.folder».
            service.folder = Path(folder)
            # Prepara una función que evaluará «service._work('check')» cuando se invoque. Asigna el resultado
            # a «thread.return_value.start.side_effect».
            thread.return_value.start.side_effect = lambda: service._work("check")
            # Llama a «service.on_start» con «True».
            service.on_start(True)
            # Llama a «service.on_start» con «True».
            service.on_start(True)
            # Llama a «online.assert_called_once» sin pasar argumentos.
            online.assert_called_once()
            # Llama a «latest.assert_called_once» sin pasar argumentos.
            latest.assert_called_once()
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «service.state['status'], 'current'».
            self.assertEqual(service.state["status"], "current")

    # UpdateTests.test_no_retry_after_offline_start_and_manual_still_works — Comprueba el siguiente
    # comportamiento. Consulta manual tras el inicio sin red.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → updates.Updates, tempfile.TemporaryDirectory,
    # patch.object, Path, service.on_start, self.assertEqual, latest.assert_not_called, service.request,
    # latest.assert_called_once, online.assert_called_once.
    # Al terminar normalmente devuelve None.
    def test_no_retry_after_offline_start_and_manual_still_works(self):
        # Llama a «updates.Updates» sin pasar argumentos. Asigna el resultado a «service».
        service = updates.Updates()
        # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
        # Llamadas de esta línea → patch.object(updates, 'internet_available', return_value=False).
        with tempfile.TemporaryDirectory() as folder, patch.object(
                # Pasa el argumento return_value = «False» a «patch.object».
                updates, "internet_available", return_value=False) as online, patch.object(
                # Pasa el argumento return_value = «None» a «patch.object».
                updates, "latest", return_value=None) as latest, patch.object(
                # Pasa «'Thread'» a «patch.object».
                updates.threading, "Thread") as thread:
            # Llama a «Path» con «folder». Asigna el resultado a «service.folder».
            service.folder = Path(folder)
            # Prepara una función que evaluará «service._work(*thread.call_args.kwargs['args'])» cuando se
            # invoque. Asigna el resultado a «thread.return_value.start.side_effect».
            thread.return_value.start.side_effect = lambda: service._work(*thread.call_args.kwargs["args"])
            # Llama a «service.on_start» con «True».
            service.on_start(True)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «service.state['status'], 'offline'».
            self.assertEqual(service.state["status"], "offline")
            # Asigna «True» a «online.return_value».
            online.return_value = True
            # Llama a «service.on_start» con «True».
            service.on_start(True)
            # Llama a «latest.assert_not_called» sin pasar argumentos.
            latest.assert_not_called()
            # Llama a «service.request» con «'manual'».
            service.request("manual")
            # Llama a «latest.assert_called_once» sin pasar argumentos.
            latest.assert_called_once()
            # Llama a «online.assert_called_once» sin pasar argumentos.
            online.assert_called_once()
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «service.state['status'], 'current'».
            self.assertEqual(service.state["status"], "current")

    # UpdateTests.test_disabled_and_failed_start_do_not_retry — Comprueba el siguiente comportamiento.
    # Ausencia de reintentos tras fallo o desactivación.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → patch.object, tempfile.TemporaryDirectory,
    # updates.Updates, disabled.on_start, thread.assert_not_called, Path, service.on_start,
    # latest.assert_called_once, self.assertEqual.
    # Al terminar normalmente devuelve None.
    def test_disabled_and_failed_start_do_not_retry(self):
        # Usa «patch.object(updates, 'latest', side_effect=TimeoutError)» durante el bloque y ejecuta su
        # salida incluso si hay un error.
        with patch.object(updates, "latest", side_effect=TimeoutError) as latest, patch.object(
                # Pasa el argumento return_value = «True» a «patch.object».
                updates, "internet_available", return_value=True), patch.object(
                # Pasa «'Thread'» a «patch.object». Llamadas de esta línea → tempfile.TemporaryDirectory().
                updates.threading, "Thread") as thread, tempfile.TemporaryDirectory() as folder:
            # Llama a «updates.Updates» sin pasar argumentos. Asigna el resultado a «disabled».
            disabled = updates.Updates()
            # Llama a «disabled.on_start» con «False».
            disabled.on_start(False)
            # Llama a «disabled.on_start» con «True».
            disabled.on_start(True)
            # Llama a «thread.assert_not_called» sin pasar argumentos.
            thread.assert_not_called()
            # Llama a «updates.Updates» sin pasar argumentos. Asigna el resultado a «service».
            service = updates.Updates()
            # Llama a «Path» con «folder». Asigna el resultado a «service.folder».
            service.folder = Path(folder)
            # Prepara una función que evaluará «service._work('check')» cuando se invoque. Asigna el resultado
            # a «thread.return_value.start.side_effect».
            thread.return_value.start.side_effect = lambda: service._work("check")
            # Llama a «service.on_start» con «True».
            service.on_start(True)
            # Llama a «service.on_start» con «True».
            service.on_start(True)
            # Llama a «latest.assert_called_once» sin pasar argumentos.
            latest.assert_called_once()
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «service.state['status'], 'offline'».
            self.assertEqual(service.state["status"], "offline")

    # UpdateTests.test_windows_connectivity_hint — Comprueba el siguiente comportamiento. Estado de
    # conectividad comunicado por Windows.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Mock, patch.object, self.assertEqual,
    # updates.internet_available, OSError, self.assertFalse.
    # Al terminar normalmente devuelve None.
    def test_windows_connectivity_hint(self):
        # Carga ctypes para usarlo en este ámbito.
        import ctypes
        # Importa Mock desde unittest.mock.
        from unittest.mock import Mock
        # Llama a «Mock» sin pasar argumentos. Asigna el resultado a «api».
        api = Mock()
        # Usa «patch.object(updates.sys, 'platform', 'win32')» durante el bloque y ejecuta su salida incluso
        # si hay un error.
        with patch.object(updates.sys, "platform", "win32"), patch.object(
                # Pasa el argumento create = «True» a «patch.object».
                ctypes, "WinDLL", return_value=api, create=True):
            # Recorre «(0, 1, 2, 3, 4, 5)» y asigna cada elemento a «level».
            for level in (0, 1, 2, 3, 4, 5):
                # UpdateTests.test_windows_connectivity_hint.read_hint — Reproduce la respuesta de
                # conectividad que leería Windows.
                # Parámetro ptr → interviene en «ptr._obj.level = level».
                # Retornos explícitos → 0.
                def read_hint(ptr):
                    # Asigna a «ptr._obj.level» la referencia actual de «level».
                    ptr._obj.level = level
                    # Entrega «0» al código que llamó a la función.
                    return 0
                # Asigna a «api.GetNetworkConnectivityHint.side_effect» la referencia actual de «read_hint».
                api.GetNetworkConnectivityHint.side_effect = read_hint
                # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
                # «updates.internet_available(), level == 3».
                self.assertEqual(updates.internet_available(), level == 3)
            # Llama a «OSError» sin pasar argumentos. Asigna el resultado a
            # «api.GetNetworkConnectivityHint.side_effect».
            api.GetNetworkConnectivityHint.side_effect = OSError()
            # Exige que la condición sea falsa mediante «self.assertFalse» con «updates.internet_available()».
            self.assertFalse(updates.internet_available())
