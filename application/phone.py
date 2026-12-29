"""Cámara Android. Una sesión, un fotograma en vuelo y una respuesta de la FSM."""
import hashlib
import json
import re
import secrets
import socket
import struct
import time

from application.controls import bounds

PORT = 48731
LIMIT = 512 * 1024


def addresses():
    try:
        return sorted(set(ip for ip in socket.gethostbyname_ex(socket.gethostname())[2]
                          if not ip.startswith('127.')))
    except OSError:
        return []


def indicator(status, mode, cfg, sample):
    _, points, size, valid = sample
    w, h = map(int, size)
    x, y, width, height = bounds(size, status['screen'], cfg)
    return dict(mode=mode, typing=cfg.get('typing', False), testing=cfg.get('testing', False),
                rect=[x/w, y/h, width/w, height/h],
                nodes=[hand[:, :2].round(4).tolist() for hand in points[valid]],
                **{k: status.get(k) for k in ('cursor', 'screen', 'fps', 'letter', 'candidate',
                                              'progress', 'action', 'clicks', 'detail', 'sub')})


class Phone:
    def __init__(self, source, stop):
        if source != 'wifi' and not re.fullmatch(r'COM[1-9][0-9]{0,2}', source):
            raise ValueError('Selecciona Wi-Fi o un puerto entrante como COM5.')
        self.source, self.stop = source, stop
        self.code = ''.join(secrets.choice('ABCDEFGHJKLMNPQRSTUVWXYZ23456789') for _ in range(16))
        self.peer = None
        self.counter = 0

    def release(self):
        if self.peer:
            self.peer.close()
            self.peer = None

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

    def send(self, data):
        if self.source == 'wifi':
            self.peer.sendall(data)
        elif self.peer.write(data) != len(data):
            raise ConnectionError('Envío Bluetooth incompleto.')

    def connect(self):
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        if self.source == 'wifi':
            with socket.socket() as server:
                server.bind(('', PORT))
                server.listen(1)
                server.settimeout(.2)
                while not self.stop.is_set():
                    try:
                        self.peer, _ = server.accept()
                        break
                    except socket.timeout:
                        continue
                if not self.peer:
                    raise ConnectionError('Cancelado')
                self.peer.settimeout(.25)
                self.peer.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        else:
            import serial
            self.peer = serial.Serial(self.source, 115200, timeout=.15, write_timeout=1)
        client = self.receive(16, 3 if self.source == 'wifi' else 180)
        salt = secrets.token_bytes(16)
        self.cipher = AESGCM(hashlib.sha256(self.code.encode() + client + salt).digest())
        self.send(salt)
        self.reply({'ready': True})

    def nonce(self):
        self.counter += 1
        return self.counter.to_bytes(12, 'big')

    def reply(self, state):
        data = json.dumps(state, allow_nan=False, separators=(',', ':')).encode()
        packet = self.cipher.encrypt(self.nonce(), data, None)
        self.send(struct.pack('>I', len(packet)) + packet)

    def read(self):
        import cv2
        import numpy as np
        from cryptography.exceptions import InvalidTag
        length, = struct.unpack('>I', self.receive(4, 10 if self.counter == 1 else 2))
        if not 17 < length <= LIMIT:
            raise ValueError('Tamaño de imagen inválido.')
        try:
            data = self.cipher.decrypt(self.nonce(), self.receive(length), None)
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
