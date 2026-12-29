import hashlib
import json
import socket
import struct
import threading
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


class PhoneTests(unittest.TestCase):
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

    def test_wifi_exchange(self):
        phone=Phone('wifi',threading.Event())
        self.addCleanup(phone.release)
        listening=threading.Event()
        class Listener(socket.socket):
            def listen(self, backlog):
                super().listen(backlog)
                self.port=self.getsockname()[1]
                listening.set()
        listener=Listener()
        with patch('application.phone.PORT',0), patch('application.phone.socket.socket',return_value=listener):
            workers=ThreadPoolExecutor(1)
            self.addCleanup(workers.shutdown)
            job=workers.submit(phone.connect)
            self.assertTrue(listening.wait(3))
        with socket.create_connection(('127.0.0.1', listener.port),timeout=3) as client:
            client.settimeout(3)
            client.sendall(bytes(16))
            stream=client.makefile('rb')
            self.addCleanup(stream.close)
            key=hashlib.sha256(phone.code.encode()+bytes(16)+stream.read(16)).digest()
            cipher=AESGCM(key)
            def response(n):
                length,=struct.unpack('>I',stream.read(4))
                return json.loads(cipher.decrypt(n.to_bytes(12,'big'),stream.read(length),None))
            self.assertTrue(response(1)['ready'])
            job.result()
            jpg=cv2.imencode('.jpg',np.zeros((48,64,3),np.uint8))[1].tobytes()
            packet=cipher.encrypt((2).to_bytes(12,'big'),b'\x01'+jpg,None)
            for _ in range(2):
                client.sendall(struct.pack('>I',len(packet))+packet)
            self.assertEqual(phone.read()[1].shape,(64,48,3))
            phone.reply({'mode':'mouse'})
            self.assertEqual(response(3)['mode'],'mouse')
            with self.assertRaises(ValueError):phone.read()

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

    def test_invalid_port(self):
        with self.assertRaises(ValueError):Phone('COM0',threading.Event())
