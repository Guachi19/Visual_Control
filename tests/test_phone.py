# Carga hashlib para usarlo en este ámbito.
import hashlib
# Carga json para usarlo en este ámbito.
import json
# Carga socket para usarlo en este ámbito.
import socket
# Carga struct para usarlo en este ámbito.
import struct
# Carga threading para usarlo en este ámbito.
import threading
# Carga time para usarlo en este ámbito.
import time
# Importa hashes, serialization desde cryptography.hazmat.primitives.
from cryptography.hazmat.primitives import hashes, serialization
# Importa ec desde cryptography.hazmat.primitives.asymmetric.
from cryptography.hazmat.primitives.asymmetric import ec
# Importa HKDF desde cryptography.hazmat.primitives.kdf.hkdf.
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
# Carga unittest para usarlo en este ámbito.
import unittest
# Importa patch desde unittest.mock.
from unittest.mock import patch
# Importa ThreadPoolExecutor desde concurrent.futures.
from concurrent.futures import ThreadPoolExecutor

# Carga cv2 para usarlo en este ámbito.
import cv2
# Carga numpy como np para usarlo en este ámbito.
import numpy as np
# Importa AESGCM desde cryptography.hazmat.primitives.ciphers.aead.
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# Importa DEFAULTS desde app.preferences.
from app.preferences import DEFAULTS
# Importa Engine desde application.controls.
from application.controls import Engine
# Importa Phone, indicator desde application.phone.
from application.phone import Phone, indicator
# Importa MODELS_DIR desde core.paths.
from core.paths import MODELS_DIR
# Importa frame desde tests.test_hand_controls.
from tests.test_hand_controls import frame


# PhoneTests — Agrupa los casos que comprueban phone.
# Hereda de unittest.TestCase.
# Métodos definidos aquí → test_screen_and_shortcuts, test_wifi_exchange,
# test_serial_partial_reads_and_cancel, test_invalid_port.
class PhoneTests(unittest.TestCase):
    # PhoneTests.test_screen_and_shortcuts — Comprueba el siguiente comportamiento. Pantalla y atajos del
    # celular.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Engine, frame, engine.step, indicator,
    # self.assertAlmostEqual, self.assertEqual, len, json.dumps, np.load, patch, self.assertIn.
    # Al terminar normalmente devuelve None.
    def test_screen_and_shortcuts(self):
        # Llama a «Engine» con «models ← MODELS_DIR / 'lsc70'». Asigna el resultado a «engine».
        engine = Engine(MODELS_DIR / 'lsc70')
        # Llama a «frame» con «'palm', 'palm'». Asigna el resultado a «sample».
        sample = frame('palm', 'palm')
        # Llama a «engine.step» con «sample, 0, (1920, 1080), DEFAULTS, 'mouse'». Asigna el resultado a
        # «(status, _)».
        status, _ = engine.step(sample, 0, (1920,1080), DEFAULTS, 'mouse')
        # Llama a «indicator» con «status, mode ← 'mouse', cfg ← DEFAULTS, sample». Asigna el resultado a
        # «hud».
        hud = indicator(status, 'mouse', DEFAULTS, sample)
        # Lee de «sample» la selección «2». Asigna el resultado a «(w, h)».
        w,h = sample[2]
        # Comprueba igualdad numérica tolerando pequeñas diferencias mediante «self.assertAlmostEqual» con
        # «hud['rect'][2] * w / (hud['rect'][3] * h), 16 / 9, delta=0.02».
        self.assertAlmostEqual(hud['rect'][2]*w/(hud['rect'][3]*h), 16/9, delta=.02)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «len(hud['nodes']), 2».
        self.assertEqual(len(hud['nodes']), 2)
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «hud['cursor'], status['cursor']».
        self.assertEqual(hud['cursor'], status['cursor'])
        # Serializa los datos en JSON mediante «json.dumps» con «hud, allow_nan=False».
        json.dumps(hud, allow_nan=False)
        # Llama a «frame» con «'v', 'palm'». Asigna el resultado a «sample».
        sample = frame('v','palm')
        # Usa «np.load(MODELS_DIR / 'lsc_knn.npz')» durante el bloque y ejecuta su salida incluso si hay un
        # error.
        with np.load(MODELS_DIR/'lsc_knn.npz') as examples:
            # Lee de «examples['caracteristicas'][examples['etiquetas'] == 'd']» la selección «0». Asigna el
            # resultado a «sample[0][0]».
            sample[0][0] = examples['caracteristicas'][examples['etiquetas']=='d'][0]
        # Usa «patch('application.lsc.lsc70_inference.Candidate', side_effect=FileNotFoundError)» durante el
        # bloque y ejecuta su salida incluso si hay un error.
        with patch('application.lsc.lsc70_inference.Candidate', side_effect=FileNotFoundError):
            # Recorre «(1, 1.2, 1.5)» y asigna cada elemento a «t».
            for t in (1,1.2,1.5):
                # Llama a «engine.step» con «sample, t, (1920, 1080), DEFAULTS, 'mouse'». Asigna el resultado
                # a «(_, actions)».
                _, actions = engine.step(sample,t,(1920,1080),DEFAULTS,'mouse')
        # Comprueba que el conjunto contenga el valor mediante «self.assertIn» con «('command',
        # 'mode:multimedia'), actions».
        self.assertIn(('command','mode:multimedia'),actions)

    # PhoneTests.test_wifi_exchange — Comprueba el siguiente comportamiento. Intercambio de imagen y respuesta
    # por Wi-Fi.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → Phone, threading.Event, self.addCleanup, Listener,
    # ThreadPoolExecutor, patch, workers.submit, self.assertTrue, listening.wait, socket.create_connection,
    # client.makefile, client.sendall, stream.read, ec.generate_private_key, ec.SECP256R1,
    # key.public_key().public_bytes, key.public_key, self.assertEqual, hashlib.sha256(server).digest,
    # hashlib.sha256, HKDF(algorithm=hashes.SHA256(), length=72, salt=hashlib.sha256(server + pub).digest(),
    # …, HKDF, hashes.SHA256, hashlib.sha256(server + pub).digest, key.exchange, ec.ECDH,
    # serialization.load_der_public_key, AESGCM, struct.unpack, wait, sender.encrypt, 1 .to_bytes,
    # self.assertFalse, job.done, phone.confirm, response, job.result, cv2.imencode('.jpg', np.zeros((48, 64,
    # 3), np.uint8))[1].tobytes, cv2.imencode, np.zeros, 3 .to_bytes, range, struct.pack, len, phone.read,
    # phone.reply, self.assertRaises.
    # Al terminar normalmente devuelve None.
    def test_wifi_exchange(self):
        # Llama a «Phone» con «source ← 'wifi', stop ← threading.Event()». Asigna el resultado a «phone».
        phone=Phone('wifi',threading.Event())
        # Llama a «self.addCleanup» con «phone.release».
        self.addCleanup(phone.release)
        # Llama a «threading.Event» sin pasar argumentos. Asigna el resultado a «listening».
        listening=threading.Event()
        # PhoneTests.test_wifi_exchange.Listener — Define el objeto de prueba Listener.
        # Hereda de socket.socket.
        # Métodos definidos aquí → listen.
        class Listener(socket.socket):
            # PhoneTests.test_wifi_exchange.Listener.listen — Sustituye la espera de conexiones en la prueba
            # de red.
            # Parámetro backlog → interviene en «super().listen(backlog)».
            # Puede modificar self.port.
            # Llamadas directas según la ruta que se tome → super().listen, super, self.getsockname,
            # listening.set.
            # Al terminar normalmente devuelve None.
            def listen(self, backlog):
                # Llama a «super().listen» con «backlog».
                super().listen(backlog)
                # Lee de «self.getsockname()» la selección «1». Asigna el resultado a «self.port».
                self.port=self.getsockname()[1]
                # Llama a «listening.set» sin pasar argumentos.
                listening.set()
        # Llama a «Listener» sin pasar argumentos. Asigna el resultado a «listener».
        listener=Listener()
        # Asigna a «original» la referencia actual de «socket.socket».
        original=socket.socket
        # PhoneTests.test_wifi_exchange.sockets — Dirige la prueba a los canales locales controlados.
        # Parámetro args → argumentos de la operación.
        # Parámetro kwargs → opciones pasadas por nombre.
        # Llamadas directas según la ruta que se tome → original.
        # Retornos explícitos → original(*args, **kwargs) if args else listener.
        def sockets(*args,**kwargs):
            # Elige «original(*args, **kwargs)» si se cumple «args» y en otro caso usa «listener» y devuelve
            # el resultado.
            return original(*args,**kwargs) if args else listener
        # Llama a «ThreadPoolExecutor» con «1». Asigna el resultado a «workers».
        workers=ThreadPoolExecutor(1)
        # Llama a «self.addCleanup» con «workers.shutdown».
        self.addCleanup(workers.shutdown)
        # Llama a «self.addCleanup» con «phone.stop.set».
        self.addCleanup(phone.stop.set)
        # Usa «patch('application.phone.PORT', 0)» durante el bloque y ejecuta su salida incluso si hay un
        # error.
        with patch('application.phone.PORT',0), patch('application.phone.socket.socket',side_effect=sockets):
            # Llama a «workers.submit» con «phone.connect». Asigna el resultado a «job».
            job=workers.submit(phone.connect)
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «listening.wait(3)».
            self.assertTrue(listening.wait(3))
        # Usa «socket.create_connection(('127.0.0.1', listener.port), timeout=3)» durante el bloque y ejecuta
        # su salida incluso si hay un error.
        with socket.create_connection(('127.0.0.1', listener.port),timeout=3) as client:
            # Llama a «client.makefile» con «'rb'». Asigna el resultado a «stream».
            stream=client.makefile('rb')
            # Llama a «self.addCleanup» con «stream.close».
            self.addCleanup(stream.close)
            # Llama a «client.sendall» con «b'VC02'».
            client.sendall(b'VC02')
            # Llama a «stream.read» con «32». Asigna el resultado a «commit».
            commit=stream.read(32)
            # Llama a «ec.generate_private_key» con «ec.SECP256R1()». Asigna el resultado a «key».
            key=ec.generate_private_key(ec.SECP256R1())
            # Llama a «key.public_key().public_bytes» con «serialization.Encoding.DER,
            # serialization.PublicFormat.SubjectPublicKeyIn…». Asigna el resultado a «pub».
            pub=key.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
            # Llama a «client.sendall» con «pub».
            client.sendall(pub)
            # Llama a «stream.read» con «91». Asigna el resultado a «server».
            server=stream.read(91)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «hashlib.sha256(server).digest(), commit».
            self.assertEqual(hashlib.sha256(server).digest(),commit)
            # Llama a «HKDF(algorithm=hashes.SHA256(), length=72, salt=hashlib.sha256(se…» con
            # «key.exchange(ec.ECDH(), serialization.load_de…». Asigna el resultado a «material». Llamadas de
            # esta línea → hashlib.sha256(server + pub).digest().
            material=HKDF(algorithm=hashes.SHA256(), length=72, salt=hashlib.sha256(server+pub).digest(),
                          # Pasa el argumento info = «b'Visual Control v2'» a «HKDF». Llamadas de esta línea →
                          # key.exchange(ec.ECDH(), serialization.load_der_public_key(server)), ec.ECDH(),
                          # serialization.load_der_public_key(server).
                          info=b'Visual Control v2').derive(key.exchange(ec.ECDH(),serialization.load_der_public_key(server)))
            # Llama a «AESGCM» con «material[:32]». Asigna el resultado a «cipher».
            cipher=AESGCM(material[:32])
            # Llama a «AESGCM» con «material[32:64]». Asigna el resultado a «sender».
            sender=AESGCM(material[32:64])
            # Extrae los campos del mensaje binario mediante «struct.unpack» con «'>II', material[64:]».
            # Asigna el resultado a «(first, second)».
            first,second=struct.unpack('>II',material[64:])
            # PhoneTests.test_wifi_exchange.wait — Espera una etapa concreta de la prueba con límite de
            # tiempo.
            # Parámetro stage → interviene en «if phone.stage==stage:return».
            # Llamadas directas según la ruta que se tome → range, time.sleep, self.fail.
            # Retornos explícitos → None.
            def wait(stage):
                # Recorre «range(150)» y asigna cada elemento a «_».
                for _ in range(150):
                    # Entra en esta rama si se cumple «phone.stage == stage». Termina la función en este punto
                    # y devuelve None.
                    if phone.stage==stage:return
                    # Suspende este hilo durante el intervalo indicado mediante «time.sleep» con «0.01».
                    time.sleep(.01)
                # Llama a «self.fail» con «stage».
                self.fail(stage)
            # Llama a «wait» con «stage ← 'pc'».
            wait('pc')
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «phone.code, f'{first % 10000:04d}'».
            self.assertEqual(phone.code,f'{first%10000:04d}')
            # Llama a «client.sendall» con «sender.encrypt(1 .to_bytes(12, 'big'), b'PAIR…».
            client.sendall(sender.encrypt((1).to_bytes(12,'big'),b'PAIR',None))
            # Llama a «wait» con «stage ← 'phone'».
            wait('phone')
            # Exige que la condición sea falsa mediante «self.assertFalse» con «job.done()».
            self.assertFalse(job.done())
            # Llama a «phone.confirm» con «f'{second % 10000:04d}'».
            phone.confirm(f'{second%10000:04d}')
            # PhoneTests.test_wifi_exchange.response — Prepara la respuesta del otro extremo de la sesión
            # simulada.
            # Parámetro n → objeto de la prueba usado en return
            # json.loads(cipher.decrypt(n.to_bytes(12,'big'),strea…
            # Llamadas directas según la ruta que se tome → struct.unpack, stream.read, json.loads,
            # cipher.decrypt, n.to_bytes.
            # Retornos explícitos → json.loads(cipher.decrypt(n.to_bytes(12, 'big'), stream.read(length),
            # None)).
            def response(n):
                # Extrae los campos del mensaje binario mediante «struct.unpack» con «'>I', stream.read(4)».
                # Asigna el resultado a «(length,)».
                length,=struct.unpack('>I',stream.read(4))
                # Interpreta el texto JSON mediante «json.loads» con «cipher.decrypt(n.to_bytes(12, 'big'),
                # stream.…» y devuelve el resultado. Llamadas de esta línea → stream.read(length).
                return json.loads(cipher.decrypt(n.to_bytes(12,'big'),stream.read(length),None))
            # Exige que la condición sea verdadera mediante «self.assertTrue» con «response(2)['ready']».
            self.assertTrue(response(2)['ready'])
            # Llama a «job.result» sin pasar argumentos.
            job.result()
            # Llama a «cv2.imencode('.jpg', np.zeros((48, 64, 3), np.uint8))[1].tobytes» sin pasar argumentos.
            # Asigna el resultado a «jpg».
            jpg=cv2.imencode('.jpg',np.zeros((48,64,3),np.uint8))[1].tobytes()
            # Llama a «sender.encrypt» con «3 .to_bytes(12, 'big'), b'\x01' + jpg, None». Asigna el resultado
            # a «packet».
            packet=sender.encrypt((3).to_bytes(12,'big'),b'\x01'+jpg,None)
            # Recorre «range(2)» y asigna cada elemento a «_».
            for _ in range(2):
                # Llama a «client.sendall» con «struct.pack('>I', len(packet)) + packet».
                client.sendall(struct.pack('>I',len(packet))+packet)
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «phone.read()[1].shape, (64, 48, 3)».
            self.assertEqual(phone.read()[1].shape,(64,48,3))
            # Llama a «phone.reply» con «{'mode': 'mouse'}».
            phone.reply({'mode':'mouse'})
            # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
            # «response(4)['mode'], 'mouse'».
            self.assertEqual(response(4)['mode'],'mouse')
            # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un
            # error. Llama a «phone.read» sin pasar argumentos.
            with self.assertRaises(ValueError):phone.read()

    # PhoneTests.test_serial_partial_reads_and_cancel — Comprueba el siguiente comportamiento. Lecturas
    # parciales y cancelación en serie.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → threading.Event, Phone, Mock, self.assertEqual,
    # phone.receive, phone.send, phone.peer.write.assert_called_once_with, stop.set, self.assertRaises.
    # Al terminar normalmente devuelve None.
    def test_serial_partial_reads_and_cancel(self):
        # Importa Mock desde unittest.mock.
        from unittest.mock import Mock
        # Llama a «threading.Event» sin pasar argumentos. Asigna el resultado a «stop».
        stop=threading.Event()
        # Llama a «Phone» con «source ← 'COM5', stop». Asigna el resultado a «phone».
        phone=Phone('COM5',stop)
        # Llama a «Mock» con «in_waiting=2». Asigna el resultado a «phone.peer».
        phone.peer=Mock(in_waiting=2)
        # Usa «[b'ab', b'', b'cd']». Asigna el resultado a «phone.peer.read.side_effect».
        phone.peer.read.side_effect=[b'ab',b'',b'cd']
        # Exige igualdad entre el resultado y el valor esperado mediante «self.assertEqual» con
        # «phone.receive(4), b'abcd'».
        self.assertEqual(phone.receive(4),b'abcd')
        # Asigna «2» a «phone.peer.write.return_value».
        phone.peer.write.return_value=2
        # Llama a «phone.send» con «b'xy'».
        phone.send(b'xy')
        # Llama a «phone.peer.write.assert_called_once_with» con «b'xy'».
        phone.peer.write.assert_called_once_with(b'xy')
        # Llama a «stop.set» sin pasar argumentos.
        stop.set()
        # Usa «self.assertRaises(ConnectionError)» durante el bloque y ejecuta su salida incluso si hay un
        # error. Llama a «phone.receive» con «1».
        with self.assertRaises(ConnectionError):phone.receive(1)

    # PhoneTests.test_invalid_port — Comprueba el siguiente comportamiento. Rechazo del puerto inválido.
    # Sin argumentos explícitos además de la instancia.
    # Llamadas directas según la ruta que se tome → self.assertRaises, Phone, threading.Event.
    # Al terminar normalmente devuelve None.
    def test_invalid_port(self):
        # Usa «self.assertRaises(ValueError)» durante el bloque y ejecuta su salida incluso si hay un error.
        # Llama a «Phone» con «source ← 'COM0', stop ← threading.Event()».
        with self.assertRaises(ValueError):Phone('COM0',threading.Event())
