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
    private static final int MINT=0xff92f3d0, DARK=0xff191926;
    private final ExecutorService worker=Executors.newSingleThreadExecutor();
    private final Handler ui=new Handler(Looper.getMainLooper());
    private Link active;
    private Camera camera;
    private EditText ip, code;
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
    Button button(String text,View.OnClickListener listener){
        Button b=new Button(this);
        b.setText(text); b.setAllCaps(false); b.setTextColor(DARK);
        b.setBackgroundTintList(android.content.res.ColorStateList.valueOf(MINT));
        b.setOnClickListener(listener);
        return b;
    }
    EditText field(String hint){
        EditText v=new EditText(this);
        v.setHint(hint); v.setSingleLine(true); v.setTextColor(Color.WHITE);
        v.setInputType(android.text.InputType.TYPE_CLASS_TEXT |
            android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS |
            android.text.InputType.TYPE_TEXT_VARIATION_VISIBLE_PASSWORD);
        v.setSaveEnabled(false);
        return v;
    }
    protected void onCreate(Bundle b){
        super.onCreate(b);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        home("Abre Celular en el PC y elige una conexión.");
    }
    void home(String message){
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        ScrollView scroll=new ScrollView(this);
        scroll.setBackgroundColor(DARK);
        LinearLayout box=new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(42),dp(22),dp(42),dp(28));
        box.addView(label("Visual Control   /   Cámara",25,MINT));
        note=label(message,15,Color.WHITE); box.addView(note);
        ip=field("IP del PC  ·  solo Wi-Fi");
        ip.setText(getPreferences(0).getString("ip",""));
        code=field("Código del PC  ·  16 caracteres");
        box.addView(ip); box.addView(code);
        LinearLayout row=new LinearLayout(this);
        row.addView(button("Wi-Fi",v->choose(false)),new LinearLayout.LayoutParams(0,-2,1));
        row.addView(button("Bluetooth",v->choose(true)),new LinearLayout.LayoutParams(0,-2,1));
        box.addView(row);
        box.addView(label("La cámara frontal se detiene al salir. Solo el PC conectado procesa los gestos.",13,0xffc0bdd1));
        scroll.addView(box);
        setContentView(scroll);
    }
    String token(){return code.getText().toString().replace(" ","").toUpperCase(Locale.ROOT);}
    void choose(boolean bt){
        bluetooth=bt;
        if(!token().matches("[A-HJ-NP-Z2-9]{16}")){
            note.setText("Revisa los cuatro grupos del código.");return;
        }
        if(!bt&&!android.util.Patterns.IP_ADDRESS.matcher(ip.getText().toString().trim()).matches()){
            note.setText("Escribe la dirección IP que muestra el PC.");return;
        }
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
        String host=ip.getText().toString().trim(), secret=token();
        if(device==null)getPreferences(0).edit().putString("ip",host).apply();
        code.setText("");
        Link link=new Link();
        active=link;
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        LinearLayout root=new LinearLayout(this);root.setBackgroundColor(DARK);
        viewport=new FrameLayout(this);root.addView(viewport,new LinearLayout.LayoutParams(0,-1,1));
        LinearLayout sidebar=new LinearLayout(this);sidebar.setOrientation(LinearLayout.VERTICAL);
        sidebar.setPadding(dp(6),dp(26),dp(10),dp(18));
        sidebar.addView(label(bluetooth?"Bluetooth":"Wi-Fi",14,MINT));
        state=label("Conectando…",15,Color.WHITE);
        ScrollView info=new ScrollView(this); info.addView(state);
        sidebar.addView(info,new LinearLayout.LayoutParams(-1,0,1));
        sidebar.addView(button("Desconectar",v->stop("Sesión cerrada.")));
        root.addView(sidebar,new LinearLayout.LayoutParams(dp(170),-1));
        if(Build.VERSION.SDK_INT>=35){
            root.setOnApplyWindowInsetsListener((v,insets)->{
                android.graphics.Insets bars=insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                v.setPadding(bars.left,bars.top,bars.right,bars.bottom);
                return insets;
            });
        }
        setContentView(root);
        ui.postDelayed(new Runnable(){
            public void run(){
                if(active!=link)return;
                if(SystemClock.elapsedRealtime()-link.last>12000)stop("Sin respuesta del PC. Reinicia la conexión.");
                else ui.postDelayed(this,1000);
            }
        },1000);
        worker.execute(()->{
            try{
                link.open(host,device,secret);
                ui.post(()->{if(active==link)viewport.post(()->{if(active==link)startCamera(link);});});
            }catch(Exception e){fail(link,e);}
        });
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
            case "home":mode="Inicio";break;
            case "keyboard":mode="Teclado";break;
            case "paused":mode="Pausa";break;
            case "lsc":mode=data.optBoolean("typing")?"LSC · Escritura":"LSC";break;
            case "multimedia":mode="arrows".equals(data.optString("sub"))?"Flechas":"Multimedia";break;
        }
        JSONArray screen=data.optJSONArray("screen");
        JSONObject c=data.optJSONObject("clicks");
        String clicks=c==null?"":"\nIzq "+c.optInt("left")+"   Der "+c.optInt("right");
        state.setText((data.optBoolean("testing")?"PRUEBA\n":"")+mode+"\n"+screen.optInt(0)+" × "+screen.optInt(1)
            +"\n"+data.optString("fps")+" FPS\n"+clicks+"\n"+value(data,"action")
            +"\n"+value(data,data.isNull("letter")?"candidate":"letter")+" "+value(data,"progress")
            +"\n"+value(data,"detail"));
    }
    void fail(Link link,Exception e){
        ui.post(()->{if(active==link)stop("Revisa el código y la conexión en el PC. "+e.getClass().getSimpleName());});
    }
    void stop(String message){
        Link old=active;active=null;
        if(old!=null)old.close();
        if(camera!=null){camera.release();camera=null;}
        home(message);
    }
    public void onBackPressed(){if(active!=null)stop("Sesión cerrada.");else super.onBackPressed();}
    protected void onPause(){if(active!=null)stop("Sesión cerrada.");super.onPause();}
    protected void onDestroy(){worker.shutdownNow();super.onDestroy();}
}
