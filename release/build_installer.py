"""Construye el ZIP x64 a partir de App. Necesita Python, uv y makensis."""
import argparse
import runpy
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'release'
VERSION = runpy.run_path(str(ROOT / 'app' / '__init__.py'))['VERSION']
PYTHON = '3.11.18'
INSTALLER = f'Instalar-VisualControl-{VERSION}-x64.exe'
PRODUCT = f'VisualControl-{VERSION}-Windows-x64'
REDIST = {
    'WebView2.exe': ('https://go.microsoft.com/fwlink/p/?LinkId=2124703',
        '63e5bf691a7ef836950a28ab98dca63a0572bdadabe15a69588e61cf7f1812a1'),
    'vc_redist.x64.exe': ('https://aka.ms/vs/17/release/vc_redist.x64.exe',
        'cc0ff0eb1dc3f5188ae6300faef32bf5beeba4bdd6e8e445a9184072096b713b'),
}
# Los modelos se verifican contra las huellas conocidas antes de preparar los archivos del
# instalador.
MODELS = {
    'hand_landmarker.task':'fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1',
    'lsc_knn.npz':'64977ad372902dd859b10c0404932860ac28322d884bf56b062b2ead33413d4f',
}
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

# Calcula la huella SHA-256 del archivo para contrastarla con la esperada.
def digest(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src,'sha256').hexdigest()

# Copia un recurso a su destino dentro de la estructura de distribución.
def copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src,dst)

# Obtiene el intérprete privado, las bibliotecas y los componentes de Windows que usará el
# instalador.
def dependencies(cache):
    cache.mkdir(parents=True, exist_ok=True)
    py = cache/'winpy'
    subprocess.run(['uv','python','install',PYTHON+'-windows-x86_64-none','--install-dir',str(py),'--no-bin'], check=True)
    libs = cache/'vclibs'
    if libs.exists():
        raise FileExistsError('Usa un directorio de construcción limpio.')
    # Solo el detector visual. JAX y SciPy se usan en convertidores y pruebas ajenos a la app.
    subprocess.run(['uv','pip','install','--python-version','3.11','--python-platform','x86_64-pc-windows-msvc',
                    '--target',str(libs),'--no-deps','-r',str(HERE/'windows-x64.txt')],check=True)
    for name,(url,_) in REDIST.items():
        urllib.request.urlretrieve(url, cache/name)

# Construye el árbol de ejecución con fuentes seleccionadas y compila lanzador e instalador con
# NSIS.
def bundle(work, cache):
    payload = work/'payload'
    for name in SOURCES:
        copy(ROOT/name,payload/name)
    for name,sha in MODELS.items():
        path = ROOT/'models'/name
        if digest(path)!=sha: raise ValueError(f'Revisar modelo {name}')
        copy(path,payload/'models'/name)
    for name,(_,sha) in REDIST.items():
        path=cache/name
        if digest(path)!=sha:
            raise ValueError(f'Microsoft cambió {name}. Comprueba el editor y actualiza la huella en REDIST.')
        copy(path, work/name)
    copy(HERE/'desktop_entry.pyw',payload/'desktop_entry.pyw')
    copy(HERE/'USO.txt',payload/'USO.txt')
    (payload/'desktop-release').write_text(VERSION,encoding='ascii')
    runtime = payload/'runtime'
    cache.mkdir(parents=True, exist_ok=True)
    py = cache/'winpy'/f'cpython-{PYTHON}-windows-x86_64-none'
    for name in ('pythonw.exe','python311.dll','python3.dll','vcruntime140.dll','vcruntime140_1.dll','LICENSE.txt'):
        copy(py/name,runtime/name)
    for name in ('Lib','DLLs'):
        shutil.copytree(py/name,runtime/name, ignore=shutil.ignore_patterns(
            'site-packages','__pycache__','test','tests','idlelib','ensurepip','turtledemo','tkinter',
            '_test*.pyd','_ctypes_test.pyd','_tkinter.pyd','tk86t.dll','tcl86t.dll'))
    site=runtime/'Lib'/'site-packages'
    libs=cache/'vclibs'
    # Filtra archivos de desarrollo y recursos innecesarios al copiar bibliotecas.
    def ignore(folder, names):
        relative=Path(folder).relative_to(libs)
        skip={'__pycache__','tests','test','demos','Demos','__pyinstaller'}
        if relative==Path('.'):
            skip.update(('bin','PyWin32.chm','adodbapi','isapi','pythonwin'))
        if relative==Path('cv2'):
            skip.add('opencv_videoio_ffmpeg4110_64.dll')
        if relative==Path('mediapipe/tasks/python/genai'):
            skip.add('converter')
        return [n for n in names if n in skip or n.endswith(('.whl','.pyc','_test.py','.tflite','.binarypb','.pyi'))]
    shutil.copytree(libs,site,ignore=ignore)
    for name in ('cv2/cv2.pyd','mediapipe/python/opencv_world3410.dll','webview/lib/runtimes/win-x64/native/WebView2Loader.dll',
                 'winrt/windows/media/control/_table.pywinrt','pythonnet/runtime/Python.Runtime.dll','numpy/__init__.py'):
        if not (site/name).is_file():raise FileNotFoundError(name)
    copy(ROOT/'src-tauri/icons/VisualControl.ico',work/'VisualControl.ico')
    for script in ('start.nsi','windows.nsi'):
        copy(HERE/script,work/script)
        if script=='windows.nsi':
            shutil.move(work/'VisualControl.exe',payload/'VisualControl.exe')
        subprocess.run(['makensis','-V2',f'-DVC_VERSION={VERSION}',script],cwd=work,check=True)

# Prepara la salida temporal, conserva el EXE para actualizar y empaqueta el ZIP de descarga con
# su huella.
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--prepared',type=Path,help='Reutilizar winpy, vclibs y redistribuibles descargados.')
    opts=parser.parse_args()
    out=HERE/'dist'
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        work=Path(folder)
        cache=opts.prepared.resolve() if opts.prepared else work/'deps'
        if not opts.prepared:dependencies(cache)
        bundle(work,cache)
        # El canal de actualización entrega el EXE directamente.
        shutil.copyfile(work/INSTALLER,out/INSTALLER)
        print('Instalador', INSTALLER, (out/INSTALLER).stat().st_size, digest(out/INSTALLER))
        package=out/(PRODUCT+'.zip')
        with zipfile.ZipFile(work/package.name,'w') as archive:
            archive.write(work/INSTALLER,INSTALLER)
            archive.write(HERE/'USO.txt','LEEME.txt')
        shutil.copyfile(work/package.name,package)
        checksum=digest(package)
        package.with_suffix('.zip.sha256').write_text(f'{checksum}  {package.name}\n',encoding='ascii')
        print(package,checksum)

if __name__=='__main__':
    main()
