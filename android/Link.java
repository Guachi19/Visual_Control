// Asocia la clase al espacio de nombres de la aplicación.
package co.visualcontrol.mobile;

// Hace disponible en el archivo «java.io.*».
import java.io.*;
// Hace disponible en el archivo «java.net.*».
import java.net.*;
// Hace disponible en el archivo «java.nio.ByteBuffer».
import java.nio.ByteBuffer;
// Hace disponible en el archivo «java.security.*».
import java.security.*;
// Hace disponible en el archivo «javax.crypto.*».
import javax.crypto.*;
// Hace disponible en el archivo «javax.crypto.spec.*».
import javax.crypto.spec.*;
// Hace disponible en el archivo «android.bluetooth.*».
import android.bluetooth.*;
// Hace disponible en el archivo «java.util.UUID».
import java.util.UUID;
// Hace disponible en el archivo «org.json.JSONObject».
import org.json.JSONObject;

// Nota del código original. Un solo lector/escritor. El hilo de la interfaz puede cancelar el enlace.
/** Un solo lector/escritor. El hilo de la interfaz puede cancelar el enlace. */
// Link — Agrupa el transporte, la vinculación y los mensajes de una conexión con el PC.
final class Link implements Closeable {
    // Reserva en la clase el campo «channel» que conservará estado entre llamadas.
    private volatile Closeable channel;
    // Reserva en la clase el campo «closed» que conservará estado entre llamadas.
    private volatile boolean closed;
    // Reserva en la clase el campo «in» que conservará estado entre llamadas.
    private DataInputStream in;
    // Reserva en la clase el campo «out» que conservará estado entre llamadas.
    private DataOutputStream out;
    // Reserva en la clase el campo «receiving» que conservará estado entre llamadas.
    private SecretKeySpec sending, receiving;
    // Reserva en la clase el campo «wifi» que conservará estado entre llamadas.
    private Socket wifi;
    // Reserva en la clase el campo «display» que conservará estado entre llamadas.
    private String expected, display;
    // Reserva en la clase el campo «counter» que conservará estado entre llamadas.
    private long counter;
    // Inicializa last con «android.os.SystemClock.elapsedRealtime()». Llama a
    // android.os.SystemClock.elapsedRealtime().
    volatile long last = android.os.SystemClock.elapsedRealtime();

    // close — Libera los recursos asociados y solicita la finalización del trabajo pendiente.
    // Sin parámetros explícitos.
    // Llamadas posibles → channel.close.
    // Finaliza sin devolver un valor (void).
    public void close() {
        // Actualiza closed con «true».
        closed = true;
        // Evalúa «(channel != null)» para decidir si entra en la rama. Llama a channel.close() y libera el
        // recurso.
        try { if (channel != null) channel.close(); } catch (IOException ignored) {}
    // Cierra el bloque o la expresión de close.
    }

    // open — Abre Wi-Fi o Bluetooth y prepara el intercambio de vinculación con el receptor.
    // Parámetros → String host indica dirección del PC. BluetoothDevice device indica dispositivo Bluetooth, o
    // null para Wi-Fi.
    // Llamadas posibles → Socket, IOException, socket.connect, InetSocketAddress, socket.setTcpNoDelay,
    // socket.setSoTimeout, DataInputStream, socket.getInputStream, DataOutputStream, socket.getOutputStream,
    // device.createRfcommSocketToServiceRecord, UUID.fromString, out.writeBytes, out.flush, in.readFully,
    // KeyPairGenerator.getInstance, gen.initialize, java.security.spec.ECGenParameterSpec,
    // gen.generateKeyPair, pair.getPublic().getEncoded, pair.getPublic, out.write, MessageDigest.getInstance,
    // MessageDigest.isEqual, hash.digest, KeyAgreement.getInstance, agreement.init, pair.getPrivate,
    // agreement.doPhase, KeyFactory.getInstance("EC").generatePublic, KeyFactory.getInstance,
    // java.security.spec.X509EncodedKeySpec, hash.update, expand, agreement.generateSecret, SecretKeySpec,
    // ByteBuffer.wrap, digits, codes.getInt.
    // Finaliza sin devolver un valor (void).
    void open(String host, BluetoothDevice device) throws Exception {
        // Evalúa «(device == null)» para decidir si entra en la rama.
        if (device == null) {
            // Inicializa socket con «wifi = new Socket()». Actualiza wifi con «new Socket()». Crea una
            // instancia de Socket().
            Socket socket = wifi = new Socket();
            // Actualiza channel con «socket».
            channel = socket;
            // Evalúa «(closed)» para decidir si entra en la rama. Crea una instancia de IOException().
            if (closed) throw new IOException();
            // Llama a socket.connect(new InetSocketAddress(host, 48731),5000) y inicia la conexión. Crea una
            // instancia de InetSocketAddress(host,48731).
            socket.connect(new InetSocketAddress(host,48731),5000);
            // Llama a socket.setTcpNoDelay(true).
            socket.setTcpNoDelay(true);
            // Llama a socket.setSoTimeout(6000) y limita la espera de una lectura.
            socket.setSoTimeout(6000);
            // Actualiza in con «new DataInputStream(socket.getInputStream())». Crea una instancia de
            // DataInputStream(socket.getInputStream()). Llama a socket.getInputStream() y abre el flujo de
            // entrada.
            in = new DataInputStream(socket.getInputStream());
            // Actualiza out con «new DataOutputStream(socket.getOutputStream())». Crea una instancia de
            // DataOutputStream(socket.getOutputStream()). Llama a socket.getOutputStream() y abre el flujo de
            // salida.
            out = new DataOutputStream(socket.getOutputStream());
        // Sigue esta alternativa si no se tomó la rama anterior.
        } else {
            // Inicializa socket con «device.createRfcommSocketToServiceRecord(UUID.fromString("0000110…».
            // Llama a
            // device.createRfcommSocketToServiceRecord(UUID.fromString("00001101-0000-1000-8000-00805f9b34fb")).
            BluetoothSocket socket = device.createRfcommSocketToServiceRecord(
                // Llama a UUID.fromString("00001101-0000-1000-8000-00805f9b34fb").
                UUID.fromString("00001101-0000-1000-8000-00805f9b34fb"));
            // Actualiza channel con «socket».
            channel = socket;
            // Evalúa «(closed)» para decidir si entra en la rama. Crea una instancia de IOException().
            if (closed) throw new IOException();
            // Llama a socket.connect() y inicia la conexión.
            socket.connect();
            // Actualiza in con «new DataInputStream(socket.getInputStream())». Crea una instancia de
            // DataInputStream(socket.getInputStream()). Llama a socket.getInputStream() y abre el flujo de
            // entrada.
            in = new DataInputStream(socket.getInputStream());
            // Actualiza out con «new DataOutputStream(socket.getOutputStream())». Crea una instancia de
            // DataOutputStream(socket.getOutputStream()). Llama a socket.getOutputStream() y abre el flujo de
            // salida.
            out = new DataOutputStream(socket.getOutputStream());
        // Cierra el bloque o la expresión de open.
        }
        // Llama a out.writeBytes("VC02").
        out.writeBytes("VC02");
        // Llama a out.flush() y fuerza la salida de los bytes pendientes.
        out.flush();
        // Inicializa commitment con «new byte[32]». Inicializa server con «new byte[91]».
        byte[] commitment = new byte[32], server = new byte[91];
        // Llama a in.readFully(commitment) y llena el búfer o informa que la transmisión se interrumpió.
        in.readFully(commitment);
        // Inicializa gen con «KeyPairGenerator.getInstance("EC")». Llama a KeyPairGenerator.getInstance("EC")
        // y obtiene una implementación del algoritmo solicitado.
        KeyPairGenerator gen = KeyPairGenerator.getInstance("EC");
        // Llama a gen.initialize(new java.security.spec.ECGenParameterSpec("secp256r1")). Crea una instancia
        // de java.security.spec.ECGenParameterSpec("secp256r1").
        gen.initialize(new java.security.spec.ECGenParameterSpec("secp256r1"));
        // Inicializa pair con «gen.generateKeyPair()». Llama a gen.generateKeyPair().
        KeyPair pair = gen.generateKeyPair();
        // Inicializa client con «pair.getPublic().getEncoded()». Llama a pair.getPublic().getEncoded() y
        // obtiene la representación en bytes. Llama a pair.getPublic().
        byte[] client = pair.getPublic().getEncoded();
        // Evalúa «(client.length != 91)» para decidir si entra en la rama. Crea una instancia de
        // IOException("Formato de clave no compatible").
        if (client.length != 91) throw new IOException("Formato de clave no compatible");
        // Llama a out.write(client) y envía los datos al flujo de salida.
        out.write(client);
        // Llama a out.flush() y fuerza la salida de los bytes pendientes.
        out.flush();
        // Llama a in.readFully(server) y llena el búfer o informa que la transmisión se interrumpió.
        in.readFully(server);
        // Inicializa hash con «MessageDigest.getInstance("SHA-256")». Llama a
        // MessageDigest.getInstance("SHA-256") y obtiene una implementación del algoritmo solicitado.
        MessageDigest hash = MessageDigest.getInstance("SHA-256");
        // Evalúa «(!MessageDigest.isEqual(commitment, hash.digest(server)))» para decidir si entra en la rama.
        // Llama a MessageDigest.isEqual(commitment,hash.digest(server)). Llama a hash.digest(server). Crea una
        // instancia de IOException().
        if (!MessageDigest.isEqual(commitment, hash.digest(server))) throw new IOException();
        // Inicializa agreement con «KeyAgreement.getInstance("ECDH")». Llama a
        // KeyAgreement.getInstance("ECDH") y obtiene una implementación del algoritmo solicitado.
        KeyAgreement agreement = KeyAgreement.getInstance("ECDH");
        // Llama a agreement.init(pair.getPrivate()). Llama a pair.getPrivate().
        agreement.init(pair.getPrivate());
        // Llama a agreement.doPhase(KeyFactory.getInstance("EC").generatePublic(new
        // java.security.spec.X509EncodedKeySp…). Llama a KeyFactory.getInstance("EC").generatePublic(new
        // java.security.spec.X509EncodedKeySpec(server)). Llama a KeyFactory.getInstance("EC") y obtiene una
        // implementación del algoritmo solicitado.
        agreement.doPhase(KeyFactory.getInstance("EC").generatePublic(
            // Crea una instancia de java.security.spec.X509EncodedKeySpec(server).
            new java.security.spec.X509EncodedKeySpec(server)),true);
        // Llama a hash.update(server).
        hash.update(server);
        // Inicializa material con «expand(hash.digest(client), agreement.generateSecret())». Llama a
        // expand(hash.digest(client),agreement.generateSecret()). Llama a hash.digest(client). Llama a
        // agreement.generateSecret().
        byte[] material = expand(hash.digest(client),agreement.generateSecret());
        // Actualiza receiving con «new SecretKeySpec(material, 0, 32, "AES")». Crea una instancia de
        // SecretKeySpec(material,0,32,"AES").
        receiving = new SecretKeySpec(material,0,32,"AES");
        // Actualiza sending con «new SecretKeySpec(material, 32, 32, "AES")». Crea una instancia de
        // SecretKeySpec(material,32,32,"AES").
        sending = new SecretKeySpec(material,32,32,"AES");
        // Inicializa codes con «ByteBuffer.wrap(material, 64, 8)». Llama a ByteBuffer.wrap(material,64,8).
        ByteBuffer codes = ByteBuffer.wrap(material,64,8);
        // Actualiza expected con «digits(codes.getInt())». Llama a digits(codes.getInt()). Llama a
        // codes.getInt().
        expected = digits(codes.getInt());
        // Actualiza display con «digits(codes.getInt())». Llama a digits(codes.getInt()). Llama a
        // codes.getInt().
        display = digits(codes.getInt());
    // Cierra el bloque o la expresión de open.
    }

    // HKDF-SHA256 (RFC 5869). Claves de tráfico y números de verificación separados.
    // expand — Obtiene el material de clave de la sesión a partir del secreto compartido.
    // Parámetros → byte[] salt indica entrada de la derivación de claves. byte[] shared indica secreto
    // compartido de la conexión.
    // Llamadas posibles → Mac.getInstance, mac.init, SecretKeySpec, mac.doFinal, ByteArrayOutputStream,
    // mac.update, "Visual Control v2".getBytes, result.write, result.toByteArray.
    // Retorna byte[] → result.toByteArray().
    private static byte[] expand(byte[] salt, byte[] shared) throws Exception {
        // Inicializa mac con «Mac.getInstance("HmacSHA256")». Llama a Mac.getInstance("HmacSHA256") y obtiene
        // una implementación del algoritmo solicitado.
        Mac mac = Mac.getInstance("HmacSHA256");
        // Llama a mac.init(new SecretKeySpec(salt, "HmacSHA256")). Crea una instancia de
        // SecretKeySpec(salt,"HmacSHA256").
        mac.init(new SecretKeySpec(salt,"HmacSHA256"));
        // Llama a mac.init(new SecretKeySpec(mac.doFinal(shared), "HmacSHA256")). Crea una instancia de
        // SecretKeySpec(mac.doFinal(shared),"HmacSHA256"). Llama a mac.doFinal(shared).
        mac.init(new SecretKeySpec(mac.doFinal(shared),"HmacSHA256"));
        // Inicializa result con «new ByteArrayOutputStream()». Crea una instancia de ByteArrayOutputStream().
        ByteArrayOutputStream result = new ByteArrayOutputStream();
        // Inicializa previous con «new byte[0]».
        byte[] previous = new byte[0];
        // Inicializa i con «1».
        for(int i=1;i<=3;i++){
            // Llama a mac.update(previous).
            mac.update(previous);
            // Llama a mac.update("Visual Control v2".getBytes("US-ASCII")). Llama a "Visual Control
            // v2".getBytes("US-ASCII") y codifica la cadena como bytes.
            mac.update("Visual Control v2".getBytes("US-ASCII"));
            // Actualiza previous con «mac.doFinal(new byte[]{(byte)i})». Llama a mac.doFinal(new
            // byte[]{(byte)i}).
            previous=mac.doFinal(new byte[]{(byte)i});
            // Llama a result.write(previous) y envía los datos al flujo de salida.
            result.write(previous);
        // Cierra el bloque o la expresión de expand.
        }
        // Devuelve «result.toByteArray()». Llama a result.toByteArray().
        return result.toByteArray();
    // Cierra el bloque o la expresión de expand.
    }

    // digits — Conserva los ceros iniciales del número de verificación.
    // Parámetros → int n indica número que se formatea.
    // Llamadas posibles → String.format.
    // Retorna String → String.format(java.util.Locale.ROOT, "%04d", (n & 4294967295L) …
    private static String digits(int n){
        // Devuelve «String.format(java.util.Locale.ROOT, "%04d", (n & 4294967295L) % …». Llama a
        // String.format(java.util.Locale.ROOT,"%04d",(n & 4294967295L) % 10000).
        return String.format(java.util.Locale.ROOT,"%04d",(n & 0xffffffffL)%10000);
    // Cierra el bloque o la expresión de digits.
    }

    // check — Compara el código escrito con el esperado y devuelve el código que se debe mostrar al otro
    // equipo.
    // Parámetros → String input indica código introducido.
    // Llamadas posibles → input.equals.
    // Retorna String → null o display.
    String check(String input){
        // Evalúa «(!input.equals(expected))» para decidir si entra en la rama. Llama a input.equals(expected)
        // y compara el contenido de los objetos. Devuelve «null».
        if(!input.equals(expected))return null;
        // Actualiza expected con «null».
        expected=null;
        // Devuelve «display».
        return display;
    // Cierra el bloque o la expresión de check.
    }

    // confirm — Completa la verificación de la sesión antes del envío de vídeo.
    // Sin parámetros explícitos.
    // Llamadas posibles → IOException, wifi.setSoTimeout, out.write, crypt, "PAIR".getBytes, out.flush,
    // receive().getBoolean, receive.
    // Finaliza sin devolver un valor (void).
    void confirm() throws Exception {
        // Evalúa «(expected != null)» para decidir si entra en la rama. Crea una instancia de IOException().
        if(expected!=null)throw new IOException();
        // Evalúa «(wifi != null)» para decidir si entra en la rama. Llama a wifi.setSoTimeout(125000) y limita
        // la espera de una lectura.
        if(wifi!=null)wifi.setSoTimeout(125000);
        // Llama a out.write(crypt(Cipher.ENCRYPT_MODE, "PAIR".getBytes("US-ASCII"))) y envía los datos al
        // flujo de salida. Llama a crypt(Cipher.ENCRYPT_MODE,"PAIR".getBytes("US-ASCII")). Llama a
        // "PAIR".getBytes("US-ASCII") y codifica la cadena como bytes.
        out.write(crypt(Cipher.ENCRYPT_MODE,"PAIR".getBytes("US-ASCII")));
        // Llama a out.flush() y fuerza la salida de los bytes pendientes.
        out.flush();
        // Evalúa «(!receive().getBoolean("ready"))» para decidir si entra en la rama. Llama a
        // receive().getBoolean("ready"). Llama a receive() y espera los datos del interlocutor. Crea una
        // instancia de IOException().
        if (!receive().getBoolean("ready")) throw new IOException();
        // Evalúa «(wifi != null)» para decidir si entra en la rama. Llama a wifi.setSoTimeout(6000) y limita
        // la espera de una lectura.
        if(wifi!=null)wifi.setSoTimeout(6000);
    // Cierra el bloque o la expresión de confirm.
    }

    // crypt — Llama al cifrado autenticado de la plataforma para proteger o comprobar un mensaje.
    // Parámetros → int mode indica operación solicitada al cifrador. byte[] data indica contenido del mensaje.
    // Llamadas posibles → Cipher.getInstance, ByteBuffer.allocate(12).putInt(0).putLong(++counter)…,
    // ByteBuffer.allocate(12).putInt(0).putLong, ByteBuffer.allocate(12).putInt, ByteBuffer.allocate,
    // cipher.init, GCMParameterSpec, cipher.doFinal.
    // Retorna byte[] → cipher.doFinal(data).
    private byte[] crypt(int mode, byte[] data) throws Exception {
        // Inicializa cipher con «Cipher.getInstance("AES/GCM/NoPadding")». Llama a
        // Cipher.getInstance("AES/GCM/NoPadding") y obtiene una implementación del algoritmo solicitado.
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        // Inicializa iv con «ByteBuffer.allocate(12).putInt(0).putLong(++counter).array()». Llama a
        // ByteBuffer.allocate(12).putInt(0).putLong(++counter).array(). Llama a
        // ByteBuffer.allocate(12).putInt(0).putLong(++counter). Llama a ByteBuffer.allocate(12).putInt(0).
        // Llama a ByteBuffer.allocate(12).
        byte[] iv = ByteBuffer.allocate(12).putInt(0).putLong(++counter).array();
        // Llama a cipher.init(mode,mode == Cipher.ENCRYPT_MODE ? sending : receiving,new GCMParameterSpec(128,
        // iv)). Crea una instancia de GCMParameterSpec(128,iv).
        cipher.init(mode,mode==Cipher.ENCRYPT_MODE?sending:receiving,new GCMParameterSpec(128,iv));
        // Devuelve «cipher.doFinal(data)». Llama a cipher.doFinal(data).
        return cipher.doFinal(data);
    // Cierra el bloque o la expresión de crypt.
    }

    // receive — Lee el mensaje del otro extremo y obtiene los datos de estado en JSON.
    // Sin parámetros explícitos.
    // Llamadas posibles → in.readInt, IOException, in.readFully, JSONObject, String, crypt,
    // android.os.SystemClock.elapsedRealtime.
    // Retorna JSONObject → result.
    private JSONObject receive() throws Exception {
        // Inicializa n con «in.readInt()». Llama a in.readInt().
        int n = in.readInt();
        // Evalúa «(n < 16 || n > 65536)» para decidir si entra en la rama. Crea una instancia de
        // IOException("Respuesta inv/u00e1lida").
        if (n < 16 || n > 65536) throw new IOException("Respuesta inválida");
        // Inicializa data con «new byte[n]».
        byte[] data = new byte[n];
        // Llama a in.readFully(data) y llena el búfer o informa que la transmisión se interrumpió.
        in.readFully(data);
        // Inicializa result con «new JSONObject(new String(crypt(Cipher.DECRYPT_MODE, data), "UTF-…». Crea una
        // instancia de JSONObject(new String(crypt(Cipher.DECRYPT_MODE, data), "UTF-8")). Crea una instancia
        // de String(crypt(Cipher.DECRYPT_MODE, data),"UTF-8"). Llama a crypt(Cipher.DECRYPT_MODE,data).
        JSONObject result = new JSONObject(new String(crypt(Cipher.DECRYPT_MODE,data),"UTF-8"));
        // Actualiza last con «android.os.SystemClock.elapsedRealtime()». Llama a
        // android.os.SystemClock.elapsedRealtime().
        last = android.os.SystemClock.elapsedRealtime();
        // Devuelve «result».
        return result;
    // Cierra el bloque o la expresión de receive.
    }

    // frame — Envía una imagen y recupera la respuesta del equipo asociado.
    // Parámetros → byte[] data indica contenido del mensaje.
    // Llamadas posibles → crypt, out.writeInt, out.write, out.flush, receive.
    // Retorna JSONObject → receive().
    JSONObject frame(byte[] data) throws Exception {
        // Inicializa encrypted con «crypt(Cipher.ENCRYPT_MODE, data)». Llama a
        // crypt(Cipher.ENCRYPT_MODE,data).
        byte[] encrypted = crypt(Cipher.ENCRYPT_MODE,data);
        // Llama a out.writeInt(encrypted.length).
        out.writeInt(encrypted.length);
        // Llama a out.write(encrypted) y envía los datos al flujo de salida.
        out.write(encrypted);
        // Llama a out.flush() y fuerza la salida de los bytes pendientes.
        out.flush();
        // Devuelve «receive()». Llama a receive() y espera los datos del interlocutor.
        return receive();
    // Cierra el bloque o la expresión de frame.
    }
// Cierra el bloque o la expresión de Link.
}
