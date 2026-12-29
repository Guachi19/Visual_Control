fn main() {
    println!("cargo:rerun-if-changed=icons/VisualControl.ico");
    tauri_build::build()
}
