// En compilaciones de distribución, Windows inicia la interfaz sin abrir una consola adicional.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use serde_json::Value;
use std::{io::{BufReader,BufRead,Write},process::{Command,ChildStdin,Stdio},sync::Mutex};
use tauri::{AppHandle, Manager, WebviewUrl, WebviewWindowBuilder};

// El bloqueo permite que varias ventanas compartan la entrada del proceso sin mezclar sus
// mensajes.
struct Engine(Mutex<ChildStdin>);

// Tauri expone esta función a la interfaz para enviar peticiones al motor.
#[tauri::command]
// Envía el mensaje JSON al proceso que interpreta los controles.
fn post(payload: Value, engine: tauri::State<'_,Engine>) -> Result<(),String> {
    let mut stream = engine.0.lock().map_err(|e|e.to_string())?;
    // Un salto de línea delimita cada mensaje. El vaciado evita esperar a que se llene el búfer.
    writeln!(stream,"{}",payload).and_then(|_|stream.flush()).map_err(|e|e.to_string())
}

// Se llama desde el lector del motor, nunca desde un manejador síncrono de WebView2.
// Alinea la barra flotante con el borde correcto usando las dimensiones de la ventana.
fn anchor_meter(app: &AppHandle, win: &tauri::WebviewWindow, role: &str) -> tauri::Result<()> {
    if role == "volume" || role == "brightness" {
        if let Some(monitor) = app.primary_monitor()? {
            let area = monitor.work_area();
            let size = win.outer_size()?;
            let dx = if role == "volume" { area.size.width.saturating_sub(size.width) } else { 0 };
            let free = area.size.height.saturating_sub(size.height);
            let dy = (free / 2).min(free.saturating_sub((244. * monitor.scale_factor()).round() as u32));
            win.set_position(tauri::PhysicalPosition::new(
                // Suma el origen del área de trabajo al desplazamiento calculado dentro de ella.
                area.position.x + dx as i32, area.position.y + dy as i32
            ))?;
        }
    }
    Ok(())
}

// Sincroniza las ventanas auxiliares solicitadas por el motor.
fn windows(app:&AppHandle, list:&[Value]) -> tauri::Result<()> {
    for role in ["main","volume","brightness","keyboard","shortcuts","navigation"] {
        let visible = list.iter().any(|v|v.as_str()==Some(role));
        if let Some(win)=app.get_webview_window(role) {
            if visible && !win.is_visible()? {
                anchor_meter(app, &win, role)?;
                win.show()?;
                if role=="main" {win.unminimize()?;win.set_focus()?;}
            } else if !visible && win.is_visible()? {win.hide()?;}
        } else if visible && role!="main" {
            let Some(monitor)=app.primary_monitor()? else {continue};
            let scale=monitor.scale_factor();
            let sw=monitor.size().width as f64/scale;
            let sh=monitor.size().height as f64/scale;
            let area=monitor.work_area();
            let (w,h)=match role {
                // El tamaño inicial corresponde a la pestaña del teclado contraído.
                "keyboard"=>(224.,76.),
                // La guía ocupa el ancho útil y limita su altura para conservar espacio visible.
                "navigation"=>(area.size.width as f64/scale,(sh/6.+10.).clamp(108.,156.)),
                // El panel de atajos tiene un ancho máximo de 680 unidades lógicas.
                "shortcuts"=>(sw.min(680.),76.),
                // Las barras laterales reservan margen para la pestaña del teclado.
                _=>(116.,(area.size.height as f64/scale-244.).clamp(260.,510.))
            };
            let x=match role {"navigation"=>area.position.x as f64/scale,"brightness"=>0.,"volume"=>sw-w,_=>(sw-w)/2.};
            let y=match role {
                // Alinea el teclado con el borde inferior.
                "keyboard"=>sh-h,
                // Reservar el borde inferior para la pestaña del teclado.
                "navigation"=>area.position.y as f64/scale+(area.size.height as f64/scale-h-84.).max(0.),
                // Los atajos se sitúan cerca del borde superior.
                "shortcuts"=>12.,
                // Centra verticalmente las ventanas restantes.
                _=>(sh-h)/2.
            };
            let win=WebviewWindowBuilder::new(app,role,WebviewUrl::App("index.html".into()))
                .title(format!("VC · {role}")).position(x,y).inner_size(w,h)
                .resizable(false).decorations(false).shadow(false).always_on_top(true)
                .transparent(role!="shortcuts").skip_taskbar(true).focused(false).focusable(false)
                .initialization_script(format!("window.VC_ROLE='{role}';")).build()?;
            anchor_meter(app, &win, role)?;
            if role=="navigation" {win.set_ignore_cursor_events(true)?;}
        }
    }
    Ok(())
}

// Inicia Tauri y enlaza sus ventanas con el proceso de Python.
fn main() {
    // Crea el constructor donde se registran las órdenes y los eventos de las ventanas.
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![post])
        .setup(|app|{
            let path=std::env::current_exe()?.with_file_name("VCMotor.exe");
            let mut cmd=Command::new(path);
            // Esta opción de creación del proceso solo tiene sentido en Windows.
            #[cfg(windows)] {
                use std::os::windows::process::CommandExt;
                cmd.creation_flags(0x08000000);
            }
            let mut child=cmd.env("PYTHONIOENCODING","utf-8").stdin(Stdio::piped())
                .stdout(Stdio::piped()).stderr(Stdio::null()).spawn()?;
            let reader=BufReader::new(child.stdout.take().unwrap());
            app.manage(Engine(Mutex::new(child.stdin.take().unwrap())));
            let handle=app.handle().clone();
            // La lectura de la salida del motor puede bloquearse mientras espera datos. Un hilo
            // aparte mantiene libre la interfaz.
            std::thread::spawn(move ||{
                for line in reader.lines().map_while(Result::ok) {
                    let Ok((role,data))=serde_json::from_str::<(String,Value)>(&line) else {continue};
                    if role=="windows" {
                        if let Some(list)=data.as_array() {
                            if windows(&handle,list).is_err() {
                                if let Some(win)=handle.get_webview_window("main"){let _=win.show();}
                            }
                        }
                    } else if role=="keyboard_bounds" {
                        if let (Some(win),Ok([x,y,w,h]))=(handle.get_webview_window("keyboard"),
                            // Exige cuatro enteros para la posición y las dimensiones antes de
                            // modificar la ventana.
                            serde_json::from_value::<[i32;4]>(data)) {
                            let _=win.set_size(tauri::PhysicalSize::new(w as u32,h as u32));
                            let _=win.set_position(tauri::PhysicalPosition::new(x,y));
                        }
                    } else if let Some(win)=handle.get_webview_window(&role) {
                        let _=win.eval(format!("window.receive?.({data})"));
                    }
                }
                let _=child.wait();
                handle.exit(0);
            });
            Ok(())
        })
        .on_window_event(|win,event|{
            if let tauri::WindowEvent::CloseRequested{api,..}=event {
                if win.label()=="main" {
                    if let Ok(mut stream)=win.state::<Engine>().0.lock() {
                        let _=writeln!(stream,"{{\"op\":\"exit\"}}");
                        let _=stream.flush();
                    }
                    win.app_handle().exit(0);
                } else {
                    api.prevent_close();
                    if let Some(main)=win.get_webview_window("main"){let _=main.show();}
                    if let Ok(mut stream)=win.state::<Engine>().0.lock() {
                        let _=writeln!(stream,"{{\"op\":\"hide\"}}");
                    }
                }
            }
        })
        .run(tauri::generate_context!()).expect("No se pudo iniciar Visual Control");
}
