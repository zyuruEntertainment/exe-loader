"""Application library manager (shared by GUI and CLI)."""

import os
import uuid
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional

from core.python.configuration import Configuration
from core.python.launcher import Launcher
from core.python.native import NativeCore


@dataclass
class Application:
    id: str
    name: str
    exe_path: str
    prefix: Optional[str] = None
    icon: Optional[str] = None
    args: List[str] = None
    env: Dict[str, str] = None

    def __post_init__(self):
        if self.args is None:
            self.args = []
        if self.env is None:
            self.env = {}

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, d):
        return cls(
            id=d.get("id") or uuid.uuid4().hex[:12],
            name=d.get("name") or os.path.basename(d.get("exe_path", "")),
            exe_path=d.get("exe_path", ""),
            prefix=d.get("prefix"),
            icon=d.get("icon"),
            args=d.get("args") or [],
            env=d.get("env") or {},
        )


class ApplicationManager:
    def __init__(self, config: Configuration, launcher: Launcher = None,
                 native: NativeCore = None):
        self.config = config
        self.launcher = launcher
        self.native = native or NativeCore()

    def _apps(self) -> List[Dict[str, Any]]:
        return self.config.config.applications

    def list(self) -> List[Application]:
        return [Application.from_dict(a) for a in self._apps()]

    def get(self, app_id: str) -> Optional[Application]:
        for a in self._apps():
            if a.get("id") == app_id:
                return Application.from_dict(a)
        return None

    def find_by_name(self, name: str) -> Optional[Application]:
        for a in self._apps():
            if a.get("name") == name:
                return Application.from_dict(a)
        return None

    def add(self, exe_path: str, name: str = None, prefix: str = None,
            icon: str = None, args: List[str] = None, env: dict = None) -> Application:
        # validate PE
        if not self.native.exe_is_valid_pe(exe_path):
            raise ValueError(f"Not a valid Windows PE executable: {exe_path}")
        app = Application(
            id=uuid.uuid4().hex[:12],
            name=name or os.path.basename(exe_path),
            exe_path=str(os.path.expanduser(exe_path)),
            prefix=prefix,
            icon=icon,
            args=args or [],
            env=env or {},
        )
        self.config.config.applications.append(app.to_dict())
        self.config.save()
        return app

    def remove(self, app_id: str) -> bool:
        before = len(self.config.config.applications)
        self.config.config.applications = [
            a for a in self.config.config.applications if a.get("id") != app_id
        ]
        if len(self.config.config.applications) < before:
            self.config.save()
            return True
        return False

    def update(self, app_id: str, **fields) -> Optional[Application]:
        for a in self.config.config.applications:
            if a.get("id") == app_id:
                for k, v in fields.items():
                    if k in ("name", "exe_path", "prefix", "icon", "args", "env"):
                        a[k] = v
                self.config.save()
                return Application.from_dict(a)
        return None

    def launch(self, app_id: str, **kwargs):
        app = self.get(app_id)
        if app is None:
            raise ValueError(f"Application not found: {app_id}")
        if self.launcher is None:
            raise RuntimeError("Launcher not configured")
        return self.launcher.launch(app.exe_path, prefix=app.prefix,
                                    args=app.args, env_overrides=app.env, **kwargs)