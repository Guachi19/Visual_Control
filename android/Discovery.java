// Asocia la clase al espacio de nombres de la aplicación.
package co.visualcontrol.mobile;

// Hace disponible en el archivo «java.net.*».
import java.net.*;
// Hace disponible en el archivo «java.util.*».
import java.util.*;
// Hace disponible en el archivo «java.io.IOException».
import java.io.IOException;
// Hace disponible en el archivo «android.os.SystemClock».
import android.os.SystemClock;

// Nota del código original. Consulta local. El origen del datagrama determina la dirección del PC.
/** Consulta local. El origen del datagrama determina la dirección del PC. */
// Discovery — Localiza receptores en la red local antes de abrir la sesión.
final class Discovery {
    // Callback — El receptor de la búsqueda recibe el nombre y la dirección del PC encontrado.
    // Parámetros → String name indica nombre del equipo o de la versión. String host indica dirección del PC.
    // Finaliza sin devolver un valor (void).
    interface Callback { void found(String name, String host); }
    // scan — Escucha respuestas de equipos disponibles y notifica los resultados al solicitante.
    // Parámetros → Callback callback indica función que recibe cada equipo descubierto.
    // Llamadas posibles → HashSet<>, targets.add, InetAddress.getByName,
    // NetworkInterface.getNetworkInterfaces, all.hasMoreElements, all.nextElement, net.isUp, net.isLoopback,
    // net.isPointToPoint, net.getInterfaceAddresses, addr.getBroadcast, DatagramSocket, udp.setBroadcast,
    // udp.setSoTimeout, "VC2-DISCOVER".getBytes, Thread.currentThread().isInterrupted, Thread.currentThread,
    // udp.send, DatagramPacket, SystemClock.elapsedRealtime, udp.receive, String, pkt.getData, pkt.getLength,
    // pkt.getAddress().getHostAddress, pkt.getAddress, pkt.getPort, text.startsWith,
    // text.substring(7).matches, text.substring, seen.size, seen.add, callback.found.
    // Finaliza sin devolver un valor (void).
    static void scan(Callback callback) throws IOException {
        // Inicializa targets con «new HashSet<>()». Crea una instancia de HashSet<>().
        Set<InetAddress> targets = new HashSet<>();
        // Llama a targets.add(InetAddress.getByName("255.255.255.255")). Llama a
        // InetAddress.getByName("255.255.255.255").
        targets.add(InetAddress.getByName("255.255.255.255"));
        // Inicializa all con «NetworkInterface.getNetworkInterfaces()». Llama a
        // NetworkInterface.getNetworkInterfaces().
        Enumeration<NetworkInterface> all = NetworkInterface.getNetworkInterfaces();
        // Llama a all.hasMoreElements().
        while (all!=null && all.hasMoreElements()) {
            // Inicializa net con «all.nextElement()». Llama a all.nextElement().
            NetworkInterface net=all.nextElement();
            // Evalúa «(!net.isUp() || net.isLoopback() || net.isPointToPoint())» para decidir si entra en la
            // rama. Llama a net.isUp(). Llama a net.isLoopback(). Llama a net.isPointToPoint().
            if (!net.isUp() || net.isLoopback() || net.isPointToPoint()) continue;
            // Llama a net.getInterfaceAddresses().
            for (InterfaceAddress addr : net.getInterfaceAddresses())
                // Evalúa «(addr.getBroadcast() != null)» para decidir si entra en la rama. Llama a
                // addr.getBroadcast(). Llama a targets.add(addr.getBroadcast()).
                if (addr.getBroadcast()!=null) targets.add(addr.getBroadcast());
        // Cierra el bloque o la expresión de scan.
        }
        // Inicializa seen con «new HashSet<>()». Crea una instancia de HashSet<>().
        Set<String> seen = new HashSet<>();
        // Inicializa udp con «new DatagramSocket()». Crea una instancia de DatagramSocket().
        try (DatagramSocket udp = new DatagramSocket()) {
            // Llama a udp.setBroadcast(true).
            udp.setBroadcast(true);
            // Llama a udp.setSoTimeout(200) y limita la espera de una lectura.
            udp.setSoTimeout(200);
            // Inicializa request con «"VC2-DISCOVER".getBytes("US-ASCII")». Llama a
            // "VC2-DISCOVER".getBytes("US-ASCII") y codifica la cadena como bytes.
            byte[] request="VC2-DISCOVER".getBytes("US-ASCII");
            // Inicializa i con «0». Llama a Thread.currentThread().isInterrupted(). Llama a
            // Thread.currentThread().
            for (int i=0;i<5 && !Thread.currentThread().isInterrupted();i++) {
                // Comprueba «for(InetAddress dst:targets)» para decidir la ejecución de este bloque.
                for(InetAddress dst:targets){
                    // Llama a udp.send(new DatagramPacket(request, request.length, dst, 48731)) y envía el
                    // mensaje. Crea una instancia de DatagramPacket(request,request.length,dst,48731).
                    try { udp.send(new DatagramPacket(request,request.length,dst,48731)); }
                    // Procesa el error de la operación protegida.
                    catch(IOException ignored){}
                // Cierra el bloque o la expresión de scan.
                }
                // Inicializa until con «SystemClock.elapsedRealtime() + 850». Llama a
                // SystemClock.elapsedRealtime().
                long until=SystemClock.elapsedRealtime()+850;
                // Llama a SystemClock.elapsedRealtime(). Llama a Thread.currentThread().isInterrupted(). Llama
                // a Thread.currentThread().
                while (SystemClock.elapsedRealtime()<until && !Thread.currentThread().isInterrupted()){
                    // Inicializa pkt con «new DatagramPacket(new byte[220], 220)». Crea una instancia de
                    // DatagramPacket(new byte[220],220).
                    DatagramPacket pkt=new DatagramPacket(new byte[220],220);
                    // Llama a udp.receive(pkt) y espera los datos del interlocutor.
                    try { udp.receive(pkt); } catch(SocketTimeoutException ex){ continue; }
                    // Inicializa text con «new String(pkt.getData(), 0, pkt.getLength(), "UTF-8")». Crea una
                    // instancia de String(pkt.getData(),0,pkt.getLength(),"UTF-8"). Llama a pkt.getData().
                    // Llama a pkt.getLength().
                    String text=new String(pkt.getData(),0,pkt.getLength(),"UTF-8");
                    // Inicializa host con «pkt.getAddress().getHostAddress()». Llama a
                    // pkt.getAddress().getHostAddress(). Llama a pkt.getAddress().
                    String host=pkt.getAddress().getHostAddress();
                    // Evalúa «(pkt.getPort() == 48731 && text.startsWith("VC2-PC ") && text.sub…» para decidir
                    // si entra en la rama. Llama a pkt.getPort(). Llama a text.startsWith("VC2-PC ").
                    if(pkt.getPort()==48731 && text.startsWith("VC2-PC ") &&
                       // Llama a text.substring(7).matches("[A-Za-z0-9._-]{1,48}"). Llama a text.substring(7).
                       text.substring(7).matches("[A-Za-z0-9._-]{1,48}") &&
                       // Llama a seen.size(). Llama a seen.add(host). Llama a
                       // callback.found(text.substring(7),host). Llama a text.substring(7).
                       seen.size()<16 && seen.add(host)) callback.found(text.substring(7),host);
                // Cierra el bloque o la expresión de scan.
                }
            // Cierra el bloque o la expresión de scan.
            }
        // Cierra el bloque o la expresión de scan.
        }
    // Cierra el bloque o la expresión de scan.
    }
// Cierra el bloque o la expresión de Discovery.
}
