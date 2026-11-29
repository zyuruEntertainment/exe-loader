"""Wine DPI manager: read/write LogPixels in a Wine prefix registry."""

import os
import re
import subprocess
from typing import Optional, Tuple

from core.python.configuration import Configuration
from core.python.native import NativeCore
from core.python.wine_manager import WineManager

REG_KEY = r"HKEY_CURRENT_USER\Control Panel\Desktop"
REG_VALUE = "LogPixels"

MIN_DPI = 72
MAX_DPI = 480
DEFAULT_DPI = 96


class DpiManager:
    def __init__(self, config: Configuration, wine_manager: Optional[WineManager] = None,
                 native: Optional[NativeCore] = None):
        self.config = config
        self.wine_manager = wine_manager or WineManager(config=config.config)
        self.native = native or NativeCore()

    # ---------- validation ----------
    @staticmethod
    def validate(dpi) -> int:
        try:
            value = int(dpi)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid DPI value: {dpi!r}. Expected an integer.")
        if value < MIN_DPI or value > MAX_DPI:
            raise ValueError(
                f"DPI {value} out of range. Allowed: {MIN_DPI}-{MAX_DPI}."
            )
        return value

    @staticmethod
    def scaling_percent(dpi: int) -> int:
        return int(round((dpi / DEFAULT_DPI) * 100))

    # ---------- prefix resolution ----------
    def _resolve_prefix(self, name: str):
        pc = self.config.get_prefix(name)
        if pc is None:
            raise ValueError(f"Prefix '{name}' not found in configuration.")
        path = pc.resolved_path()
        if not path.exists():
            raise FileNotFoundError(f"Prefix path does not exist: {path}")
        return pc, path

    def _wine_binary(self) -> str:
        info = self.wine_manager.detect()
        if not info.installed or not info.binary:
            raise RuntimeError("Wine is not installed. Run 'exe-loader doctor'.")
        return info.binary

    # ---------- read ----------
    def get_dpi(self, prefix_name: str) -> int:
        pc, path = self._resolve_prefix(prefix_name)
        wine = self._wine_binary()
        env = dict(os.environ)
        env["WINEPREFIX"] = str(path)
        env.setdefault("WINEDEBUG", "-all")
        cmd = [wine, "reg", "query", REG_KEY, "/v", REG_VALUE]
        try:
            result = subprocess.run(
                cmd, env=env, capture_output=True, text=True, timeout=30,
            )
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
            raise RuntimeError(f"Failed to query DPI registry: {e}")

        stdout = result.stdout or ""
        # parse "LogPixels    REG_DWORD    0x60 (96)" or decimal
        m = re.search(
            r"LogPixels\s+REG_DWORD\s+(0x[0-9a-fA-F]+|\d+)(?:\s*\((\d+)\))?",
            stdout,
        )
        if m:
            hex_or_dec = m.group(1)
            paren = m.group(2)
            if paren is not None:
                return int(paren)
            if hex_or_dec.lower().startswith("0x"):
                return int(hex_or_dec, 16)
            return int(hex_or_dec)

        # Missing value or key -> default 96
        combined = ((result.stdout or "") + " " + (result.stderr or "")).lower()
        if result.returncode != 0 and (
            "unable" in combined or "not found" in combined
            or "cannot find" in combined
        ):
            return DEFAULT_DPI
        if result.returncode != 0:
            raise RuntimeError(
                f"Failed to query DPI registry (exit {result.returncode}): "
                f"{(result.stderr or result.stdout).strip()}"
            )
        return DEFAULT_DPI

    # ---------- write ----------
    # Additional registry key that Wine's font subsystem consults.
    FONTS_KEY = r"HKEY_CURRENT_USER\Software\Wine\Fonts"

    def set_dpi(self, prefix_name: str, dpi) -> int:
        value = self.validate(dpi)
        pc, path = self._resolve_prefix(prefix_name)
        wine = self._wine_binary()
        env = dict(os.environ)
        env["WINEPREFIX"] = str(path)
        env.setdefault("WINEDEBUG", "-all")

        # Write both Desktop and Wine Fonts LogPixels so DPI stays consistent.
        targets = (REG_KEY, self.FONTS_KEY)
        for key in targets:
            cmd = [
                wine, "reg", "add", key, "/v", REG_VALUE,
                "/t", "REG_DWORD", "/d", str(value), "/f",
            ]
            try:
                subprocess.run(
                    cmd, env=env, capture_output=True, text=True, timeout=30, check=True,
                )
            except subprocess.CalledProcessError as e:
                raise RuntimeError(
                    f"Failed to set DPI in {key} (exit {e.returncode}): "
                    f"{(e.stderr or e.stdout or '').strip()}"
                )
            except (subprocess.TimeoutExpired, FileNotFoundError, OSError) as e:
                raise RuntimeError(f"Failed to set DPI registry ({key}): {e}")
        return value

    def reset_dpi(self, prefix_name: str) -> int:
        return self.set_dpi(prefix_name, DEFAULT_DPI)

    def get_info(self, prefix_name: str) -> Tuple[str, int, int]:
        pc, _ = self._resolve_prefix(prefix_name)
        dpi = self.get_dpi(prefix_name)
        return pc.name, dpi, self.scaling_percent(dpi)