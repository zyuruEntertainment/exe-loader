import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.configuration import Configuration
from core.python.native import NativeCore
from core.python.wine_manager import WineManager


def test_wine_detect_no_crash():
    cfg = Configuration()
    cfg.load()
    wm = WineManager(native=NativeCore(), config=cfg.config)
    info = wm.detect()
    assert hasattr(info, "installed")
    assert hasattr(info, "binary")
    assert hasattr(info, "version")


def test_wine_candidates_list():
    cfg = Configuration()
    cfg.load()
    wm = WineManager(native=NativeCore(), config=cfg.config)
    cands = wm.list_candidates()
    assert isinstance(cands, list)


def test_wine_check_dependencies():
    cfg = Configuration()
    cfg.load()
    wm = WineManager(native=NativeCore(), config=cfg.config)
    deps = wm.check_dependencies()
    assert isinstance(deps, list)