# Documentación original de phone.py.
"""Cámara Android. Una sesión, un fotograma en vuelo y una respuesta de la FSM."""
# Carga hashlib para usarlo en este ámbito.
import hashlib
# Carga json para usarlo en este ámbito.
import json
# Carga re para usarlo en este ámbito.
import re
# Carga secrets para usarlo en este ámbito.
import secrets
# Carga queue para usarlo en este ámbito.
import queue
# Carga select para usarlo en este ámbito.
import select
# Carga socket para usarlo en este ámbito.
import socket
# Carga struct para usarlo en este ámbito.
import struct
# Carga time para usarlo en este ámbito.
import time

# Importa bounds desde application.controls.
from application.controls import bounds

# Asigna «48731» a «PORT».
PORT = 48731
# Multiplica «512» y «1024». Asigna el resultado a «LIMIT».
LIMIT = 512 * 1024


# addresses — Localiza las direcciones del equipo para presentar las opciones de conexión.
# Sin argumentos explícitos.
# Llamadas directas según la ruta que se tome → sorted, set, socket.gethostbyname_ex, socket.gethostname,
# ip.startswith.
# Retornos explícitos → sorted(set((ip for ip in socket.gethostbyname_ex(socket.gethostname())[2] if not
# ip.sta… o [].
def addresses():
    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
    try:
        # Genera una secuencia ordenada mediante «sorted» con «set((ip for ip in socket.gethostbyname_ex(soc…»
        # y devuelve el resultado. Llamadas de esta línea → socket.gethostname().
        return sorted(set(ip for ip in socket.gethostbyname_ex(socket.gethostname())[2]
                          # Continúa la expresión de addresses con «if not ip.startswith('127.')))».
                          if not ip.startswith('127.')))
    # Atiende «OSError» en esta rama.
    except OSError:
        # Entrega «[]» al código que llamó a la función.
        return []


# indicator — Resume modo, posición y estado que debe dibujar Android.
# Parámetro status → estado comunicado por el motor.
# Parámetro mode → modo de trabajo.
# Parámetro cfg → preferencias efectivas de la sesión.
# Parámetro sample → muestra del detector con rasgos, puntos, dimensiones y máscara de manos válidas.
# Llamadas directas según la ruta que se tome → map, bounds, dict, cfg.get, hand[:, :2].round(4).tolist,
# hand[:, :2].round, status.get.
# Retornos explícitos → dict(mode=mode, typing=cfg.get('typing', False), testing=cfg.get('testing', False),
# rec…
def indicator(status, mode, cfg, sample):
    # Asigna a «(_, points, size, valid)» la referencia actual de «sample».
    _, points, size, valid = sample
    # Llama a «map» con «int, size». Asigna el resultado a «(w, h)».
    w, h = map(int, size)
    # Llama a «bounds» con «size, screen ← status['screen'], cfg». Asigna el resultado a «(x, y, width,
    # height)».
    x, y, width, height = bounds(size, status['screen'], cfg)
    # Crea un diccionario con «mode=mode, typing=cfg.get('typing', False), testing=cfg.get('testing', False),
    # rect=[x / w, y / h, width / w, height / h], nodes=[hand[:, :2].round(4).tolist() for hand in …, **{k…» y
    # devuelve el resultado.
    return dict(mode=mode, typing=cfg.get('typing', False), testing=cfg.get('testing', False),
                # Pasa el argumento rect = «[x / w, y / h, width / w, height / h]» a «dict».
                rect=[x/w, y/h, width/w, height/h],
                # Pasa el argumento nodes = «[hand[:, :2].round(4).tolist() for hand in points[valid]]» a
                # «dict».
                nodes=[hand[:, :2].round(4).tolist() for hand in points[valid]],
                # Pasa «**{k: status.get(k) for k in ('cursor', 'screen', 'fps', 'letter'…» a «dict».
                **{k: status.get(k) for k in ('cursor', 'screen', 'fps', 'letter', 'candidate',
                                              # Continúa la expresión de indicator con «'progress', 'action',
                                              # 'clicks', 'detail', 'sub', 'level_hint')})».
                                              'progress', 'action', 'clicks', 'detail', 'sub', 'level_hint')})


# Phone — Adapta los fotogramas del teléfono a la interfaz de lectura que consume Runtime.
# Métodos definidos aquí → __init__, release, receive, send, accept_wifi, confirm, connect, nonce, reply,
# read.
class Phone:
    # Phone.__init__ — Guarda la fuente, la señal de cierre y el estado de la conexión.
    # Parámetro source → canal de entrada de la cámara.
    # Parámetro stop → señal para detener el hilo.
    # Puede modificar self.source, self.stop, self.answers, self.stage, self.code, self.peer, self.counter.
    # Llamadas directas según la ruta que se tome → re.fullmatch, ValueError, queue.Queue.
    # Al terminar normalmente devuelve None.
    def __init__(self, source, stop):
        # Entra en esta rama si se cumple «source != 'wifi' and (not re.fullmatch('COM[1-9][0-9]{0,2}',
        # source))».
        if source != 'wifi' and not re.fullmatch(r'COM[1-9][0-9]{0,2}', source):
            # Interrumpe el flujo y comunica «ValueError('Selecciona Wi-Fi o un puerto entrante como COM5.')».
            raise ValueError('Selecciona Wi-Fi o un puerto entrante como COM5.')
        # Usa «(source, stop)». Asigna el resultado a «(self.source, self.stop)».
        self.source, self.stop = source, stop
        # Llama a «queue.Queue» con «maxsize=1». Asigna el resultado a «self.answers».
        self.answers = queue.Queue(maxsize=1)
        # Asigna «'waiting'» a «self.stage».
        self.stage = 'waiting'
        # Asigna «''» a «self.code».
        self.code = ''
        # Deja «self.peer» sin un valor activo (None).
        self.peer = None
        # Asigna «0» a «self.counter».
        self.counter = 0

    # Phone.release — Libera los canales de comunicación de esta sesión.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.peer.
    # Llamadas directas según la ruta que se tome → self.peer.close.
    # Al terminar normalmente devuelve None.
    def release(self):
        # Entra en esta rama si se cumple «self.peer».
        if self.peer:
            # Llama a «self.peer.close» sin pasar argumentos.
            self.peer.close()
            # Deja «self.peer» sin un valor activo (None).
            self.peer = None

    # Phone.receive — Reúne el número exacto de bytes aunque el transporte los entregue por partes.
    # Parámetro length → número exacto de bytes que se deben reunir.
    # Parámetro timeout por defecto 2 → espera máxima en segundos.
    # Llamadas directas según la ruta que se tome → time.monotonic, bytearray, len, self.stop.is_set,
    # ConnectionError, self.peer.recv, self.peer.read, min, data.extend, bytes.
    # Retornos explícitos → bytes(data).
    def receive(self, length, timeout=2):
        # Combina «time.monotonic()» y «timeout». Asigna el resultado a «deadline».
        deadline = time.monotonic() + timeout
        # Llama a «bytearray» sin pasar argumentos. Asigna el resultado a «data».
        data = bytearray()
        # Repite el bloque mientras se cumpla «len(data) < length».
        while len(data) < length:
            # Entra en esta rama si se cumple «self.stop.is_set() or time.monotonic() >= deadline».
            if self.stop.is_set() or time.monotonic() >= deadline:
                # Interrumpe el flujo y comunica «ConnectionError('Se perdió la señal del celular.')».
                raise ConnectionError('Se perdió la señal del celular.')
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Entra en esta rama si se cumple «self.source == 'wifi'».
                if self.source == 'wifi':
                    # Llama a «self.peer.recv» con «length - len(data)». Asigna el resultado a «part».
                    part = self.peer.recv(length-len(data))
                    # Entra en esta rama si se cumple «not part».
                    if not part:
                        # Interrumpe el flujo y comunica «ConnectionError('Celular desconectado.')».
                        raise ConnectionError('Celular desconectado.')
                # Sigue esta alternativa si no se tomó la rama anterior.
                else:
                    # Llama a «self.peer.read» con «min(length - len(data), self.peer.in_waiting …». Asigna el
                    # resultado a «part».
                    part = self.peer.read(min(length-len(data), self.peer.in_waiting or 1))
                # Agrega a «data» los elementos de «part». Llamadas de esta línea → data.extend(part).
                data.extend(part)
            # Atiende «socket.timeout» en esta rama.
            except socket.timeout:
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
        # Llama a «bytes» con «data» y devuelve el resultado.
        return bytes(data)

    # Phone.send — Escribe los bytes en el transporte elegido.
    # Parámetro data → datos de entrada.
    # Llamadas directas según la ruta que se tome → self.peer.sendall, self.peer.write, len, ConnectionError.
    # Al terminar normalmente devuelve None.
    def send(self, data):
        # Entra en esta rama si se cumple «self.source == 'wifi'».
        if self.source == 'wifi':
            # Llama a «self.peer.sendall» con «data».
            self.peer.sendall(data)
        # Si las ramas anteriores fallaron, comprueba «self.peer.write(data) != len(data)».
        elif self.peer.write(data) != len(data):
            # Interrumpe el flujo y comunica «ConnectionError('Envío Bluetooth incompleto.')».
            raise ConnectionError('Envío Bluetooth incompleto.')

    # Phone.accept_wifi — Anuncia la disponibilidad en la red local solo mientras el equipo espera un
    # teléfono.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.peer.
    # Llamadas directas según la ruta que se tome → socket.socket, server.bind, server.listen, udp.bind,
    # inputs.append, time.monotonic, self.stop.is_set, select.select, server.accept, self.peer.settimeout,
    # self.peer.setsockopt, udp.recvfrom, re.sub('[^A-Za-z0-9._-]', '_', socket.gethostname()[:48]).encode,
    # re.sub, socket.gethostname, udp.sendto, ConnectionError.
    # Retornos explícitos → None.
    def accept_wifi(self):
        # El anuncio solo responde a solicitudes mientras se espera una conexión.
        # Usa «socket.socket()» durante el bloque y ejecuta su salida incluso si hay un error.
        with socket.socket() as server, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
            # Llama a «server.bind» con «('', PORT)».
            server.bind(('', PORT))
            # Llama a «server.listen» con «1».
            server.listen(1)
            # Usa «[server]». Asigna el resultado a «inputs».
            inputs = [server]
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Llama a «udp.bind» con «('', PORT)».
                udp.bind(('', PORT))
                # Agrega a «inputs» el valor «udp». Llamadas de esta línea → inputs.append(udp).
                inputs.append(udp)
            # Atiende «OSError» en esta rama.
            except OSError:
                # Deja esta rama sin acciones adicionales.
                pass  # Aún se puede usar la IP manual.
            # Combina «time.monotonic()» y «180». Asigna el resultado a «deadline».
            deadline = time.monotonic() + 180
            # Repite el bloque mientras se cumpla «not self.stop.is_set() and time.monotonic() < deadline».
            while not self.stop.is_set() and time.monotonic() < deadline:
                # Llama a «select.select» con «inputs, [], [], 0.2». Asigna el resultado a «(ready, _, _)».
                ready, _, _ = select.select(inputs, [], [], .2)
                # Entra en esta rama si se cumple «server in ready».
                if server in ready:
                    # Llama a «server.accept» sin pasar argumentos. Asigna el resultado a «(self.peer, _)».
                    self.peer, _ = server.accept()
                    # Llama a «self.peer.settimeout» con «0.25».
                    self.peer.settimeout(.25)
                    # Llama a «self.peer.setsockopt» con «socket.IPPROTO_TCP, socket.TCP_NODELAY, 1».
                    self.peer.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    # Termina la función en este punto y devuelve None.
                    return
                # Entra en esta rama si se cumple «udp in ready».
                if udp in ready:
                    # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
                    try:
                        # Llama a «udp.recvfrom» con «256». Asigna el resultado a «(query, addr)».
                        query, addr = udp.recvfrom(256)
                        # Entra en esta rama si se cumple «query == b'VC2-DISCOVER'».
                        if query == b'VC2-DISCOVER':
                            # Codifica el mensaje en bytes mediante «re.sub('[^A-Za-z0-9._-]', '_',
                            # socket.gethostname()[:48]).encode» con «'ascii'». Asigna el resultado a «name».
                            name = re.sub('[^A-Za-z0-9._-]', '_', socket.gethostname()[:48]).encode('ascii')
                            # Llama a «udp.sendto» con «b'VC2-PC ' + name, addr».
                            udp.sendto(b'VC2-PC ' + name, addr)
                    # Atiende «OSError» en esta rama.
                    except OSError:
                        # Omite el resto de esta vuelta y pasa a la siguiente.
                        continue
        # Interrumpe el flujo y comunica «ConnectionError('Se agotó la espera. Pulsa Recibir otra vez.')».
        raise ConnectionError('Se agotó la espera. Pulsa Recibir otra vez.')

    # Phone.confirm — Entrega los dígitos introducidos en la interfaz al proceso de vinculación.
    # Parámetro value → valor que se desea aplicar.
    # Llamadas directas según la ruta que se tome → isinstance, re.fullmatch, self.answers.put_nowait.
    # Al terminar normalmente devuelve None.
    def confirm(self, value):
        # Entra en esta rama si se cumple «self.stage == 'phone' and isinstance(value, str) and
        # re.fullmatch('[0-9]{4}', value)».
        if self.stage == 'phone' and isinstance(value,str) and re.fullmatch('[0-9]{4}',value):
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Llama a «self.answers.put_nowait» con «value».
                self.answers.put_nowait(value)
            # Atiende «queue.Full» en esta rama.
            except queue.Full:
                # Deja esta rama sin acciones adicionales.
                pass

    # Phone.connect — Abre el transporte y completa el intercambio de claves y la confirmación antes de
    # aceptar vídeo.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.peer, self.cipher, self.incoming, self.code, self.stage.
    # Llamadas directas según la ruta que se tome → self.accept_wifi, serial.Serial, self.receive,
    # ConnectionError, ec.generate_private_key, ec.SECP256R1, private.public_key().public_bytes,
    # private.public_key, self.send, hashlib.sha256(public).digest, hashlib.sha256,
    # serialization.load_der_public_key, isinstance, ValueError, HKDF(algorithm=hashes.SHA256(), length=72,
    # salt=hashlib.sha256(public + client).digest(…, HKDF, hashes.SHA256, hashlib.sha256(public +
    # client).digest, private.exchange, ec.ECDH, AESGCM, struct.unpack, self.incoming.decrypt, self.nonce,
    # time.monotonic, self.stop.is_set, self.answers.get, select.select, secrets.compare_digest, self.reply.
    # Retornos explícitos → None.
    def connect(self):
        # Importa hashes, serialization desde cryptography.hazmat.primitives.
        from cryptography.hazmat.primitives import hashes, serialization
        # Importa ec desde cryptography.hazmat.primitives.asymmetric.
        from cryptography.hazmat.primitives.asymmetric import ec
        # Importa HKDF desde cryptography.hazmat.primitives.kdf.hkdf.
        from cryptography.hazmat.primitives.kdf.hkdf import HKDF
        # Importa AESGCM desde cryptography.hazmat.primitives.ciphers.aead.
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        # Entra en esta rama si se cumple «self.source == 'wifi'».
        if self.source == 'wifi':
            # Llama a «self.accept_wifi» sin pasar argumentos.
            self.accept_wifi()
        # Sigue esta alternativa si no se tomó la rama anterior.
        else:
            # Carga serial para usarlo en este ámbito.
            import serial
            # Llama a «serial.Serial» con «self.source, 115200, timeout=0.15, write_timeout=1». Asigna el
            # resultado a «self.peer».
            self.peer = serial.Serial(self.source, 115200, timeout=.15, write_timeout=1)
        # Entra en esta rama si se cumple «self.receive(4, 6 if self.source == 'wifi' else 180) != b'VC02'».
        if self.receive(4, 6 if self.source=='wifi' else 180) != b'VC02':
            # Interrumpe el flujo y comunica «ConnectionError('Actualiza Visual Control en Android.')».
            raise ConnectionError('Actualiza Visual Control en Android.')
        # Compromiso antes de recibir la clave efímera del otro equipo.
        # Llama a «ec.generate_private_key» con «ec.SECP256R1()». Asigna el resultado a «private».
        private = ec.generate_private_key(ec.SECP256R1())
        # Llama a «private.public_key().public_bytes» con «serialization.Encoding.DER,
        # serialization.PublicFormat.SubjectPublicKeyIn…». Asigna el resultado a «public».
        public = private.public_key().public_bytes(serialization.Encoding.DER,
                                                  # Pasa «serialization.PublicFormat.SubjectPublicKeyInfo» a
                                                  # «private.public_key().public_bytes».
                                                  serialization.PublicFormat.SubjectPublicKeyInfo)
        # Llama a «self.send» con «data ← hashlib.sha256(public).digest()».
        self.send(hashlib.sha256(public).digest())
        # Llama a «self.receive» con «length ← 91, timeout ← 6». Asigna el resultado a «client».
        client = self.receive(91, 6)
        # Llama a «serialization.load_der_public_key» con «client». Asigna el resultado a «peer».
        peer = serialization.load_der_public_key(client)
        # Entra en esta rama si se cumple «not isinstance(peer, ec.EllipticCurvePublicKey) or not
        # isinstance(peer.curve, ec.SECP25…».
        if not isinstance(peer, ec.EllipticCurvePublicKey) or not isinstance(peer.curve, ec.SECP256R1):
            # Interrumpe el flujo y comunica «ValueError('Clave de sesión no válida.')».
            raise ValueError('Clave de sesión no válida.')
        # Llama a «self.send» con «data ← public».
        self.send(public)
        # Llama a «HKDF(algorithm=hashes.SHA256(), length=72, salt=hashlib.sha256(pu…» con
        # «private.exchange(ec.ECDH(), peer)». Asigna el resultado a «material».
        material = HKDF(algorithm=hashes.SHA256(), length=72,
                        # Pasa el argumento salt = «hashlib.sha256(public + client).digest()» a «HKDF».
                        salt=hashlib.sha256(public+client).digest(),
                        # Pasa el argumento info = «b'Visual Control v2'» a «HKDF». Llamadas de esta línea →
                        # private.exchange(ec.ECDH(), peer), ec.ECDH().
                        info=b'Visual Control v2').derive(private.exchange(ec.ECDH(), peer))
        # Llama a «AESGCM» con «material[:32]». Asigna el resultado a «self.cipher».
        self.cipher = AESGCM(material[:32])
        # Llama a «AESGCM» con «material[32:64]». Asigna el resultado a «self.incoming».
        self.incoming = AESGCM(material[32:64])
        # Extrae los campos del mensaje binario mediante «struct.unpack» con «'>II', material[64:]». Asigna el
        # resultado a «(first, second)».
        first, second = struct.unpack('>II', material[64:])
        # Forma el texto sustituyendo las expresiones entre llaves en «f'{first % 10000:04d}'». Asigna el
        # resultado a «self.code».
        self.code = f'{first % 10000:04d}'
        # Asigna «'pc'» a «self.stage».
        self.stage = 'pc'
        # Llama a «self.incoming.decrypt» con «self.nonce(), self.receive(20, 120), None». Asigna el resultado
        # a «proof».
        proof = self.incoming.decrypt(self.nonce(), self.receive(20, 120), None)
        # Entra en esta rama si se cumple «proof != b'PAIR'».
        if proof != b'PAIR':
            # Interrumpe el flujo y comunica «ConnectionError('No se pudo verificar el celular.')».
            raise ConnectionError('No se pudo verificar el celular.')
        # Asigna «'phone'» a «self.stage».
        self.stage = 'phone'
        # Asigna «''» a «self.code».
        self.code = ''
        # Combina «time.monotonic()» y «120». Asigna el resultado a «end».
        end = time.monotonic()+120
        # Repite el bloque mientras se cumpla «not self.stop.is_set() and time.monotonic() < end».
        while not self.stop.is_set() and time.monotonic()<end:
            # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
            try:
                # Llama a «self.answers.get» con «timeout=0.2». Asigna el resultado a «typed».
                typed = self.answers.get(timeout=.2)
            # Atiende «queue.Empty» en esta rama.
            except queue.Empty:
                # Entra en esta rama si se cumple «self.source == 'wifi' and select.select([self.peer], [],
                # [], 0)[0]».
                if self.source=='wifi' and select.select([self.peer],[],[],0)[0]:
                    # Interrumpe el flujo y comunica «ConnectionError('El celular canceló la conexión.')».
                    raise ConnectionError('El celular canceló la conexión.')
                # Omite el resto de esta vuelta y pasa a la siguiente.
                continue
            # Entra en esta rama si se cumple «not secrets.compare_digest(typed, f'{second % 10000:04d}')».
            if not secrets.compare_digest(typed, f'{second % 10000:04d}'):
                # Interrumpe el flujo y comunica «ValueError('Código incorrecto. Vuelve a iniciar la
                # conexión.')».
                raise ValueError('Código incorrecto. Vuelve a iniciar la conexión.')
            # Asigna «'ready'» a «self.stage».
            self.stage = 'ready'
            # Llama a «self.reply» con «state ← {'ready': True}».
            self.reply({'ready': True})
            # Termina la función en este punto y devuelve None.
            return
        # Interrumpe el flujo y comunica «ConnectionError('La vinculación caducó. Inténtalo de nuevo.')».
        raise ConnectionError('La vinculación caducó. Inténtalo de nuevo.')

    # Phone.nonce — Genera el identificador de mensaje que utilizará el cifrado de la sesión.
    # Sin argumentos explícitos además de la instancia.
    # Puede modificar self.counter.
    # Llamadas directas según la ruta que se tome → self.counter.to_bytes.
    # Retornos explícitos → self.counter.to_bytes(12, 'big').
    def nonce(self):
        # Suma o incorpora «1» y actualiza «self.counter».
        self.counter += 1
        # Llama a «self.counter.to_bytes» con «12, 'big'» y devuelve el resultado.
        return self.counter.to_bytes(12, 'big')

    # Phone.reply — Devuelve al celular el estado de escritorio protegido por la sesión.
    # Parámetro state → estado que se comunica al otro extremo.
    # Llamadas directas según la ruta que se tome → json.dumps(state, allow_nan=False, separators=(',',
    # ':')).encode, json.dumps, self.cipher.encrypt, self.nonce, self.send, struct.pack, len.
    # Al terminar normalmente devuelve None.
    def reply(self, state):
        # Codifica el mensaje en bytes mediante «json.dumps(state, allow_nan=False, separators=(',',
        # ':')).encode». Asigna el resultado a «data».
        data = json.dumps(state, allow_nan=False, separators=(',', ':')).encode()
        # Llama a «self.cipher.encrypt» con «self.nonce(), data, None». Asigna el resultado a «packet».
        packet = self.cipher.encrypt(self.nonce(), data, None)
        # Llama a «self.send» con «data ← struct.pack('>I', len(packet)) + packet».
        self.send(struct.pack('>I', len(packet)) + packet)

    # Phone.read — Lee un mensaje de imagen, verifica su autenticidad y decodifica los bytes como un
    # fotograma.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → struct.unpack, self.receive, ValueError,
    # self.incoming.decrypt, self.nonce, cv2.imdecode, np.frombuffer, max, cv2.rotate.
    # Retornos explícitos → (True, frame).
    def read(self):
        # Carga cv2 para usarlo en este ámbito.
        import cv2
        # Carga numpy como np para usarlo en este ámbito.
        import numpy as np
        # Importa InvalidTag desde cryptography.exceptions.
        from cryptography.exceptions import InvalidTag
        # Extrae los campos del mensaje binario mediante «struct.unpack» con «'>I', self.receive(4, 10 if
        # self.counter == 2 else …». Asigna el resultado a «(length,)».
        length, = struct.unpack('>I', self.receive(4, 10 if self.counter == 2 else 2))
        # Entra en esta rama si se cumple «not 17 < length <= LIMIT».
        if not 17 < length <= LIMIT:
            # Interrumpe el flujo y comunica «ValueError('Tamaño de imagen inválido.')».
            raise ValueError('Tamaño de imagen inválido.')
        # Acota las instrucciones cuyos errores tratarán las ramas siguientes.
        try:
            # Llama a «self.incoming.decrypt» con «self.nonce(), self.receive(length), None». Asigna el
            # resultado a «data».
            data = self.incoming.decrypt(self.nonce(), self.receive(length), None)
        # Atiende «InvalidTag» en esta rama.
        except InvalidTag as exc:
            # Interrumpe el flujo y comunica «ValueError('Código de sesión incorrecto.')».
            raise ValueError('Código de sesión incorrecto.') from exc
        # Reconstruye la imagen desde los bytes comprimidos mediante «cv2.imdecode» con «np.frombuffer(data,
        # np.uint8, offset=1), cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTAT…». Asigna el resultado a «frame».
        frame = cv2.imdecode(np.frombuffer(data, np.uint8, offset=1),
                             # Pasa «cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION» a «cv2.imdecode».
                             cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
        # Entra en esta rama si se cumple «frame is None or data[0] > 3 or max(frame.shape) > 1920».
        if frame is None or data[0] > 3 or max(frame.shape) > 1920:
            # Interrumpe el flujo y comunica «ValueError('Imagen no válida.')».
            raise ValueError('Imagen no válida.')
        # Entra en esta rama si se cumple «data[0]».
        if data[0]:
            # Llama a «cv2.rotate» con «frame, (0, cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180, …». Asigna el
            # resultado a «frame».
            frame = cv2.rotate(frame, (0, cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180,
                                       # Continúa la expresión de Phone.read con
                                       # «cv2.ROTATE_90_COUNTERCLOCKWISE)[data[0]])».
                                       cv2.ROTATE_90_COUNTERCLOCKWISE)[data[0]])
        # Entrega «(True, frame)» al código que llamó a la función.
        return True, frame
