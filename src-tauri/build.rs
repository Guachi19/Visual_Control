fn main() {
    // Icono de 32 px en formato ICO/DIB para los recursos del ejecutable.
    std::fs::create_dir_all("icons").unwrap();
    let mut ico: Vec<u8> = vec![0,0,1,0,1,0,32,32,0,0,1,0,32,0];
    for n in [4264u32,22,40,32,64,2097153,0,4096,0,0,0,0] {
        ico.extend(n.to_le_bytes());
    }
    for y in -16i32..16 {
        for x in -16i32..16 {
            let r = x*x + y*y;
            let pixel = if r < 20 { [55,221,253,255] }
                else if (440..=630).contains(&(2*x*x+6*y*y)) { [238,139,156,255] }
                else { [82,65,65,255] };
            ico.extend(pixel);
        }
    }
    ico.extend([0u8;128]);
    let path = "icons/icon.ico";
    if std::fs::read(path).ok().as_ref()!=Some(&ico) {std::fs::write(path,ico).unwrap();}
    tauri_build::build()
}
