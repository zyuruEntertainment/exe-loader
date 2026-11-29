import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.configuration import Configuration
from core.python.dpi_manager import DpiManager, DEFAULT_DPI


def test_validate_valid():
    assert DpiManager.validate(96) == 96
    assert DpiManager.validate(120) == 120
    assert DpiManager.validate(144) == 144
    assert DpiManager.validate("192") == 192


def test_validate_invalid():
    for v in (0, 10, 71, 481, 1000, "abc", None):
        try:
            DpiManager.validate(v)
            raised = False
        except ValueError:
            raised = True
        assert raised, v


def test_scaling_percent():
    assert DpiManager.scaling_percent(96) == 100
    assert DpiManager.scaling_percent(120) == 125
    assert DpiManager.scaling_percent(144) == 150
    assert DpiManager.scaling_percent(192) == 200


def test_prefix_not_found():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        dm = DpiManager(config=cfg)
        try:
            dm.get_dpi("nope")
            raised = False
        except ValueError:
            raised = True
        assert raised
        try:
            dm.set_dpi("nope", 120)
            raised = False
        except ValueError:
            raised = True
        assert raised


def test_default_constant():
    assert DEFAULT_DPI == 96