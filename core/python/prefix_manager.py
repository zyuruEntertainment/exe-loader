"""Wine prefix management with per-application isolation."""

import os
import shutil
import tarfile
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from core.python.configuration import Configuration, PrefixConfig, prefixes_dir


class PrefixManager:
    def __init__(self, config: Configuration, wine_manager=None):
        self.config = config
        self.wine_manager = wine_manager

    def list_prefixes(self) -> List[PrefixConfig]:
        return list(self.config.config.prefixes)

    def get(self, name: str) -> Optional[PrefixConfig]:
        return self.config.get_prefix(name)

    def create(self, name: str, architecture: str = "win64", path: str = None) -> PrefixConfig:
        if not name or not name.strip():
            raise ValueError("Prefix name is required")
        if self.config.get_prefix(name) is not None:
            raise ValueError(f"Prefix '{name}' already exists")
        if architecture not in ("win32", "win64"):
            raise ValueError("Architecture must be win32 or win64")
        pc = self.config.add_prefix(name, architecture, path)
        pc_path = pc.resolved_path()
        pc_path.mkdir(parents=True, exist_ok=True)
        # initialize via wineboot if wine available
        if self.wine_manager is not None:
            try:
                self.wine_manager.ensure_prefix_initialized(str(pc_path), architecture)
            except Exception:
                # wine may be absent in tests/dev; leave directory
                pass
        self.config.save()
        return pc

    def remove(self, name: str, delete_files: bool = False, confirm: bool = False):
        pc = self.config.get_prefix(name)
        if pc is None:
            raise ValueError(f"Prefix '{name}' not found")
        if name == self.config.config.default_prefix:
            raise ValueError("Cannot remove the default prefix")
        if delete_files and not confirm:
            raise PermissionError("Prefix deletion requires explicit confirmation")
        path = pc.resolved_path()
        self.config.remove_prefix(name)
        self.config.save()
        if delete_files and confirm and path.exists():
            shutil.rmtree(path, ignore_errors=True)
        return pc

    def backup(self, name: str, destination: str = None) -> str:
        pc = self.config.get_prefix(name)
        if pc is None:
            raise ValueError(f"Prefix '{name}' not found")
        src = pc.resolved_path()
        if not src.exists():
            raise FileNotFoundError(f"Prefix path does not exist: {src}")
        if destination is None:
            ts = datetime.now().strftime("%Y%m%d-%H%M%S")
            destination = str(Path.home() / f"{name}-{ts}.tar.gz")
        dest = Path(destination)
        with tarfile.open(dest, "w:gz") as tar:
            tar.add(src, arcname=name)
        return str(dest)

    def restore(self, archive: str, name: str = None) -> str:
        archive = str(Path(archive).expanduser())
        if not os.path.exists(archive):
            raise FileNotFoundError(archive)
        if name is None:
            name = Path(archive).stem.split(".")[0]
        target = prefixes_dir() / name
        target.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive, "r:gz") as tar:
            tar.extractall(path=prefixes_dir())
        # register if missing
        if self.config.get_prefix(name) is None:
            self.config.add_prefix(name, "win64", str(target))
            self.config.save()
        return str(target)

    def env_for(self, name: str = None) -> dict:
        if name is None:
            name = self.config.config.default_prefix
        pc = self.config.get_prefix(name)
        if pc is None:
            # fallback: create in-memory default
            pc = PrefixConfig(name=name, architecture="win64", path=str(prefixes_dir() / name))
        env = {"WINEPREFIX": str(pc.resolved_path())}
        if pc.architecture:
            env["WINEARCH"] = "win64" if pc.architecture == "win64" else "win32"
        return env