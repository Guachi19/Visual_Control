"""Cámara Android. Una sesión, un fotograma en vuelo y una respuesta de la FSM."""
import hashlib
import json
import re
import secrets
import queue
import select
import socket
import struct
import time

from application.controls import bounds

PORT = 48731
LIMIT = 512 * 1024


# Localiza las direcciones del equipo para presentar las opciones de conexión.
def addresses():
    try:
        return sorted(set(ip for ip in socket.gethostbyname_ex(socket.gethostname())[2]
                          if not ip.startswith('127.')))
    except OSError:
        return []


# Resume modo, posición y estado que debe dibujar Android.
def indicator(status, mode, cfg, sample):
    _, points, size, valid = sample
    w, h = map(int, size)
    x, y, width, height = bounds(size, status['screen'], cfg)
    return dict(mode=mode, typing=cfg.get('typing', False), testing=cfg.get('testing', False),
                rect=[x/w, y/h, width/w, height/h],
                nodes=[hand[:, :2].round(4).tolist() for hand in points[valid]],
                **{k: status.get(k) for k in ('cursor', 'screen', 'fps', 'letter', 'candidate',
                                              'progress', 'action', 'clicks', 'detail', 'sub', 'level_hint')})


# Adapta los fotogramas del teléfono a la interfaz de lectura que consume Runtime.
class Phone:
    # Guarda la fuente, la señal de cierre y el estado de la conexión.
    def __init__(self, source, stop):
        if source != 'wifi' and not re.fullmatch(r'COM[1-9][0-9]{0,2}', source):
            raise ValueError('Selecciona Wi-Fi o un puerto entrante como COM5.')
        self.source, self.stop = source, stop
        self.answers = queue.Queue(maxsize=1)
        self.stage = 'waiting'
        self.code = ''
        self.peer = None
        self.counter = 0

    # Libera los canales de comunicación de esta sesión.
    def release(self):
        if self.peer:
            self.peer.close()
            self.peer = None

    # Reúne el número exacto de bytes aunque el transporte los entregue por partes.
    def receive(self, length, timeout=2):
        deadline = time.monotonic() + timeout
        data = bytearray()
        while len(data) < length:
            if self.stop.is_set() or time.monotonic() >= deadline:
                raise ConnectionError('Se perdió la señal del celular.')
            try:
                if self.source == 'wifi':
                    part = self.peer.recv(length-len(data))
                    if not part:
                        raise ConnectionError('Celular desconectado.')
                else:
                    part = self.peer.read(min(length-len(data), self.peer.in_waiting or 1))
                data.extend(part)
            except socket.timeout:
                continue
        return bytes(data)

    # Escribe los bytes en el transporte elegido.
    def send(self, data):
        if self.source == 'wifi':
            self.peer.sendall(data)
        elif self.peer.write(data) != len(data):
            raise ConnectionError('Envío Bluetooth incompleto.')

    # Anuncia la disponibilidad en la red local solo mientras el equipo espera un teléfono.
    def accept_wifi(self):
        # El anuncio solo responde a solicitudes mientras se espera una conexión.
        with socket.socket() as server, socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as udp:
            server.bind(('', PORT))
            server.listen(1)
            inputs = [server]
            try:
                udp.bind(('', PORT))
                inputs.append(udp)
            except OSError:
                pass  # Aún se puede usar la IP manual.
            deadline = time.monotonic() + 180
            while not self.stop.is_set() and time.monotonic() < deadline:
                ready, _, _ = select.select(inputs, [], [], .2)
                if server in ready:
                    self.peer, _ = server.accept()
                    self.peer.settimeout(.25)
                    self.peer.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    return
                if udp in ready:
                    try:
                        query, addr = udp.recvfrom(256)
                        if query == b'VC2-DISCOVER':
                            name = re.sub('[^A-Za-z0-9._-]', '_', socket.gethostname()[:48]).encode('ascii')
                            udp.sendto(b'VC2-PC ' + name, addr)
                    except OSError:
                        continue
        raise ConnectionError('Se agotó la espera. Pulsa Recibir otra vez.')

    # Entrega los dígitos introducidos en la interfaz al proceso de vinculación.
    def confirm(self, value):
        if self.stage == 'phone' and isinstance(value,str) and re.fullmatch('[0-9]{4}',value):
            try:
                self.answers.put_nowait(value)
            except queue.Full:
                pass

    # Abre el transporte y completa el intercambio de claves y la confirmación antes de aceptar
    # vídeo.
    def connect(self):
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives.kdf.hkdf import HKDF
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        if self.source == 'wifi':
            self.accept_wifi()
        else:
            import serial
            self.peer = serial.Serial(self.source, 115200, timeout=.15, write_timeout=1)
        if self.receive(4, 6 if self.source=='wifi' else 180) != b'VC02':
            raise ConnectionError('Actualiza Visual Control en Android.')
        # Compromiso antes de recibir la clave efímera del otro equipo.
        private = ec.generate_private_key(ec.SECP256R1())
        public = private.public_key().public_bytes(serialization.Encoding.DER,
                                                  serialization.PublicFormat.SubjectPublicKeyInfo)
        self.send(hashlib.sha256(public).digest())
        client = self.receive(91, 6)
        peer = serialization.load_der_public_key(client)
        if not isinstance(peer, ec.EllipticCurvePublicKey) or not isinstance(peer.curve, ec.SECP256R1):
            raise ValueError('Clave de sesión no válida.')
        self.send(public)
        material = HKDF(algorithm=hashes.SHA256(), length=72,
                        salt=hashlib.sha256(public+client).digest(),
                        info=b'Visual Control v2').derive(private.exchange(ec.ECDH(), peer))
        self.cipher = AESGCM(material[:32])
        self.incoming = AESGCM(material[32:64])
        first, second = struct.unpack('>II', material[64:])
        self.code = f'{first % 10000:04d}'
        self.stage = 'pc'
        proof = self.incoming.decrypt(self.nonce(), self.receive(20, 120), None)
        if proof != b'PAIR':
            raise ConnectionError('No se pudo verificar el celular.')
        self.stage = 'phone'
        self.code = ''
        end = time.monotonic()+120
        while not self.stop.is_set() and time.monotonic()<end:
            try:
                typed = self.answers.get(timeout=.2)
            except queue.Empty:
                if self.source=='wifi' and select.select([self.peer],[],[],0)[0]:
                    raise ConnectionError('El celular canceló la conexión.')
                continue
            if not secrets.compare_digest(typed, f'{second % 10000:04d}'):
                raise ValueError('Código incorrecto. Vuelve a iniciar la conexión.')
            self.stage = 'ready'
            self.reply({'ready': True})
            return
        raise ConnectionError('La vinculación caducó. Inténtalo de nuevo.')

    # Genera el identificador de mensaje que utilizará el cifrado de la sesión.
    def nonce(self):
        self.counter += 1
        return self.counter.to_bytes(12, 'big')

    # Devuelve al celular el estado de escritorio protegido por la sesión.
    def reply(self, state):
        data = json.dumps(state, allow_nan=False, separators=(',', ':')).encode()
        packet = self.cipher.encrypt(self.nonce(), data, None)
        self.send(struct.pack('>I', len(packet)) + packet)

    # Lee un mensaje de imagen, verifica su autenticidad y decodifica los bytes como un
    # fotograma.
    def read(self):
        import cv2
        import numpy as np
        from cryptography.exceptions import InvalidTag
        length, = struct.unpack('>I', self.receive(4, 10 if self.counter == 2 else 2))
        if not 17 < length <= LIMIT:
            raise ValueError('Tamaño de imagen inválido.')
        try:
            data = self.incoming.decrypt(self.nonce(), self.receive(length), None)
        except InvalidTag as exc:
            raise ValueError('Código de sesión incorrecto.') from exc
        frame = cv2.imdecode(np.frombuffer(data, np.uint8, offset=1),
                             cv2.IMREAD_COLOR | cv2.IMREAD_IGNORE_ORIENTATION)
        if frame is None or data[0] > 3 or max(frame.shape) > 1920:
            raise ValueError('Imagen no válida.')
        if data[0]:
            frame = cv2.rotate(frame, (0, cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180,
                                       cv2.ROTATE_90_COUNTERCLOCKWISE)[data[0]])
        return True, frame
