import hashlib
import json
import socket
import struct
import threading
import time
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.preferences import DEFAULTS
from application.controls import Engine
from application.phone import Phone, indicator
from core.paths import MODELS_DIR
from tests.test_hand_controls import frame


# Agrupa los casos que comprueban phone.
class PhoneTests(unittest.TestCase):
    # Comprueba el siguiente comportamiento. Pantalla y atajos del celular.
    def test_screen_and_shortcuts(self):
        engine = Engine(MODELS_DIR / 'lsc70')
        sample = frame('palm', 'palm')
        status, _ = engine.step(sample, 0, (1920,1080), DEFAULTS, 'mouse')
        hud = indicator(status, 'mouse', DEFAULTS, sample)
        w,h = sample[2]
        self.assertAlmostEqual(hud['rect'][2]*w/(hud['rect'][3]*h), 16/9, delta=.02)
        self.assertEqual(len(hud['nodes']), 2)
        self.assertEqual(hud['cursor'], status['cursor'])
        json.dumps(hud, allow_nan=False)
        sample = frame('v','palm')
        with np.load(MODELS_DIR/'lsc_knn.npz') as examples:
            sample[0][0] = examples['caracteristicas'][examples['etiquetas']=='d'][0]
        with patch('application.lsc.lsc70_inference.Candidate', side_effect=FileNotFoundError):
            for t in (1,1.2,1.5):
                _, actions = engine.step(sample,t,(1920,1080),DEFAULTS,'mouse')
        self.assertIn(('command','mode:multimedia'),actions)

    # Comprueba el siguiente comportamiento. Intercambio de imagen y respuesta por Wi-Fi.
    def test_wifi_exchange(self):
        phone=Phone('wifi',threading.Event())
        self.addCleanup(phone.release)
        listening=threading.Event()
        # Define el objeto de prueba Listener.
        class Listener(socket.socket):
            # Sustituye la espera de conexiones en la prueba de red.
            def listen(self, backlog):
                super().listen(backlog)
                self.port=self.getsockname()[1]
                listening.set()
        listener=Listener()
        original=socket.socket
        # Dirige la prueba a los canales locales controlados.
        def sockets(*args,**kwargs):
            return original(*args,**kwargs) if args else listener
        workers=ThreadPoolExecutor(1)
        self.addCleanup(workers.shutdown)
        self.addCleanup(phone.stop.set)
        with patch('application.phone.PORT',0), patch('application.phone.socket.socket',side_effect=sockets):
            job=workers.submit(phone.connect)
            self.assertTrue(listening.wait(3))
        with socket.create_connection(('127.0.0.1', listener.port),timeout=3) as client:
            stream=client.makefile('rb')
            self.addCleanup(stream.close)
            client.sendall(b'VC02')
            commit=stream.read(32)
            key=ec.generate_private_key(ec.SECP256R1())
            pub=key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
            client.sendall(pub)
            server=stream.read(91)
            self.assertEqual(hashlib.sha256(server).digest(),commit)
            material=HKDF(algorithm=hashes.SHA256(), length=72, salt=hashlib.sha256(server+pub).digest(),
                          info=b'Visual Control v2').derive(key.exchange(ec.ECDH(),serialization.load_der_public_key(server)))
            cipher=AESGCM(material[:32])
            sender=AESGCM(material[32:64])
            first,second=struct.unpack('>II',material[64:])
            # Espera una etapa concreta de la prueba con límite de tiempo.
            def wait(stage):
                for _ in range(150):
                    if phone.stage==stage:return
                    time.sleep(.01)
                self.fail(stage)
            wait('pc')
            self.assertEqual(phone.code,f'{first%10000:04d}')
            client.sendall(sender.encrypt((1).to_bytes(12,'big'),b'PAIR',None))
            wait('phone')
            self.assertFalse(job.done())
            phone.confirm(f'{second%10000:04d}')
            # Prepara la respuesta del otro extremo de la sesión simulada.
            def response(n):
                length,=struct.unpack('>I',stream.read(4))
                return json.loads(cipher.decrypt(n.to_bytes(12,'big'),stream.read(length),None))
            self.assertTrue(response(2)['ready'])
            job.result()
            jpg=cv2.imencode('.jpg',np.zeros((48,64,3),np.uint8))[1].tobytes()
            packet=sender.encrypt((3).to_bytes(12,'big'),b'\x01'+jpg,None)
            for _ in range(2):
                client.sendall(struct.pack('>I',len(packet))+packet)
            self.assertEqual(phone.read()[1].shape,(64,48,3))
            phone.reply({'mode':'mouse'})
            self.assertEqual(response(4)['mode'],'mouse')
            with self.assertRaises(ValueError):phone.read()

    # Comprueba el siguiente comportamiento. Lecturas parciales y cancelación en serie.
    def test_serial_partial_reads_and_cancel(self):
        from unittest.mock import Mock
        stop=threading.Event()
        phone=Phone('COM5',stop)
        phone.peer=Mock(in_waiting=2)
        phone.peer.read.side_effect=[b'ab',b'',b'cd']
        self.assertEqual(phone.receive(4),b'abcd')
        phone.peer.write.return_value=2
        phone.send(b'xy')
        phone.peer.write.assert_called_once_with(b'xy')
        stop.set()
        with self.assertRaises(ConnectionError):phone.receive(1)

    # Comprueba el siguiente comportamiento. Rechazo del puerto inválido.
    def test_invalid_port(self):
        with self.assertRaises(ValueError):Phone('COM0',threading.Event())
