param([string]$Python = "")
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if ($env:OS -ne "Windows_NT") { throw "Este build requiere Windows." }

# Centraliza la ejecución de herramientas y convierte un código de salida distinto de cero en un
# fallo del proceso.
function Invoke-Checked([string]$Program, [string[]]$Arguments) {
    & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "Falló: $Program $($Arguments -join ' ')" }
}

if (-not $Python) {
    $Python = ".venv-release\Scripts\python.exe"
    if (-not (Test-Path $Python)) {
        Invoke-Checked "py" @("-3.11", "-m", "venv", ".venv-release")
    }
}
$Python = (Resolve-Path $Python).Path
Invoke-Checked $Python @("-m", "pip", "install", "-r", "release/requirements-build.txt")
Invoke-Checked $Python @("-m", "release.launcher", "--self-test")

if (-not (Get-Command cargo -ErrorAction SilentlyContinue)) { throw "Instala Rust MSVC para compilar Tauri. Para probar sin compilar abre Visual_Control.bat." }
Invoke-Checked "cargo" @("build","--release","--manifest-path","src-tauri/Cargo.toml")
# Lista de inclusión explícita: no se empaqueta el repositorio entero.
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

Copy-Item "src-tauri/target/release/visual-control.exe" "release/dist/VCMotor/VisualControl.exe" -Force
$exe = (Resolve-Path "release/dist/VCMotor/VCMotor.exe").Path
$test = Start-Process -FilePath $exe -ArgumentList "--self-test" -Wait -PassThru
if ($test.ExitCode -ne 0) { throw "El ejecutable empaquetado no superó el self-test." }
Copy-Item "release/USO.txt" "release/dist/VCMotor/USO.txt" -Force
$zip = "release/dist/VisualControl-v0.1.1-Tauri-Windows.zip"
Compress-Archive -Path "release/dist/VCMotor/*" -DestinationPath $zip -Force
Get-FileHash $zip -Algorithm SHA256
Write-Host "Paquete listo para pruebas manuales: $zip"
