// Asocia la clase al espacio de nombres de la aplicación.
package co.visualcontrol.mobile;

// Hace disponible en el archivo «android.app.*».
import android.app.*;
// Hace disponible en el archivo «android.bluetooth.*».
import android.bluetooth.*;
// Hace disponible en el archivo «android.content.pm.PackageManager».
import android.content.pm.PackageManager;
// Hace disponible en el archivo «android.graphics.*».
import android.graphics.*;
// Hace disponible en el archivo «android.hardware.Camera».
import android.hardware.Camera;
// Hace disponible en el archivo «android.os.*».
import android.os.*;
// Hace disponible en el archivo «android.view.*».
import android.view.*;
// Hace disponible en el archivo «android.widget.*».
import android.widget.*;
// Hace disponible en el archivo «java.io.*».
import java.io.*;
// Hace disponible en el archivo «java.util.*».
import java.util.*;
// Hace disponible en el archivo «java.util.concurrent.*».
import java.util.concurrent.*;
// Hace disponible en el archivo «org.json.*».
import org.json.*;

// Anotación del compilador para la declaración siguiente.
@SuppressWarnings("deprecation")
// Main — Coordina las pantallas de Android, los permisos y el ciclo de vida de la cámara.
public class Main extends Activity {
    // Inicializa LILAC con «-6517778». Inicializa DARK con «-12500654». Inicializa MENU con «-9934723».
    // Inicializa GOLD con «-139977». Inicializa SHADOW con «-7201001».
    private static final int LILAC=0xff9c8bee, DARK=0xff414152, MENU=0xff68687d, GOLD=0xfffddd37, SHADOW=0xff921f17;
    // Inicializa worker con «Executors.newSingleThreadExecutor()». Llama a
    // Executors.newSingleThreadExecutor().
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    // Inicializa ui con «new Handler(Looper.getMainLooper())». Crea una instancia de
    // Handler(Looper.getMainLooper()). Llama a Looper.getMainLooper().
    private final Handler ui=new Handler(Looper.getMainLooper());
    // Inicializa updates con «new Updates(this)». Crea una instancia de Updates(this).
    private final Updates updates = new Updates(this);
    // Reserva en la clase el campo «active» que conservará estado entre llamadas.
    private Link active;
    // Reserva en la clase el campo «camera» que conservará estado entre llamadas.
    private Camera camera;
    // Reserva en la clase el campo «ip» que conservará estado entre llamadas.
    private EditText ip;
    // Reserva en la clase el campo «devices» que conservará estado entre llamadas.
    private LinearLayout devices;
    // Reserva en la clase el campo «search» que conservará estado entre llamadas.
    private Future<?> search;
    // Reserva en la clase el campo «generation» que conservará estado entre llamadas.
    private int generation;
    // Reserva en la clase el campo «host» que conservará estado entre llamadas.
    private String host;
    // Reserva en la clase el campo «expiry» que conservará estado entre llamadas.
    private Runnable expiry;
    // Reserva en la clase el campo «windowBadge» que conservará estado entre llamadas.
    private TextView modeBadge, windowBadge;
    // Reserva en la clase el campo «state» que conservará estado entre llamadas.
    private TextView note, state;
    // Reserva en la clase el campo «hud» que conservará estado entre llamadas.
    private Hud hud;
    // Reserva en la clase el campo «viewport» que conservará estado entre llamadas.
    private FrameLayout viewport;
    // Reserva en la clase el campo «bluetooth» que conservará estado entre llamadas.
    private boolean bluetooth;
    // Reserva en la clase el campo «width,height,rotation» que conservará estado entre llamadas.
    private int width,height,rotation;

    // dp — Convierte unidades de diseño a píxeles según la densidad de la pantalla.
    // Parámetros → int x indica medida en unidades de densidad.
    // Llamadas posibles → Math.round, getResources().getDisplayMetrics, getResources.
    // Retorna int → Math.round(x * getResources().getDisplayMetrics().density).
    // Devuelve «Math.round(x * getResources().getDisplayMetrics().density)». Llama a Math.round(x *
    // getResources().getDisplayMetrics().density). Llama a getResources().getDisplayMetrics(). Llama a
    // getResources().
    int dp(int x){ return Math.round(x*getResources().getDisplayMetrics().density); }
    // label — Crea el texto con el color y tamaño indicados.
    // Parámetros → String text indica texto de la vista. int size indica tamaño del texto. int color indica
    // color Android.
    // Llamadas posibles → TextView, v.setText, v.setTextSize, v.setTextColor, v.setPadding, dp.
    // Retorna TextView → v.
    TextView label(String text,int size,int color){
        // Inicializa v con «new TextView(this)». Crea una instancia de TextView(this).
        TextView v=new TextView(this);
        // Llama a v.setText(text) y cambia el texto visible. Llama a v.setTextSize(size) y cambia el tamaño
        // del texto. Llama a v.setTextColor(color) y aplica el color del texto.
        v.setText(text); v.setTextSize(size); v.setTextColor(color);
        // Llama a v.setPadding(dp(8),dp(6),dp(8),dp(6)) y ajusta el espacio interior. Llama a dp(8). Llama a
        // dp(6).
        v.setPadding(dp(8),dp(6),dp(8),dp(6));
        // Devuelve «v».
        return v;
    // Cierra el bloque o la expresión de label.
    }
    // tile — Prepara un fondo con color y esquinas redondeadas.
    // Parámetros → int color indica color Android. int radius indica radio de las esquinas.
    // Llamadas posibles → android.graphics.drawable.GradientDrawable, shape.setCornerRadius, dp,
    // shape.setColor.
    // Retorna android.graphics.drawable.GradientDrawable → shape.
    android.graphics.drawable.GradientDrawable tile(int color,int radius){
        // Inicializa shape con «new android.graphics.drawable.GradientDrawable()». Crea una instancia de
        // android.graphics.drawable.GradientDrawable().
        android.graphics.drawable.GradientDrawable shape=new android.graphics.drawable.GradientDrawable();
        // Llama a shape.setCornerRadius(dp(radius)). Llama a dp(radius). Llama a shape.setColor(color).
        shape.setCornerRadius(dp(radius));shape.setColor(color);
        // Devuelve «shape».
        return shape;
    // Cierra el bloque o la expresión de tile.
    }
    // button — Conecta el botón con la acción que debe ejecutar al tocarlo.
    // Parámetros → String text indica texto de la vista. View.OnClickListener listener indica función para la
    // pulsación.
    // Llamadas posibles → Button, b.setAllCaps, b.setText, b.setTextSize, b.setTypeface, b.setTextColor,
    // b.setMinHeight, dp, b.setPadding, b.setBackground, android.graphics.drawable.RippleDrawable,
    // android.content.res.ColorStateList.valueOf, tile, b.setOutlineSpotShadowColor, b.setOnClickListener.
    // Retorna Button → b.
    Button button(String text,View.OnClickListener listener){
        // Inicializa b con «new Button(this)». Crea una instancia de Button(this).
        Button b=new Button(this);
        // Llama a b.setAllCaps(false). Llama a b.setText(text) y cambia el texto visible. Llama a
        // b.setTextSize(16) y cambia el tamaño del texto.
        b.setAllCaps(false); b.setText(text); b.setTextSize(16);
        // Llama a b.setTypeface(Typeface.DEFAULT_BOLD). Llama a b.setTextColor(GOLD) y aplica el color del
        // texto.
        b.setTypeface(Typeface.DEFAULT_BOLD); b.setTextColor(GOLD);
        // Llama a b.setMinHeight(dp(52)). Llama a dp(52). Llama a b.setPadding(dp(15),dp(8),dp(15),dp(8)) y
        // ajusta el espacio interior. Llama a dp(15). Llama a dp(8).
        b.setMinHeight(dp(52)); b.setPadding(dp(15),dp(8),dp(15),dp(8));
        // Llama a b.setBackground(new
        // android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.val…) y aplica el fondo
        // del componente. Crea una instancia de
        // android.graphics.drawable.RippleDrawable(android.content.res.ColorStateList.valueOf(1084001262),tile(MENU,
        // 15),null).
        b.setBackground(new android.graphics.drawable.RippleDrawable(
            // Llama a android.content.res.ColorStateList.valueOf(1084001262). Llama a tile(MENU,15).
            android.content.res.ColorStateList.valueOf(0x409c8bee),tile(MENU,15),null));
        // Evalúa «(Build.VERSION.SDK_INT >= 28)» para decidir si entra en la rama. Llama a
        // b.setOutlineSpotShadowColor(SHADOW).
        if(Build.VERSION.SDK_INT>=28)b.setOutlineSpotShadowColor(SHADOW);
        // Llama a b.setOnClickListener(listener) y vincula la acción al toque del usuario.
        b.setOnClickListener(listener);
        // Devuelve «b».
        return b;
    // Cierra el bloque o la expresión de button.
    }
    // column — Agrupa controles en una disposición vertical.
    // Sin parámetros explícitos.
    // Llamadas posibles → LinearLayout, box.setOrientation.
    // Retorna LinearLayout → box.
    LinearLayout column(){
        // Inicializa box con «new LinearLayout(this)». Crea una instancia de LinearLayout(this).
        LinearLayout box=new LinearLayout(this);
        // Llama a box.setOrientation(LinearLayout.VERTICAL).
        box.setOrientation(LinearLayout.VERTICAL);
        // Devuelve «box».
        return box;
    // Cierra el bloque o la expresión de column.
    }
    // add — Incorpora la vista al contenedor con sus parámetros de presentación.
    // Parámetros → LinearLayout box indica contenedor vertical. View view indica componente de la pantalla.
    // Llamadas posibles → LinearLayout.LayoutParams, dp, box.addView.
    // Finaliza sin devolver un valor (void).
    void add(LinearLayout box,View view){
        // Inicializa lp con «new LinearLayout.LayoutParams(-1, -2)». Crea una instancia de
        // LinearLayout.LayoutParams(-1,-2).
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);
        // Actualiza lp.topMargin con «dp(10)». Llama a dp(10). Llama a box.addView(view,lp) y incorpora una
        // vista hija al contenedor.
        lp.topMargin=dp(10);box.addView(view,lp);
    // Cierra el bloque o la expresión de add.
    }
    // field — Prepara un campo de entrada con texto de ayuda.
    // Parámetros → String hint indica ayuda del campo vacío.
    // Llamadas posibles → EditText, v.setHint, v.setSingleLine, v.setTextColor, v.setHintTextColor,
    // v.setSaveEnabled, v.setPadding, dp, v.setBackground, tile, v.setInputType, v.setImeOptions.
    // Retorna EditText → v.
    EditText field(String hint){
        // Inicializa v con «new EditText(this)». Crea una instancia de EditText(this).
        EditText v=new EditText(this);
        // Llama a v.setHint(hint). Llama a v.setSingleLine(true). Llama a v.setTextColor(Color.WHITE) y aplica
        // el color del texto.
        v.setHint(hint);v.setSingleLine(true);v.setTextColor(Color.WHITE);
        // Llama a v.setHintTextColor(-2041092). Llama a v.setSaveEnabled(false).
        v.setHintTextColor(0xffe0dafc);v.setSaveEnabled(false);
        // Llama a v.setPadding(dp(14),dp(12),dp(14),dp(12)) y ajusta el espacio interior. Llama a dp(14).
        // Llama a dp(12). Llama a v.setBackground(tile(-13619137, 14)) y aplica el fondo del componente. Llama
        // a tile(-13619137,14).
        v.setPadding(dp(14),dp(12),dp(14),dp(12));v.setBackground(tile(0xff30303f,14));
        // Llama a v.setInputType(android.text.InputType.TYPE_CLASS_NUMBER).
        v.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        // Llama a v.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE).
        v.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE);
        // Devuelve «v».
        return v;
    // Cierra el bloque o la expresión de field.
    }
    // screen — Sustituye la vista activa de la actividad.
    // Parámetros → View root indica vista que pasa al primer plano.
    // Llamadas posibles → root.setOnApplyWindowInsetsListener, insets.getInsets, WindowInsets.Type.systemBars,
    // WindowInsets.Type.displayCutout, WindowInsets.Type.ime, v.setPadding, setContentView.
    // Finaliza sin devolver un valor (void).
    void screen(View root){
        // Evalúa «(Build.VERSION.SDK_INT >= 35)» para decidir si entra en la rama.
        if(Build.VERSION.SDK_INT>=35){
            // Llama a root.setOnApplyWindowInsetsListener((v,insets)->{ android.graphics.Insets bars =
            // insets.getInsets(WindowInsets.Type.sys…).
            root.setOnApplyWindowInsetsListener((v,insets)->{
                // Inicializa bars con «insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Ty…».
                // Llama a insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout()
                // | WindowInsets.T…). Llama a WindowInsets.Type.systemBars().
                android.graphics.Insets bars=insets.getInsets(WindowInsets.Type.systemBars() |
                    // Llama a WindowInsets.Type.displayCutout(). Llama a WindowInsets.Type.ime().
                    WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                // Llama a v.setPadding(bars.left,bars.top,bars.right,bars.bottom) y ajusta el espacio
                // interior.
                v.setPadding(bars.left,bars.top,bars.right,bars.bottom);
                // Devuelve «insets».
                return insets;
            // Cierra el bloque o la expresión de screen.
            });
        // Cierra el bloque o la expresión de screen.
        }
        // Llama a setContentView(root) y cambia el contenido de la actividad.
        setContentView(root);
    // Cierra el bloque o la expresión de screen.
    }
    // panel — Prepara la cabecera y el cuerpo para el paso actual de conexión.
    // Parámetros → String title indica título del panel. String message indica mensaje al usuario.
    // Llamadas posibles → LinearLayout, root.setBackground, android.graphics.drawable.GradientDrawable,
    // column, brand.setGravity, ImageView, logo.setImageResource, brand.addView, LinearLayout.LayoutParams,
    // dp, label, name.setTypeface, name.setGravity, root.addView, ScrollView, scroll.setBackground, tile,
    // box.setPadding, header.setTypeface, box.addView, scroll.addView, lp.setMargins, screen.
    // Retorna LinearLayout → box.
    LinearLayout panel(String title,String message){
        // Inicializa root con «new LinearLayout(this)». Crea una instancia de LinearLayout(this).
        LinearLayout root=new LinearLayout(this);
        // Llama a root.setBackground(new
        // android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDr…) y aplica el fondo
        // del componente. Crea una instancia de
        // android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new
        // int[]{LILAC, DARK}).
        root.setBackground(new android.graphics.drawable.GradientDrawable(
            // Continúa la declaración o llamada de panel en la línea anterior.
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{LILAC,DARK}));
        // Inicializa brand con «column()». Llama a column(). Llama a brand.setGravity(Gravity.CENTER).
        LinearLayout brand=column();brand.setGravity(Gravity.CENTER);
        // Inicializa logo con «new ImageView(this)». Crea una instancia de ImageView(this).
        ImageView logo=new ImageView(this);
        // Llama a logo.setImageResource(R.drawable.brand).
        logo.setImageResource(R.drawable.brand);
        // Llama a brand.addView(logo,new LinearLayout.LayoutParams(dp(103), dp(103))) y incorpora una vista
        // hija al contenedor. Crea una instancia de LinearLayout.LayoutParams(dp(103),dp(103)). Llama a
        // dp(103).
        brand.addView(logo,new LinearLayout.LayoutParams(dp(103),dp(103)));
        // Inicializa name con «label("Visual Control", 21, Color.WHITE)». Llama a label("Visual
        // Control",21,Color.WHITE).
        TextView name=label("Visual Control",21,Color.WHITE);
        // Llama a name.setTypeface(Typeface.DEFAULT_BOLD). Llama a name.setGravity(Gravity.CENTER).
        name.setTypeface(Typeface.DEFAULT_BOLD);name.setGravity(Gravity.CENTER);
        // Llama a brand.addView(name) y incorpora una vista hija al contenedor.
        brand.addView(name);
        // Llama a root.addView(brand,new LinearLayout.LayoutParams(0, -1, 1)) y incorpora una vista hija al
        // contenedor. Crea una instancia de LinearLayout.LayoutParams(0,-1,1).
        root.addView(brand,new LinearLayout.LayoutParams(0,-1,1));
        // Inicializa scroll con «new ScrollView(this)». Crea una instancia de ScrollView(this). Llama a
        // scroll.setBackground(tile(DARK, 24)) y aplica el fondo del componente. Llama a tile(DARK,24).
        ScrollView scroll=new ScrollView(this);scroll.setBackground(tile(DARK,24));
        // Inicializa box con «column()». Llama a column(). Llama a box.setPadding(dp(20),dp(12),dp(20),dp(20))
        // y ajusta el espacio interior. Llama a dp(20). Llama a dp(12).
        LinearLayout box=column();box.setPadding(dp(20),dp(12),dp(20),dp(20));
        // Inicializa header con «label(title, 23, Color.WHITE)». Llama a label(title,23,Color.WHITE). Llama a
        // header.setTypeface(Typeface.DEFAULT_BOLD).
        TextView header=label(title,23,Color.WHITE);header.setTypeface(Typeface.DEFAULT_BOLD);
        // Llama a box.addView(header) y incorpora una vista hija al contenedor.
        box.addView(header);
        // Actualiza note con «label(message, 16, -1119489)». Llama a label(message,16,-1119489). Llama a
        // box.addView(note) y incorpora una vista hija al contenedor.
        note=label(message,16,0xffeeeaff);box.addView(note);
        // Llama a scroll.addView(box) y incorpora una vista hija al contenedor.
        scroll.addView(box);
        // Inicializa lp con «new LinearLayout.LayoutParams(0, -1, 2)». Crea una instancia de
        // LinearLayout.LayoutParams(0,-1,2).
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-1,2);
        // Llama a lp.setMargins(0,dp(12),dp(14),dp(12)). Llama a dp(12). Llama a dp(14). Llama a
        // root.addView(scroll,lp) y incorpora una vista hija al contenedor.
        lp.setMargins(0,dp(12),dp(14),dp(12));root.addView(scroll,lp);
        // Llama a screen(root). Devuelve «box».
        screen(root);return box;
    // Cierra el bloque o la expresión de panel.
    }
    // onCreate — Construye la primera vista y pone en marcha la actividad.
    // Parámetros → Bundle b indica estado previo de Android.
    // Llamadas posibles → super.onCreate, getWindow().addFlags, getWindow, home, updates.checkOnLaunch.
    // Finaliza sin devolver un valor (void).
    protected void onCreate(Bundle b){
        // Llama a super.onCreate(b).
        super.onCreate(b);
        // Llama a getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE). Llama a getWindow().
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        // Llama a home("En el PC, abre Celular y pulsa Recibir por Wi-Fi.").
        home("En el PC, abre Celular y pulsa Recibir por Wi-Fi.");
        // Evalúa «(b == null)» para decidir si entra en la rama. Llama a updates.checkOnLaunch().
        if (b == null) updates.checkOnLaunch();
    // Cierra el bloque o la expresión de onCreate.
    }
    // cancelSearch — Invalida las respuestas pendientes de una búsqueda anterior.
    // Sin parámetros explícitos.
    // Llamadas posibles → search.cancel.
    // Finaliza sin devolver un valor (void).
    void cancelSearch(){
        // Continúa la declaración o llamada de cancelSearch en la línea anterior.
        generation++;
        // Evalúa «(search != null)» para decidir si entra en la rama. Llama a search.cancel(true).
        if(search!=null)search.cancel(true);
    // Cierra el bloque o la expresión de cancelSearch.
    }
    // home — Construye el inicio del teléfono con equipos disponibles y opciones de conexión.
    // Parámetros → String message indica mensaje al usuario.
    // Llamadas posibles → cancelSearch, getWindow().clearFlags, getWindow, panel, column, box.addView, label,
    // add, button, home, manual, choose, updates.attach, scan.
    // Finaliza sin devolver un valor (void).
    void home(String message){
        // Llama a cancelSearch().
        cancelSearch();
        // Llama a getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON). Llama a getWindow().
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        // Inicializa box con «panel("Elige tu PC", message)». Llama a panel("Elige tu PC",message).
        LinearLayout box=panel("Elige tu PC",message);
        // Actualiza devices con «column()». Llama a column(). Llama a box.addView(devices) y incorpora una
        // vista hija al contenedor.
        devices=column();box.addView(devices);
        // Inicializa summary con «label("Buscando equipos/u2026", 15, GOLD)». Llama a label("Buscando
        // equipos/u2026",15,GOLD). Llama a box.addView(summary) y incorpora una vista hija al contenedor.
        TextView summary=label("Buscando equipos…",15,GOLD);box.addView(summary);
        // Llama a add(box,button("Buscar de nuevo", (v)->home("Conecta ambos equipos a la misma red Wi-Fi…).
        // Llama a button("Buscar de nuevo",(v)->home("Conecta ambos equipos a la misma red Wi-Fi.")). Llama a
        // home("Conecta ambos equipos a la misma red Wi-Fi.").
        add(box,button("Buscar de nuevo",v->home("Conecta ambos equipos a la misma red Wi-Fi.")));
        // Llama a add(box,button("IP manual", (v)->manual())). Llama a button("IP manual",(v)->manual()).
        // Llama a manual().
        add(box,button("IP manual",v->manual()));
        // Llama a add(box,button("Bluetooth", (v)->choose(true))). Llama a
        // button("Bluetooth",(v)->choose(true)). Llama a choose(true).
        add(box,button("Bluetooth",v->choose(true)));
        // Inicializa update con «button("Buscar actualizaciones", (v)->{ })». Llama a button("Buscar
        // actualizaciones",(v)->{ }).
        Button update = button("Buscar actualizaciones", v -> {});
        // Llama a add(box,update).
        add(box, update);
        // Llama a updates.attach(update).
        updates.attach(update);
        // Llama a scan(generation,summary).
        scan(generation,summary);
    // Cierra el bloque o la expresión de home.
    }
    // scan — Busca equipos y descarta resultados si el usuario ya abandonó esta pantalla.
    // Parámetros → int ticket indica identificador de la búsqueda actual. TextView summary indica vista de
    // estado de la búsqueda.
    // Llamadas posibles → isFinishing, isDestroyed, worker.submit, Discovery.scan, ui.post, add, button,
    // choose, summary.setText, devices.getChildCount, ui.postDelayed, summary.isShown, scan.
    // Finaliza sin devolver un valor (void).
    void scan(int ticket, TextView summary){
        // Evalúa «(ticket != generation || isFinishing() || isDestroyed())» para decidir si entra en la rama.
        // Llama a isFinishing(). Llama a isDestroyed(). Sale de la función.
        if(ticket!=generation || isFinishing() || isDestroyed())return;
        // Actualiza search con «worker.submit(()->{ try { Discovery.scan((name,address)->ui.post(…». Llama a
        // worker.submit(()->{ try { Discovery.scan((name,address)->ui.post(()->{ if (ticket != generation) …).
        search=worker.submit(()->{
            // Delimita operaciones con tratamiento local de errores.
            try {
                // Llama a Discovery.scan((name,address)->ui.post(()->{ if (ticket != generation) return;
                // add(devices, button…). Llama a ui.post(()->{ if (ticket != generation) return; add(devices,
                // button(name + " /u00b7 Conecta…) y envía el trabajo a la cola de la interfaz.
                Discovery.scan((name,address)->ui.post(()->{
                    // Evalúa «(ticket != generation)» para decidir si entra en la rama. Sale de la función.
                    if(ticket!=generation)return;
                    // Llama a add(devices,button(name + " /u00b7 Conectar", (v)->{ host = address;
                    // choose(false); })). Llama a button(name + " /u00b7 Conectar",(v)->{ host = address;
                    // choose(false); }). Actualiza host con «address». Llama a choose(false).
                    add(devices,button(name+"   ·   Conectar",v->{host=address;choose(false);}));
                    // Llama a summary.setText("Equipo disponible por Wi-Fi") y cambia el texto visible.
                    summary.setText("Equipo disponible por Wi-Fi");
                // Continúa la declaración o llamada de scan en la línea anterior.
                }));
            // Procesa el error de la operación protegida.
            }catch(IOException | SecurityException ignored){}
            // Llama a ui.post(()->{ if (ticket != generation || devices.getChildCount() != 0) return;
            // summary.set…) y envía el trabajo a la cola de la interfaz.
            ui.post(()->{
                // Evalúa «(ticket != generation || devices.getChildCount() != 0)» para decidir si entra en la
                // rama. Llama a devices.getChildCount(). Sale de la función.
                if(ticket!=generation || devices.getChildCount()!=0)return;
                // Llama a summary.setText("Sin equipos. Revisa la red, la VPN o usa IP manual.") y cambia el
                // texto visible.
                summary.setText("Sin equipos. Revisa la red, la VPN o usa IP manual.");
                // Llama a ui.postDelayed(()->{ if (summary.isShown()) scan(ticket, summary); },2500) y
                // programa una acción después de la demora indicada. Evalúa «(summary.isShown())» para decidir
                // si entra en la rama. Llama a summary.isShown(). Llama a scan(ticket,summary).
                ui.postDelayed(()->{if(summary.isShown())scan(ticket,summary);},2500);
            // Cierra el bloque o la expresión de scan.
            });
        // Cierra el bloque o la expresión de scan.
        });
    // Cierra el bloque o la expresión de scan.
    }
    // manual — Muestra el formulario para conectarse mediante una dirección introducida a mano.
    // Sin parámetros explícitos.
    // Llamadas posibles → cancelSearch, panel, field, ip.setKeyListener,
    // android.text.method.DigitsKeyListener.getInstance, ip.setText, getPreferences(0).getString,
    // getPreferences, add, button, ip.getText().toString().trim, ip.getText().toString, ip.getText,
    // android.util.Patterns.IP_ADDRESS.matcher(host).match…, android.util.Patterns.IP_ADDRESS.matcher,
    // note.setText, choose, home.
    // Finaliza sin devolver un valor (void).
    void manual(){
        // Llama a cancelSearch().
        cancelSearch();
        // Inicializa box con «panel("IP manual", "Escribe la direcci/u00f3n Wi-Fi del panel Cel…». Llama a
        // panel("IP manual","Escribe la direcci/u00f3n Wi-Fi del panel Celular.").
        LinearLayout box=panel("IP manual","Escribe la dirección Wi-Fi del panel Celular.");
        // Actualiza ip con «field("192.168.1.10")». Llama a field("192.168.1.10"). Llama a
        // ip.setKeyListener(android.text.method.DigitsKeyListener.getInstance("0123456789.")). Llama a
        // android.text.method.DigitsKeyListener.getInstance("0123456789.") y obtiene una implementación del
        // algoritmo solicitado.
        ip=field("192.168.1.10");ip.setKeyListener(android.text.method.DigitsKeyListener.getInstance("0123456789."));
        // Llama a ip.setText(getPreferences(0).getString("ip", "")) y cambia el texto visible. Llama a
        // getPreferences(0).getString("ip","") y recupera un campo de texto. Llama a getPreferences(0). Llama
        // a add(box,ip).
        ip.setText(getPreferences(0).getString("ip",""));add(box,ip);
        // Llama a add(box,button("Conectar", (v)->{ host = ip.getText().toString().trim(); if (!android.u…).
        // Llama a button("Conectar",(v)->{ host = ip.getText().toString().trim(); if
        // (!android.util.Patterns…).
        add(box,button("Conectar",v->{
            // Actualiza host con «ip.getText().toString().trim()». Llama a ip.getText().toString().trim().
            // Llama a ip.getText().toString(). Llama a ip.getText().
            host=ip.getText().toString().trim();
            // Evalúa «(!android.util.Patterns.IP_ADDRESS.matcher(host).matches())» para decidir si entra en la
            // rama. Llama a android.util.Patterns.IP_ADDRESS.matcher(host).matches(). Llama a
            // android.util.Patterns.IP_ADDRESS.matcher(host).
            if(!android.util.Patterns.IP_ADDRESS.matcher(host).matches()){
                // Llama a note.setText("Revisa la direcci/u00f3n IP del PC.") y cambia el texto visible. Sale
                // de la función.
                note.setText("Revisa la dirección IP del PC.");return;
            // Cierra el bloque o la expresión de manual.
            }
            // Llama a choose(false).
            choose(false);
        // Continúa la declaración o llamada de manual en la línea anterior.
        }));
        // Llama a add(box,button("Volver", (v)->home("Elige el equipo que quieres conectar."))). Llama a
        // button("Volver",(v)->home("Elige el equipo que quieres conectar.")). Llama a home("Elige el equipo
        // que quieres conectar.").
        add(box,button("Volver",v->home("Elige el equipo que quieres conectar.")));
    // Cierra el bloque o la expresión de manual.
    }
    // choose — Decide el transporte y solicita los permisos que falten.
    // Parámetros → boolean bt indica indica si se usará Bluetooth.
    // Llamadas posibles → ArrayList<>, permissions.add, permissions.removeIf, checkSelfPermission,
    // permissions.isEmpty, requestPermissions, permissions.toArray, connect,
    // BluetoothAdapter.getDefaultAdapter, adapter.isEnabled, note.setText, adapter.getBondedDevices,
    // paired.isEmpty, paired.size, paired.get(i).getName, paired.get, paired.get(i).getAddress, new
    // AlertDialog.Builder(this).setTitle, AlertDialog.Builder.
    // Finaliza sin devolver un valor (void).
    void choose(boolean bt){
        // Actualiza bluetooth con «bt».
        bluetooth=bt;
        // Inicializa permissions con «new ArrayList<>()». Crea una instancia de ArrayList<>().
        ArrayList<String> permissions=new ArrayList<>();
        // Llama a permissions.add("android.permission.CAMERA").
        permissions.add("android.permission.CAMERA");
        // Evalúa «(bt && Build.VERSION.SDK_INT >= 31)» para decidir si entra en la rama. Llama a
        // permissions.add("android.permission.BLUETOOTH_CONNECT").
        if(bt&&Build.VERSION.SDK_INT>=31) permissions.add("android.permission.BLUETOOTH_CONNECT");
        // Llama a permissions.removeIf((p)->checkSelfPermission(p) == PackageManager.PERMISSION_GRANTED).
        // Llama a checkSelfPermission(p).
        permissions.removeIf(p->checkSelfPermission(p)==PackageManager.PERMISSION_GRANTED);
        // Evalúa «(!permissions.isEmpty())» para decidir si entra en la rama. Llama a permissions.isEmpty().
        if(!permissions.isEmpty()){
            // Llama a requestPermissions(permissions.toArray(new String[0]),1) y pide al sistema los permisos
            // necesarios. Llama a permissions.toArray(new String[0]). Sale de la función.
            requestPermissions(permissions.toArray(new String[0]),1);return;
        // Cierra el bloque o la expresión de choose.
        }
        // Evalúa «(!bt)» para decidir si entra en la rama. Llama a connect(null) y inicia la conexión. Sale de
        // la función.
        if(!bt){connect(null);return;}
        // Inicializa adapter con «BluetoothAdapter.getDefaultAdapter()». Llama a
        // BluetoothAdapter.getDefaultAdapter().
        BluetoothAdapter adapter=BluetoothAdapter.getDefaultAdapter();
        // Evalúa «(adapter == null || !adapter.isEnabled())» para decidir si entra en la rama. Llama a
        // adapter.isEnabled(). Llama a note.setText("Activa Bluetooth.") y cambia el texto visible. Sale de la
        // función.
        if(adapter==null||!adapter.isEnabled()){note.setText("Activa Bluetooth.");return;}
        // Inicializa paired con «new ArrayList<>(adapter.getBondedDevices())». Crea una instancia de
        // ArrayList<>(adapter.getBondedDevices()). Llama a adapter.getBondedDevices().
        List<BluetoothDevice> paired=new ArrayList<>(adapter.getBondedDevices());
        // Evalúa «(paired.isEmpty())» para decidir si entra en la rama. Llama a paired.isEmpty(). Llama a
        // note.setText("Vincula el PC desde Ajustes de Bluetooth.") y cambia el texto visible. Sale de la
        // función.
        if(paired.isEmpty()){note.setText("Vincula el PC desde Ajustes de Bluetooth.");return;}
        // Inicializa names con «new String[paired.size()]». Llama a paired.size().
        String[] names=new String[paired.size()];
        // Inicializa i con «0». Actualiza names[i] con «paired.get(i).getName() + " /u00b7 " +
        // paired.get(i).getAddress()». Llama a paired.get(i).getName(). Llama a paired.get(i). Llama a
        // paired.get(i).getAddress().
        for(int i=0;i<names.length;i++)names[i]=paired.get(i).getName()+" · "+paired.get(i).getAddress();
        // Llama a new AlertDialog.Builder(this).setTitle("Selecciona el PC vinculado"). Crea una instancia de
        // AlertDialog.Builder(this).
        new AlertDialog.Builder(this).setTitle("Selecciona el PC vinculado")
            // Llama a connect(paired.get(i)) y inicia la conexión. Llama a paired.get(i).
            .setItems(names,(dialog,i)->connect(paired.get(i))).show();
    // Cierra el bloque o la expresión de choose.
    }
    // onRequestPermissionsResult — Reanuda la acción solo si Android concedió los permisos necesarios.
    // Parámetros → int id indica código de la solicitud. String[] names indica permisos solicitados. int[]
    // grants indica respuestas del sistema.
    // Llamadas posibles → note.setText, choose.
    // Finaliza sin devolver un valor (void).
    public void onRequestPermissionsResult(int id,String[] names,int[] grants){
        // Evalúa «(grants.length == 0)» para decidir si entra en la rama. Sale de la función.
        if(grants.length==0)return;
        // Evalúa «(g != 0)» para decidir si entra en la rama. Llama a note.setText("Permiso denegado. Revisa
        // los ajustes de la aplicaci/u00f3n.") y cambia el texto visible. Sale de la función.
        for(int g:grants)if(g!=0){note.setText("Permiso denegado. Revisa los ajustes de la aplicación.");return;}
        // Llama a choose(bluetooth).
        choose(bluetooth);
    // Cierra el bloque o la expresión de onRequestPermissionsResult.
    }
    // connect — Abre la conexión en el hilo de trabajo para mantener la interfaz disponible.
    // Parámetros → BluetoothDevice device indica dispositivo Bluetooth, o null para Wi-Fi.
    // Llamadas posibles → cancelSearch, getPreferences(0).edit().putString("ip", host).apply,
    // getPreferences(0).edit().putString, getPreferences(0).edit, getPreferences, Link, getWindow().addFlags,
    // getWindow, panel, add, button, stop, expire, worker.execute, link.open, ui.post, verify, fail.
    // Finaliza sin devolver un valor (void).
    void connect(BluetoothDevice device){
        // Llama a cancelSearch().
        cancelSearch();
        // Evalúa «(device == null)» para decidir si entra en la rama. Llama a
        // getPreferences(0).edit().putString("ip", host).apply(). Llama a
        // getPreferences(0).edit().putString("ip",host). Llama a getPreferences(0).edit(). Llama a
        // getPreferences(0).
        if(device==null)getPreferences(0).edit().putString("ip",host).apply();
        // Inicializa link con «new Link()». Crea una instancia de Link(). Actualiza active con «link».
        Link link=new Link();active=link;
        // Llama a getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON). Llama a getWindow().
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        // Inicializa box con «panel("Conectando/u2026", "Espera a que aparezca el n/u00famero e…». Llama a
        // panel("Conectando/u2026","Espera a que aparezca el n/u00famero en el PC.").
        LinearLayout box=panel("Conectando…","Espera a que aparezca el número en el PC.");
        // Llama a add(box,button("Cancelar", (v)->stop("Conexi/u00f3n cancelada."))). Llama a
        // button("Cancelar",(v)->stop("Conexi/u00f3n cancelada.")). Llama a stop("Conexi/u00f3n cancelada.").
        add(box,button("Cancelar",v->stop("Conexión cancelada.")));
        // Llama a expire(link,15000,box).
        expire(link,15000,box);
        // Llama a worker.execute(()->{ try { link.open(host, device); ui.post(()->{ if (active == link)
        // verify(link)…).
        worker.execute(()->{
            // Delimita operaciones con tratamiento local de errores.
            try{
                // Llama a link.open(host,device).
                link.open(host,device);
                // Llama a ui.post(()->{ if (active == link) verify(link); }) y envía el trabajo a la cola de
                // la interfaz. Evalúa «(active == link)» para decidir si entra en la rama. Llama a
                // verify(link).
                ui.post(()->{if(active==link)verify(link);});
            // Llama a fail(link,e).
            }catch(Exception e){fail(link,e);}
        // Cierra el bloque o la expresión de connect.
        });
    // Cierra el bloque o la expresión de connect.
    }
    // expire — Aplica el tiempo de espera solo si la conexión y pantalla siguen siendo las previstas.
    // Parámetros → Link link indica conexión al PC. long millis indica tiempo máximo en milisegundos. View
    // page indica pantalla asociada a la espera.
    // Llamadas posibles → ui.removeCallbacks, page.isAttachedToWindow, stop, ui.postDelayed.
    // Finaliza sin devolver un valor (void).
    void expire(Link link,long millis,View page){
        // Evalúa «(expiry != null)» para decidir si entra en la rama. Llama a ui.removeCallbacks(expiry).
        if(expiry!=null)ui.removeCallbacks(expiry);
        // Actualiza expiry con «()->{ if (active == link && page.isAttachedToWindow()) stop("Tiem…».
        expiry=()->{
            // Evalúa «(active == link && page.isAttachedToWindow())» para decidir si entra en la rama. Llama a
            // page.isAttachedToWindow(). Llama a stop("Tiempo agotado. Vuelve a pulsar Recibir en el PC.").
            if(active==link && page.isAttachedToWindow())stop("Tiempo agotado. Vuelve a pulsar Recibir en el PC.");
        // Cierra el bloque o la expresión de expire.
        };
        // Llama a ui.postDelayed(expiry,millis) y programa una acción después de la demora indicada.
        ui.postDelayed(expiry,millis);
    // Cierra el bloque o la expresión de expire.
    }
    // verify — Solicita el código de vinculación y presenta la confirmación para el otro dispositivo.
    // Parámetros → Link link indica conexión al PC.
    // Llamadas posibles → panel, field, code.setFilters, android.text.InputFilter.LengthFilter,
    // code.setTextSize, code.setLetterSpacing, code.setGravity, add, button, box.isAttachedToWindow,
    // code.length, note.setText, link.check, code.getText().toString, code.getText, code.setText, stop,
    // getSystemService, code.getWindowToken, label, digits.setGravity, digits.setTypeface,
    // digits.setLetterSpacing, expire, worker.execute, link.confirm, ui.post, cameraPage, fail,
    // code.setOnEditorActionListener, next.performClick.
    // Finaliza sin devolver un valor (void).
    void verify(Link link){
        // Inicializa box con «panel("1 de 2 /u00b7 C/u00f3digo del PC", "Escribe las cuatro cif…». Llama a
        // panel("1 de 2 /u00b7 C/u00f3digo del PC","Escribe las cuatro cifras que ves en el computa…).
        LinearLayout box=panel("1 de 2   ·   Código del PC","Escribe las cuatro cifras que ves en el computador.");
        // Inicializa code con «field("0000")». Llama a field("0000").
        EditText code=field("0000");
        // Llama a code.setFilters(new android.text.InputFilter[]{new
        // android.text.InputFilter.LengthFilter(4)}). Crea una instancia de
        // android.text.InputFilter.LengthFilter(4).
        code.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(4)});
        // Llama a code.setTextSize(26) y cambia el tamaño del texto. Llama a code.setLetterSpacing(0.2F).
        // Llama a code.setGravity(Gravity.CENTER). Llama a add(box,code).
        code.setTextSize(26);code.setLetterSpacing(.2f);code.setGravity(Gravity.CENTER);add(box,code);
        // Inicializa next con «button("Continuar", (v)->{ if (active != link || !box.isAttachedT…». Llama a
        // button("Continuar",(v)->{ if (active != link || !box.isAttachedToWindow()) return; if (cod…).
        Button next=button("Continuar",v->{
            // Evalúa «(active != link || !box.isAttachedToWindow())» para decidir si entra en la rama. Llama a
            // box.isAttachedToWindow(). Sale de la función.
            if(active!=link || !box.isAttachedToWindow())return;
            // Evalúa «(code.length() != 4)» para decidir si entra en la rama. Llama a code.length(). Llama a
            // note.setText("Escribe cuatro cifras.") y cambia el texto visible. Sale de la función.
            if(code.length()!=4){note.setText("Escribe cuatro cifras.");return;}
            // Inicializa second con «link.check(code.getText().toString())». Llama a
            // link.check(code.getText().toString()). Llama a code.getText().toString(). Llama a
            // code.getText().
            String second=link.check(code.getText().toString());
            // Llama a code.setText("") y cambia el texto visible.
            code.setText("");
            // Evalúa «(second == null)» para decidir si entra en la rama. Llama a stop("N/u00famero
            // incorrecto. Pulsa Recibir otra vez en el PC."). Sale de la función.
            if(second==null){stop("Número incorrecto. Pulsa Recibir otra vez en el PC.");return;}
            // Llama a getSystemService(INPUT_METHOD_SERVICE).
            ((android.view.inputmethod.InputMethodManager)getSystemService(INPUT_METHOD_SERVICE))
                // Llama a code.getWindowToken().
                .hideSoftInputFromWindow(code.getWindowToken(),0);
            // Inicializa wait con «panel("2 de 2 /u00b7 C/u00f3digo del celular", "Escribe este n/u0…». Llama
            // a panel("2 de 2 /u00b7 C/u00f3digo del celular","Escribe este n/u00famero en el PC y pulsa …).
            LinearLayout wait=panel("2 de 2   ·   Código del celular","Escribe este número en el PC y pulsa Conectar.");
            // Inicializa digits con «label(second, 40, GOLD)». Llama a label(second,40,GOLD).
            TextView digits=label(second,40,GOLD);
            // Llama a digits.setGravity(Gravity.CENTER). Llama a digits.setTypeface(Typeface.DEFAULT_BOLD).
            // Llama a digits.setLetterSpacing(0.18F).
            digits.setGravity(Gravity.CENTER);digits.setTypeface(Typeface.DEFAULT_BOLD);digits.setLetterSpacing(.18f);
            // Llama a add(wait,digits). Llama a add(wait,button("Cancelar", (b)->stop("Conexi/u00f3n
            // cancelada."))). Llama a button("Cancelar",(b)->stop("Conexi/u00f3n cancelada.")). Llama a
            // stop("Conexi/u00f3n cancelada.").
            add(wait,digits);add(wait,button("Cancelar",b->stop("Conexión cancelada.")));
            // Llama a expire(link,125000,wait).
            expire(link,125000,wait);
            // Llama a worker.execute(()->{ try { link.confirm(); ui.post(()->{ if (active == link)
            // cameraPage(link); });…).
            worker.execute(()->{
                // Delimita operaciones con tratamiento local de errores.
                try{
                    // Llama a link.confirm().
                    link.confirm();
                    // Llama a ui.post(()->{ if (active == link) cameraPage(link); }) y envía el trabajo a la
                    // cola de la interfaz. Evalúa «(active == link)» para decidir si entra en la rama. Llama a
                    // cameraPage(link).
                    ui.post(()->{if(active==link)cameraPage(link);});
                // Llama a fail(link,e).
                }catch(Exception e){fail(link,e);}
            // Cierra el bloque o la expresión de verify.
            });
        // Cierra el bloque o la expresión de verify.
        });
        // Llama a add(box,next).
        add(box,next);
        // Llama a code.setOnEditorActionListener((v,id,event)->{ next.performClick(); return true; }). Llama a
        // next.performClick(). Devuelve «true».
        code.setOnEditorActionListener((v,id,event)->{next.performClick();return true;});
        // Llama a add(box,button("Cancelar", (v)->stop("Conexi/u00f3n cancelada."))). Llama a
        // button("Cancelar",(v)->stop("Conexi/u00f3n cancelada.")). Llama a stop("Conexi/u00f3n cancelada.").
        add(box,button("Cancelar",v->stop("Conexión cancelada.")));
        // Llama a expire(link,120000,box).
        expire(link,120000,box);
    // Cierra el bloque o la expresión de verify.
    }
    // cameraPage — Presenta el visor de cámara con el estado de la sesión.
    // Parámetros → Link link indica conexión al PC.
    // Llamadas posibles → ui.removeCallbacks, LinearLayout, root.setBackgroundColor, FrameLayout,
    // root.addView, LinearLayout.LayoutParams, sidebar.setOrientation, sidebar.setPadding, dp,
    // sidebar.addView, label, ScrollView, info.addView, button, stop, screen, viewport.post, startCamera,
    // ui.postDelayed, Runnable, SystemClock.elapsedRealtime.
    // Finaliza sin devolver un valor (void).
    void cameraPage(Link link){
        // Llama a ui.removeCallbacks(expiry). Actualiza expiry con «null».
        ui.removeCallbacks(expiry);expiry=null;
        // Inicializa root con «new LinearLayout(this)». Crea una instancia de LinearLayout(this). Llama a
        // root.setBackgroundColor(DARK).
        LinearLayout root=new LinearLayout(this);root.setBackgroundColor(DARK);
        // Actualiza viewport con «new FrameLayout(this)». Crea una instancia de FrameLayout(this). Llama a
        // root.addView(viewport,new LinearLayout.LayoutParams(0, -1, 1)) y incorpora una vista hija al
        // contenedor. Crea una instancia de LinearLayout.LayoutParams(0,-1,1).
        viewport=new FrameLayout(this);root.addView(viewport,new LinearLayout.LayoutParams(0,-1,1));
        // Inicializa sidebar con «new LinearLayout(this)». Crea una instancia de LinearLayout(this). Llama a
        // sidebar.setOrientation(LinearLayout.VERTICAL).
        LinearLayout sidebar=new LinearLayout(this);sidebar.setOrientation(LinearLayout.VERTICAL);
        // Llama a sidebar.setPadding(dp(6),dp(26),dp(10),dp(18)) y ajusta el espacio interior. Llama a dp(6).
        // Llama a dp(26). Llama a dp(10). Llama a dp(18).
        sidebar.setPadding(dp(6),dp(26),dp(10),dp(18));
        // Llama a sidebar.addView(label(bluetooth ? "Bluetooth" : "Wi-Fi", 14, GOLD)) y incorpora una vista
        // hija al contenedor. Llama a label(bluetooth ? "Bluetooth" : "Wi-Fi",14,GOLD).
        sidebar.addView(label(bluetooth?"Bluetooth":"Wi-Fi",14,GOLD));
        // Actualiza state con «label("Conectando/u2026", 15, Color.WHITE)». Llama a
        // label("Conectando/u2026",15,Color.WHITE).
        state=label("Conectando…",15,Color.WHITE);
        // Inicializa info con «new ScrollView(this)». Crea una instancia de ScrollView(this). Llama a
        // info.addView(state) y incorpora una vista hija al contenedor.
        ScrollView info=new ScrollView(this); info.addView(state);
        // Llama a sidebar.addView(info,new LinearLayout.LayoutParams(-1, 0, 1)) y incorpora una vista hija al
        // contenedor. Crea una instancia de LinearLayout.LayoutParams(-1,0,1).
        sidebar.addView(info,new LinearLayout.LayoutParams(-1,0,1));
        // Llama a sidebar.addView(button("Desconectar", (v)->stop("Sesi/u00f3n cerrada."))) y incorpora una
        // vista hija al contenedor. Llama a button("Desconectar",(v)->stop("Sesi/u00f3n cerrada.")). Llama a
        // stop("Sesi/u00f3n cerrada.").
        sidebar.addView(button("Desconectar",v->stop("Sesión cerrada.")));
        // Llama a root.addView(sidebar,new LinearLayout.LayoutParams(dp(170), -1)) y incorpora una vista hija
        // al contenedor. Crea una instancia de LinearLayout.LayoutParams(dp(170),-1). Llama a dp(170).
        root.addView(sidebar,new LinearLayout.LayoutParams(dp(170),-1));
        // Llama a screen(root).
        screen(root);
        // Llama a viewport.post(()->{ if (active == link) startCamera(link); }) y envía el trabajo a la cola
        // de la interfaz. Evalúa «(active == link)» para decidir si entra en la rama. Llama a
        // startCamera(link).
        viewport.post(()->{if(active==link)startCamera(link);});
        // Llama a ui.postDelayed(new Runnable(){ public void run() { if (active != link) return; if
        // (SystemClock.ela…) y programa una acción después de la demora indicada. Crea una instancia de
        // Runnable().
        ui.postDelayed(new Runnable(){
            // run — Atiende el trabajo diferido de la conexión mientras siga vigente.
            // Sin parámetros explícitos.
            // Llamadas posibles → SystemClock.elapsedRealtime, stop, ui.postDelayed.
            // Finaliza sin devolver un valor (void).
            public void run(){
                // Evalúa «(active != link)» para decidir si entra en la rama. Sale de la función.
                if(active!=link)return;
                // Evalúa «(SystemClock.elapsedRealtime() - link.last > 12000)» para decidir si entra en la
                // rama. Llama a SystemClock.elapsedRealtime(). Llama a stop("Sin respuesta del PC. Reinicia la
                // conexi/u00f3n.").
                if(SystemClock.elapsedRealtime()-link.last>12000)stop("Sin respuesta del PC. Reinicia la conexión.");
                // Llama a ui.postDelayed(this,1000) y programa una acción después de la demora indicada.
                else ui.postDelayed(this,1000);
            // Cierra el bloque o la expresión de run.
            }
        // Continúa la declaración o llamada de cameraPage en la línea anterior.
        },1000);
    // Cierra el bloque o la expresión de cameraPage.
    }
    // startCamera — Conecta la cámara frontal al visor una vez disponible su superficie.
    // Parámetros → Link link indica conexión al PC.
    // Llamadas posibles → Camera.CameraInfo, Camera.getNumberOfCameras, Camera.getCameraInfo, Camera.open,
    // getWindowManager().getDefaultDisplay().getRotation, getWindowManager().getDefaultDisplay,
    // getWindowManager, camera.setDisplayOrientation, camera.getParameters, params.getSupportedPreviewSizes,
    // Math.abs, params.setPreviewSize, params.setPreviewFormat, camera.setParameters, SurfaceView, Hud,
    // Math.min, viewport.getWidth, viewport.getHeight, FrameLayout.LayoutParams, Math.round,
    // view.getHolder().addCallback, view.getHolder, SurfaceHolder.Callback, camera.setPreviewDisplay,
    // camera.startPreview, next, fail, stop, viewport.addView, column, badge.setBackground, tile, label,
    // modeBadge.setTypeface, windowBadge.setSingleLine, windowBadge.setEllipsize, badge.addView,
    // pos.setMargins, dp.
    // Finaliza sin devolver un valor (void).
    void startCamera(Link link){
        // Delimita operaciones con tratamiento local de errores.
        try{
            // Inicializa info con «new Camera.CameraInfo()». Crea una instancia de Camera.CameraInfo().
            Camera.CameraInfo info=new Camera.CameraInfo();
            // Inicializa id con «0».
            int id=0;
            // Llama a Camera.getNumberOfCameras().
            for(;id<Camera.getNumberOfCameras();id++){
                // Llama a Camera.getCameraInfo(id,info).
                Camera.getCameraInfo(id,info);
                // Evalúa «(info.facing == Camera.CameraInfo.CAMERA_FACING_FRONT)» para decidir si entra en la
                // rama.
                if(info.facing==Camera.CameraInfo.CAMERA_FACING_FRONT)break;
            // Cierra el bloque o la expresión de startCamera.
            }
            // Actualiza camera con «Camera.open(id)». Llama a Camera.open(id).
            camera=Camera.open(id);
            // Actualiza rotation con «(info.orientation / 90 + getWindowManager().getDefaultDisplay().g…».
            // Llama a getWindowManager().getDefaultDisplay().getRotation(). Llama a
            // getWindowManager().getDefaultDisplay(). Llama a getWindowManager().
            rotation=(info.orientation/90+getWindowManager().getDefaultDisplay().getRotation())%4;
            // Llama a camera.setDisplayOrientation((360 - 90 * rotation) % 360).
            camera.setDisplayOrientation((360-90*rotation)%360);
            // Inicializa params con «camera.getParameters()». Llama a camera.getParameters().
            Camera.Parameters params=camera.getParameters();
            // Inicializa target con «bluetooth ? 320 : 640». Inicializa best con «Integer.MAX_VALUE».
            int target=bluetooth?320:640, best=Integer.MAX_VALUE;
            // Llama a params.getSupportedPreviewSizes().
            for(Camera.Size size:params.getSupportedPreviewSizes()){
                // Inicializa cost con «Math.abs(size.width - target) + Math.abs(size.height - target * 3…».
                // Llama a Math.abs(size.width - target). Llama a Math.abs(size.height - target * 3 / 4).
                int cost=Math.abs(size.width-target)+Math.abs(size.height-target*3/4);
                // Evalúa «(cost < best)» para decidir si entra en la rama. Actualiza best con «cost».
                // Actualiza width con «size.width». Actualiza height con «size.height».
                if(cost<best){best=cost;width=size.width;height=size.height;}
            // Cierra el bloque o la expresión de startCamera.
            }
            // Llama a params.setPreviewSize(width,height). Llama a params.setPreviewFormat(ImageFormat.NV21).
            params.setPreviewSize(width,height); params.setPreviewFormat(ImageFormat.NV21);
            // Llama a camera.setParameters(params).
            camera.setParameters(params);
            // Inicializa view con «new SurfaceView(this)». Crea una instancia de SurfaceView(this).
            SurfaceView view=new SurfaceView(this);
            // Actualiza hud con «new Hud(this)». Crea una instancia de Hud(this).
            hud=new Hud(this);
            // Inicializa w con «rotation % 2 == 0 ? width : height». Inicializa h con «rotation % 2 == 0 ?
            // height : width».
            int w=rotation%2==0?width:height, h=rotation%2==0?height:width;
            // Inicializa scale con «Math.min(viewport.getWidth() / (float)w, viewport.getHeight() / (…». Llama
            // a Math.min(viewport.getWidth() / (float)w,viewport.getHeight() / (float)h). Llama a
            // viewport.getWidth(). Llama a viewport.getHeight().
            float scale=Math.min(viewport.getWidth()/(float)w,viewport.getHeight()/(float)h);
            // Inicializa fit con «new FrameLayout.LayoutParams(Math.round(w * scale), Math.round(h …». Crea
            // una instancia de FrameLayout.LayoutParams(Math.round(w * scale),Math.round(h *
            // scale),Gravity.CENTER). Llama a Math.round(w * scale). Llama a Math.round(h * scale).
            FrameLayout.LayoutParams fit=new FrameLayout.LayoutParams(Math.round(w*scale),Math.round(h*scale),Gravity.CENTER);
            // Llama a view.getHolder().addCallback(new SurfaceHolder.Callback(){ public void
            // surfaceCreated(SurfaceHolder holder) { if…). Llama a view.getHolder(). Crea una instancia de
            // SurfaceHolder.Callback().
            view.getHolder().addCallback(new SurfaceHolder.Callback(){
                // surfaceCreated — Inicia la vista de cámara al quedar lista la superficie.
                // Parámetros → SurfaceHolder holder indica soporte de la vista de cámara.
                // Llamadas posibles → camera.setPreviewDisplay, camera.startPreview, next, fail.
                // Finaliza sin devolver un valor (void).
                public void surfaceCreated(SurfaceHolder holder){
                    // Evalúa «(active != link)» para decidir si entra en la rama. Sale de la función.
                    if(active!=link)return;
                    // Llama a camera.setPreviewDisplay(holder). Llama a camera.startPreview() y inicia la
                    // previsualización de cámara. Llama a next(link).
                    try{ camera.setPreviewDisplay(holder);camera.startPreview();next(link); }
                    // Llama a fail(link,e).
                    catch(Exception e){fail(link,e);}
                // Cierra el bloque o la expresión de surfaceCreated.
                }
                // surfaceChanged — Recibe los cambios de tamaño o formato del visor.
                // Parámetros → SurfaceHolder holder indica soporte de la vista de cámara. int format indica
                // formato de imagen. int w indica ancho de la superficie. int h indica alto de la superficie.
                // Finaliza sin devolver un valor (void).
                public void surfaceChanged(SurfaceHolder holder,int format,int w,int h){}
                // surfaceDestroyed — Detiene la captura cuando desaparece la superficie asociada.
                // Parámetros → SurfaceHolder holder indica soporte de la vista de cámara.
                // Llamadas posibles → stop.
                // Finaliza sin devolver un valor (void).
                // Evalúa «(active == link)» para decidir si entra en la rama. Llama a stop("C/u00e1mara
                // cerrada.").
                public void surfaceDestroyed(SurfaceHolder holder){if(active==link)stop("Cámara cerrada.");}
            // Cierra el bloque o la expresión de startCamera.
            });
            // Llama a viewport.addView(view,fit) y incorpora una vista hija al contenedor. Llama a
            // viewport.addView(hud,fit) y incorpora una vista hija al contenedor.
            viewport.addView(view,fit);viewport.addView(hud,fit);
            // Inicializa badge con «column()». Llama a column(). Llama a badge.setBackground(tile(-935247534,
            // 16)) y aplica el fondo del componente. Llama a tile(-935247534,16).
            LinearLayout badge=column();badge.setBackground(tile(0xc8414152,16));
            // Actualiza modeBadge con «label("C/u00e1mara", 16, GOLD)». Llama a label("C/u00e1mara",16,GOLD).
            // Llama a modeBadge.setTypeface(Typeface.DEFAULT_BOLD).
            modeBadge=label("Cámara",16,GOLD);modeBadge.setTypeface(Typeface.DEFAULT_BOLD);
            // Actualiza windowBadge con «label("", 14, Color.WHITE)». Llama a label("",14,Color.WHITE). Llama
            // a windowBadge.setSingleLine(true).
            windowBadge=label("",14,Color.WHITE);windowBadge.setSingleLine(true);
            // Llama a windowBadge.setEllipsize(android.text.TextUtils.TruncateAt.END).
            windowBadge.setEllipsize(android.text.TextUtils.TruncateAt.END);
            // Llama a badge.addView(modeBadge) y incorpora una vista hija al contenedor. Llama a
            // badge.addView(windowBadge) y incorpora una vista hija al contenedor.
            badge.addView(modeBadge);badge.addView(windowBadge);
            // Inicializa pos con «new FrameLayout.LayoutParams(-2, -2, Gravity.TOP | Gravity.CENTER…». Crea
            // una instancia de FrameLayout.LayoutParams(-2,-2,Gravity.TOP | Gravity.CENTER_HORIZONTAL).
            FrameLayout.LayoutParams pos=new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
            // Llama a pos.setMargins(dp(12),dp(10),dp(12),0). Llama a dp(12). Llama a dp(10). Llama a
            // viewport.addView(badge,pos) y incorpora una vista hija al contenedor.
            pos.setMargins(dp(12),dp(10),dp(12),0);viewport.addView(badge,pos);
        // Llama a fail(link,e).
        }catch(Exception e){fail(link,e);}
    // Cierra el bloque o la expresión de startCamera.
    }
    // next — Pide un único fotograma y espera la respuesta antes de pedir el siguiente.
    // Parámetros → Link link indica conexión al PC.
    // Llamadas posibles → camera.setOneShotPreviewCallback, worker.execute, ByteArrayOutputStream, jpeg.write,
    // YuvImage, image.compressToJpeg, Rect, IOException, link.frame, jpeg.toByteArray, ui.post, show, next,
    // fail.
    // Finaliza sin devolver un valor (void).
    void next(Link link){
        // El callback de un solo uso permite pedir la siguiente imagen cuando el PC ha contestado. Así no se
        // acumula una cola de vídeo atrasado. Evalúa «(active != link)» para decidir si entra en la rama. Sale
        // de la función.
        if(active!=link)return;
        // Llama a camera.setOneShotPreviewCallback((bytes,cam)->{ if (active != link) return; int w = width;
        // int h = height; int r = r…).
        camera.setOneShotPreviewCallback((bytes,cam)->{
            // Evalúa «(active != link)» para decidir si entra en la rama. Sale de la función.
            if(active!=link)return;
            // El enlace Bluetooth emplea una calidad JPEG menor para reducir los bytes que debe mover por
            // imagen. Inicializa w con «width». Inicializa h con «height». Inicializa r con «rotation».
            // Inicializa quality con «bluetooth ? 38 : 72».
            int w=width,h=height,r=rotation,quality=bluetooth?38:72;
            // Llama a worker.execute(()->{ try { ByteArrayOutputStream jpeg = new ByteArrayOutputStream();
            // jpeg.write(r)…).
            worker.execute(()->{
                // Delimita operaciones con tratamiento local de errores.
                try{
                    // Inicializa jpeg con «new ByteArrayOutputStream()». Crea una instancia de
                    // ByteArrayOutputStream().
                    ByteArrayOutputStream jpeg=new ByteArrayOutputStream();
                    // La rotación ocupa el primer byte. El receptor la separa antes de decodificar el resto
                    // como JPEG. Llama a jpeg.write(r) y envía los datos al flujo de salida.
                    jpeg.write(r);
                    // Inicializa image con «new YuvImage(bytes, ImageFormat.NV21, w, h, null)». Crea una
                    // instancia de YuvImage(bytes,ImageFormat.NV21,w,h,null).
                    YuvImage image=new YuvImage(bytes,ImageFormat.NV21,w,h,null);
                    // Evalúa «(!image.compressToJpeg(new Rect(0, 0, w, h), quality, jpeg))» para decidir si
                    // entra en la rama. Llama a image.compressToJpeg(new Rect(0, 0, w, h),quality,jpeg). Crea
                    // una instancia de Rect(0,0,w,h). Crea una instancia de IOException().
                    if(!image.compressToJpeg(new Rect(0,0,w,h),quality,jpeg))throw new IOException();
                    // Inicializa data con «link.frame(jpeg.toByteArray())». Llama a
                    // link.frame(jpeg.toByteArray()). Llama a jpeg.toByteArray().
                    JSONObject data=link.frame(jpeg.toByteArray());
                    // Llama a ui.post(()->{ if (active == link) { show(data); next(link); } }) y envía el
                    // trabajo a la cola de la interfaz. Evalúa «(active == link)» para decidir si entra en la
                    // rama. Llama a show(data). Llama a next(link).
                    ui.post(()->{if(active==link){show(data);next(link);}});
                // Llama a fail(link,e).
                }catch(Exception e){fail(link,e);}
            // Cierra el bloque o la expresión de next.
            });
        // Cierra el bloque o la expresión de next.
        });
    // Cierra el bloque o la expresión de next.
    }
    // value — Obtiene el dato de estado solicitado para presentarlo en el teléfono.
    // Parámetros → JSONObject data indica contenido del mensaje. String key indica campo del mensaje.
    // Llamadas posibles → data.isNull, data.optString.
    // Retorna String → data.isNull(key) ? "" : data.optString(key).
    String value(JSONObject data,String key){
        // Devuelve «data.isNull(key) ? "" : data.optString(key)». Llama a data.isNull(key). Llama a
        // data.optString(key) y lee el texto de un campo opcional.
        return data.isNull(key)?"":data.optString(key);
    // Cierra el bloque o la expresión de value.
    }
    // show — Actualiza el modo y el resto de indicadores a partir del mensaje del PC.
    // Parámetros → JSONObject data indica contenido del mensaje.
    // Llamadas posibles → hud.update, data.optString, data.optBoolean, "arrows".equals, "player".equals,
    // "volume".equals, "brightness".equals, modeBadge.setText, value, windowBadge.setText, title.isEmpty,
    // data.optJSONArray, data.optJSONObject, c.optInt, state.setText, screen.optInt, data.isNull.
    // Finaliza sin devolver un valor (void).
    void show(JSONObject data){
        // Llama a hud.update(data).
        hud.update(data);
        // Inicializa mode con «data.optString("mode")». Llama a data.optString("mode") y lee el texto de un
        // campo opcional.
        String mode=data.optString("mode");
        // Ejecuta «switch» dentro de show.
        switch(mode){
            // Actualiza mode con «"Mouse"».
            case "mouse":mode="Mouse";break;
            // Actualiza mode con «"Visor 3D"».
            case "cad":mode="Visor 3D";break;
            // Actualiza mode con «"Inicio"».
            case "home":mode="Inicio";break;
            // Actualiza mode con «"Teclado"».
            case "keyboard":mode="Teclado";break;
            // Actualiza mode con «"Pausa"».
            case "paused":mode="Pausa";break;
            // Actualiza mode con «data.optBoolean("typing") ? "LSC /u00b7 Escritura" : "LSC"». Llama a
            // data.optBoolean("typing").
            case "lsc":mode=data.optBoolean("typing")?"LSC · Escritura":"LSC";break;
            // Continúa la declaración o llamada de show en la línea anterior.
            case "multimedia":
                // Inicializa sub con «data.optString("sub")». Llama a data.optString("sub") y lee el texto de
                // un campo opcional.
                String sub=data.optString("sub");
                // Actualiza mode con «"Multimedia /u00b7 " + ("arrows".equals(sub) ? "Flechas" : "playe…».
                // Llama a "arrows".equals(sub) y compara el contenido de los objetos. Llama a
                // "player".equals(sub) y compara el contenido de los objetos.
                mode="Multimedia · "+("arrows".equals(sub)?"Flechas":"player".equals(sub)?"Reproductor":
                    // Llama a "volume".equals(data.optString("side")) y compara el contenido de los objetos.
                    // Llama a data.optString("side") y lee el texto de un campo opcional. Llama a
                    // "brightness".equals(data.optString("side")) y compara el contenido de los objetos.
                    "volume".equals(data.optString("side"))?"Volumen":"brightness".equals(data.optString("side"))?"Brillo":"Niveles");break;
        // Cierra el bloque o la expresión de show.
        }
        // Inicializa locked con «data.optBoolean("protected")». Llama a data.optBoolean("protected").
        boolean locked=data.optBoolean("protected");
        // Llama a modeBadge.setText((data.optBoolean("testing") ? "Prueba /u00b7 " : "") + mode) y cambia el
        // texto visible. Llama a data.optBoolean("testing").
        modeBadge.setText((data.optBoolean("testing")?"Prueba · ":"")+mode);
        // Inicializa title con «value(data, "window")». Llama a value(data,"window").
        String title=value(data,"window");
        // Llama a windowBadge.setText(locked ? "Escritorio protegido" : title.isEmpty() ? "Sin t/u00edtulo
        // disponible" : …) y cambia el texto visible. Llama a title.isEmpty().
        windowBadge.setText(locked?"Escritorio protegido":title.isEmpty()?"Sin título disponible":title);
        // Inicializa screen con «data.optJSONArray("screen")». Llama a data.optJSONArray("screen").
        JSONArray screen=data.optJSONArray("screen");
        // Inicializa c con «data.optJSONObject("clicks")». Llama a data.optJSONObject("clicks").
        JSONObject c=data.optJSONObject("clicks");
        // Inicializa clicks con «c == null ? "" : "\nIzq " + c.optInt("left") + " Der " + c.optInt…». Llama a
        // c.optInt("left") y consulta un número entero opcional. Llama a c.optInt("right") y consulta un
        // número entero opcional.
        String clicks=c==null?"":"\nIzq "+c.optInt("left")+"   Der "+c.optInt("right");
        // Llama a state.setText((data.optBoolean("testing") ? "PRUEBA\n" : "") + mode + "\n" +
        // screen.optInt(0) + "…) y cambia el texto visible. Llama a data.optBoolean("testing"). Llama a
        // screen.optInt(0) y consulta un número entero opcional. Llama a screen.optInt(1) y consulta un número
        // entero opcional.
        state.setText((data.optBoolean("testing")?"PRUEBA\n":"")+mode+"\n"+screen.optInt(0)+" × "+screen.optInt(1)
            // Llama a data.optString("fps") y lee el texto de un campo opcional. Llama a value(data,"action").
            +"\n"+data.optString("fps")+" FPS\n"+clicks+"\n"+value(data,"action")
            // Llama a value(data,data.isNull("letter") ? "candidate" : "letter"). Llama a
            // data.isNull("letter"). Llama a value(data,"progress").
            +"\n"+value(data,data.isNull("letter")?"candidate":"letter")+" "+value(data,"progress")
            // Llama a value(data,"level_hint"). Llama a value(data,"detail").
            +"\n"+value(data,"level_hint")+"\n"+value(data,"detail"));
    // Cierra el bloque o la expresión de show.
    }
    // fail — Gestiona la excepción de una sesión y evita afectar a una conexión posterior.
    // Parámetros → Link link indica conexión al PC. Exception e indica excepción que causó el fallo.
    // Llamadas posibles → ui.post, stop.
    // Finaliza sin devolver un valor (void).
    void fail(Link link,Exception e){
        // Llama a ui.post(()->{ if (active == link) stop("Se interrumpi/u00f3 la conexi/u00f3n. Revisa los
        // n\…) y envía el trabajo a la cola de la interfaz. Evalúa «(active == link)» para decidir si entra en
        // la rama. Llama a stop("Se interrumpi/u00f3 la conexi/u00f3n. Revisa los n/u00fameros y pulsa Recibir
        // en e…).
        ui.post(()->{if(active==link)stop("Se interrumpió la conexión. Revisa los números y pulsa Recibir en el PC.");});
    // Cierra el bloque o la expresión de fail.
    }
    // stop — Libera cámara y enlace antes de volver al inicio.
    // Parámetros → String message indica mensaje al usuario.
    // Llamadas posibles → ui.removeCallbacks, old.close, camera.release, home.
    // Finaliza sin devolver un valor (void).
    void stop(String message){
        // Evalúa «(expiry != null)» para decidir si entra en la rama. Llama a ui.removeCallbacks(expiry).
        // Actualiza expiry con «null».
        if(expiry!=null){ui.removeCallbacks(expiry);expiry=null;}
        // Inicializa old con «active». Actualiza active con «null».
        Link old=active;active=null;
        // Evalúa «(old != null)» para decidir si entra en la rama. Llama a old.close() y libera el recurso.
        if(old!=null)old.close();
        // Evalúa «(camera != null)» para decidir si entra en la rama. Llama a camera.release() y libera el
        // recurso del dispositivo. Actualiza camera con «null».
        if(camera!=null){camera.release();camera=null;}
        // Llama a home(message).
        home(message);
    // Cierra el bloque o la expresión de stop.
    }
    // onBackPressed — Interrumpe la conexión activa o delega la navegación en Android.
    // Sin parámetros explícitos.
    // Llamadas posibles → stop, ip.isAttachedToWindow, home, super.onBackPressed.
    // Finaliza sin devolver un valor (void).
    // Evalúa «(active != null)» para decidir si entra en la rama. Llama a stop("Sesi/u00f3n cerrada."). Evalúa
    // «(ip != null && ip.isAttachedToWindow())» para decidir si entra en la rama. Llama a
    // ip.isAttachedToWindow(). Llama a home("Elige tu PC."). Llama a super.onBackPressed().
    public void onBackPressed(){if(active!=null)stop("Sesión cerrada.");else if(ip!=null && ip.isAttachedToWindow())home("Elige tu PC.");else super.onBackPressed();}
    // onPause — Cierra una sesión activa cuando la actividad pierde el primer plano.
    // Sin parámetros explícitos.
    // Llamadas posibles → stop, super.onPause.
    // Finaliza sin devolver un valor (void).
    // Evalúa «(active != null)» para decidir si entra en la rama. Llama a stop("Sesi/u00f3n cerrada."). Llama
    // a super.onPause().
    protected void onPause(){if(active!=null)stop("Sesión cerrada.");super.onPause();}
    // onDestroy — Libera el servicio de actualizaciones y las tareas pendientes al destruir la pantalla.
    // Sin parámetros explícitos.
    // Llamadas posibles → updates.close, cancelSearch, ui.removeCallbacksAndMessages, worker.shutdownNow,
    // super.onDestroy.
    // Finaliza sin devolver un valor (void).
    // Llama a updates.close() y libera el recurso. Llama a cancelSearch(). Llama a
    // ui.removeCallbacksAndMessages(null). Llama a worker.shutdownNow(). Llama a super.onDestroy().
    protected void onDestroy(){updates.close();cancelSearch();ui.removeCallbacksAndMessages(null);worker.shutdownNow();super.onDestroy();}
// Cierra el bloque o la expresión de Main.
}
