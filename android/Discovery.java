package co.visualcontrol.mobile;

import java.net.*;
import java.util.*;
import java.io.IOException;
import android.os.SystemClock;

/** Consulta local. El origen del datagrama determina la dirección del PC. */
// Localiza receptores en la red local antes de abrir la sesión.
final class Discovery {
    // Describe cómo avisar a la pantalla de un equipo detectado.
    interface Callback { void found(String name, String host); }
    // Escucha respuestas de equipos disponibles y notifica los resultados al solicitante.
    static void scan(Callback callback) throws IOException {
        Set<InetAddress> targets = new HashSet<>();
        targets.add(InetAddress.getByName("255.255.255.255"));
        Enumeration<NetworkInterface> all = NetworkInterface.getNetworkInterfaces();
        while (all!=null && all.hasMoreElements()) {
            NetworkInterface net=all.nextElement();
            if (!net.isUp() || net.isLoopback() || net.isPointToPoint()) continue;
            for (InterfaceAddress addr : net.getInterfaceAddresses())
                if (addr.getBroadcast()!=null) targets.add(addr.getBroadcast());
        }
        Set<String> seen = new HashSet<>();
        try (DatagramSocket udp = new DatagramSocket()) {
            udp.setBroadcast(true);
            udp.setSoTimeout(200);
            byte[] request="VC2-DISCOVER".getBytes("US-ASCII");
            for (int i=0;i<5 && !Thread.currentThread().isInterrupted();i++) {
                for(InetAddress dst:targets){
                    try { udp.send(new DatagramPacket(request,request.length,dst,48731)); }
                    catch(IOException ignored){}
                }
                long until=SystemClock.elapsedRealtime()+850;
                while (SystemClock.elapsedRealtime()<until && !Thread.currentThread().isInterrupted()){
                    DatagramPacket pkt=new DatagramPacket(new byte[220],220);
                    try { udp.receive(pkt); } catch(SocketTimeoutException ex){ continue; }
                    String text=new String(pkt.getData(),0,pkt.getLength(),"UTF-8");
                    String host=pkt.getAddress().getHostAddress();
                    if(pkt.getPort()==48731 && text.startsWith("VC2-PC ") &&
                       text.substring(7).matches("[A-Za-z0-9._-]{1,48}") &&
                       seen.size()<16 && seen.add(host)) callback.found(text.substring(7),host);
                }
            }
        }
    }
}
