"""Canal estable. La UI nunca proporciona una ruta, un hash ni una URL de descarga."""
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import threading
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

from app import VERSION
from app.preferences import data_dir

# Esta URL está fijada en el programa. Mover el ZIP a R2 no cambia dónde busca nuevas versiones
# una instalación existente.
FEED = "https://raw.githubusercontent.com/Guachi19/Visual_Control/main/release/updates.json"
LIMIT = 512 * 1024 * 1024


@dataclass(frozen=True)
# Describe el instalador anunciado con su versión, dirección, tamaño y huella.
class Release:
    version: str
    url: str
    sha256: str
    size: int


# Rechaza direcciones de descarga sin HTTPS o con credenciales incrustadas.
def secure(url):
    p = urlsplit(url)
    return (p.scheme == "https" and bool(p.hostname) and not p.username
            and not p.password and not p.fragment and p.port in (None, 443))


# Supervisa también los destinos intermedios de una descarga.
class SecureRedirect(HTTPRedirectHandler):
    # Verifica el nuevo destino antes de seguir una redirección.
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not secure(newurl):
            raise ValueError("Redirección no segura")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


# Abre la conexión con tiempo límite y la política de redirección definida aquí.
def fetch(url):
    return build_opener(SecureRedirect()).open(
        Request(url, headers={"User-Agent": "VisualControl-Updates/1"}), timeout=12)


# Convierte los componentes a números para que 0.1.10 sea posterior a 0.1.9.
def version_tuple(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{1,6}(\.[0-9]{1,6}){2}", value):
        raise ValueError("Versión no válida")
    return tuple(map(int, value.split(".")))


# Valida formato, versión y metadatos del catálogo antes de ofrecer una descarga de Windows.
def latest(current=VERSION):
    with fetch(FEED) as response:
        if response.geturl() != FEED:
            raise ValueError("Origen inesperado")
        # Leer un byte adicional permite distinguir un catálogo que cabe justo de uno truncado
        # por el límite.
        data = response.read(16385)
    if len(data) > 16384:
        raise ValueError("Catálogo demasiado grande")
    feed = json.loads(data)
    if feed["schema"] != 1:
        raise ValueError("Formato incompatible")
    item = feed["windows"]
    # Una entrada nula o una versión igual o anterior deja la instalación como está.
    if item is None or version_tuple(item["version"]) <= version_tuple(current):
        return None
    result = Release(**item)
    if (not secure(result.url) or not re.fullmatch("[0-9a-f]{64}", result.sha256)
            or type(result.size) is not int or not 0 < result.size <= LIMIT):
        raise ValueError("Metadatos inválidos")
    return result


# Escribe en un archivo temporal y verifica longitud y SHA-256 antes de entregar el instalador.
def download(release, folder, report, cancelled):
    folder.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="vc-", dir=folder))
    partial = work / "descarga.part"
    target = work / "Instalar-VisualControl.exe"
    try:
        total = 0
        digest = hashlib.sha256()
        with fetch(release.url) as src, partial.open("xb") as out:
            if not secure(src.geturl()):
                raise ValueError("Origen no seguro")
            while chunk := src.read(256 * 1024):
                total += len(chunk)
                if cancelled.is_set() or total > release.size:
                    raise ValueError("Descarga interrumpida")
                digest.update(chunk)
                out.write(chunk)
                report(total * 100 // release.size)
        if total != release.size or digest.hexdigest() != release.sha256:
            raise ValueError("Archivo incompleto o modificado")
        partial.rename(target)
        return target
    except Exception:
        partial.unlink(missing_ok=True)
        work.rmdir()
        raise


# Pregunta a Windows si detecta Internet sin iniciar una conexión de prueba.
def internet_available():
    """Consulta local de Windows. No crea una conexión ni hace peticiones de prueba."""
    if sys.platform != "win32":
        return False
    import ctypes as c

    # Reproduce el formato de la respuesta nativa de conectividad.
    class ConnectivityHint(c.Structure):
        # NL_NETWORK_CONNECTIVITY_HINT, disponible desde Windows 10 2004.
        _fields_ = [("level", c.c_int), ("cost", c.c_int),
                    ("approaching_limit", c.c_ubyte), ("over_limit", c.c_ubyte),
                    ("roaming", c.c_ubyte)]

    try:
        query = c.WinDLL("iphlpapi").GetNetworkConnectivityHint
        query.argtypes = [c.POINTER(ConnectivityHint)]
        query.restype = c.c_uint32
        hint = ConnectivityHint()
        # NetworkConnectivityLevelHintInternetAccess = 3, excluye portal cautivo y LAN.
        return query(c.byref(hint)) == 0 and hint.level == 3
    except (AttributeError, OSError):
        return False


# Separa las operaciones lentas de red y disco del hilo que atiende gestos.
class Updates:
    """El hilo de la sesión consume instantáneas. La red y el disco usan otro hilo."""
    # Prepara señales independientes para cancelar, descargar e instalar.
    def __init__(self):
        self.state = {"status": "idle"}
        self.started = False
        self.busy = False
        self.cancel = threading.Event()
        self.install = threading.Event()
        self.release = None
        self.later = False
        self.folder = Path(os.environ.get("LOCALAPPDATA", data_dir().parent)) / "VisualControl" / "updates"

    # Reemplaza el estado que leerá la interfaz por una instantánea coherente.
    def publish(self, status, **extra):
        self.state = dict(status=status, version=self.release.version if self.release else "",
                          later=self.later, **extra)

    # Permite un único intento de consulta automática al arrancar.
    def on_start(self, enabled):
        """Una sola oportunidad por sesión, incluso si la red aparece más tarde."""
        if self.started:
            return
        self.started = True
        if enabled:
            self.request("check")

    # Interpreta decisiones del usuario y evita trabajos simultáneos.
    def request(self, command):
        if command == "later":
            self.later = True
            self.state = {**self.state, "later": True}
            return
        if command == "install" and self.state["status"] == "ready":
            self.install.set()
            return
        if self.busy or command not in ("check", "manual", "download"):
            return
        if command == "download" and not self.release:
            return
        self.busy = True
        self.later = False
        self.publish("downloading" if command == "download" else "checking", progress=0)
        threading.Thread(target=self._work, args=(command,), daemon=True).start()

    # Ejecuta la operación en segundo plano y publica tanto resultados como fallos.
    def _work(self, command):
        try:
            if command != "download":
                # Limpia únicamente restos conocidos de ejecuciones anteriores.
                for name in ("Instalar-VisualControl.exe", "descarga.part"):
                    for path in self.folder.glob("vc-????????/" + name):
                        try:
                            if time.time() - path.stat().st_mtime > 86400 and not path.parent.is_symlink():
                                path.unlink()
                                path.parent.rmdir()
                        except OSError:
                            pass
                if command == "check" and not internet_available():
                    self.publish("offline")
                    return
                self.release = latest()
                self.publish("available" if self.release else "current")
            else:
                # Actualiza el progreso a partir de los bytes procesados.
                def progress(p):
                    self.publish("downloading", progress=p)
                exe = download(self.release, self.folder, progress, self.cancel)
                self.install.clear()
                self.publish("ready")
                while not self.cancel.is_set():
                    if self.install.wait(.25):
                        if not self.cancel.is_set():
                            launch(exe, self.release)
                            self.publish("launching")
                        break
                if self.cancel.is_set() and self.state["status"] != "launching":
                    exe.unlink(missing_ok=True)
        except HTTPError as error:
            error.close()
            missing = error.code == 404 and command != "download"
            self.publish("pending" if missing else "failed" if command == "download" else "offline")
        except Exception:
            self.publish("failed" if command == "download" else "offline")
        finally:
            self.busy = False


# Inicia el instalador bajo las condiciones de instalación que controla la sesión.
def launch(path, release):
    # Volver a verificar después de la espera. Sin shell ni opciones silenciosas.
    if sys.platform != "win32":
        raise OSError("Instalador exclusivo de Windows")
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != release.sha256:
            raise ValueError("El instalador cambió")
    subprocess.Popen([str(path)], cwd=path.parent, close_fds=True)
