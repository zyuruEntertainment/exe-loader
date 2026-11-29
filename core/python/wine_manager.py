"""Wine detection and management."""

import os
import shutil
import subprocess
from dataclasses import dataclass
from typing import List, Optional

from core.python.native import NativeCore


@dataclass
class WineInfo:
    binary: Optional[str]
    version: str
    installed: bool


class WineManager:
    def __init__(self, native: NativeCore = None, config=None):
        self.native = native or NativeCore()
        self.config = config

    def detect(self) -> WineInfo:
        binary = self.native.wine_find_binary()
        # respect config override if set and exists
        if self.config is not None and getattr(self.config, "wine_binary", None):
            cfg_bin = self.config.wine_binary
            if cfg_bin and os.path.isfile(cfg_bin) and os.access(cfg_bin, os.X_OK):
                binary = cfg_bin
        installed = bool(binary) and os.path.isfile(binary) and os.access(binary, os.X_OK)
        version = ""
        if installed:
            version = self.native.wine_version(binary)
        return WineInfo(binary=binary if installed else None, version=version, installed=installed)

    def list_candidates(self) -> List[str]:
        cands = []
        for name in ("wine", "wine64", "wine32", "wine-stable", "wine-devel"):
            p = shutil.which(name)
            if p and p not in cands:
                cands.append(p)
        # common paths
        for p in ("/usr/bin/wine", "/usr/bin/wine64", "/usr/local/bin/wine", "/opt/wine/bin/wine"):
            if os.path.isfile(p) and os.access(p, os.X_OK) and p not in cands:
                cands.append(p)
        return cands

    def check_dependencies(self) -> List[str]:
        """Return list of missing recommended tools."""
        missing = []
        for tool in ("wine", "wineserver", "wineboot", "winecfg"):
            if shutil.which(tool) is None:
                # maybe alongside binary
                pass
        # check wineserver
        if shutil.which("wineserver") is None:
            missing.append("wineserver")
        if shutil.which("wineboot") is None:
            missing.append("wineboot")
        return missing

    def run_winecfg(self, prefix_path: str = None, env=None):
        wine = self.detect().binary
        if not wine:
            raise RuntimeError("Wine is not installed")
        e = dict(os.environ)
        if prefix_path:
            e["WINEPREFIX"] = str(prefix_path)
        if env:
            e.update(env)
        subprocess.run([wine, "winecfg"], env=e, check=False)

    def run_wineboot(self, prefix_path: str, env=None, init=True):
        wine = self.detect().binary
        if not wine:
            raise RuntimeError("Wine is not installed")
        e = dict(os.environ)
        e["WINEPREFIX"] = str(prefix_path)
        if env:
            e.update(env)
        args = [wine, "wineboot"]
        if init:
            args.append("--init")
        subprocess.run(args, env=e, check=False)

    def ensure_prefix_initialized(self, prefix_path: str, architecture: str = "win64"):
        """Run wineboot --init if prefix not yet initialized."""
        p = os.path.join(prefix_path, "system.reg")
        if os.path.exists(p):
            return False
        os.makedirs(prefix_path, exist_ok=True)
        env = {}
        if architecture:
            env["WINEARCH"] = "win64" if architecture == "win64" else "win32"
        self.run_wineboot(prefix_path, env=env, init=True)
        return True