package co.visualcontrol.mobile;

import java.io.*;
import java.net.*;
import java.nio.ByteBuffer;
import java.security.*;
import javax.crypto.*;
import javax.crypto.spec.*;
import android.bluetooth.*;
import java.util.UUID;
import org.json.JSONObject;

/** Un solo lector/escritor. El hilo de la interfaz puede cancelar el enlace. */
final class Link implements Closeable {
    private volatile Closeable channel;
    private volatile boolean closed;
    private DataInputStream in;
    private DataOutputStream out;
    private SecretKeySpec key;
    private long counter;
    volatile long last = android.os.SystemClock.elapsedRealtime();

    public void close() {
        closed = true;
        try { if (channel != null) channel.close(); } catch (IOException ignored) {}
    }

    void open(String host, BluetoothDevice device, String code) throws Exception {
        if (device == null) {
            Socket socket = new Socket();
            channel = socket;
            if (closed) throw new IOException();
            socket.connect(new InetSocketAddress(host,48731),5000);
            socket.setTcpNoDelay(true);
            socket.setSoTimeout(6000);
            in = new DataInputStream(socket.getInputStream());
            out = new DataOutputStream(socket.getOutputStream());
        } else {
            BluetoothSocket socket = device.createRfcommSocketToServiceRecord(
                UUID.fromString("00001101-0000-1000-8000-00805f9b34fb"));
            channel = socket;
            if (closed) throw new IOException();
            socket.connect();
            in = new DataInputStream(socket.getInputStream());
            out = new DataOutputStream(socket.getOutputStream());
        }
        byte[] client = new byte[16], salt = new byte[16];
        new SecureRandom().nextBytes(client);
        out.write(client);
        out.flush();
        in.readFully(salt);
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        digest.update(code.getBytes("US-ASCII"));
        digest.update(client);
        key = new SecretKeySpec(digest.digest(salt),"AES");
        if (!receive().getBoolean("ready")) throw new IOException();
    }

    private byte[] crypt(int mode, byte[] data) throws Exception {
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        byte[] iv = ByteBuffer.allocate(12).putInt(0).putLong(++counter).array();
        cipher.init(mode,key,new GCMParameterSpec(128,iv));
        return cipher.doFinal(data);
    }

    private JSONObject receive() throws Exception {
        int n = in.readInt();
        if (n < 16 || n > 65536) throw new IOException("Respuesta inválida");
        byte[] data = new byte[n];
        in.readFully(data);
        JSONObject result = new JSONObject(new String(crypt(Cipher.DECRYPT_MODE,data),"UTF-8"));
        last = android.os.SystemClock.elapsedRealtime();
        return result;
    }

    JSONObject frame(byte[] data) throws Exception {
        byte[] encrypted = crypt(Cipher.ENCRYPT_MODE,data);
        out.writeInt(encrypted.length);
        out.write(encrypted);
        out.flush();
        return receive();
    }
}
