import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.configuration import Configuration
from core.python.native import NativeCore
from core.python.prefix_manager import PrefixManager
from core.python.wine_manager import WineManager


def test_prefix_create_list_remove():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        wm = WineManager(native=NativeCore(), config=cfg.config)
        pm = PrefixManager(config=cfg, wine_manager=wm)
        pc = pm.create("myprefix", architecture="win64")
        assert pc.name == "myprefix"
        assert pm.get("myprefix") is not None
        # cannot remove default
        try:
            pm.remove("default", delete_files=True, confirm=True)
            raised = False
        except ValueError:
            raised = True
        assert raised
        pm.remove("myprefix", delete_files=False)
        assert pm.get("myprefix") is None


def test_prefix_remove_requires_confirm():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        wm = WineManager(native=NativeCore(), config=cfg.config)
        pm = PrefixManager(config=cfg, wine_manager=wm)
        pm.create("todelete", architecture="win64")
        try:
            pm.remove("todelete", delete_files=True, confirm=False)
            raised = False
        except PermissionError:
            raised = True
        assert raised


def test_prefix_env_for():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        wm = WineManager(native=NativeCore(), config=cfg.config)
        pm = PrefixManager(config=cfg, wine_manager=wm)
        pm.create("envtest", architecture="win64")
        env = pm.env_for("envtest")
        assert "WINEPREFIX" in env
        assert env["WINEARCH"] == "win64"