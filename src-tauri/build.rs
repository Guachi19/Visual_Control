// main — Invoca la fase de construcción de Tauri.
// Sin parámetros explícitos.
// Llamadas posibles → tauri_build::build.
// La función principal termina sin un valor de retorno explícito.
fn main() {
    // Pide a Cargo que vuelva a ejecutar este paso si se modifica el icono.
    println!("cargo:rerun-if-changed=icons/VisualControl.ico");
    // Prepara los recursos que Tauri necesita para compilar.
    tauri_build::build()
// Cierra el bloque o la expresión de main.
}
