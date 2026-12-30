"""Pruebas sin Internet, instalador real ni acceso a la cámara."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from app import updates
from app.__main__ import frontend_html

ROOT = Path(__file__).resolve().parents[1]
DATA = b"solo una prueba"
ITEM = dict(version="0.1.10", url="https://example.org/Instalar.exe",
            size=len(DATA), sha256=hashlib.sha256(DATA).hexdigest())


class Response(BytesIO):
    def geturl(self):
        return updates.FEED


class UpdateTests(unittest.TestCase):
    def latest(self, item, current):
        payload = json.dumps({"schema": 1, "windows": item}).encode()
        with patch.object(updates, "fetch", return_value=Response(payload)):
            return updates.latest(current)

    def test_only_newer(self):
        self.assertIsNone(self.latest(None, "0.1.0"))
        self.assertIsNone(self.latest(ITEM, "0.1.10"))
        self.assertIsNone(self.latest(ITEM, "0.2.0"))
        self.assertEqual(self.latest(ITEM, "0.1.9").version, "0.1.10")

    def test_reject_bad_catalog(self):
        for bad in [dict(url="http://example.org/file"), dict(url="file:///tmp/test"),
                    dict(sha256="x"), dict(version="1.0.2-beta"), dict(size=0)]:
            with self.assertRaises(ValueError):
                self.latest(dict(ITEM, **bad), "0.0.1")

    def test_download_requires_exact_content(self):
        release = updates.Release(**ITEM)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for data in (DATA[:-1], DATA+b"x", b"x"*len(DATA)):
                with patch.object(updates, "fetch", return_value=Response(data)):
                    with self.assertRaises(ValueError):
                        updates.download(release, root, lambda p: None, threading.Event())
                    self.assertEqual(list(root.iterdir()), [])
            with patch.object(updates, "fetch", return_value=Response(DATA)):
                path = updates.download(release, root, lambda p: None, threading.Event())
                self.assertEqual(path.read_bytes(), DATA)

    def test_install_is_explicit(self):
        service = updates.Updates()
        service.release = updates.Release(**ITEM)
        with tempfile.TemporaryDirectory() as folder, patch.object(
                updates, "fetch", return_value=Response(DATA)), patch.object(updates, "launch") as launch:
            service.folder = Path(folder)
            ready = threading.Event()
            publish = service.publish
            def signal(status, **extra):
                publish(status, **extra)
                if status == "ready":
                    ready.set()
            service.publish = signal
            thread = threading.Thread(target=service._work, args=("download",), daemon=True)
            thread.start()
            try:
                self.assertTrue(ready.wait(3))
                service.request("later")
                launch.assert_not_called()
                service.request("install")
                thread.join(3)
                launch.assert_called_once()
                self.assertEqual(service.state["status"], "launching")
            finally:
                service.cancel.set()
                thread.join(1)

    def test_offline(self):
        service = updates.Updates()
        with patch.object(updates, "fetch", side_effect=TimeoutError):
            service._work("manual")
        self.assertEqual(service.state["status"], "offline")
        self.assertFalse(service.busy)

    def test_inline_guide_only_on_main(self):
        base = ROOT / "frontend"
        full = frontend_html(base)
        small = frontend_html(base, include_guide=False)
        self.assertEqual(full.count("data:image/jpeg;base64,"), 8)
        self.assertNotIn('url("guide/', full)
        self.assertNotIn("data:image/jpeg;base64,", small)
        self.assertNotIn("function openGestureGuide", small)
        self.assertIn("function openGestureGuide", full)
        self.assertIn("Modo oculto", full)

    def test_auto_check_online_only_once(self):
        service = updates.Updates()
        with tempfile.TemporaryDirectory() as folder, patch.object(
                updates, "internet_available", return_value=True) as online, patch.object(
                updates, "latest", return_value=None) as latest, patch.object(
                updates.threading, "Thread") as thread:
            service.folder = Path(folder)
            thread.return_value.start.side_effect = lambda: service._work("check")
            service.on_start(True)
            service.on_start(True)
            online.assert_called_once()
            latest.assert_called_once()
            self.assertEqual(service.state["status"], "current")

    def test_no_retry_after_offline_start_and_manual_still_works(self):
        service = updates.Updates()
        with tempfile.TemporaryDirectory() as folder, patch.object(
                updates, "internet_available", return_value=False) as online, patch.object(
                updates, "latest", return_value=None) as latest, patch.object(
                updates.threading, "Thread") as thread:
            service.folder = Path(folder)
            thread.return_value.start.side_effect = lambda: service._work(*thread.call_args.kwargs["args"])
            service.on_start(True)
            self.assertEqual(service.state["status"], "offline")
            online.return_value = True
            service.on_start(True)
            latest.assert_not_called()
            service.request("manual")
            latest.assert_called_once()
            online.assert_called_once()
            self.assertEqual(service.state["status"], "current")

    def test_disabled_and_failed_start_do_not_retry(self):
        with patch.object(updates, "latest", side_effect=TimeoutError) as latest, patch.object(
                updates, "internet_available", return_value=True), patch.object(
                updates.threading, "Thread") as thread, tempfile.TemporaryDirectory() as folder:
            disabled = updates.Updates()
            disabled.on_start(False)
            disabled.on_start(True)
            thread.assert_not_called()
            service = updates.Updates()
            service.folder = Path(folder)
            thread.return_value.start.side_effect = lambda: service._work("check")
            service.on_start(True)
            service.on_start(True)
            latest.assert_called_once()
            self.assertEqual(service.state["status"], "offline")

    def test_windows_connectivity_hint(self):
        import ctypes
        from unittest.mock import Mock
        api = Mock()
        with patch.object(updates.sys, "platform", "win32"), patch.object(
                ctypes, "WinDLL", return_value=api, create=True):
            for level in (0, 1, 2, 3, 4, 5):
                def read_hint(ptr):
                    ptr._obj.level = level
                    return 0
                api.GetNetworkConnectivityHint.side_effect = read_hint
                self.assertEqual(updates.internet_available(), level == 3)
            api.GetNetworkConnectivityHint.side_effect = OSError()
            self.assertFalse(updates.internet_available())
