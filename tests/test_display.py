import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.configuration import Configuration
from core.python.display_diagnostics import DisplayDiagnostics


def test_session_info_keys():
    dd = DisplayDiagnostics()
    info = dd.session_info()
    assert "session_type" in info
    assert "display" in info
    assert "wayland_display" in info
    assert "xwayland" in info


def test_display_info_keys():
    dd = DisplayDiagnostics()
    info = dd.display_info()
    assert set(info.keys()) == {"resolution", "x_server_dpi", "xft_dpi"}


def test_gnome_info_keys():
    dd = DisplayDiagnostics()
    info = dd.gnome_info()
    assert set(info.keys()) == {"scaling_factor", "text_scaling_factor", "cursor_size", "experimental_features"}


def test_font_info_keys():
    dd = DisplayDiagnostics()
    info = dd.font_info()
    for k in ("tahoma", "ms_sans_serif", "segoe_ui", "liberation_sans", "dejavu_sans", "fallback"):
        assert k in info


def test_full_report_structure():
    cfg = Configuration()
    cfg.load()
    dd = DisplayDiagnostics(config=cfg)
    report = dd.full_report(cfg.config.default_prefix)
    assert set(report.keys()) == {"session", "display", "gnome", "wine", "fonts"}


def test_wine_info_no_manager():
    dd = DisplayDiagnostics()
    info = dd.wine_info("default")
    assert info["installed"] is False
    assert info["binary"] == "Not available"