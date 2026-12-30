# Documentación original de build_installer.py.
"""Construye el ZIP x64 a partir de App. Necesita Python, uv y makensis."""
# Carga argparse para usarlo en este ámbito.
import argparse
# Carga runpy para usarlo en este ámbito.
import runpy
# Carga hashlib para usarlo en este ámbito.
import hashlib
# Importa Path desde pathlib.
from pathlib import Path
# Carga shutil para usarlo en este ámbito.
import shutil
# Carga subprocess para usarlo en este ámbito.
import subprocess
# Carga tempfile para usarlo en este ámbito.
import tempfile
# Carga urllib.request para usarlo en este ámbito.
import urllib.request
# Carga zipfile para usarlo en este ámbito.
import zipfile

# Lee de «Path(__file__).resolve().parents» la selección «1». Asigna el resultado a «ROOT».
ROOT = Path(__file__).resolve().parents[1]
# Forma la ruta «ROOT / 'release'». Asigna el resultado a «HERE».
HERE = ROOT / 'release'
# Lee de «runpy.run_path(str(ROOT / 'app' / '__init__.py'))» la selección «'VERSION'». Asigna el resultado a
# «VERSION».
VERSION = runpy.run_path(str(ROOT / 'app' / '__init__.py'))['VERSION']
# Asigna «'3.11.18'» a «PYTHON».
PYTHON = '3.11.18'
# Forma el texto sustituyendo las expresiones entre llaves en «f'Instalar-VisualControl-{VERSION}-x64.exe'».
# Asigna el resultado a «INSTALLER».
INSTALLER = f'Instalar-VisualControl-{VERSION}-x64.exe'
# Forma el texto sustituyendo las expresiones entre llaves en «f'VisualControl-{VERSION}-Windows-x64'». Asigna
# el resultado a «PRODUCT».
PRODUCT = f'VisualControl-{VERSION}-Windows-x64'
# Agrupa 2 entradas en un diccionario. Asigna el resultado a «REDIST».
REDIST = {
    # Guarda en la clave «'WebView2.exe'» el valor «('https://go.microsoft.com/fwlink/p/?LinkId=2124703',
    # '63e5bf691a…».
    'WebView2.exe': ('https://go.microsoft.com/fwlink/p/?LinkId=2124703',
        # Continúa la expresión de build_installer.py con
        # «'63e5bf691a7ef836950a28ab98dca63a0572bdadabe15a69588e61cf7f1812a1…».
        '63e5bf691a7ef836950a28ab98dca63a0572bdadabe15a69588e61cf7f1812a1'),
    # Guarda en la clave «'vc_redist.x64.exe'» el valor «('https://aka.ms/vs/17/release/vc_redist.x64.exe',
    # 'cc0ff0eb1dc3f…».
    'vc_redist.x64.exe': ('https://aka.ms/vs/17/release/vc_redist.x64.exe',
        # Continúa la expresión de build_installer.py con
        # «'cc0ff0eb1dc3f5188ae6300faef32bf5beeba4bdd6e8e445a9184072096b713b…».
        'cc0ff0eb1dc3f5188ae6300faef32bf5beeba4bdd6e8e445a9184072096b713b'),
# Termina la expresión abierta en las líneas anteriores.
}
# Los modelos se verifican contra las huellas conocidas antes de preparar los archivos del instalador.
MODELS = {
    # Guarda en la clave «'hand_landmarker.task'» el valor
    # «'fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1'».
    'hand_landmarker.task':'fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1',
    # Guarda en la clave «'lsc_knn.npz'» el valor
    # «'64977ad372902dd859b10c0404932860ac28322d884bf56b062b2ead33413d4f'».
    'lsc_knn.npz':'64977ad372902dd859b10c0404932860ac28322d884bf56b062b2ead33413d4f',
# Termina la expresión abierta en las líneas anteriores.
}
# L28 · Llama a «'\napp/__init__.py app/__main__.py app/updates.py app/bridge.py a…» sin pasar argumentos.
# Asigna el resultado a «SOURCES».
# L29 · Parte del texto de varias líneas iniciado en la línea 28.
# L30 · Parte del texto de varias líneas iniciado en la línea 28.
# L31 · Parte del texto de varias líneas iniciado en la línea 28.
# L32 · Parte del texto de varias líneas iniciado en la línea 28.
# L33 · Parte del texto de varias líneas iniciado en la línea 28.
# L34 · Parte del texto de varias líneas iniciado en la línea 28.
# L35 · Parte del texto de varias líneas iniciado en la línea 28.
# L36 · Parte del texto de varias líneas iniciado en la línea 28.
# L37 · Parte del texto de varias líneas iniciado en la línea 28.
# L38 · Parte del texto de varias líneas iniciado en la línea 28.
# L39 · Parte del texto de varias líneas iniciado en la línea 28.
# L40 · Parte del texto de varias líneas iniciado en la línea 28.
# L41 · Parte del texto de varias líneas iniciado en la línea 28.
# L42 · Parte del texto de varias líneas iniciado en la línea 28.
SOURCES = """
app/__init__.py app/__main__.py app/updates.py app/bridge.py app/platform_services.py app/preferences.py app/state.py
app/assets/LICENSE-LUCIDE.txt core/__init__.py core/paths.py
application/__init__.py application/controls.py application/runtime.py application/phone.py
application/live_gestures.py application/mouse_diagnostics.py
application/desktop/__init__.py application/desktop/keyboard_dock.py application/desktop/lock_session.py
application/desktop/mouse_mapping.py application/desktop/system_io.py application/desktop/windows_actions.py
application/lsc/__init__.py application/lsc/lsc70_inference.py application/lsc/lsc_clasificador.py
application/lsc/temporal_features.py
frontend/index.html frontend/Logo.png frontend/app.js frontend/keyboard.js frontend/style.css
frontend/updates.js frontend/guide.js frontend/guide-demos.js frontend/guide-hands.js frontend/guide.css
frontend/guide/v.jpg frontend/guide/m.jpg frontend/guide/d.jpg frontend/guide/t.jpg frontend/guide/p.jpg
frontend/guide/palm.jpg frontend/guide/fist.jpg frontend/guide/level.jpg frontend/guide/CREDITOS.txt
frontend/overlays.css frontend/overlays.js src-tauri/icons/VisualControl.ico
""".split()

# digest — Calcula la huella SHA-256 del archivo para contrastarla con la esperada.
# Parámetro path → ruta en el sistema de archivos.
# Llamadas directas según la ruta que se tome → path.open, hashlib.file_digest(src, 'sha256').hexdigest,
# hashlib.file_digest.
# Retornos explícitos → hashlib.file_digest(src, 'sha256').hexdigest().
def digest(path):
    # Usa «path.open('rb')» durante el bloque y ejecuta su salida incluso si hay un error.
    with path.open('rb') as src:
        # Representa la huella en hexadecimal mediante «hashlib.file_digest(src, 'sha256').hexdigest» y
        # devuelve el resultado.
        return hashlib.file_digest(src,'sha256').hexdigest()

# copy — Copia un recurso a su destino dentro de la estructura de distribución.
# Parámetro src → ruta de origen.
# Parámetro dst → ruta de destino.
# Llamadas directas según la ruta que se tome → dst.parent.mkdir, shutil.copy2.
# Al terminar normalmente devuelve None.
def copy(src, dst):
    # Crea el directorio que recibirá los archivos mediante «dst.parent.mkdir» con «parents=True,
    # exist_ok=True».
    dst.parent.mkdir(parents=True, exist_ok=True)
    # Llama a «shutil.copy2» con «src, dst».
    shutil.copy2(src,dst)

# dependencies — Obtiene el intérprete privado, las bibliotecas y los componentes de Windows que usará el
# instalador.
# Parámetro cache → carpeta para reutilizar descargas.
# Llamadas directas según la ruta que se tome → cache.mkdir, subprocess.run, str, libs.exists,
# FileExistsError, REDIST.items, urllib.request.urlretrieve.
# Al terminar normalmente devuelve None.
def dependencies(cache):
    # Crea el directorio que recibirá los archivos mediante «cache.mkdir» con «parents=True, exist_ok=True».
    cache.mkdir(parents=True, exist_ok=True)
    # Forma la ruta «cache / 'winpy'». Asigna el resultado a «py».
    py = cache/'winpy'
    # Llama a «subprocess.run» con «['uv', 'python', 'install', PYTHON + '-window…, check=True».
    subprocess.run(['uv','python','install',PYTHON+'-windows-x86_64-none','--install-dir',str(py),'--no-bin'], check=True)
    # Forma la ruta «cache / 'vclibs'». Asigna el resultado a «libs».
    libs = cache/'vclibs'
    # Entra en esta rama si se cumple «libs.exists()».
    if libs.exists():
        # Interrumpe el flujo y comunica «FileExistsError('Usa un directorio de construcción limpio.')».
        raise FileExistsError('Usa un directorio de construcción limpio.')
    # Solo el detector visual. JAX y SciPy se usan en convertidores y pruebas ajenos a la app.
    # Llama a «subprocess.run» con «['uv', 'pip', 'install', '--python-version', …, check=True».
    subprocess.run(['uv','pip','install','--python-version','3.11','--python-platform','x86_64-pc-windows-msvc',
                    # Pasa el argumento check = «True» a «subprocess.run».
                    '--target',str(libs),'--no-deps','-r',str(HERE/'windows-x64.txt')],check=True)
    # Recorre «REDIST.items()» y asigna cada elemento a «(name, (url, _))».
    for name,(url,_) in REDIST.items():
        # Llama a «urllib.request.urlretrieve» con «url, cache / name».
        urllib.request.urlretrieve(url, cache/name)

# bundle — Construye el árbol de ejecución con fuentes seleccionadas y compila lanzador e instalador con NSIS.
# Parámetro work → directorio de preparación del paquete.
# Parámetro cache → carpeta para reutilizar descargas.
# Llamadas directas según la ruta que se tome → copy, MODELS.items, digest, ValueError, REDIST.items, (payload
# / 'desktop-release').write_text, cache.mkdir, shutil.copytree, shutil.ignore_patterns, (site /
# name).is_file, FileNotFoundError, shutil.move, subprocess.run.
# Al terminar normalmente devuelve None.
def bundle(work, cache):
    # Forma la ruta «work / 'payload'». Asigna el resultado a «payload».
    payload = work/'payload'
    # Recorre «SOURCES» y asigna cada elemento a «name».
    for name in SOURCES:
        # Obtiene una copia de los datos mediante «copy» con «src ← ROOT / name, dst ← payload / name».
        copy(ROOT/name,payload/name)
    # Recorre «MODELS.items()» y asigna cada elemento a «(name, sha)».
    for name,sha in MODELS.items():
        # Forma la ruta «ROOT / 'models' / name». Asigna el resultado a «path».
        path = ROOT/'models'/name
        # Entra en esta rama si se cumple «digest(path) != sha». Interrumpe el flujo y comunica
        # «ValueError(f'Revisar modelo {name}')».
        if digest(path)!=sha: raise ValueError(f'Revisar modelo {name}')
        # Obtiene una copia de los datos mediante «copy» con «src ← path, dst ← payload / 'models' / name».
        copy(path,payload/'models'/name)
    # Recorre «REDIST.items()» y asigna cada elemento a «(name, (_, sha))».
    for name,(_,sha) in REDIST.items():
        # Divide «cache» por «name». Asigna el resultado a «path».
        path=cache/name
        # Entra en esta rama si se cumple «digest(path) != sha».
        if digest(path)!=sha:
            # Interrumpe el flujo y comunica «ValueError(f'Microsoft cambió {name}. Comprueba el editor y
            # actualiza la huella en REDI…».
            raise ValueError(f'Microsoft cambió {name}. Comprueba el editor y actualiza la huella en REDIST.')
        # Obtiene una copia de los datos mediante «copy» con «src ← path, dst ← work / name».
        copy(path, work/name)
    # Obtiene una copia de los datos mediante «copy» con «src ← HERE / 'desktop_entry.pyw', dst ← payload /
    # 'desktop_entry.pyw'».
    copy(HERE/'desktop_entry.pyw',payload/'desktop_entry.pyw')
    # Obtiene una copia de los datos mediante «copy» con «src ← HERE / 'USO.txt', dst ← payload / 'USO.txt'».
    copy(HERE/'USO.txt',payload/'USO.txt')
    # Guarda texto en disco mediante «(payload / 'desktop-release').write_text» con «VERSION,
    # encoding='ascii'».
    (payload/'desktop-release').write_text(VERSION,encoding='ascii')
    # Forma la ruta «payload / 'runtime'». Asigna el resultado a «runtime».
    runtime = payload/'runtime'
    # Crea el directorio que recibirá los archivos mediante «cache.mkdir» con «parents=True, exist_ok=True».
    cache.mkdir(parents=True, exist_ok=True)
    # Divide «cache / 'winpy'» por «f'cpython-{PYTHON}-windows-x86_64-none'». Asigna el resultado a «py».
    py = cache/'winpy'/f'cpython-{PYTHON}-windows-x86_64-none'
    # Recorre «('pythonw.exe', 'python311.dll', 'python3.dll', 'vcruntime140.dll', 'vcruntime140_1.dll…» y
    # asigna cada elemento a «name».
    for name in ('pythonw.exe','python311.dll','python3.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt'):
        # Obtiene una copia de los datos mediante «copy» con «src ← py / name, dst ← runtime / name».
        copy(py/name,runtime/name)
    # Recorre «('Lib', 'DLLs')» y asigna cada elemento a «name».
    for name in ('Lib','DLLs'):
        # Llama a «shutil.copytree» con «py / name, runtime / name,
        # ignore=shutil.ignore_patterns('site-packages', '__…».
        shutil.copytree(py/name,runtime/name, ignore=shutil.ignore_patterns(
            # Pasa «'tkinter'» a «shutil.ignore_patterns».
            'site-packages','__pycache__','test','tests','idlelib','ensurepip','turtledemo','tkinter',
            # Pasa «'tcl86t.dll'» a «shutil.ignore_patterns».
            '_test*.pyd','_ctypes_test.pyd','_tkinter.pyd','tk86t.dll','tcl86t.dll'))
    # Forma la ruta «runtime / 'Lib' / 'site-packages'». Asigna el resultado a «site».
    site=runtime/'Lib'/'site-packages'
    # Forma la ruta «cache / 'vclibs'». Asigna el resultado a «libs».
    libs=cache/'vclibs'
    # bundle.ignore — Filtra archivos de desarrollo y recursos innecesarios al copiar bibliotecas.
    # Parámetro folder → carpeta de trabajo.
    # Parámetro names → entradas de la carpeta.
    # Llamadas directas según la ruta que se tome → Path(folder).relative_to, Path, skip.update, skip.add,
    # n.endswith.
    # Retornos explícitos → [n for n in names if n in skip or n.endswith(('.whl', '.pyc', '_test.py',
    # '.tflite', '.…
    def ignore(folder, names):
        # Llama a «Path(folder).relative_to» con «libs». Asigna el resultado a «relative».
        relative=Path(folder).relative_to(libs)
        # Usa «{'__pycache__', 'tests', 'test', 'demos', 'Demos', '__pyinstaller'}». Asigna el resultado a
        # «skip».
        skip={'__pycache__','tests','test','demos','Demos','__pyinstaller'}
        # Entra en esta rama si se cumple «relative == Path('.')».
        if relative==Path('.'):
            # Llama a «skip.update» con «('bin', 'PyWin32.chm', 'adodbapi', 'isapi', '…».
            skip.update(('bin','PyWin32.chm','adodbapi','isapi','pythonwin'))
        # Entra en esta rama si se cumple «relative == Path('cv2')».
        if relative==Path('cv2'):
            # Agrega a «skip» el valor «'opencv_videoio_ffmpeg4110_64.dll'». Llamadas de esta línea →
            # skip.add('opencv_videoio_ffmpeg4110_64.dll').
            skip.add('opencv_videoio_ffmpeg4110_64.dll')
        # Entra en esta rama si se cumple «relative == Path('mediapipe/tasks/python/genai')».
        if relative==Path('mediapipe/tasks/python/genai'):
            # Agrega a «skip» el valor «'converter'». Llamadas de esta línea → skip.add('converter').
            skip.add('converter')
        # Entrega «[n for n in names if n in skip or n.endswith(('.whl', '.pyc', '_test.py', '.tflite', '.…»
        # al código que llamó a la función.
        return [n for n in names if n in skip or n.endswith(('.whl','.pyc','_test.py','.tflite','.binarypb','.pyi'))]
    # Llama a «shutil.copytree» con «libs, site, ignore=ignore».
    shutil.copytree(libs,site,ignore=ignore)
    # Recorre «('cv2/cv2.pyd', 'mediapipe/python/opencv_world3410.dll', 'webview/lib/runtimes/win-x64/…» y
    # asigna cada elemento a «name».
    for name in ('cv2/cv2.pyd','mediapipe/python/opencv_world3410.dll','webview/lib/runtimes/win-x64/native/WebView2Loader.dll',
                 # Continúa la expresión de bundle con
                 # «'winrt/windows/media/control/_table.pywinrt','pythonnet/runtime/P…».
                 'winrt/windows/media/control/_table.pywinrt','pythonnet/runtime/Python.Runtime.dll','numpy/__init__.py'):
        # Entra en esta rama si se cumple «not (site / name).is_file()». Interrumpe el flujo y comunica
        # «FileNotFoundError(name)».
        if not (site/name).is_file():raise FileNotFoundError(name)
    # Obtiene una copia de los datos mediante «copy» con «src ← ROOT / 'src-tauri/icons/VisualControl.ico',
    # dst ← work / 'VisualControl.ico'».
    copy(ROOT/'src-tauri/icons/VisualControl.ico',work/'VisualControl.ico')
    # Recorre «('start.nsi', 'windows.nsi')» y asigna cada elemento a «script».
    for script in ('start.nsi','windows.nsi'):
        # Obtiene una copia de los datos mediante «copy» con «src ← HERE / script, dst ← work / script».
        copy(HERE/script,work/script)
        # Entra en esta rama si se cumple «script == 'windows.nsi'».
        if script=='windows.nsi':
            # Llama a «shutil.move» con «work / 'VisualControl.exe', payload / 'VisualControl.exe'».
            shutil.move(work/'VisualControl.exe',payload/'VisualControl.exe')
        # Llama a «subprocess.run» con «['makensis', '-V2', f'-DVC_VERSION={VERSION}'…, cwd=work, check=True».
        subprocess.run(['makensis','-V2',f'-DVC_VERSION={VERSION}',script],cwd=work,check=True)

# main — Prepara la salida temporal, conserva el EXE para actualizar y empaqueta el ZIP de descarga con su
# huella.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → argparse.ArgumentParser, parser.add_argument,
# parser.parse_args, out.mkdir, tempfile.TemporaryDirectory, Path, opts.prepared.resolve, dependencies,
# bundle, shutil.copyfile, print, (out / INSTALLER).stat, digest, zipfile.ZipFile, archive.write,
# package.with_suffix('.zip.sha256').write_text, package.with_suffix.
# Al terminar normalmente devuelve None.
def main():
    # Llama a «argparse.ArgumentParser» sin pasar argumentos. Asigna el resultado a «parser».
    parser=argparse.ArgumentParser()
    # Declara una opción y su interpretación en la línea de comandos mediante «parser.add_argument» con
    # «'--prepared', type=Path, help='Reutilizar winpy, vclibs y redistribuibles…».
    parser.add_argument('--prepared',type=Path,help='Reutilizar winpy, vclibs y redistribuibles descargados.')
    # Lee y valida las opciones de consola mediante «parser.parse_args». Asigna el resultado a «opts».
    opts=parser.parse_args()
    # Forma la ruta «HERE / 'dist'». Asigna el resultado a «out».
    out=HERE/'dist'
    # Crea el directorio que recibirá los archivos mediante «out.mkdir» con «exist_ok=True».
    out.mkdir(exist_ok=True)
    # Usa «tempfile.TemporaryDirectory()» durante el bloque y ejecuta su salida incluso si hay un error.
    with tempfile.TemporaryDirectory() as folder:
        # Llama a «Path» con «folder». Asigna el resultado a «work».
        work=Path(folder)
        # Elige «opts.prepared.resolve()» si se cumple «opts.prepared» y en otro caso usa «work / 'deps'».
        # Asigna el resultado a «cache».
        cache=opts.prepared.resolve() if opts.prepared else work/'deps'
        # Entra en esta rama si se cumple «not opts.prepared». Llama a «dependencies» con «cache».
        if not opts.prepared:dependencies(cache)
        # Llama a «bundle» con «work, cache».
        bundle(work,cache)
        # El canal de actualización entrega el EXE directamente.
        # Copia el archivo al destino indicado mediante «shutil.copyfile» con «work / INSTALLER, out /
        # INSTALLER».
        shutil.copyfile(work/INSTALLER,out/INSTALLER)
        # Escribe en la salida «'Instalador', INSTALLER, (out / INSTALLER).stat().st_size, digest(out /
        # INSTALLER)». Llamadas de esta línea → print('Instalador', INSTALLER, (out /
        # INSTALLER).stat().st_size, digest(o…).
        print('Instalador', INSTALLER, (out/INSTALLER).stat().st_size, digest(out/INSTALLER))
        # Divide «out» por «PRODUCT + '.zip'». Asigna el resultado a «package».
        package=out/(PRODUCT+'.zip')
        # Usa «zipfile.ZipFile(work / package.name, 'w')» durante el bloque y ejecuta su salida incluso si hay
        # un error.
        with zipfile.ZipFile(work/package.name,'w') as archive:
            # Llama a «archive.write» con «work / INSTALLER, INSTALLER».
            archive.write(work/INSTALLER,INSTALLER)
            # Llama a «archive.write» con «HERE / 'USO.txt', 'LEEME.txt'».
            archive.write(HERE/'USO.txt','LEEME.txt')
        # Copia el archivo al destino indicado mediante «shutil.copyfile» con «work / package.name, package».
        shutil.copyfile(work/package.name,package)
        # Llama a «digest» con «path ← package». Asigna el resultado a «checksum».
        checksum=digest(package)
        # Guarda texto en disco mediante «package.with_suffix('.zip.sha256').write_text» con «f'{checksum}
        # {package.name}\n', encoding='ascii'».
        package.with_suffix('.zip.sha256').write_text(f'{checksum}  {package.name}\n',encoding='ascii')
        # Escribe en la salida «package, checksum». Llamadas de esta línea → print(package, checksum).
        print(package,checksum)

# Entra en esta rama si se cumple «__name__ == '__main__'».
if __name__=='__main__':
    # Llama a «main» sin pasar argumentos.
    main()
