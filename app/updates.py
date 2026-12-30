# Documentación original de updates.py.
"""Canal estable. La UI nunca proporciona una ruta, un hash ni una URL de descarga."""
# Importa dataclass desde dataclasses.
from dataclasses import dataclass
# Carga hashlib para usarlo en este ámbito.
import hashlib
# Carga json para usarlo en este ámbito.
import json
# Carga os para usarlo en este ámbito.
import os
# Importa Path desde pathlib.
from pathlib import Path
# Carga re para usarlo en este ámbito.
import re
# Carga subprocess para usarlo en este ámbito.
import subprocess
# Carga sys para usarlo en este ámbito.
import sys
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga threading para usarlo en este ámbito.
import threading
# Carga time para usarlo en este ámbito.
import time
# Importa HTTPError desde urllib.error.
from urllib.error import HTTPError
# Importa urlsplit desde urllib.parse.
from urllib.parse import urlsplit
# Importa build_opener, HTTPRedirectHandler, Request desde urllib.request.
from urllib.request import build_opener, HTTPRedirectHandler, Request

# Importa VERSION desde app.
from app import VERSION
# Importa data_dir desde app.preferences.
from app.preferences import data_dir

# Esta URL está fijada en el programa. Mover el ZIP a R2 no cambia dónde busca nuevas versiones una
# instalación existente.
FEED = "https://raw.githubusercontent.com/Guachi19/Visual_Control/main/release/updates.json"
# Multiplica «512 * 1024» y «1024». Asigna el resultado a «LIMIT».
LIMIT = 512 * 1024 * 1024


# Aplica «@dataclass(frozen=True)» a la declaración siguiente.
@dataclass(frozen=True)
# Release — Describe el instalador anunciado con su versión, dirección, tamaño y huella.
class Release:
    # Declara «version» de tipo «str».
    version: str
    # Declara «url» de tipo «str».
    url: str
    # Declara «sha256» de tipo «str».
    sha256: str
    # Declara «size» de tipo «int».
    size: int


# secure — Rechaza direcciones de descarga sin HTTPS o con credenciales incrustadas.
# Parámetro url → dirección del recurso remoto.
# Llamadas directas según la ruta que se tome → urlsplit, bool.
# Retornos explícitos → p.scheme == 'https' and bool(p.hostname) and (not p.username) and (not p.password) and
# …
def secure(url):
    # Llama a «urlsplit» con «url». Asigna el resultado a «p».
    p = urlsplit(url)
    # Entrega «p.scheme == 'https' and bool(p.hostname) and (not p.username) and (not p.password) and …» al
    # código que llamó a la función.
    return (p.scheme == "https" and bool(p.hostname) and not p.username
            # Continúa la expresión de secure con «and not p.password and not p.fragment and p.port in (None,
            # 443))».
            and not p.password and not p.fragment and p.port in (None, 443))


# SecureRedirect — Supervisa también los destinos intermedios de una descarga.
# Hereda de HTTPRedirectHandler.
# Métodos definidos aquí → redirect_request.
class SecureRedirect(HTTPRedirectHandler):
    # SecureRedirect.redirect_request — Verifica el nuevo destino antes de seguir una redirección.
    # Parámetro req → solicitud HTTP original.
    # Parámetro fp → flujo de la respuesta.
    # Parámetro code → código HTTP de redirección.
    # Parámetro msg → mensaje de la respuesta HTTP.
    # Parámetro headers → cabeceras HTTP.
    # Parámetro newurl → destino propuesto para la redirección.
    # Llamadas directas según la ruta que se tome → secure, ValueError, super().redirect_request, super.
    # Retornos explícitos → super().redirect_request(req, fp, code, msg, headers, newurl).
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Entra en esta rama si se cumple «not secure(newurl)».
        if not secure(newurl):
            # Interrumpe el flujo y comunica «ValueError('Redirección no segura')».
            raise ValueError("Redirección no segura")
        # Llama a «super().redirect_request» con «req, fp, code, msg, headers, newurl» y devuelve el
        # resultado.
        return super().redirect_request(req, fp, code, msg, headers, newurl)


# fetch — Abre la conexión con tiempo límite y la política de redirección definida aquí.
# Parámetro url → dirección del recurso remoto.
# Llamadas directas según la ruta que se tome → build_opener(SecureRedirect()).open, build_opener,
# SecureRedirect, Request.
# Retornos explícitos → build_opener(SecureRedirect()).open(Request(url, headers={'User-Agent':
# 'VisualControl-…
def fetch(url):
    # Llama a «build_opener(SecureRedirect()).open» con «Request(url, headers={'User-Agent': 'VisualCo…,
    # timeout=12» y devuelve el resultado.
    return build_opener(SecureRedirect()).open(
        # Pasa el argumento timeout = «12» a «build_opener(SecureRedirect()).open». Llamadas de esta línea →
        # Request(url, headers={'User-Agent': 'VisualControl-Updates/1'}).
        Request(url, headers={"User-Agent": "VisualControl-Updates/1"}), timeout=12)


# version_tuple — Convierte los componentes a números para que 0.1.10 sea posterior a 0.1.9.
# Parámetro value → valor que se desea aplicar.
# Llamadas directas según la ruta que se tome → isinstance, re.fullmatch, ValueError, tuple, map, value.split.
# Retornos explícitos → tuple(map(int, value.split('.'))).
def version_tuple(value):
    # Entra en esta rama si se cumple «not isinstance(value, str) or not
    # re.fullmatch('[0-9]{1,6}(\\.[0-9]{1,6}){2}', value)».
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,6}){2}", value):
        # Interrumpe el flujo y comunica «ValueError('Versión no válida')».
        raise ValueError("Versión no válida")
    # Construye una tupla a partir de «map(int, value.split('.'))» y devuelve el resultado.
    return tuple(map(int, value.split(".")))


# latest — Valida formato, versión y metadatos del catálogo antes de ofrecer una descarga de Windows.
# Parámetro current por defecto VERSION → versión instalada.
# Llamadas directas según la ruta que se tome → fetch, response.geturl, ValueError, response.read, len,
# json.loads, version_tuple, Release, secure, re.fullmatch, type.
# Retornos explícitos → None o result.
def latest(current=VERSION):
    # Usa «fetch(FEED)» durante el bloque y ejecuta su salida incluso si hay un error.
    with fetch(FEED) as response:
        # Entra en esta rama si se cumple «response.geturl() != FEED».
        if response.geturl() != FEED:
            # Interrumpe el flujo y comunica «ValueError('Origen inesperado')».
            raise ValueError("Origen inesperado")
        # Leer un byte adicional permite distinguir un catálogo que cabe justo de uno truncado por el límite.
        data = response.read(16385)
    # Entra en esta rama si se cumple «len(data) > 16384».
    if len(data) > 16384:
        # Interrumpe el flujo y comunica «ValueError('Catálogo demasiado grande')».
        raise ValueError("Catálogo demasiado grande")
    # Interpreta el texto JSON mediante «json.loads» con «data». Asigna el resultado a «feed».
    feed = json.loads(data)
    # Entra en esta rama si se cumple «feed['schema'] != 1».
    if feed["schema"] != 1:
        # Interrumpe el flujo y comunica «ValueError('Formato incompatible')».
        raise ValueError("Formato incompatible")
    # Lee de «feed» la selección «'windows'». Asigna el resultado a «item».
    item = feed["windows"]
    # Una entrada nula o una versión igual o anterior deja la instalación como está.
    if item is None or version_tuple(item["version"]) <= version_tuple(current):
        # Termina esta llamada sin entregar un valor distinto de None.
        return None
    # Llama a «Release» con «**item». Asigna el resultado a «result».
    result = Release(**item)
    # Entra en esta rama si se cumple «not secure(result.url) or not re.fullmatch('[0-9a-f]{64}',
    # result.sha256) or type(resul…».
    if (not secure(result.url) or not re.fullmatch("[0-9a-f]{64}", result.sha256)
            # Completa la expresión con «or type(result.size) is not int or not 0 < result.size <= LIMIT):».
            or type(result.size) is not int or not 0 < result.size <= LIMIT):
        # Interrumpe el flujo y comunica «ValueError('Metadatos inválidos')».
        raise ValueError("Metadatos inválidos")
    # Entrega «result» al código que llamó a la función.
    return result


# download — Escribe en un archivo temporal y verifica longitud y SHA-256 antes de entregar el instalador.
# Parámetro release → versión ofrecida para instalar.
# Parámetro folder → carpeta de trabajo.
# Parámetro report → informe que se procesa.
# Parámetro cancelled → función para consultar si se canceló la descarga.
# Llamadas directas según la ruta que se tome → folder.mkdir, Path, tempfile.mkdtemp, hashlib.sha256, fetch,
# partial.open, secure, src.geturl, ValueError, src.read, len, cancelled.is_set, digest.update, out.write,
# report, digest.hexdigest, partial.rename, partial.unlink, work.rmdir.
# Retornos explícitos → target.
def download(release, folder, report, cancelled):
    # Crea el directorio que recibirá los archivos mediante «folder.mkdir» con «parents=True, exist_ok=True».
    folder.mkdir(parents=True, exist_ok=True)
    # Llama a «Path» con «tempfile.mkdtemp(prefix='vc-', dir=folder)». Asigna el resultado a «work».
    work = Path(tempfile.mkdtemp(prefix="vc-", dir=folder))
    # Forma la ruta «work / 'descarga.part'». Asigna el resultado a «partial».
    partial = work / "descarga.part"
    # Forma la ruta «work / 'Instalar-VisualControl.exe'». Asigna el resultado a «target».
    target = work / "Instalar-VisualControl.exe"
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Asigna «0» a «total».
        total = 0
        # Calcula el resumen SHA-256 mediante «hashlib.sha256». Asigna el resultado a «digest».
        digest = hashlib.sha256()
        # Usa «fetch(release.url)» durante el bloque y ejecuta su salida incluso si hay un error. Llamadas de
        # esta línea → partial.open('xb').
        with fetch(release.url) as src, partial.open("xb") as out:
            # Entra en esta rama si se cumple «not secure(src.geturl())».
            if not secure(src.geturl()):
                # Interrumpe el flujo y comunica «ValueError('Origen no seguro')».
                raise ValueError("Origen no seguro")
            # Repite el bloque mientras se cumpla «(chunk := src.read(256 * 1024))».
            while chunk := src.read(256 * 1024):
                # Suma o incorpora «len(chunk)» y actualiza «total».
                total += len(chunk)
                # Entra en esta rama si se cumple «cancelled.is_set() or total > release.size».
                if cancelled.is_set() or total > release.size:
                    # Interrumpe el flujo y comunica «ValueError('Descarga interrumpida')».
                    raise ValueError("Descarga interrumpida")
                # Llama a «digest.update» con «chunk».
                digest.update(chunk)
                # Llama a «out.write» con «chunk».
                out.write(chunk)
                # Llama a «report» con «total * 100 // release.size».
                report(total * 100 // release.size)
        # Entra en esta rama si se cumple «total != release.size or digest.hexdigest() != release.sha256».
        if total != release.size or digest.hexdigest() != release.sha256:
            # Interrumpe el flujo y comunica «ValueError('Archivo incompleto o modificado')».
            raise ValueError("Archivo incompleto o modificado")
        # Llama a «partial.rename» con «target».
        partial.rename(target)
        # Entrega «target» al código que llamó a la función.
        return target
    # Atiende «Exception» en esta rama.
    except Exception:
        # Llama a «partial.unlink» con «missing_ok=True».
        partial.unlink(missing_ok=True)
        # Llama a «work.rmdir» sin pasar argumentos.
        work.rmdir()
        # Vuelve a propagar el error recibido.
        raise


# internet_available — Pregunta a Windows si detecta Internet sin iniciar una conexión de prueba.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → c.WinDLL, c.POINTER, ConnectivityHint, query, c.byref.
# Retornos explícitos → False o query(c.byref(hint)) == 0 and hint.level == 3.
def internet_available():
    # Documentación original de internet_available.
    """Consulta local de Windows. No crea una conexión ni hace peticiones de prueba."""
    # Entra en esta rama si se cumple «sys.platform != 'win32'».
    if sys.platform != "win32":
        # Entrega «False» al código que llamó a la función.
        return False
    # Carga ctypes como c para usarlo en este ámbito.
    import ctypes as c

    # internet_available.ConnectivityHint — Reproduce el formato de la respuesta nativa de conectividad.
    # Hereda de c.Structure.
    class ConnectivityHint(c.Structure):
        # NL_NETWORK_CONNECTIVITY_HINT, disponible desde Windows 10 2004.
        # Usa «[('level', c.c_int), ('cost', c.c_int), ('approaching_limit', c.c_ubyte), ('over_limit'…».
        # Asigna el resultado a «_fields_».
        _fields_ = [("level", c.c_int), ("cost", c.c_int),
                    # Continúa la expresión de internet_available.ConnectivityHint con «("approaching_limit",
                    # c.c_ubyte), ("over_limit", c.c_ubyte),».
                    ("approaching_limit", c.c_ubyte), ("over_limit", c.c_ubyte),
                    # Continúa la expresión de internet_available.ConnectivityHint con «("roaming",
                    # c.c_ubyte)]».
                    ("roaming", c.c_ubyte)]

    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Asigna a «query» la referencia actual de «c.WinDLL('iphlpapi').GetNetworkConnectivityHint».
        query = c.WinDLL("iphlpapi").GetNetworkConnectivityHint
        # Usa «[c.POINTER(ConnectivityHint)]». Asigna el resultado a «query.argtypes».
        query.argtypes = [c.POINTER(ConnectivityHint)]
        # Asigna a «query.restype» la referencia actual de «c.c_uint32».
        query.restype = c.c_uint32
        # Llama a «ConnectivityHint» sin pasar argumentos. Asigna el resultado a «hint».
        hint = ConnectivityHint()
        # NetworkConnectivityLevelHintInternetAccess = 3, excluye portal cautivo y LAN.
        # Entrega «query(c.byref(hint)) == 0 and hint.level == 3» al código que llamó a la función.
        return query(c.byref(hint)) == 0 and hint.level == 3
    # Atiende «(AttributeError, OSError)» en esta rama.
    except (AttributeError, OSError):
        # Entrega «False» al código que llamó a la función.
        return False


# Updates — Separa las operaciones lentas de red y disco del hilo que atiende gestos.
# Métodos definidos aquí → __init__, publish, on_start, request, _work.
class Updates:
    # Documentación original de Updates.
    """El hilo de la sesión consume instantáneas. La red y el disco usan otro hilo."""
    # Updates.__init__ — Prepara señales independientes para cancelar, descargar e instalar.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.state, self.started, self.busy, self.cancel, self.install, self.release,
    # self.later, self.folder.
    # Llamadas directas según la ruta que se tome → threading.Event, Path, os.environ.get, data_dir.
    # Al terminar normalmente devuelve None.
    def __init__(self):
        # Agrupa 1 entradas en un diccionario. Asigna el resultado a «self.state».
        self.state = {"status": "idle"}
        # Asigna «False» a «self.started».
        self.started = False
        # Asigna «False» a «self.busy».
        self.busy = False
        # Llama a «threading.Event» sin pasar argumentos. Asigna el resultado a «self.cancel».
        self.cancel = threading.Event()
        # Llama a «threading.Event» sin pasar argumentos. Asigna el resultado a «self.install».
        self.install = threading.Event()
        # Deja «self.release» sin un valor activo (None).
        self.release = None
        # Asigna «False» a «self.later».
        self.later = False
        # Forma la ruta «Path(os.environ.get('LOCALAPPDATA', data_dir().parent)) / 'Visual…». Asigna el
        # resultado a «self.folder».
        self.folder = Path(os.environ.get("LOCALAPPDATA", data_dir().parent)) / "VisualControl" / "updates"

    # Updates.publish — Reemplaza el estado que leerá la interfaz por una instantánea coherente.
    # Parámetro status → estado comunicado por el motor.
    # Parámetro extra → campos adicionales.
    # Puede modificar self.state.
    # Llamadas directas según la ruta que se tome → dict.
    # Al terminar normalmente devuelve None.
    def publish(self, status, **extra):
        # Crea un diccionario con «status=status, version=self.release.version if self.release else '',
        # later=self.later, **extra». Asigna el resultado a «self.state».
        self.state = dict(status=status, version=self.release.version if self.release else "",
                          # Pasa «**extra» a «dict».
                          later=self.later, **extra)

    # Updates.on_start — Permite un único intento de consulta automática al arrancar.
    # Parámetro enabled → indica si la función está habilitada.
    # Puede modificar self.started.
    # Llamadas directas según la ruta que se tome → self.request.
    # Retornos explícitos → None.
    def on_start(self, enabled):
        # Documentación original de Updates.on_start.
        """Una sola oportunidad por sesión, incluso si la red aparece más tarde."""
        # Entra en esta rama si se cumple «self.started».
        if self.started:
            # Termina la función en este punto y devuelve None.
            return
        # Asigna «True» a «self.started».
        self.started = True
        # Entra en esta rama si se cumple «enabled».
        if enabled:
            # Llama a «self.request» con «command ← 'check'».
            self.request("check")

    # Updates.request — Interpreta decisiones del usuario y evita trabajos simultáneos.
    # Parámetro command → orden que se va a ejecutar.
    # Puede modificar self.later, self.state, self.busy.
    # Llamadas directas según la ruta que se tome → self.install.set, self.publish,
    # threading.Thread(target=self._work, args=(command,), daemon=True).start, threading.Thread.
    # Retornos explícitos → None.
    def request(self, command):
        # Entra en esta rama si se cumple «command == 'later'».
        if command == "later":
            # Asigna «True» a «self.later».
            self.later = True
            # Agrupa 2 entradas en un diccionario. Asigna el resultado a «self.state».
            self.state = {**self.state, "later": True}
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «command == 'install' and self.state['status'] == 'ready'».
        if command == "install" and self.state["status"] == "ready":
            # Llama a «self.install.set» sin pasar argumentos.
            self.install.set()
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «self.busy or command not in ('check', 'manual', 'download')».
        if self.busy or command not in ("check", "manual", "download"):
            # Termina la función en este punto y devuelve None.
            return
        # Entra en esta rama si se cumple «command == 'download' and (not self.release)».
        if command == "download" and not self.release:
            # Termina la función en este punto y devuelve None.
            return
        # Asigna «True» a «self.busy».
        self.busy = True
        # Asigna «False» a «self.later».
        self.later = False
        # Llama a «self.publish» con «status ← 'downloading' if command == 'download' else '…, progress=0».
        self.publish("downloading" if command == "download" else "checking", progress=0)
        # Llama a «threading.Thread(target=self._work, args=(command,), daemon=True)…» sin pasar argumentos.
        threading.Thread(target=self._work, args=(command,), daemon=True).start()

    # Updates._work — Ejecuta la operación en segundo plano y publica tanto resultados como fallos.
    # Parámetro command → orden que se va a ejecutar.
    # Puede modificar self.release, self.busy.
    # Llamadas directas según la ruta que se tome → self.folder.glob, time.time, path.stat,
    # path.parent.is_symlink, path.unlink, path.parent.rmdir, internet_available, self.publish, latest,
    # download, self.install.clear, self.cancel.is_set, self.install.wait, launch, exe.unlink, error.close.
    # Retornos explícitos → None.
    def _work(self, command):
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Entra en esta rama si se cumple «command != 'download'».
            if command != "download":
                # Limpia únicamente restos conocidos de ejecuciones anteriores.
                # Recorre «('Instalar-VisualControl.exe', 'descarga.part')» y asigna cada elemento a «name».
                for name in ("Instalar-VisualControl.exe", "descarga.part"):
                    # Recorre «self.folder.glob('vc-????????/' + name)» y asigna cada elemento a «path».
                    for path in self.folder.glob("vc-????????/" + name):
                        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                        try:
                            # Entra en esta rama si se cumple «time.time() - path.stat().st_mtime > 86400 and
                            # (not path.parent.is_symlink())».
                            if time.time() - path.stat().st_mtime > 86400 and not path.parent.is_symlink():
                                # Llama a «path.unlink» sin pasar argumentos.
                                path.unlink()
                                # Llama a «path.parent.rmdir» sin pasar argumentos.
                                path.parent.rmdir()
                        # Atiende «OSError» en esta rama.
                        except OSError:
                            # Deja esta rama sin acciones adicionales.
                            pass
                # Entra en esta rama si se cumple «command == 'check' and (not internet_available())».
                if command == "check" and not internet_available():
                    # Llama a «self.publish» con «status ← 'offline'».
                    self.publish("offline")
                    # Termina la función en este punto y devuelve None.
                    return
                # Llama a «latest» sin pasar argumentos. Asigna el resultado a «self.release».
                self.release = latest()
                # Llama a «self.publish» con «status ← 'available' if self.release else 'current'».
                self.publish("available" if self.release else "current")
            # Sigue esta alternativa si no se tomó la rama anterior.
            else:
                # Updates._work.progress — Actualiza el progreso a partir de los bytes procesados.
                # Parámetro p → avance que se muestra durante la descarga.
                # Llamadas directas según la ruta que se tome → self.publish.
                # Al terminar normalmente devuelve None.
                def progress(p):
                    # Llama a «self.publish» con «status ← 'downloading', progress=p».
                    self.publish("downloading", progress=p)
                # Llama a «download» con «release ← self.release, folder ← self.folder, report ← progress,
                # cancelled ← self.cancel». Asigna el resultado a «exe».
                exe = download(self.release, self.folder, progress, self.cancel)
                # Llama a «self.install.clear» sin pasar argumentos.
                self.install.clear()
                # Llama a «self.publish» con «status ← 'ready'».
                self.publish("ready")
                # Repite el bloque mientras se cumpla «not self.cancel.is_set()».
                while not self.cancel.is_set():
                    # Entra en esta rama si se cumple «self.install.wait(0.25)».
                    if self.install.wait(.25):
                        # Entra en esta rama si se cumple «not self.cancel.is_set()».
                        if not self.cancel.is_set():
                            # Llama a «launch» con «exe, self.release».
                            launch(exe, self.release)
                            # Llama a «self.publish» con «status ← 'launching'».
                            self.publish("launching")
                        # Abandona el bucle más cercano.
                        break
                # Entra en esta rama si se cumple «self.cancel.is_set() and self.state['status'] !=
                # 'launching'».
                if self.cancel.is_set() and self.state["status"] != "launching":
                    # Llama a «exe.unlink» con «missing_ok=True».
                    exe.unlink(missing_ok=True)
        # Atiende «HTTPError» en esta rama.
        except HTTPError as error:
            # Llama a «error.close» sin pasar argumentos.
            error.close()
            # Evalúa de izquierda a derecha «error.code == 404 and command != 'download'» hasta el primer
            # valor falso. Asigna el resultado a «missing».
            missing = error.code == 404 and command != "download"
            # Llama a «self.publish» con «status ← 'pending' if missing else 'failed' if command…».
            self.publish("pending" if missing else "failed" if command == "download" else "offline")
        # Atiende «Exception» en esta rama.
        except Exception:
            # Llama a «self.publish» con «status ← 'failed' if command == 'download' else 'offli…».
            self.publish("failed" if command == "download" else "offline")
        # Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        finally:
            # Asigna «False» a «self.busy».
            self.busy = False


# launch — Inicia el instalador bajo las condiciones de instalación que controla la sesión.
# Parámetro path → ruta en el sistema de archivos.
# Parámetro release → versión ofrecida para instalar.
# Llamadas directas según la ruta que se tome → OSError, path.open, hashlib.file_digest(src,
# 'sha256').hexdigest, hashlib.file_digest, ValueError, subprocess.Popen, str.
# Al terminar normalmente devuelve None.
def launch(path, release):
    # Volver a verificar después de la espera. Sin shell ni opciones silenciosas.
    # Entra en esta rama si se cumple «sys.platform != 'win32'».
    if sys.platform != "win32":
        # Interrumpe el flujo y comunica «OSError('Instalador exclusivo de Windows')».
        raise OSError("Instalador exclusivo de Windows")
    # Usa «path.open('rb')» durante el bloque y ejecuta su salida incluso si hay un error.
    with path.open("rb") as src:
        # Entra en esta rama si se cumple «hashlib.file_digest(src, 'sha256').hexdigest() != release.sha256».
        if hashlib.file_digest(src, "sha256").hexdigest() != release.sha256:
            # Interrumpe el flujo y comunica «ValueError('El instalador cambió')».
            raise ValueError("El instalador cambió")
    # Llama a «subprocess.Popen» con «[str(path)], cwd=path.parent, close_fds=True».
    subprocess.Popen([str(path)], cwd=path.parent, close_fds=True)
