import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.application import ApplicationManager
from core.python.configuration import Configuration
from core.python.launcher import Launcher
from core.python.native import NativeCore
from core.python.prefix_manager import PrefixManager
from core.python.process_manager import ProcessManager
from core.python.wine_manager import WineManager


def make_pe(path):
    data = b"MZ" + b"\x00" * 58 + (64).to_bytes(4, "little")
    data += b"PE\x00\x00" + (0x14c).to_bytes(2, "little") + b"\x00" * 18
    data += (0x10b).to_bytes(2, "little")
    with open(path, "wb") as f:
        f.write(data)


def test_validate_rejects_invalid():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        native = NativeCore()
        wm = WineManager(native=native, config=cfg.config)
        pm = PrefixManager(config=cfg, wine_manager=wm)
        proc = ProcessManager(native=native)
        launcher = Launcher(config=cfg, wine_manager=wm, prefix_manager=pm,
                           process_manager=proc, native=native)
        bad = os.path.join(d, "bad.exe")
        with open(bad, "wb") as f:
            f.write(b"not pe")
        try:
            launcher.validate_executable(bad)
            raised = False
        except ValueError:
            raised = True
        assert raised


def test_application_manager_add_remove():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        native = NativeCore()
        wm = WineManager(native=native, config=cfg.config)
        pm = PrefixManager(config=cfg, wine_manager=wm)
        proc = ProcessManager(native=native)
        launcher = Launcher(config=cfg, wine_manager=wm, prefix_manager=pm,
                           process_manager=proc, native=native)
        am = ApplicationManager(config=cfg, launcher=launcher, native=native)
        exe = os.path.join(d, "app.exe")
        make_pe(exe)
        app = am.add(exe, name="MyApp")
        assert app.name == "MyApp"
        assert am.get(app.id) is not None
        assert am.remove(app.id)
        assert am.get(app.id) is None