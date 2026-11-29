"""Read-only display, GNOME, Wine and font diagnostics for EXE Loader."""

import os
import re
import shutil
import subprocess
from typing import Any, Dict, List, Optional


def _run(cmd: List[str], timeout: int = 10) -> Optional[str]:
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
        return None
    out = (r.stdout or "") + (r.stderr or "")
    return out.strip() if out.strip() else None


class DisplayDiagnostics:
    def __init__(self, config=None, wine_manager=None, dpi_manager=None):
        self.config = config
        self.wine_manager = wine_manager
        self.dpi_manager = dpi_manager

    # ---------- session ----------
    def session_info(self) -> Dict[str, Any]:
        info = {
            "session_type": os.environ.get("XDG_SESSION_TYPE", "Unknown"),
            "display": os.environ.get("DISPLAY", "Not set"),
            "wayland_display": os.environ.get("WAYLAND_DISPLAY", "Not set"),
            "xwayland": "Unknown",
        }
        if shutil.which("pgrep"):
            out = _run(["pgrep", "-x", "Xwayland"])
            info["xwayland"] = "Available" if out else "Not running"
        elif os.environ.get("DISPLAY"):
            info["xwayland"] = "Likely available"
        return info

    # ---------- display ----------
    def display_info(self) -> Dict[str, Any]:
        info = {
            "resolution": "Unknown",
            "x_server_dpi": "Unknown",
            "xft_dpi": "Unknown",
        }
        # xdpyinfo
        if shutil.which("xdpyinfo"):
            out = _run(["xdpyinfo"])
            if out:
                m = re.search(r"dimensions:\s+(\d+x\d+)\s+pixels", out)
                if m:
                    info["resolution"] = m.group(1)
                m = re.search(r"resolution:\s+(\d+x\d+)\s+dots per inch", out)
                if m:
                    info["x_server_dpi"] = m.group(1)
        # xrdb
        if shutil.which("xrdb"):
            out = _run(["xrdb", "-query"])
            if out:
                m = re.search(r"Xft\.dpi:\s*(\d+)", out)
                if m:
                    info["xft_dpi"] = m.group(1)
        # fallback xrandr for resolution
        if info["resolution"] == "Unknown" and shutil.which("xrandr"):
            out = _run(["xrandr"])
            if out:
                m = re.search(r"current\s+(\d+)\s+x\s+(\d+)", out)
                if m:
                    info["resolution"] = f"{m.group(1)}x{m.group(2)}"
        return info

    # ---------- gnome ----------
    def gnome_info(self) -> Dict[str, Any]:
        info = {
            "scaling_factor": "Unknown",
            "text_scaling_factor": "Unknown",
            "cursor_size": "Unknown",
            "experimental_features": "Unknown",
        }
        if not shutil.which("gsettings"):
            return info
        out = _run(["gsettings", "get", "org.gnome.desktop.interface", "scaling-factor"])
        if out:
            info["scaling_factor"] = out
        out = _run(["gsettings", "get", "org.gnome.desktop.interface", "text-scaling-factor"])
        if out:
            info["text_scaling_factor"] = out
        out = _run(["gsettings", "get", "org.gnome.desktop.interface", "cursor-size"])
        if out:
            info["cursor_size"] = out
        out = _run(["gsettings", "get", "org.gnome.mutter", "experimental-features"])
        if out:
            info["experimental_features"] = out
        return info

    # ---------- wine ----------
    def wine_info(self, prefix_name: Optional[str] = None) -> Dict[str, Any]:
        info: Dict[str, Any] = {
            "version": "Unknown",
            "binary": "Not available",
            "installed": False,
            "prefix": prefix_name or "Unknown",
            "desktop_dpi": "Unknown",
            "fonts_dpi": "Unknown",
        }
        if self.wine_manager is not None:
            wi = self.wine_manager.detect()
            info["installed"] = bool(wi.installed)
            info["binary"] = wi.binary or "Not available"
            info["version"] = wi.version or "Unknown"
        # registry DPI
        if prefix_name and self.dpi_manager is not None:
            try:
                info["desktop_dpi"] = self.dpi_manager.get_dpi(prefix_name)
            except Exception:
                info["desktop_dpi"] = "Unknown"
        # Wine Fonts LogPixels via reg
        if prefix_name and self.config is not None:
            try:
                pc = self.config.get_prefix(prefix_name)
                if pc is not None:
                    path = str(pc.resolved_path())
                    wine_bin = None
                    if self.wine_manager is not None:
                        wi = self.wine_manager.detect()
                        wine_bin = wi.binary if wi.installed else None
                    if wine_bin:
                        env = dict(os.environ)
                        env["WINEPREFIX"] = path
                        env.setdefault("WINEDEBUG", "-all")
                        r = subprocess.run(
                            [wine_bin, "reg", "query",
                             r"HKEY_CURRENT_USER\Software\Wine\Fonts", "/v", "LogPixels"],
                            env=env, capture_output=True, text=True, timeout=15,
                        )
                        out = (r.stdout or "") + (r.stderr or "")
                        m = re.search(r"LogPixels\s+REG_DWORD\s+(0x[0-9a-fA-F]+|\d+)(?:\s*\((\d+)\))?", out)
                        if m:
                            if m.group(2):
                                info["fonts_dpi"] = int(m.group(2))
                            else:
                                v = m.group(1)
                                info["fonts_dpi"] = int(v, 16) if v.lower().startswith("0x") else int(v)
            except Exception:
                info["fonts_dpi"] = "Unknown"
        return info

    # ---------- fonts ----------
    def font_info(self) -> Dict[str, Any]:
        info = {
            "tahoma": "Not found",
            "ms_sans_serif": "Not found",
            "segoe_ui": "Not found",
            "liberation_sans": "Not found",
            "dejavu_sans": "Not found",
            "fallback": "Unknown",
        }
        families = set()
        if shutil.which("fc-list"):
            out = _run(["fc-list", ":", "family"])
            if out:
                for line in out.splitlines():
                    for fam in line.split(","):
                        families.add(fam.strip().lower())
        def present(name):
            return name.lower() in families
        if present("tahoma"):
            info["tahoma"] = "Available"
        if present("ms sans serif") or present("microsoft sans serif"):
            info["ms_sans_serif"] = "Available"
        if present("segoe ui"):
            info["segoe_ui"] = "Available"
        if present("liberation sans"):
            info["liberation_sans"] = "Available"
        if present("dejavu sans"):
            info["dejavu_sans"] = "Available"
        # fallback guess
        if info["tahoma"] == "Not found" and info["liberation_sans"] == "Available":
            info["fallback"] = "Liberation Sans (likely)"
        elif info["dejavu_sans"] == "Available":
            info["fallback"] = "DejaVu Sans (likely)"
        else:
            info["fallback"] = "Unknown"
        # also check wine prefix fonts dirs
        if self.config is not None:
            try:
                for pc in self.config.config.prefixes:
                    p = pc.resolved_path() / "drive_c" / "windows" / "fonts"
                    if p.exists():
                        files = [f.name.lower() for f in p.iterdir() if f.is_file()]
                        if any("tahoma" in f for f in files) and info["tahoma"] == "Not found":
                            info["tahoma"] = "Available (prefix)"
                        if any("segoe" in f for f in files) and info["segoe_ui"] == "Not found":
                            info["segoe_ui"] = "Available (prefix)"
            except Exception:
                pass
        return info

    def full_report(self, prefix_name: Optional[str] = None) -> Dict[str, Any]:
        return {
            "session": self.session_info(),
            "display": self.display_info(),
            "gnome": self.gnome_info(),
            "wine": self.wine_info(prefix_name),
            "fonts": self.font_info(),
        }