"""Configuration management following XDG Base Directory Specification."""

import json
import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List


def xdg_config_home():
    return Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))


def xdg_data_home():
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))


def xdg_cache_home():
    return Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))


def xdg_state_home():
    return Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local" / "state"))


APP = "exe-loader"


def config_dir():
    return xdg_config_home() / APP


def data_dir():
    return xdg_data_home() / APP


def cache_dir():
    return xdg_cache_home() / APP


def state_dir():
    return xdg_state_home() / APP


def prefixes_dir():
    return data_dir() / "prefixes"


def logs_dir():
    return state_dir() / "logs"


def config_path():
    return config_dir() / "config.json"


@dataclass
class PrefixConfig:
    name: str
    architecture: str = "win64"  # win32 | win64
    path: str = ""

    def resolved_path(self) -> Path:
        p = self.path or str(prefixes_dir() / self.name)
        return Path(os.path.expanduser(os.path.expandvars(p)))


@dataclass
class AppConfig:
    wine_binary: str = "/usr/bin/wine"
    default_prefix: str = "default"
    wine_candidates: List[str] = field(default_factory=list)
    applications: List[Dict[str, Any]] = field(default_factory=list)
    prefixes: List[PrefixConfig] = field(default_factory=list)

    def to_dict(self):
        return {
            "wine": {
                "binary": self.wine_binary,
                "default_prefix": self.default_prefix,
                "candidates": self.wine_candidates,
            },
            "applications": self.applications,
            "prefixes": [asdict(p) for p in self.prefixes],
        }

    @classmethod
    def from_dict(cls, d):
        wine = d.get("wine", {}) or {}
        prefixes = [PrefixConfig(**p) for p in (d.get("prefixes") or [])]
        return cls(
            wine_binary=wine.get("binary", "/usr/bin/wine"),
            default_prefix=wine.get("default_prefix", "default"),
            wine_candidates=wine.get("candidates", []) or [],
            applications=d.get("applications", []) or [],
            prefixes=prefixes,
        )


class Configuration:
    def __init__(self, path=None):
        self.path = Path(path) if path else config_path()
        self.config = AppConfig()
        self._ensure_dirs()

    def _ensure_dirs(self):
        for d in (config_dir(), data_dir(), cache_dir(), state_dir(), prefixes_dir(), logs_dir()):
            d.mkdir(parents=True, exist_ok=True)

    def load(self):
        if self.path.exists():
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.config = AppConfig.from_dict(data)
            except (json.JSONDecodeError, OSError, TypeError, ValueError):
                # keep defaults on corrupt config
                self.config = AppConfig()
        # ensure default prefix exists in config
        if not self.config.prefixes:
            self.config.prefixes.append(PrefixConfig(name="default", architecture="win64",
                                                    path=str(prefixes_dir() / "default")))
        return self.config

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.config.to_dict(), f, indent=4, ensure_ascii=False)
            f.write("\n")

    def reset_to_default(self, default_config_path=None):
        if default_config_path and Path(default_config_path).exists():
            with open(default_config_path, encoding="utf-8") as f:
                data = json.load(f)
            self.config = AppConfig.from_dict(data)
        else:
            self.config = AppConfig()
            self.config.prefixes = [PrefixConfig(name="default", architecture="win64",
                                                path=str(prefixes_dir() / "default"))]
        self.save()

    def get_prefix(self, name):
        for p in self.config.prefixes:
            if p.name == name:
                return p
        return None

    def add_prefix(self, name, architecture="win64", path=None):
        if self.get_prefix(name) is not None:
            raise ValueError(f"Prefix '{name}' already exists")
        pc = PrefixConfig(name=name, architecture=architecture,
                          path=path or str(prefixes_dir() / name))
        self.config.prefixes.append(pc)
        return pc

    def remove_prefix(self, name):
        pc = self.get_prefix(name)
        if pc is None:
            raise ValueError(f"Prefix '{name}' not found")
        self.config.prefixes = [p for p in self.config.prefixes if p.name != name]
        return pc