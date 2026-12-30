// Asocia la clase al espacio de nombres de la aplicación.
package co.visualcontrol.mobile;

// Hace disponible en el archivo «android.app.AlertDialog».
import android.app.AlertDialog;
// Hace disponible en el archivo «android.content.*».
import android.content.*;
// Hace disponible en el archivo «android.content.pm.PackageInfo».
import android.content.pm.PackageInfo;
// Hace disponible en el archivo «android.net.Uri».
import android.net.Uri;
// Hace disponible en el archivo «android.os.Build».
import android.os.Build;
// Hace disponible en el archivo «android.net.ConnectivityManager».
import android.net.ConnectivityManager;
// Hace disponible en el archivo «android.net.Network».
import android.net.Network;
// Hace disponible en el archivo «android.net.NetworkCapabilities».
import android.net.NetworkCapabilities;
// Hace disponible en el archivo «android.widget.Button».
import android.widget.Button;
// Hace disponible en el archivo «android.widget.Toast».
import android.widget.Toast;
// Hace disponible en el archivo «java.io.*».
import java.io.*;
// Hace disponible en el archivo «java.net.URL».
import java.net.URL;
// Hace disponible en el archivo «java.util.concurrent.ExecutorService».
import java.util.concurrent.ExecutorService;
// Hace disponible en el archivo «java.util.concurrent.Executors».
import java.util.concurrent.Executors;
// Hace disponible en el archivo «javax.net.ssl.HttpsURLConnection».
import javax.net.ssl.HttpsURLConnection;
// Hace disponible en el archivo «org.json.JSONObject».
import org.json.JSONObject;

// Nota del código original. Independiente del hilo de cámara y del descubrimiento local.
/** Independiente del hilo de cámara y del descubrimiento local. */
// Updates — Consulta y ofrece versiones para el teléfono.
final class Updates {
    // Inicializa FEED con «"https://raw.githubusercontent.com/Guachi19/Visual_Control/main/r…».
    private static final String FEED =
        // Continúa la declaración o llamada de Updates en la línea anterior.
        "https://raw.githubusercontent.com/Guachi19/Visual_Control/main/release/updates.json";
    // Reserva en la clase el campo «activity» que conservará estado entre llamadas.
    private final Main activity;
    // Inicializa network con «Executors.newSingleThreadExecutor()». Llama a
    // Executors.newSingleThreadExecutor().
    private final ExecutorService network = Executors.newSingleThreadExecutor();
    // Reserva en la clase el campo «button» que conservará estado entre llamadas.
    private Button button;
    // Reserva en la clase el campo «announced» que conservará estado entre llamadas.
    private boolean busy, announced;
    // Reserva en la clase el campo «version» que conservará estado entre llamadas.
    private String version;
    // Reserva en la clase el campo «link» que conservará estado entre llamadas.
    private Uri link;

    // Updates — Inicializa Updates vinculándolo con la pantalla Android que lo creó.
    // Parámetros → Main activity indica pantalla que administra el ciclo de vida.
    // Constructor que inicializa la instancia.
    // Actualiza this.activity con «activity».
    Updates(Main activity) { this.activity = activity; }

    // attach — Enlaza el botón actual con el estado del actualizador.
    // Parámetros → Button view indica componente de la pantalla.
    // Llamadas posibles → button.setOnClickListener, check, offer, refresh.
    // Finaliza sin devolver un valor (void).
    void attach(Button view) {
        // Actualiza button con «view».
        button = view;
        // Llama a button.setOnClickListener((v)->{ if (link == null) check(true); else offer(); }) y vincula
        // la acción al toque del usuario.
        button.setOnClickListener(v -> {
            // Evalúa «(link == null)» para decidir si entra en la rama. Llama a check(true).
            if (link == null) check(true);
            // Llama a offer().
            else offer();
        // Cierra el bloque o la expresión de attach.
        });
        // Llama a refresh().
        refresh();
    // Cierra el bloque o la expresión de attach.
    }

    // Solo desde Main.onCreate. Volver a Inicio o reconectar el Wi-Fi no dispara consultas.
    // checkOnLaunch — Limita la consulta de inicio a una oportunidad con conectividad.
    // Sin parámetros explícitos.
    // Llamadas posibles → activity.getSystemService, manager.getActiveNetwork, manager.getNetworkCapabilities,
    // caps.hasCapability, check.
    // Finaliza sin devolver un valor (void).
    void checkOnLaunch() {
        // Delimita operaciones con tratamiento local de errores.
        try {
            // Inicializa manager con «activity.getSystemService(ConnectivityManager.class)». Llama a
            // activity.getSystemService(ConnectivityManager.class).
            ConnectivityManager manager = activity.getSystemService(ConnectivityManager.class);
            // Inicializa active con «manager == null ? null : manager.getActiveNetwork()». Llama a
            // manager.getActiveNetwork().
            Network active = manager == null ? null : manager.getActiveNetwork();
            // Evalúa «(active == null)» para decidir si entra en la rama. Sale de la función.
            if (active == null) return;
            // Inicializa caps con «manager.getNetworkCapabilities(active)». Llama a
            // manager.getNetworkCapabilities(active).
            NetworkCapabilities caps = manager.getNetworkCapabilities(active);
            // Evalúa «(caps != null && caps.hasCapability(NetworkCapabilities.NET_CAPAB…» para decidir si
            // entra en la rama. Llama a caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET).
            if (caps != null && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                    // Llama a caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED).
                    && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED)) {
                // Llama a check(false).
                check(false);
            // Cierra el bloque o la expresión de checkOnLaunch.
            }
        // Procesa el error de la operación protegida.
        } catch (SecurityException ignored) {
            // Si el sistema no informa la conectividad, queda disponible la búsqueda manual.
        // Cierra el bloque o la expresión de checkOnLaunch.
        }
    // Cierra el bloque o la expresión de checkOnLaunch.
    }

    // close — Libera los recursos asociados y solicita la finalización del trabajo pendiente.
    // Sin parámetros explícitos.
    // Llamadas posibles → network.shutdownNow.
    // Finaliza sin devolver un valor (void).
    void close() {
        // Llama a network.shutdownNow().
        network.shutdownNow();
        // Actualiza button con «null».
        button = null;
    // Cierra el bloque o la expresión de close.
    }

    // refresh — Sincroniza la etiqueta y disponibilidad del botón en la pantalla activa.
    // Sin parámetros explícitos.
    // Llamadas posibles → button.setEnabled, button.setText.
    // Finaliza sin devolver un valor (void).
    private void refresh() {
        // Evalúa «(button == null)» para decidir si entra en la rama. Sale de la función.
        if (button == null) return;
        // Llama a button.setEnabled(!busy) y habilita o deshabilita la interacción.
        button.setEnabled(!busy);
        // Llama a button.setText(busy ? "Consultando/u2026" : link == null ? "Buscar actualizaciones" :
        // "Actualizar …) y cambia el texto visible.
        button.setText(busy ? "Consultando…" :
            // Continúa la declaración o llamada de refresh en la línea anterior.
            link == null ? "Buscar actualizaciones" : "Actualizar a " + version);
    // Cierra el bloque o la expresión de refresh.
    }

    // catalog — Abre y valida el catálogo remoto que contiene los datos de Android.
    // Sin parámetros explícitos.
    // Llamadas posibles → new URL(FEED).openConnection, URL, request.setInstanceFollowRedirects,
    // request.setConnectTimeout, request.setReadTimeout, request.setUseCaches, request.getResponseCode,
    // FileNotFoundException, IOException, request.getInputStream, ByteArrayOutputStream, stream.read,
    // bytes.size, bytes.write, JSONObject, bytes.toString, json.getInt, json.has, json.isNull,
    // json.getJSONObject, request.disconnect.
    // Retorna JSONObject → json.isNull("android") ? null : json.getJSONObject("android").
    private static JSONObject catalog() throws Exception {
        // Inicializa request con «(HttpsURLConnection)new URL(FEED).openConnection()». Llama a new
        // URL(FEED).openConnection(). Crea una instancia de URL(FEED).
        HttpsURLConnection request = (HttpsURLConnection)new URL(FEED).openConnection();
        // Llama a request.setInstanceFollowRedirects(false).
        request.setInstanceFollowRedirects(false);
        // Llama a request.setConnectTimeout(6000).
        request.setConnectTimeout(6000);
        // Llama a request.setReadTimeout(6000).
        request.setReadTimeout(6000);
        // Llama a request.setUseCaches(false).
        request.setUseCaches(false);
        // Delimita operaciones con tratamiento local de errores.
        try {
            // Inicializa response con «request.getResponseCode()». Llama a request.getResponseCode().
            int response = request.getResponseCode();
            // Evalúa «(response == 404)» para decidir si entra en la rama. Crea una instancia de
            // FileNotFoundException().
            if (response == 404) throw new FileNotFoundException();
            // Evalúa «(response != 200)» para decidir si entra en la rama. Crea una instancia de
            // IOException().
            if (response != 200) throw new IOException();
            // Inicializa stream con «request.getInputStream()». Llama a request.getInputStream() y abre el
            // flujo de entrada.
            try (InputStream stream = request.getInputStream()) {
                // Inicializa bytes con «new ByteArrayOutputStream()». Crea una instancia de
                // ByteArrayOutputStream().
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                // Inicializa buf con «new byte[2048]».
                byte[] buf = new byte[2048];
                // Continúa la declaración o llamada de catalog en la línea anterior.
                int n;
                // Actualiza n con «stream.read(buf)». Llama a stream.read(buf).
                while ((n = stream.read(buf)) != -1) {
                    // Evalúa «(bytes.size() + n > 16384)» para decidir si entra en la rama. Llama a
                    // bytes.size(). Crea una instancia de IOException().
                    if (bytes.size() + n > 16384) throw new IOException();
                    // Llama a bytes.write(buf,0,n) y envía los datos al flujo de salida.
                    bytes.write(buf, 0, n);
                // Cierra el bloque o la expresión de catalog.
                }
                // Inicializa json con «new JSONObject(bytes.toString("UTF-8"))». Crea una instancia de
                // JSONObject(bytes.toString("UTF-8")). Llama a bytes.toString("UTF-8").
                JSONObject json = new JSONObject(bytes.toString("UTF-8"));
                // Evalúa «(json.getInt("schema") != 1 || !json.has("android"))» para decidir si entra en la
                // rama. Llama a json.getInt("schema"). Llama a json.has("android"). Crea una instancia de
                // IOException().
                if (json.getInt("schema") != 1 || !json.has("android")) throw new IOException();
                // Devuelve «json.isNull("android") ? null : json.getJSONObject("android")». Llama a
                // json.isNull("android"). Llama a json.getJSONObject("android").
                return json.isNull("android") ? null : json.getJSONObject("android");
            // Cierra el bloque o la expresión de catalog.
            }
        // Ejecuta la limpieza tanto si hubo un error como si la operación terminó bien.
        } finally {
            // Llama a request.disconnect().
            request.disconnect();
        // Cierra el bloque o la expresión de catalog.
        }
    // Cierra el bloque o la expresión de catalog.
    }

    // Anotación del compilador para la declaración siguiente.
    // Parámetros → boolean manual indica distingue consultas manuales y automáticas.
    // Llamadas posibles → refresh, network.submit, catalog, activity.getPackageName,
    // activity.getPackageManager().getPackageInfo, activity.getPackageManager, info.getLongVersionCode,
    // update.getLong, finish, update.getString, name.matches, IOException, "com.android.vending".equals,
    // activity.getPackageManager().getInstallerPackageName, update.optString, URL, "https".equals,
    // checked.getProtocol, checked.getUserInfo, checked.getHost().isEmpty, checked.getHost, store.equals,
    // checked.getPath().endsWith, checked.getPath, Uri.parse.
    // Finaliza sin devolver un valor (void).
    @SuppressWarnings("deprecation")
    // check — Distingue las consultas manuales y automáticas antes de leer el catálogo.
    private void check(boolean manual) {
        // Evalúa «(busy)» para decidir si entra en la rama. Sale de la función.
        if (busy) return;
        // Actualiza busy con «true».
        busy = true;
        // Llama a refresh().
        refresh();
        // Llama a network.submit(()->{ try { JSONObject update = catalog(); String id =
        // activity.getPackageName(); P…).
        network.submit(() -> {
            // Delimita operaciones con tratamiento local de errores.
            try {
                // Inicializa update con «catalog()». Llama a catalog().
                JSONObject update = catalog();
                // Inicializa id con «activity.getPackageName()». Llama a activity.getPackageName().
                String id = activity.getPackageName();
                // Inicializa info con «activity.getPackageManager().getPackageInfo(id, 0)». Llama a
                // activity.getPackageManager().getPackageInfo(id,0). Llama a activity.getPackageManager().
                PackageInfo info = activity.getPackageManager().getPackageInfo(id, 0);
                // Inicializa current con «Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.ve…».
                // Llama a info.getLongVersionCode().
                long current = Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode;
                // Evalúa «(update == null || update.getLong("versionCode") <= current)» para decidir si entra
                // en la rama. Llama a update.getLong("versionCode").
                if (update == null || update.getLong("versionCode") <= current) {
                    // Llama a finish(manual,null,null,"Est/u00e1s al d/u00eda.") y completa la operación en
                    // curso.
                    finish(manual, null, null, "Estás al día.");
                    // Sale de la función.
                    return;
                // Cierra el bloque o la expresión de check.
                }
                // Inicializa name con «update.getString("version")». Llama a update.getString("version") y
                // recupera un campo de texto.
                String name = update.getString("version");
                // Evalúa «(!name.matches("[0-9]{1,6}(\\.[0-9]{1,6}){2}"))» para decidir si entra en la rama.
                // Llama a name.matches("[0-9]{1,6}(\\.[0-9]{1,6}){2}"). Crea una instancia de IOException().
                if (!name.matches("[0-9]{1,6}(\\.[0-9]{1,6}){2}")) throw new IOException();
                // Inicializa store con «"https://play.google.com/store/apps/details?id=" + id».
                String store = "https://play.google.com/store/apps/details?id=" + id;
                // Inicializa play con «"com.android.vending".equals(activity.getPackageManager().getInst…».
                // Llama a
                // "com.android.vending".equals(activity.getPackageManager().getInstallerPackageName(id)) y
                // compara el contenido de los objetos.
                boolean play = "com.android.vending".equals(
                    // Llama a activity.getPackageManager().getInstallerPackageName(id). Llama a
                    // activity.getPackageManager().
                    activity.getPackageManager().getInstallerPackageName(id));
                // Inicializa url con «play ? store : update.optString("url", store)». Llama a
                // update.optString("url",store) y lee el texto de un campo opcional.
                String url = play ? store : update.optString("url", store);
                // Inicializa checked con «new URL(url)». Crea una instancia de URL(url).
                URL checked = new URL(url);
                // Evalúa «(!"https".equals(checked.getProtocol()) || checked.getUserInfo() …» para decidir si
                // entra en la rama. Llama a "https".equals(checked.getProtocol()) y compara el contenido de
                // los objetos. Llama a checked.getProtocol(). Llama a checked.getUserInfo().
                if (!"https".equals(checked.getProtocol()) || checked.getUserInfo() != null ||
                    // Llama a checked.getHost().isEmpty(). Llama a checked.getHost(). Llama a
                    // store.equals(url) y compara el contenido de los objetos.
                    checked.getHost().isEmpty() || (!store.equals(url) &&
                    // Llama a checked.getPath().endsWith(".apk"). Llama a checked.getPath(). Crea una
                    // instancia de IOException().
                    !checked.getPath().endsWith(".apk"))) throw new IOException();
                // Llama a finish(manual,name,Uri.parse(url),null) y completa la operación en curso. Llama a
                // Uri.parse(url).
                finish(manual, name, Uri.parse(url), null);
            // Procesa el error de la operación protegida.
            } catch (FileNotFoundException pending) {
                // Llama a finish(manual,null,null,"El canal de actualizaciones a/u00fan no est/u00e1
                // publicado.") y completa la operación en curso.
                finish(manual, null, null, "El canal de actualizaciones aún no está publicado.");
            // Procesa el error de la operación protegida.
            } catch (Exception unavailable) {
                // Llama a finish(manual,null,null,"Sin acceso al cat/u00e1logo. Puedes seguir usando la
                // c/u00e1mara.") y completa la operación en curso.
                finish(manual, null, null, "Sin acceso al catálogo. Puedes seguir usando la cámara.");
            // Cierra el bloque o la expresión de check.
            }
        // Cierra el bloque o la expresión de check.
        });
    // Cierra el bloque o la expresión de check.
    }

    // finish — Devuelve el resultado al hilo de interfaz y decide si avisar al usuario.
    // Parámetros → boolean manual indica distingue consultas manuales y automáticas. String name indica nombre
    // del equipo o de la versión. Uri uri indica enlace de la nueva versión. String message indica mensaje al
    // usuario.
    // Llamadas posibles → activity.runOnUiThread, activity.isFinishing, activity.isDestroyed,
    // java.util.Objects.equals, refresh, button.isAttachedToWindow, activity.hasWindowFocus, offer,
    // Toast.makeText(activity, message, Toast.LENGTH_LONG)…, Toast.makeText.
    // Finaliza sin devolver un valor (void).
    private void finish(boolean manual, String name, Uri uri, String message) {
        // Llama a activity.runOnUiThread(()->{ if (activity.isFinishing() || activity.isDestroyed()) return;
        // busy = false; i…) y programa la actualización en el hilo de Android.
        activity.runOnUiThread(() -> {
            // Evalúa «(activity.isFinishing() || activity.isDestroyed())» para decidir si entra en la rama.
            // Llama a activity.isFinishing(). Llama a activity.isDestroyed(). Sale de la función.
            if (activity.isFinishing() || activity.isDestroyed()) return;
            // Actualiza busy con «false».
            busy = false;
            // Evalúa «(!java.util.Objects.equals(name, version))» para decidir si entra en la rama. Llama a
            // java.util.Objects.equals(name,version) y compara el contenido de los objetos. Actualiza
            // announced con «false».
            if (!java.util.Objects.equals(name, version)) announced = false;
            // Actualiza link con «uri».
            link = uri;
            // Actualiza version con «name».
            version = name;
            // Llama a refresh().
            refresh();
            // Evalúa «(button == null || !button.isAttachedToWindow() || !activity.hasW…» para decidir si
            // entra en la rama. Llama a button.isAttachedToWindow(). Llama a activity.hasWindowFocus(). Sale
            // de la función.
            if (button == null || !button.isAttachedToWindow() || !activity.hasWindowFocus()) return;
            // Evalúa «(uri != null && (manual || !announced))» para decidir si entra en la rama. Llama a
            // offer().
            if (uri != null && (manual || !announced)) offer();
            // Evalúa «(manual && message != null)» para decidir si entra en la rama.
            else if (manual && message != null)
                // Llama a Toast.makeText(activity, message, Toast.LENGTH_LONG).show(). Llama a
                // Toast.makeText(activity,message,Toast.LENGTH_LONG).
                Toast.makeText(activity, message, Toast.LENGTH_LONG).show();
        // Cierra el bloque o la expresión de finish.
        });
    // Cierra el bloque o la expresión de finish.
    }

    // offer — Presenta el enlace de actualización para que el usuario pueda abrirlo.
    // Sin parámetros explícitos.
    // Llamadas posibles → "play.google.com".equals, destination.getHost, new
    // AlertDialog.Builder(activity).setTitle, AlertDialog.Builder, activity.startActivity, Intent,
    // Toast.makeText.
    // Finaliza sin devolver un valor (void).
    private void offer() {
        // Inicializa destination con «link».
        final Uri destination = link;
        // Actualiza announced con «true».
        announced = true;
        // Inicializa store con «"play.google.com".equals(destination.getHost())». Llama a
        // "play.google.com".equals(destination.getHost()) y compara el contenido de los objetos. Llama a
        // destination.getHost().
        boolean store = "play.google.com".equals(destination.getHost());
        // Llama a new AlertDialog.Builder(activity).setTitle("Visual Control " + version). Crea una instancia
        // de AlertDialog.Builder(activity).
        new AlertDialog.Builder(activity)
            // Ejecuta «.setTitle» dentro de offer.
            .setTitle("Visual Control " + version)
            // Ejecuta «.setMessage» dentro de offer.
            .setMessage(store ? "Hay una actualización en Google Play." :
                // Llama a destination.getHost().
                "Se abrirá la descarga desde " + destination.getHost() +
                // Continúa la declaración o llamada de offer en la línea anterior.
                ". Abre el APK descargado y confirma la actualización en Android.")
            // Ejecuta «.setNegativeButton» dentro de offer.
            .setNegativeButton("Más tarde", null)
            // Ejecuta «.setPositiveButton» dentro de offer.
            .setPositiveButton("Actualizar", (dialog, which) -> {
                // Delimita operaciones con tratamiento local de errores.
                try {
                    // Llama a activity.startActivity(new Intent(Intent.ACTION_VIEW, destination)). Crea una
                    // instancia de Intent(Intent.ACTION_VIEW,destination).
                    activity.startActivity(new Intent(Intent.ACTION_VIEW, destination));
                // Procesa el error de la operación protegida.
                } catch (ActivityNotFoundException | SecurityException e) {
                    // Llama a Toast.makeText(activity,"No se pudo abrir el enlace.",Toast.LENGTH_LONG).
                    Toast.makeText(activity, "No se pudo abrir el enlace.", Toast.LENGTH_LONG).show();
                // Cierra el bloque o la expresión de offer.
                }
            // Continúa la declaración o llamada de offer en la línea anterior.
            }).show();
    // Cierra el bloque o la expresión de offer.
    }
// Cierra el bloque o la expresión de Updates.
}
