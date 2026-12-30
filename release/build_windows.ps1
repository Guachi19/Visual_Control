# Permite elegir la ruta de Python. Si se omite se preparará el entorno .venv-release.
param([string]$Python = "")
# Hace que PowerShell interrumpa la construcción en cuanto falle una operación.
$ErrorActionPreference = "Stop"
# Fija el directorio de trabajo para las herramientas con «(Split-Path $PSScriptRoot -Parent)».
Set-Location (Split-Path $PSScriptRoot -Parent)
# Evalúa la condición antes de continuar con «($env:OS -ne "Windows_NT") { throw "Este build requiere
# Windows." }».
if ($env:OS -ne "Windows_NT") { throw "Este build requiere Windows." }

# Centraliza la ejecución de herramientas y convierte un código de salida distinto de cero en un fallo del
# proceso.
# Program es el ejecutable. Arguments contiene la lista de argumentos.
# La llamada usa & y detiene la construcción si el proceso devuelve un código distinto de cero.
function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    # Lanza Program y expande cada elemento de Arguments como argumento independiente.
    & $Program @Arguments
    # Un código distinto de cero detiene el script e identifica la orden que falló.
    if ($LASTEXITCODE -ne 0) { throw "Falló: $Program $($Arguments -join ' ')" }
# Cierra la estructura abierta en las líneas anteriores.
}

# Evalúa la condición antes de continuar con «(-not $Python) {».
if (-not $Python) {
    # Establece el parámetro «$Python».
    $Python = ".venv-release\Scripts\python.exe"
    # Evalúa la condición antes de continuar con «(-not (Test-Path $Python)) {».
    if (-not (Test-Path $Python)) {
        # Ejecuta con control de errores «"py" @("-3.11", "-m", "venv", ".venv-release")».
        Invoke-Checked "py" @("-3.11", "-m", "venv", ".venv-release")
    # Cierra la estructura abierta en las líneas anteriores.
    }
# Cierra la estructura abierta en las líneas anteriores.
}
# Convierte el intérprete elegido en una ruta absoluta antes de invocar otras herramientas.
$Python = (Resolve-Path $Python).Path
# Ejecuta con control de errores «$Python @("-m", "pip", "install", "-r", "release/requirements-bui…».
Invoke-Checked $Python @("-m", "pip", "install", "-r", "release/requirements-build.txt")
# Ejecuta la autoprueba del motor antes de invertir tiempo en empaquetarlo.
Invoke-Checked $Python @("-m", "release.launcher", "--self-test")

# Evalúa la condición antes de continuar con «(-not (Get-Command cargo -ErrorAction SilentlyContinue)) { throw
# "Insta…».
if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) { throw "Instala Rust MSVC para compilar Tauri. Para probar sin compilar abre Visual_Control.bat." }
# Compila el anfitrión de Windows con Cargo usando el perfil de distribución.
Invoke-Checked "cargo" @("build","--release","--manifest-path","src-tauri/Cargo.toml")
# Lista de inclusión explícita: no se empaqueta el repositorio entero.
# L24 · Invoca PyInstaller con salida en carpeta y limpia la caché previa.
# L25 · Configura el motor VCMotor y sus dependencias de visión.
# L26 · Empaqueta «models/hand_landmarker.task» en «models».
# L27 · Empaqueta «models/lsc70/static_candidate.npz» en «models/lsc70».
# L28 · Empaqueta «models/lsc70/temporal_candidate.npz» en «models/lsc70».
# L29 · Empaqueta «models/lsc70/manifest.json» en «models/lsc70».
# L30 · Empaqueta «models/lsc70/ATTRIBUTION.md» en «models/lsc70».
# L31 · Empaqueta «app/assets/LICENSE-LUCIDE.txt» en «licenses».
# L32 · Separa la aplicación final de los archivos intermedios de construcción.
# L33 · Usa release/launcher.py como punto de entrada del motor empaquetado.
Invoke-Checked $Python @("-m", "PyInstaller", "--noconfirm", "--clean", "--onedir",
    "--console", "--name", "VCMotor", "--paths", ".", "--collect-all", "mediapipe", "--collect-all", "screen_brightness_control", "--collect-submodules", "pycaw", "--collect-all", "winrt",
    "--add-data", "models/hand_landmarker.task;models",
    "--add-data", "models/lsc70/static_candidate.npz;models/lsc70",
    "--add-data", "models/lsc70/temporal_candidate.npz;models/lsc70",
    "--add-data", "models/lsc70/manifest.json;models/lsc70",
    "--add-data", "models/lsc70/ATTRIBUTION.md;models/lsc70",
    "--add-data", "app/assets/LICENSE-LUCIDE.txt;licenses",
    "--distpath", "release/dist", "--workpath", "release/build", "--specpath", ".",
    "release/launcher.py")

# Coloca la interfaz compilada junto al motor con el nombre que verá el usuario.
Copy-Item "src-tauri/target/release/visual-control.exe" "release/dist/VCMotor/VisualControl.exe" -Force
# Establece el parámetro «$exe».
$exe = (Resolve-Path "release/dist/VCMotor/VCMotor.exe").Path
# Ejecuta el motor empaquetado en modo de prueba y espera su código de salida.
$test = Start-Process -FilePath $exe -ArgumentList "--self-test" -Wait -PassThru
# Interrumpe el proceso si el ejecutable no superó la autoprueba.
if ($test.ExitCode -ne 0) { throw "El ejecutable empaquetado no superó el self-test." }
# Instrucción de construcción «Copy-Item» en build_windows.ps1.
Copy-Item "release/USO.txt" "release/dist/VCMotor/USO.txt" -Force
# Establece el parámetro «$zip».
$zip = "release/dist/VisualControl-v0.1.1-Tauri-Windows.zip"
# Instrucción de construcción «Compress-Archive» en build_windows.ps1.
Compress-Archive -Path "release/dist/VCMotor/*" -DestinationPath $zip -Force
# Calcula la huella SHA-256 del archivo para poder comparar la descarga con el original.
Get-FileHash $zip -Algorithm SHA256
# Instrucción de construcción «Write-Host» en build_windows.ps1.
Write-Host "Paquete listo para pruebas manuales: $zip"
