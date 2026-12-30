// Asocia la clase al espacio de nombres de la aplicación.
package co.visualcontrol.mobile;

// Hace disponible en el archivo «android.graphics.*».
import android.graphics.*;
// Hace disponible en el archivo «android.view.View».
import android.view.View;
// Hace disponible en el archivo «android.content.Context».
import android.content.Context;
// Hace disponible en el archivo «org.json.*».
import org.json.*;

// Hud — Superpone los datos que devuelve el PC sobre la vista de la cámara.
final class Hud extends View {
    // Inicializa paint con «new Paint(Paint.ANTI_ALIAS_FLAG)». Crea una instancia de
    // Paint(Paint.ANTI_ALIAS_FLAG).
    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    // Reserva en la clase el campo «data» que conservará estado entre llamadas.
    private JSONObject data;
    // Inicializa paths con «{{0, 1, 2, 3, 4}, {0, 5, 6, 7, 8}, {5, 9, 10, 11, 12}, {9, 13, 14…».
    private static final int[][] paths = {{0,1,2,3,4},{0,5,6,7,8},{5,9,10,11,12},
                                          // Continúa la declaración o llamada de Hud en la línea anterior.
                                          {9,13,14,15,16},{13,17,18,19,20},{17,0}};
    // Hud — Inicializa Hud vinculándolo con la pantalla Android que lo creó.
    // Parámetros → Context context indica contexto Android de la vista.
    // Llamadas posibles → super.
    // Constructor que inicializa la instancia.
    // Llama a super(context).
    Hud(Context context) { super(context); }
    // update — Guarda los datos devueltos por el PC y solicita repintar la capa.
    // Parámetros → JSONObject value indica datos que debe dibujar el indicador.
    // Llamadas posibles → invalidate.
    // Finaliza sin devolver un valor (void).
    // Actualiza data con «value». Llama a invalidate() y solicita que se repinte la vista.
    void update(JSONObject value) { data=value; invalidate(); }

    // onDraw — Dibuja las referencias del escritorio con las dimensiones reales del lienzo.
    // Parámetros → Canvas canvas indica superficie en la que se pinta.
    // Llamadas posibles → getWidth, getHeight, getResources().getDisplayMetrics, getResources,
    // data.getJSONArray, r.getDouble, paint.setStrokeWidth, paint.setColor, paint.setStyle, canvas.drawRect,
    // nodes.length, nodes.getJSONArray, hand.getJSONArray, pt.getDouble, canvas.drawLine, canvas.drawCircle,
    // data.optJSONArray, cursor.getDouble.
    // Finaliza sin devolver un valor (void).
    protected void onDraw(Canvas canvas) {
        // Evalúa «(data == null)» para decidir si entra en la rama. Sale de la función.
        if (data==null) return;
        // Inicializa w con «getWidth()». Llama a getWidth(). Inicializa h con «getHeight()». Llama a
        // getHeight(). Inicializa d con «getResources().getDisplayMetrics().density». Llama a
        // getResources().getDisplayMetrics(). Llama a getResources().
        float w=getWidth(), h=getHeight(), d=getResources().getDisplayMetrics().density;
        // Delimita operaciones con tratamiento local de errores.
        try {
            // Inicializa r con «data.getJSONArray("rect")». Llama a data.getJSONArray("rect").
            JSONArray r=data.getJSONArray("rect");
            // Inicializa x con «(float)r.getDouble(0) * w». Llama a r.getDouble(0). Inicializa y con
            // «(float)r.getDouble(1) * h». Llama a r.getDouble(1).
            float x=(float)r.getDouble(0)*w, y=(float)r.getDouble(1)*h;
            // Inicializa width con «(float)r.getDouble(2) * w». Llama a r.getDouble(2). Inicializa height con
            // «(float)r.getDouble(3) * h». Llama a r.getDouble(3).
            float width=(float)r.getDouble(2)*w, height=(float)r.getDouble(3)*h;
            // Llama a paint.setStrokeWidth(2 * d).
            paint.setStrokeWidth(2*d);
            // Llama a paint.setColor(-6517778).
            paint.setColor(0xff9c8bee);
            // Llama a paint.setStyle(Paint.Style.STROKE).
            paint.setStyle(Paint.Style.STROKE);
            // Llama a canvas.drawRect(x,y,x + width,y + height,paint).
            canvas.drawRect(x,y,x+width,y+height,paint);
            // Inicializa nodes con «data.getJSONArray("nodes")». Llama a data.getJSONArray("nodes").
            JSONArray nodes=data.getJSONArray("nodes");
            // Inicializa i con «0». Llama a nodes.length().
            for(int i=0;i<nodes.length();i++){
                // Llama a paint.setColor(i == 0 ? -3425537 : -139977).
                paint.setColor(i==0?0xffcbbaff:0xfffddd37);
                // Inicializa hand con «nodes.getJSONArray(i)». Llama a nodes.getJSONArray(i).
                JSONArray hand=nodes.getJSONArray(i);
                // Comprueba «for(int[] path:paths)» para decidir la ejecución de este bloque.
                for(int[] path:paths){
                    // Inicializa a con «0». Inicializa b con «0».
                    float a=0,b=0;
                    // Inicializa j con «0».
                    for(int j=0;j<path.length;j++){
                        // Inicializa pt con «hand.getJSONArray(path[j])». Llama a hand.getJSONArray(path[j]).
                        JSONArray pt=hand.getJSONArray(path[j]);
                        // Inicializa u con «(float)pt.getDouble(0) * w». Llama a pt.getDouble(0). Inicializa v
                        // con «(float)pt.getDouble(1) * h». Llama a pt.getDouble(1).
                        float u=(float)pt.getDouble(0)*w, v=(float)pt.getDouble(1)*h;
                        // Evalúa «(j > 0)» para decidir si entra en la rama. Llama a
                        // canvas.drawLine(a,b,u,v,paint) y traza una línea entre los extremos.
                        if(j>0)canvas.drawLine(a,b,u,v,paint);
                        // Llama a canvas.drawCircle(u,v,2 * d,paint) y dibuja un punto de referencia.
                        canvas.drawCircle(u,v,2*d,paint);
                        // Actualiza a con «u». Actualiza b con «v».
                        a=u;b=v;
                    // Cierra el bloque o la expresión de onDraw.
                    }
                // Cierra el bloque o la expresión de onDraw.
                }
            // Cierra el bloque o la expresión de onDraw.
            }
            // Inicializa cursor con «data.optJSONArray("cursor")». Llama a data.optJSONArray("cursor").
            JSONArray cursor=data.optJSONArray("cursor");
            // Evalúa «(cursor != null)» para decidir si entra en la rama.
            if(cursor!=null){
                // Inicializa cx con «x + width * (float)cursor.getDouble(0)». Llama a cursor.getDouble(0).
                // Inicializa cy con «y + height * (float)cursor.getDouble(1)». Llama a cursor.getDouble(1).
                float cx=x+width*(float)cursor.getDouble(0), cy=y+height*(float)cursor.getDouble(1);
                // Llama a paint.setColor(Color.BLACK).
                paint.setColor(Color.BLACK);
                // Llama a paint.setStrokeWidth(5 * d).
                paint.setStrokeWidth(5*d);
                // Llama a canvas.drawCircle(cx,cy,9 * d,paint) y dibuja un punto de referencia.
                canvas.drawCircle(cx,cy,9*d,paint);
                // Llama a paint.setColor(Color.WHITE).
                paint.setColor(Color.WHITE);
                // Llama a paint.setStrokeWidth(2 * d).
                paint.setStrokeWidth(2*d);
                // Llama a canvas.drawCircle(cx,cy,9 * d,paint) y dibuja un punto de referencia.
                canvas.drawCircle(cx,cy,9*d,paint);
                // Llama a paint.setStyle(Paint.Style.FILL).
                paint.setStyle(Paint.Style.FILL);
                // Llama a canvas.drawCircle(cx,cy,3 * d,paint) y dibuja un punto de referencia.
                canvas.drawCircle(cx,cy,3*d,paint);
            // Cierra el bloque o la expresión de onDraw.
            }
        // Procesa el error de la operación protegida.
        } catch(JSONException ignored) {}
    // Cierra el bloque o la expresión de onDraw.
    }
// Cierra el bloque o la expresión de Hud.
}
