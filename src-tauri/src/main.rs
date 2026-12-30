// En compilaciones de distribución, Windows inicia la interfaz sin abrir una consola adicional.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

// Hace disponible en el archivo «serde_json::Value».
use serde_json::Value;
// Hace disponible en el archivo «std::{io::{BufReader,BufRead,Write},process::{Command,ChildStdin,Stdio}…».
use std::{io::{BufReader,BufRead,Write},process::{Command,ChildStdin,Stdio},sync::Mutex};
// Hace disponible en el archivo «tauri::{AppHandle, Manager, WebviewUrl, WebviewWindowBuilder}».
use tauri::{AppHandle, Manager, WebviewUrl, WebviewWindowBuilder};

// El bloqueo permite que varias ventanas compartan la entrada del proceso sin mezclar sus mensajes.
struct Engine(Mutex<ChildStdin>);

// Tauri expone esta función a la interfaz para enviar peticiones al motor.
#[tauri::command]
// post — Envía el mensaje JSON al proceso que interpreta los controles.
// Parámetros → payload contiene el mensaje JSON. engine conserva la entrada del motor.
// Llamadas posibles → lock, writeln!, flush, map_err.
// Devuelve Ok(()) o el error de escritura convertido a texto.
fn post(payload: Value, engine: tauri::State<'_,Engine>) -> Result<(),String> {
    // Asigna a «let mut stream» el resultado de «engine.0.lock().map_err(|e|e.to_string())?».
    let mut stream = engine.0.lock().map_err(|e|e.to_string())?;
    // Un salto de línea delimita cada mensaje. El vaciado evita esperar a que se llene el búfer.
    writeln!(stream,"{}",payload).and_then(|_|stream.flush()).map_err(|e|e.to_string())
// Cierra el bloque o la expresión de post.
}

// Se llama desde el lector del motor, nunca desde un manejador síncrono de WebView2.
// anchor_meter — Alinea la barra flotante con el borde correcto usando las dimensiones de la ventana.
// Parámetros → app identifica la aplicación. win es la ventana. role distingue brillo y volumen.
// Llamadas posibles → primary_monitor, work_area, outer_size, set_position.
// Propaga los errores de Tauri al posicionar el control.
fn anchor_meter(app: &AppHandle, win: &tauri::WebviewWindow, role: &str) -> tauri::Result<()> {
    // Comprueba «if role == "volume" || role == "brightness"» para decidir la ejecución de este bloque.
    if role == "volume" || role == "brightness" {
        // Comprueba «if let Some(monitor) = app.primary_monitor()?» para decidir la ejecución de este bloque.
        if let Some(monitor) = app.primary_monitor()? {
            // Asigna a «let area» el resultado de «monitor.work_area()».
            let area = monitor.work_area();
            // Asigna a «let size» el resultado de «win.outer_size()?».
            let size = win.outer_size()?;
            // Asigna a «let dx» el resultado de «if role == "volume" {
            // area.size.width.saturating_sub(size.width) } else…».
            let dx = if role == "volume" { area.size.width.saturating_sub(size.width) } else { 0 };
            // Asigna a «let free» el resultado de «area.size.height.saturating_sub(size.height)».
            let free = area.size.height.saturating_sub(size.height);
            // Asigna a «let dy» el resultado de «(free / 2).min(free.saturating_sub((244. *
            // monitor.scale_factor()).roun…».
            let dy = (free / 2).min(free.saturating_sub((244. * monitor.scale_factor()).round() as u32));
            // Ejecuta «win.set_position» dentro de anchor_meter.
            win.set_position(tauri::PhysicalPosition::new(
                // Suma el origen del área de trabajo al desplazamiento calculado dentro de ella.
                area.position.x + dx as i32, area.position.y + dy as i32
            // Termina la llamada y propaga el error si no se pudo situar la ventana.
            ))?;
        // Cierra el bloque o la expresión de anchor_meter.
        }
    // Cierra el bloque o la expresión de anchor_meter.
    }
    // Ejecuta «Ok» dentro de anchor_meter.
    Ok(())
// Cierra el bloque o la expresión de anchor_meter.
}

// windows — Sincroniza las ventanas auxiliares solicitadas por el motor.
// Parámetros → app permite consultar ventanas. list identifica las que deben verse.
// Llamadas posibles → get_webview_window, anchor_meter, show, hide, build.
// Devuelve el resultado de sincronizar la visibilidad.
fn windows(app:&AppHandle, list:&[Value]) -> tauri::Result<()> {
    // Comprueba «for role in ["main","volume","brightness","keyboard","shortcuts","navig…» para decidir la
    // ejecución de este bloque.
    for role in ["main","volume","brightness","keyboard","shortcuts","navigation"] {
        // Asigna a «let visible» el resultado de «list.iter().any(|v|v.as_str()==Some(role))».
        let visible = list.iter().any(|v|v.as_str()==Some(role));
        // Comprueba «if let Some(win)=app.get_webview_window(role)» para decidir la ejecución de este bloque.
        if let Some(win)=app.get_webview_window(role) {
            // Comprueba «if visible && !win.is_visible()?» para decidir la ejecución de este bloque.
            if visible && !win.is_visible()? {
                // Ejecuta «anchor_meter» dentro de windows.
                anchor_meter(app, &win, role)?;
                // Ejecuta «win.show» dentro de windows.
                win.show()?;
                // Comprueba «if role=="main"» para decidir la ejecución de este bloque.
                if role=="main" {win.unminimize()?;win.set_focus()?;}
            // Sigue esta alternativa si no se tomó la rama anterior.
            } else if !visible && win.is_visible()? {win.hide()?;}
        // Sigue esta alternativa si no se tomó la rama anterior.
        } else if visible && role!="main" {
            // Asigna a «let Some(monitor)» el resultado de «app.primary_monitor()? else {continue}».
            let Some(monitor)=app.primary_monitor()? else {continue};
            // Asigna a «let scale» el resultado de «monitor.scale_factor()».
            let scale=monitor.scale_factor();
            // Asigna a «let sw» el resultado de «monitor.size().width as f64/scale».
            let sw=monitor.size().width as f64/scale;
            // Asigna a «let sh» el resultado de «monitor.size().height as f64/scale».
            let sh=monitor.size().height as f64/scale;
            // Asigna a «let area» el resultado de «monitor.work_area()».
            let area=monitor.work_area();
            // Asigna a «let (w,h)» el resultado de «match role {».
            let (w,h)=match role {
                // El tamaño inicial corresponde a la pestaña del teclado contraído.
                "keyboard"=>(224.,76.),
                // La guía ocupa el ancho útil y limita su altura para conservar espacio visible.
                "navigation"=>(area.size.width as f64/scale,(sh/6.+10.).clamp(108.,156.)),
                // El panel de atajos tiene un ancho máximo de 680 unidades lógicas.
                "shortcuts"=>(sw.min(680.),76.),
                // Las barras laterales reservan margen para la pestaña del teclado.
                _=>(116.,(area.size.height as f64/scale-244.).clamp(260.,510.))
            // Cierra el bloque o la expresión de windows.
            };
            // Asigna a «let x» el resultado de «match role {"navigation"=>area.position.x as
            // f64/scale,"brightness"=>0.…».
            let x=match role {"navigation"=>area.position.x as f64/scale,"brightness"=>0.,"volume"=>sw-w,_=>(sw-w)/2.};
            // Asigna a «let y» el resultado de «match role {».
            let y=match role {
                // Alinea el teclado con el borde inferior.
                "keyboard"=>sh-h,
                // Reservar el borde inferior para la pestaña del teclado.
                // Completa la expresión de windows con «"navigation"=>area.position.y as f64/scale+(area.si…».
                "navigation"=>area.position.y as f64/scale+(area.size.height as f64/scale-h-84.).max(0.),
                // Los atajos se sitúan cerca del borde superior.
                "shortcuts"=>12.,
                // Centra verticalmente las ventanas restantes.
                _=>(sh-h)/2.
            // Cierra el bloque o la expresión de windows.
            };
            // Asigna a «let win» el resultado de
            // «WebviewWindowBuilder::new(app,role,WebviewUrl::App("index.html".into()))».
            let win=WebviewWindowBuilder::new(app,role,WebviewUrl::App("index.html".into()))
                // Ejecuta «.title» dentro de windows.
                .title(format!("VC · {role}")).position(x,y).inner_size(w,h)
                // Ejecuta «.resizable» dentro de windows.
                .resizable(false).decorations(false).shadow(false).always_on_top(true)
                // Ejecuta «.transparent» dentro de windows.
                .transparent(role!="shortcuts").skip_taskbar(true).focused(false).focusable(false)
                // Ejecuta «.initialization_script» dentro de windows.
                .initialization_script(format!("window.VC_ROLE='{role}';")).build()?;
            // Ejecuta «anchor_meter» dentro de windows.
            anchor_meter(app, &win, role)?;
            // Comprueba «if role=="navigation"» para decidir la ejecución de este bloque.
            if role=="navigation" {win.set_ignore_cursor_events(true)?;}
        // Cierra el bloque o la expresión de windows.
        }
    // Cierra el bloque o la expresión de windows.
    }
    // Ejecuta «Ok» dentro de windows.
    Ok(())
// Cierra el bloque o la expresión de windows.
}

// main — Inicia Tauri y enlaza sus ventanas con el proceso de Python.
// Sin parámetros explícitos.
// Llamadas posibles → setup, on_window_event, run.
// La función principal termina sin un valor de retorno explícito.
fn main() {
    // Crea el constructor donde se registran las órdenes y los eventos de las ventanas.
    tauri::Builder::default()
        // Ejecuta «.invoke_handler» dentro de main.
        .invoke_handler(tauri::generate_handler![post])
        // Ejecuta «.setup» dentro de main.
        .setup(|app|{
            // Asigna a «let path» el resultado de «std::env::current_exe()?.with_file_name("VCMotor.exe")».
            let path=std::env::current_exe()?.with_file_name("VCMotor.exe");
            // Asigna a «let mut cmd» el resultado de «Command::new(path)».
            let mut cmd=Command::new(path);
            // Esta opción de creación del proceso solo tiene sentido en Windows.
            #[cfg(windows)] {
                // Hace disponible en el archivo «std::os::windows::process::CommandExt».
                use std::os::windows::process::CommandExt;
                // Ejecuta «cmd.creation_flags» dentro de main.
                cmd.creation_flags(0x08000000);
            // Cierra el bloque o la expresión de main.
            }
            // Asigna a «let mut child» el resultado de
            // «cmd.env("PYTHONIOENCODING","utf-8").stdin(Stdio::piped())».
            let mut child=cmd.env("PYTHONIOENCODING","utf-8").stdin(Stdio::piped())
                // Ejecuta «.stdout» dentro de main.
                .stdout(Stdio::piped()).stderr(Stdio::null()).spawn()?;
            // Asigna a «let reader» el resultado de «BufReader::new(child.stdout.take().unwrap())».
            let reader=BufReader::new(child.stdout.take().unwrap());
            // Ejecuta «app.manage» dentro de main.
            app.manage(Engine(Mutex::new(child.stdin.take().unwrap())));
            // Asigna a «let handle» el resultado de «app.handle().clone()».
            let handle=app.handle().clone();
            // La lectura de la salida del motor puede bloquearse mientras espera datos. Un hilo aparte
            // mantiene libre la interfaz.
            std::thread::spawn(move ||{
                // Comprueba «for line in reader.lines().map_while(Result::ok)» para decidir la ejecución de
                // este bloque.
                for line in reader.lines().map_while(Result::ok) {
                    // Asigna a «let Ok((role,data))» el resultado de
                    // «serde_json::from_str::<(String,Value)>(&line) else {continue}».
                    let Ok((role,data))=serde_json::from_str::<(String,Value)>(&line) else {continue};
                    // Comprueba «if role=="windows"» para decidir la ejecución de este bloque.
                    if role=="windows" {
                        // Comprueba «if let Some(list)=data.as_array()» para decidir la ejecución de este
                        // bloque.
                        if let Some(list)=data.as_array() {
                            // Comprueba «if windows(&handle,list).is_err()» para decidir la ejecución de este
                            // bloque.
                            if windows(&handle,list).is_err() {
                                // Comprueba «if let Some(win)=handle.get_webview_window("main")» para decidir
                                // la ejecución de este bloque.
                                if let Some(win)=handle.get_webview_window("main"){let _=win.show();}
                            // Cierra el bloque o la expresión de main.
                            }
                        // Cierra el bloque o la expresión de main.
                        }
                    // Sigue esta alternativa si no se tomó la rama anterior.
                    } else if role=="keyboard_bounds" {
                        // Comprueba «if let (Some(win),Ok([x,y,w,h]))=(handle.get_webview_window("keyboard"),»
                        // para decidir la ejecución de este bloque.
                        if let (Some(win),Ok([x,y,w,h]))=(handle.get_webview_window("keyboard"),
                            // Exige cuatro enteros para la posición y las dimensiones antes de modificar la
                            // ventana.
                            serde_json::from_value::<[i32;4]>(data)) {
                            // Asigna a «let _» el resultado de «win.set_size(tauri::PhysicalSize::new(w as
                            // u32,h as u32))».
                            let _=win.set_size(tauri::PhysicalSize::new(w as u32,h as u32));
                            // Asigna a «let _» el resultado de
                            // «win.set_position(tauri::PhysicalPosition::new(x,y))».
                            let _=win.set_position(tauri::PhysicalPosition::new(x,y));
                        // Cierra el bloque o la expresión de main.
                        }
                    // Sigue esta alternativa si no se tomó la rama anterior.
                    } else if let Some(win)=handle.get_webview_window(&role) {
                        // Asigna a «let _» el resultado de «win.eval(format!("window.receive?.({data})"))».
                        let _=win.eval(format!("window.receive?.({data})"));
                    // Cierra el bloque o la expresión de main.
                    }
                // Cierra el bloque o la expresión de main.
                }
                // Asigna a «let _» el resultado de «child.wait()».
                let _=child.wait();
                // Ejecuta «handle.exit» dentro de main.
                handle.exit(0);
            // Cierra el bloque o la expresión de main.
            });
            // Ejecuta «Ok» dentro de main.
            Ok(())
        // Cierra el bloque o la expresión de main.
        })
        // Ejecuta «.on_window_event» dentro de main.
        .on_window_event(|win,event|{
            // Comprueba «if let tauri::WindowEvent::CloseRequested» para decidir la ejecución de este bloque.
            if let tauri::WindowEvent::CloseRequested{api,..}=event {
                // Comprueba «if win.label()=="main"» para decidir la ejecución de este bloque.
                if win.label()=="main" {
                    // Comprueba «if let Ok(mut stream)=win.state::<Engine>().0.lock()» para decidir la
                    // ejecución de este bloque.
                    if let Ok(mut stream)=win.state::<Engine>().0.lock() {
                        // Asigna a «let _» el resultado de «writeln!(stream,"{{\"op\":\"exit\"}}")».
                        let _=writeln!(stream,"{{\"op\":\"exit\"}}");
                        // Asigna a «let _» el resultado de «stream.flush()».
                        let _=stream.flush();
                    // Cierra el bloque o la expresión de main.
                    }
                    // Ejecuta «win.app_handle» dentro de main.
                    win.app_handle().exit(0);
                // Sigue esta alternativa si no se tomó la rama anterior.
                } else {
                    // Ejecuta «api.prevent_close» dentro de main.
                    api.prevent_close();
                    // Comprueba «if let Some(main)=win.get_webview_window("main")» para decidir la ejecución
                    // de este bloque.
                    if let Some(main)=win.get_webview_window("main"){let _=main.show();}
                    // Comprueba «if let Ok(mut stream)=win.state::<Engine>().0.lock()» para decidir la
                    // ejecución de este bloque.
                    if let Ok(mut stream)=win.state::<Engine>().0.lock() {
                        // Asigna a «let _» el resultado de «writeln!(stream,"{{\"op\":\"hide\"}}")».
                        let _=writeln!(stream,"{{\"op\":\"hide\"}}");
                    // Cierra el bloque o la expresión de main.
                    }
                // Cierra el bloque o la expresión de main.
                }
            // Cierra el bloque o la expresión de main.
            }
        // Cierra el bloque o la expresión de main.
        })
        // Ejecuta «.run» dentro de main.
        .run(tauri::generate_context!()).expect("No se pudo iniciar Visual Control");
// Cierra el bloque o la expresión de main.
}
