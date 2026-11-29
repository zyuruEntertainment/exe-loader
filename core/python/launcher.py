"""Application launcher: validates PE, prepares env, runs via Wine."""

import os
import subprocess
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from core.python.configuration import Configuration, logs_dir
from core.python.native import NativeCore
from core.python.prefix_manager import PrefixManager
from core.python.wine_manager import WineManager


@dataclass
class LaunchResult:
    run_id: str
    pid: int
    command: List[str]
    exit_code: Optional[int]
    log_path: str
    started_at: float
    finished_at: Optional[float] = None
    error: Optional[str] = None


class Launcher:
    def __init__(self, config: Configuration, wine_manager: WineManager,
                 prefix_manager: PrefixManager, process_manager=None,
                 native: NativeCore = None):
        self.config = config
        self.wine_manager = wine_manager
        self.prefix_manager = prefix_manager
        self.process_manager = process_manager
        self.native = native or NativeCore()

    def validate_executable(self, path: str) -> None:
        p = Path(path).expanduser()
        if not p.exists():
            raise FileNotFoundError(f"Executable not found: {p}")
        if not p.is_file():
            raise ValueError(f"Not a file: {p}")
        if not os.access(p, os.R_OK):
            raise PermissionError(f"Cannot read executable: {p}")
        if os.geteuid() == 0:
            raise PermissionError("Refusing to run as root")
        if not self.native.exe_is_valid_pe(str(p)):
            raise ValueError(f"Not a valid Windows PE executable: {p}")

    def launch(self, path: str, prefix: str = None, args: List[str] = None,
               env_overrides: dict = None, wait: bool = True,
               background: bool = False) -> LaunchResult:
        args = args or []
        self.validate_executable(path)
        wine_info = self.wine_manager.detect()
        if not wine_info.installed:
            raise RuntimeError("Wine is not installed. Run 'exe-loader doctor'.")
        wine_bin = wine_info.binary

        if prefix is None:
            prefix = self.config.config.default_prefix

        env = dict(os.environ)
        env.update(self.prefix_manager.env_for(prefix))
        if env_overrides:
            env.update(env_overrides)

        run_id = uuid.uuid4().hex[:12]
        log_path = str(logs_dir() / f"{run_id}.log")
        cmd = [wine_bin, str(Path(path).expanduser().resolve())] + list(args)

        result = LaunchResult(run_id=run_id, pid=-1, command=cmd,
                            exit_code=None, log_path=log_path,
                            started_at=time.time())

        # safety: never run as root
        if os.geteuid() == 0:
            raise PermissionError("Refusing to launch as root")

        if background or not wait:
            proc = subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
            result.pid = proc.pid
            if self.process_manager is not None:
                self.process_manager.track(run_id, proc.pid, str(path), prefix, log_path)
            return result

        with open(log_path, "w", encoding="utf-8") as lf:
            proc = subprocess.run(cmd, env=env, stdout=lf, stderr=subprocess.STDOUT)
        result.pid = proc.pid if hasattr(proc, "pid") else -1
        result.exit_code = proc.returncode
        result.finished_at = time.time()
        if self.process_manager is not None:
            self.process_manager.track(run_id, result.pid, str(path), prefix, log_path,
                                      exit_code=result.exit_code,
                                      finished=True)
        return result