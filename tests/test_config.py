import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.configuration import Configuration, PrefixConfig


def test_config_roundtrip():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        cfg.config.wine_binary = "/opt/wine/bin/wine"
        cfg.add_prefix("p1", "win32")
        cfg.save()
        cfg2 = Configuration(path=os.path.join(d, "config.json"))
        cfg2.load()
        assert cfg2.config.wine_binary == "/opt/wine/bin/wine"
        assert cfg2.get_prefix("p1").architecture == "win32"


def test_path_expansion():
    pc = PrefixConfig(name="x", path="~/foo")
    assert "~" not in str(pc.resolved_path())
    assert str(pc.resolved_path()).endswith("foo")


def test_default_prefix_present():
    with tempfile.TemporaryDirectory() as d:
        cfg = Configuration(path=os.path.join(d, "config.json"))
        cfg.load()
        assert cfg.get_prefix("default") is not None