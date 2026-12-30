package co.visualcontrol.mobile;

import android.app.*;
import android.bluetooth.*;
import android.content.pm.PackageManager;
import android.graphics.*;
import android.hardware.Camera;
import android.os.*;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;
import java.util.concurrent.*;
import org.json.*;

@SuppressWarnings("deprecation")
public class Main extends Activity {
    private static final int LILAC=0xff9c8bee, DARK=0xff414152, MENU=0xff68687d, GOLD=0xfffddd37, SHADOW=0xff921f17;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final Handler ui=new Handler(Looper.getMainLooper());
    private final Updates updates = new Updates(this);
    private Link active;
    private Camera camera;
    private EditText ip;
    private LinearLayout devices;
    private Future<?> search;
    private int generation;
    private String host;
    private Runnable expiry;
    private TextView modeBadge, windowBadge;
    private TextView note, state;
    private Hud hud;
    private FrameLayout viewport;
    private boolean bluetooth;
    private int width,height,rotation;

    int dp(int x){ return Math.round(x*getResources().getDisplayMetrics().density); }
    TextView label(String text,int size,int color){
        TextView v=new TextView(this);
        v.setText(text); v.setTextSize(size); v.setTextColor(color);
        v.setPadding(dp(8),dp(6),dp(8),dp(6));
        return v;
    }
    android.graphics.drawable.GradientDrawable tile(int color,int radius){
        android.graphics.drawable.GradientDrawable shape=new android.graphics.drawable.GradientDrawable();
        shape.setCornerRadius(dp(radius));shape.setColor(color);
        return shape;
    }
    Button button(String text,View.OnClickListener listener){
        Button b=new Button(this);
        b.setAllCaps(false); b.setText(text); b.setTextSize(16);
        b.setTypeface(Typeface.DEFAULT_BOLD); b.setTextColor(GOLD);
        b.setMinHeight(dp(52)); b.setPadding(dp(15),dp(8),dp(15),dp(8));
        b.setBackground(new android.graphics.drawable.RippleDrawable(
            android.content.res.ColorStateList.valueOf(0x409c8bee),tile(MENU,15),null));
        if(Build.VERSION.SDK_INT>=28)b.setOutlineSpotShadowColor(SHADOW);
        b.setOnClickListener(listener);
        return b;
    }
    LinearLayout column(){
        LinearLayout box=new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        return box;
    }
    void add(LinearLayout box,View view){
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);
        lp.topMargin=dp(10);box.addView(view,lp);
    }
    EditText field(String hint){
        EditText v=new EditText(this);
        v.setHint(hint);v.setSingleLine(true);v.setTextColor(Color.WHITE);
        v.setHintTextColor(0xffe0dafc);v.setSaveEnabled(false);
        v.setPadding(dp(14),dp(12),dp(14),dp(12));v.setBackground(tile(0xff30303f,14));
        v.setInputType(android.text.InputType.TYPE_CLASS_NUMBER);
        v.setImeOptions(android.view.inputmethod.EditorInfo.IME_ACTION_DONE);
        return v;
    }
    void screen(View root){
        if(Build.VERSION.SDK_INT>=35){
            root.setOnApplyWindowInsetsListener((v,insets)->{
                android.graphics.Insets bars=insets.getInsets(WindowInsets.Type.systemBars() |
                    WindowInsets.Type.displayCutout() | WindowInsets.Type.ime());
                v.setPadding(bars.left,bars.top,bars.right,bars.bottom);
                return insets;
            });
        }
        setContentView(root);
    }
    LinearLayout panel(String title,String message){
        LinearLayout root=new LinearLayout(this);
        root.setBackground(new android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{LILAC,DARK}));
        LinearLayout brand=column();brand.setGravity(Gravity.CENTER);
        ImageView logo=new ImageView(this);
        logo.setImageResource(R.drawable.brand);
        brand.addView(logo,new LinearLayout.LayoutParams(dp(103),dp(103)));
        TextView name=label("Visual Control",21,Color.WHITE);
        name.setTypeface(Typeface.DEFAULT_BOLD);name.setGravity(Gravity.CENTER);
        brand.addView(name);
        root.addView(brand,new LinearLayout.LayoutParams(0,-1,1));
        ScrollView scroll=new ScrollView(this);scroll.setBackground(tile(DARK,24));
        LinearLayout box=column();box.setPadding(dp(20),dp(12),dp(20),dp(20));
        TextView header=label(title,23,Color.WHITE);header.setTypeface(Typeface.DEFAULT_BOLD);
        box.addView(header);
        note=label(message,16,0xffeeeaff);box.addView(note);
        scroll.addView(box);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-1,2);
        lp.setMargins(0,dp(12),dp(14),dp(12));root.addView(scroll,lp);
        screen(root);return box;
    }
    protected void onCreate(Bundle b){
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        home("En el PC, abre Celular y pulsa Recibir por Wi-Fi.");
        if (b == null) updates.checkOnLaunch();
    }
    void cancelSearch(){
        generation++;
        if(search!=null)search.cancel(true);
    }
    void home(String message){
        cancelSearch();
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        LinearLayout box=panel("Elige tu PC",message);
        devices=column();box.addView(devices);
        TextView summary=label("Buscando equipos…",15,GOLD);box.addView(summary);
        add(box,button("Buscar de nuevo",v->home("Conecta ambos equipos a la misma red Wi-Fi.")));
        add(box,button("IP manual",v->manual()));
        add(box,button("Bluetooth",v->choose(true)));
        Button update = button("Buscar actualizaciones", v -> {});
        add(box, update);
        updates.attach(update);
        scan(generation,summary);
    }
    void scan(int ticket, TextView summary){
        if(ticket!=generation || isFinishing() || isDestroyed())return;
        search=worker.submit(()->{
            try {
                Discovery.scan((name,address)->ui.post(()->{
                    if(ticket!=generation)return;
                    add(devices,button(name+"   ·   Conectar",v->{host=address;choose(false);}));
                    summary.setText("Equipo disponible por Wi-Fi");
                }));
            }catch(IOException | SecurityException ignored){}
            ui.post(()->{
                if(ticket!=generation || devices.getChildCount()!=0)return;
                summary.setText("Sin equipos. Revisa la red, la VPN o usa IP manual.");
                ui.postDelayed(()->{if(summary.isShown())scan(ticket,summary);},2500);
            });
        });
    }
    void manual(){
        cancelSearch();
        LinearLayout box=panel("IP manual","Escribe la dirección Wi-Fi del panel Celular.");
        ip=field("192.168.1.10");ip.setKeyListener(android.text.method.DigitsKeyListener.getInstance("0123456789."));
        ip.setText(getPreferences(0).getString("ip",""));add(box,ip);
        add(box,button("Conectar",v->{
            host=ip.getText().toString().trim();
            if(!android.util.Patterns.IP_ADDRESS.matcher(host).matches()){
                note.setText("Revisa la dirección IP del PC.");return;
            }
            choose(false);
        }));
        add(box,button("Volver",v->home("Elige el equipo que quieres conectar.")));
    }
    void choose(boolean bt){
        bluetooth=bt;
        ArrayList<String> permissions=new ArrayList<>();
        permissions.add("android.permission.CAMERA");
        if(bt&&Build.VERSION.SDK_INT>=31) permissions.add("android.permission.BLUETOOTH_CONNECT");
        permissions.removeIf(p->checkSelfPermission(p)==PackageManager.PERMISSION_GRANTED);
        if(!permissions.isEmpty()){
            requestPermissions(permissions.toArray(new String[0]),1);return;
        }
        if(!bt){connect(null);return;}
        BluetoothAdapter adapter=BluetoothAdapter.getDefaultAdapter();
        if(adapter==null||!adapter.isEnabled()){note.setText("Activa Bluetooth.");return;}
        List<BluetoothDevice> paired=new ArrayList<>(adapter.getBondedDevices());
        if(paired.isEmpty()){note.setText("Vincula el PC desde Ajustes de Bluetooth.");return;}
        String[] names=new String[paired.size()];
        for(int i=0;i<names.length;i++)names[i]=paired.get(i).getName()+" · "+paired.get(i).getAddress();
        new AlertDialog.Builder(this).setTitle("Selecciona el PC vinculado")
            .setItems(names,(dialog,i)->connect(paired.get(i))).show();
    }
    public void onRequestPermissionsResult(int id,String[] names,int[] grants){
        if(grants.length==0)return;
        for(int g:grants)if(g!=0){note.setText("Permiso denegado. Revisa los ajustes de la aplicación.");return;}
        choose(bluetooth);
    }
    void connect(BluetoothDevice device){
        cancelSearch();
        if(device==null)getPreferences(0).edit().putString("ip",host).apply();
        Link link=new Link();active=link;
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        LinearLayout box=panel("Conectando…","Espera a que aparezca el número en el PC.");
        add(box,button("Cancelar",v->stop("Conexión cancelada.")));
        expire(link,15000,box);
        worker.execute(()->{
            try{
                link.open(host,device);
                ui.post(()->{if(active==link)verify(link);});
            }catch(Exception e){fail(link,e);}
        });
    }
    void expire(Link link,long millis,View page){
        if(expiry!=null)ui.removeCallbacks(expiry);
        expiry=()->{
            if(active==link && page.isAttachedToWindow())stop("Tiempo agotado. Vuelve a pulsar Recibir en el PC.");
        };
        ui.postDelayed(expiry,millis);
    }
    void verify(Link link){
        LinearLayout box=panel("1 de 2   ·   Código del PC","Escribe las cuatro cifras que ves en el computador.");
        EditText code=field("0000");
        code.setFilters(new android.text.InputFilter[]{new android.text.InputFilter.LengthFilter(4)});
        code.setTextSize(26);code.setLetterSpacing(.2f);code.setGravity(Gravity.CENTER);add(box,code);
        Button next=button("Continuar",v->{
            if(active!=link || !box.isAttachedToWindow())return;
            if(code.length()!=4){note.setText("Escribe cuatro cifras.");return;}
            String second=link.check(code.getText().toString());
            code.setText("");
            if(second==null){stop("Número incorrecto. Pulsa Recibir otra vez en el PC.");return;}
            ((android.view.inputmethod.InputMethodManager)getSystemService(INPUT_METHOD_SERVICE))
                .hideSoftInputFromWindow(code.getWindowToken(),0);
            LinearLayout wait=panel("2 de 2   ·   Código del celular","Escribe este número en el PC y pulsa Conectar.");
            TextView digits=label(second,40,GOLD);
            digits.setGravity(Gravity.CENTER);digits.setTypeface(Typeface.DEFAULT_BOLD);digits.setLetterSpacing(.18f);
            add(wait,digits);add(wait,button("Cancelar",b->stop("Conexión cancelada.")));
            expire(link,125000,wait);
            worker.execute(()->{
                try{
                    link.confirm();
                    ui.post(()->{if(active==link)cameraPage(link);});
                }catch(Exception e){fail(link,e);}
            });
        });
        add(box,next);
        code.setOnEditorActionListener((v,id,event)->{next.performClick();return true;});
        add(box,button("Cancelar",v->stop("Conexión cancelada.")));
        expire(link,120000,box);
    }
    void cameraPage(Link link){
        ui.removeCallbacks(expiry);expiry=null;
        LinearLayout root=new LinearLayout(this);root.setBackgroundColor(DARK);
        viewport=new FrameLayout(this);root.addView(viewport,new LinearLayout.LayoutParams(0,-1,1));
        LinearLayout sidebar=new LinearLayout(this);sidebar.setOrientation(LinearLayout.VERTICAL);
        sidebar.setPadding(dp(6),dp(26),dp(10),dp(18));
        sidebar.addView(label(bluetooth?"Bluetooth":"Wi-Fi",14,GOLD));
        state=label("Conectando…",15,Color.WHITE);
        ScrollView info=new ScrollView(this); info.addView(state);
        sidebar.addView(info,new LinearLayout.LayoutParams(-1,0,1));
        sidebar.addView(button("Desconectar",v->stop("Sesión cerrada.")));
        root.addView(sidebar,new LinearLayout.LayoutParams(dp(170),-1));
        screen(root);
        viewport.post(()->{if(active==link)startCamera(link);});
        ui.postDelayed(new Runnable(){
            public void run(){
                if(active!=link)return;
                if(SystemClock.elapsedRealtime()-link.last>12000)stop("Sin respuesta del PC. Reinicia la conexión.");
                else ui.postDelayed(this,1000);
            }
        },1000);
    }
    void startCamera(Link link){
        try{
            Camera.CameraInfo info=new Camera.CameraInfo();
            int id=0;
            for(;id<Camera.getNumberOfCameras();id++){
                Camera.getCameraInfo(id,info);
                if(info.facing==Camera.CameraInfo.CAMERA_FACING_FRONT)break;
            }
            camera=Camera.open(id);
            rotation=(info.orientation/90+getWindowManager().getDefaultDisplay().getRotation())%4;
            camera.setDisplayOrientation((360-90*rotation)%360);
            Camera.Parameters params=camera.getParameters();
            int target=bluetooth?320:640, best=Integer.MAX_VALUE;
            for(Camera.Size size:params.getSupportedPreviewSizes()){
                int cost=Math.abs(size.width-target)+Math.abs(size.height-target*3/4);
                if(cost<best){best=cost;width=size.width;height=size.height;}
            }
            params.setPreviewSize(width,height); params.setPreviewFormat(ImageFormat.NV21);
            camera.setParameters(params);
            SurfaceView view=new SurfaceView(this);
            hud=new Hud(this);
            int w=rotation%2==0?width:height, h=rotation%2==0?height:width;
            float scale=Math.min(viewport.getWidth()/(float)w,viewport.getHeight()/(float)h);
            FrameLayout.LayoutParams fit=new FrameLayout.LayoutParams(Math.round(w*scale),Math.round(h*scale),Gravity.CENTER);
            view.getHolder().addCallback(new SurfaceHolder.Callback(){
                public void surfaceCreated(SurfaceHolder holder){
                    if(active!=link)return;
                    try{ camera.setPreviewDisplay(holder);camera.startPreview();next(link); }
                    catch(Exception e){fail(link,e);}
                }
                public void surfaceChanged(SurfaceHolder holder,int format,int w,int h){}
                public void surfaceDestroyed(SurfaceHolder holder){if(active==link)stop("Cámara cerrada.");}
            });
            viewport.addView(view,fit);viewport.addView(hud,fit);
            LinearLayout badge=column();badge.setBackground(tile(0xc8414152,16));
            modeBadge=label("Cámara",16,GOLD);modeBadge.setTypeface(Typeface.DEFAULT_BOLD);
            windowBadge=label("",14,Color.WHITE);windowBadge.setSingleLine(true);
            windowBadge.setEllipsize(android.text.TextUtils.TruncateAt.END);
            badge.addView(modeBadge);badge.addView(windowBadge);
            FrameLayout.LayoutParams pos=new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.CENTER_HORIZONTAL);
            pos.setMargins(dp(12),dp(10),dp(12),0);viewport.addView(badge,pos);
        }catch(Exception e){fail(link,e);}
    }
    void next(Link link){
        if(active!=link)return;
        camera.setOneShotPreviewCallback((bytes,cam)->{
            if(active!=link)return;
            int w=width,h=height,r=rotation,quality=bluetooth?38:72;
            worker.execute(()->{
                try{
                    ByteArrayOutputStream jpeg=new ByteArrayOutputStream();
                    jpeg.write(r);
                    YuvImage image=new YuvImage(bytes,ImageFormat.NV21,w,h,null);
                    if(!image.compressToJpeg(new Rect(0,0,w,h),quality,jpeg))throw new IOException();
                    JSONObject data=link.frame(jpeg.toByteArray());
                    ui.post(()->{if(active==link){show(data);next(link);}});
                }catch(Exception e){fail(link,e);}
            });
        });
    }
    String value(JSONObject data,String key){
        return data.isNull(key)?"":data.optString(key);
    }
    void show(JSONObject data){
        hud.update(data);
        String mode=data.optString("mode");
        switch(mode){
            case "mouse":mode="Mouse";break;
            case "cad":mode="Visor 3D";break;
            case "home":mode="Inicio";break;
            case "keyboard":mode="Teclado";break;
            case "paused":mode="Pausa";break;
            case "lsc":mode=data.optBoolean("typing")?"LSC · Escritura":"LSC";break;
            case "multimedia":
                String sub=data.optString("sub");
                mode="Multimedia · "+("arrows".equals(sub)?"Flechas":"player".equals(sub)?"Reproductor":
                    "volume".equals(data.optString("side"))?"Volumen":"brightness".equals(data.optString("side"))?"Brillo":"Niveles");break;
        }
        boolean locked=data.optBoolean("protected");
        modeBadge.setText((data.optBoolean("testing")?"Prueba · ":"")+mode);
        String title=value(data,"window");
        windowBadge.setText(locked?"Escritorio protegido":title.isEmpty()?"Sin título disponible":title);
        JSONArray screen=data.optJSONArray("screen");
        JSONObject c=data.optJSONObject("clicks");
        String clicks=c==null?"":"\nIzq "+c.optInt("left")+"   Der "+c.optInt("right");
        state.setText((data.optBoolean("testing")?"PRUEBA\n":"")+mode+"\n"+screen.optInt(0)+" × "+screen.optInt(1)
            +"\n"+data.optString("fps")+" FPS\n"+clicks+"\n"+value(data,"action")
            +"\n"+value(data,data.isNull("letter")?"candidate":"letter")+" "+value(data,"progress")
            +"\n"+value(data,"level_hint")+"\n"+value(data,"detail"));
    }
    void fail(Link link,Exception e){
        ui.post(()->{if(active==link)stop("Se interrumpió la conexión. Revisa los números y pulsa Recibir en el PC.");});
    }
    void stop(String message){
        if(expiry!=null){ui.removeCallbacks(expiry);expiry=null;}
        Link old=active;active=null;
        if(old!=null)old.close();
        if(camera!=null){camera.release();camera=null;}
        home(message);
    }
    public void onBackPressed(){if(active!=null)stop("Sesión cerrada.");else if(ip!=null && ip.isAttachedToWindow())home("Elige tu PC.");else super.onBackPressed();}
    protected void onPause(){if(active!=null)stop("Sesión cerrada.");super.onPause();}
    protected void onDestroy(){updates.close();cancelSearch();ui.removeCallbacksAndMessages(null);worker.shutdownNow();super.onDestroy();}
}
