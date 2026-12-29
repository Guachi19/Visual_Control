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
    private SecretKeySpec sending, receiving;
    private Socket wifi;
    private String expected, display;
    private long counter;
    volatile long last = android.os.SystemClock.elapsedRealtime();

    public void close() {
        closed = true;
        try { if (channel != null) channel.close(); } catch (IOException ignored) {}
    }

    void open(String host, BluetoothDevice device) throws Exception {
        if (device == null) {
            Socket socket = wifi = new Socket();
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
        out.writeBytes("VC02");
        out.flush();
        byte[] commitment = new byte[32], server = new byte[91];
        in.readFully(commitment);
        KeyPairGenerator gen = KeyPairGenerator.getInstance("EC");
        gen.initialize(new java.security.spec.ECGenParameterSpec("secp256r1"));
        KeyPair pair = gen.generateKeyPair();
        byte[] client = pair.getPublic().getEncoded();
        if (client.length != 91) throw new IOException("Formato de clave no compatible");
        out.write(client);
        out.flush();
        in.readFully(server);
        MessageDigest hash = MessageDigest.getInstance("SHA-256");
        if (!MessageDigest.isEqual(commitment, hash.digest(server))) throw new IOException();
        KeyAgreement agreement = KeyAgreement.getInstance("ECDH");
        agreement.init(pair.getPrivate());
        agreement.doPhase(KeyFactory.getInstance("EC").generatePublic(
            new java.security.spec.X509EncodedKeySpec(server)),true);
        hash.update(server);
        byte[] material = expand(hash.digest(client),agreement.generateSecret());
        receiving = new SecretKeySpec(material,0,32,"AES");
        sending = new SecretKeySpec(material,32,32,"AES");
        ByteBuffer codes = ByteBuffer.wrap(material,64,8);
        expected = digits(codes.getInt());
        display = digits(codes.getInt());
    }

    // HKDF-SHA256 (RFC 5869). Claves de tráfico y números de verificación separados.
    private static byte[] expand(byte[] salt, byte[] shared) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(salt,"HmacSHA256"));
        mac.init(new SecretKeySpec(mac.doFinal(shared),"HmacSHA256"));
        ByteArrayOutputStream result = new ByteArrayOutputStream();
        byte[] previous = new byte[0];
        for(int i=1;i<=3;i++){
            mac.update(previous);
            mac.update("Visual Control v2".getBytes("US-ASCII"));
            previous=mac.doFinal(new byte[]{(byte)i});
            result.write(previous);
        }
        return result.toByteArray();
    }

    private static String digits(int n){
        return String.format(java.util.Locale.ROOT,"%04d",(n & 0xffffffffL)%10000);
    }

    String check(String input){
        if(!input.equals(expected))return null;
        expected=null;
        return display;
    }

    void confirm() throws Exception {
        if(expected!=null)throw new IOException();
        if(wifi!=null)wifi.setSoTimeout(125000);
        out.write(crypt(Cipher.ENCRYPT_MODE,"PAIR".getBytes("US-ASCII")));
        out.flush();
        if (!receive().getBoolean("ready")) throw new IOException();
        if(wifi!=null)wifi.setSoTimeout(6000);
    }

    private byte[] crypt(int mode, byte[] data) throws Exception {
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        byte[] iv = ByteBuffer.allocate(12).putInt(0).putLong(++counter).array();
        cipher.init(mode,mode==Cipher.ENCRYPT_MODE?sending:receiving,new GCMParameterSpec(128,iv));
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
