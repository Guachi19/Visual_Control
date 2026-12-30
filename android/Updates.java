package co.visualcontrol.mobile;

import android.app.AlertDialog;
import android.content.*;
import android.content.pm.PackageInfo;
import android.net.Uri;
import android.os.Build;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.widget.Button;
import android.widget.Toast;
import java.io.*;
import java.net.URL;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import javax.net.ssl.HttpsURLConnection;
import org.json.JSONObject;

/** Independiente del hilo de cámara y del descubrimiento local. */
// Consulta y ofrece versiones para el teléfono.
final class Updates {
    private static final String FEED =
        "https://raw.githubusercontent.com/Guachi19/Visual_Control/main/release/updates.json";
    private final Main activity;
    private final ExecutorService network = Executors.newSingleThreadExecutor();
    private Button button;
    private boolean busy, announced;
    private String version;
    private Uri link;

    // Inicializa Updates vinculándolo con la pantalla Android que lo creó.
    Updates(Main activity) { this.activity = activity; }

    // Enlaza el botón actual con el estado del actualizador.
    void attach(Button view) {
        button = view;
        button.setOnClickListener(v -> {
            if (link == null) check(true);
            else offer();
        });
        refresh();
    }

    // Solo desde Main.onCreate. Volver a Inicio o reconectar el Wi-Fi no dispara consultas.
    // Limita la consulta de inicio a una oportunidad con conectividad.
    void checkOnLaunch() {
        try {
            ConnectivityManager manager = activity.getSystemService(ConnectivityManager.class);
            Network active = manager == null ? null : manager.getActiveNetwork();
            if (active == null) return;
            NetworkCapabilities caps = manager.getNetworkCapabilities(active);
            if (caps != null && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                    && caps.hasCapability(NetworkCapabilities.NET_CAPABILITY_VALIDATED)) {
                check(false);
            }
        } catch (SecurityException ignored) {
            // Si el sistema no informa la conectividad, queda disponible la búsqueda manual.
        }
    }

    // Libera los recursos asociados y solicita la finalización del trabajo pendiente.
    void close() {
        network.shutdownNow();
        button = null;
    }

    // Sincroniza la etiqueta y disponibilidad del botón en la pantalla activa.
    private void refresh() {
        if (button == null) return;
        button.setEnabled(!busy);
        button.setText(busy ? "Consultando…" :
            link == null ? "Buscar actualizaciones" : "Actualizar a " + version);
    }

    // Abre y valida el catálogo remoto que contiene los datos de Android.
    private static JSONObject catalog() throws Exception {
        HttpsURLConnection request = (HttpsURLConnection)new URL(FEED).openConnection();
        request.setInstanceFollowRedirects(false);
        request.setConnectTimeout(6000);
        request.setReadTimeout(6000);
        request.setUseCaches(false);
        try {
            int response = request.getResponseCode();
            if (response == 404) throw new FileNotFoundException();
            if (response != 200) throw new IOException();
            try (InputStream stream = request.getInputStream()) {
                ByteArrayOutputStream bytes = new ByteArrayOutputStream();
                byte[] buf = new byte[2048];
                int n;
                while ((n = stream.read(buf)) != -1) {
                    if (bytes.size() + n > 16384) throw new IOException();
                    bytes.write(buf, 0, n);
                }
                JSONObject json = new JSONObject(bytes.toString("UTF-8"));
                if (json.getInt("schema") != 1 || !json.has("android")) throw new IOException();
                return json.isNull("android") ? null : json.getJSONObject("android");
            }
        } finally {
            request.disconnect();
        }
    }

    @SuppressWarnings("deprecation")
    // Distingue las consultas manuales y automáticas antes de leer el catálogo.
    private void check(boolean manual) {
        if (busy) return;
        busy = true;
        refresh();
        network.submit(() -> {
            try {
                JSONObject update = catalog();
                String id = activity.getPackageName();
                PackageInfo info = activity.getPackageManager().getPackageInfo(id, 0);
                long current = Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode;
                if (update == null || update.getLong("versionCode") <= current) {
                    finish(manual, null, null, "Estás al día.");
                    return;
                }
                String name = update.getString("version");
                if (!name.matches("[0-9]{1,6}(\\.[0-9]{1,6}){2}")) throw new IOException();
                String store = "https://play.google.com/store/apps/details?id=" + id;
                boolean play = "com.android.vending".equals(
                    activity.getPackageManager().getInstallerPackageName(id));
                String url = play ? store : update.optString("url", store);
                URL checked = new URL(url);
                if (!"https".equals(checked.getProtocol()) || checked.getUserInfo() != null ||
                    checked.getHost().isEmpty() || (!store.equals(url) &&
                    !checked.getPath().endsWith(".apk"))) throw new IOException();
                finish(manual, name, Uri.parse(url), null);
            } catch (FileNotFoundException pending) {
                finish(manual, null, null, "El canal de actualizaciones aún no está publicado.");
            } catch (Exception unavailable) {
                finish(manual, null, null, "Sin acceso al catálogo. Puedes seguir usando la cámara.");
            }
        });
    }

    // Devuelve el resultado al hilo de interfaz y decide si avisar al usuario.
    private void finish(boolean manual, String name, Uri uri, String message) {
        activity.runOnUiThread(() -> {
            if (activity.isFinishing() || activity.isDestroyed()) return;
            busy = false;
            if (!java.util.Objects.equals(name, version)) announced = false;
            link = uri;
            version = name;
            refresh();
            if (button == null || !button.isAttachedToWindow() || !activity.hasWindowFocus()) return;
            if (uri != null && (manual || !announced)) offer();
            else if (manual && message != null)
                Toast.makeText(activity, message, Toast.LENGTH_LONG).show();
        });
    }

    // Presenta el enlace de actualización para que el usuario pueda abrirlo.
    private void offer() {
        final Uri destination = link;
        announced = true;
        boolean store = "play.google.com".equals(destination.getHost());
        new AlertDialog.Builder(activity)
            .setTitle("Visual Control " + version)
            .setMessage(store ? "Hay una actualización en Google Play." :
                "Se abrirá la descarga desde " + destination.getHost() +
                ". Abre el APK descargado y confirma la actualización en Android.")
            .setNegativeButton("Más tarde", null)
            .setPositiveButton("Actualizar", (dialog, which) -> {
                try {
                    activity.startActivity(new Intent(Intent.ACTION_VIEW, destination));
                } catch (ActivityNotFoundException | SecurityException e) {
                    Toast.makeText(activity, "No se pudo abrir el enlace.", Toast.LENGTH_LONG).show();
                }
            }).show();
    }
}
