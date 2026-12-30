package co.visualcontrol.mobile;

import android.graphics.*;
import android.view.View;
import android.content.Context;
import org.json.*;

// Superpone los datos que devuelve el PC sobre la vista de la cámara.
final class Hud extends View {
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private JSONObject data;
    private static final int[][] paths = {{0,1,2,3,4},{0,5,6,7,8},{5,9,10,11,12},
                                          {9,13,14,15,16},{13,17,18,19,20},{17,0}};
    // Inicializa Hud vinculándolo con la pantalla Android que lo creó.
    Hud(Context context) { super(context); }
    // Guarda los datos devueltos por el PC y solicita repintar la capa.
    void update(JSONObject value) { data=value; invalidate(); }

    // Dibuja las referencias del escritorio con las dimensiones reales del lienzo.
    protected void onDraw(Canvas canvas) {
        if (data==null) return;
        float w=getWidth(), h=getHeight(), d=getResources().getDisplayMetrics().density;
        try {
            JSONArray r=data.getJSONArray("rect");
            float x=(float)r.getDouble(0)*w, y=(float)r.getDouble(1)*h;
            float width=(float)r.getDouble(2)*w, height=(float)r.getDouble(3)*h;
            paint.setStrokeWidth(2*d);
            paint.setColor(0xff9c8bee);
            paint.setStyle(Paint.Style.STROKE);
            canvas.drawRect(x,y,x+width,y+height,paint);
            JSONArray nodes=data.getJSONArray("nodes");
            for(int i=0;i<nodes.length();i++){
                paint.setColor(i==0?0xffcbbaff:0xfffddd37);
                JSONArray hand=nodes.getJSONArray(i);
                for(int[] path:paths){
                    float a=0,b=0;
                    for(int j=0;j<path.length;j++){
                        JSONArray pt=hand.getJSONArray(path[j]);
                        float u=(float)pt.getDouble(0)*w, v=(float)pt.getDouble(1)*h;
                        if(j>0)canvas.drawLine(a,b,u,v,paint);
                        canvas.drawCircle(u,v,2*d,paint);
                        a=u;b=v;
                    }
                }
            }
            JSONArray cursor=data.optJSONArray("cursor");
            if(cursor!=null){
                float cx=x+width*(float)cursor.getDouble(0), cy=y+height*(float)cursor.getDouble(1);
                paint.setColor(Color.BLACK);
                paint.setStrokeWidth(5*d);
                canvas.drawCircle(cx,cy,9*d,paint);
                paint.setColor(Color.WHITE);
                paint.setStrokeWidth(2*d);
                canvas.drawCircle(cx,cy,9*d,paint);
                paint.setStyle(Paint.Style.FILL);
                canvas.drawCircle(cx,cy,3*d,paint);
            }
        } catch(JSONException ignored) {}
    }
}
