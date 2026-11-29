"""Process tracking and management for launched Windows apps."""

import json
import os
import signal
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from core.python.configuration import state_dir
from core.python.native import NativeCore


RUNS_FILE = state_dir() / "runs.json"


class ProcessManager:
    def __init__(self, native: NativeCore = None):
        self.native = native or NativeCore()
        self._runs: List[Dict[str, Any]] = []
        self._load()

    def _load(self):
        if RUNS_FILE.exists():
            try:
                with open(RUNS_FILE, encoding="utf-8") as f:
                    self._runs = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._runs = []

    def _save(self):
        RUNS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(RUNS_FILE, "w", encoding="utf-8") as f:
            json.dump(self._runs, f, indent=2, ensure_ascii=False)

    def track(self, run_id, pid, exe, prefix, log_path, exit_code=None, finished=False):
        entry = {
            "run_id": run_id,
            "pid": pid,
            "exe": exe,
            "prefix": prefix,
            "log_path": log_path,
            "started_at": datetime.now().isoformat(),
            "exit_code": exit_code,
            "finished": finished,
        }
        # update existing
        for r in self._runs:
            if r.get("run_id") == run_id:
                r.update(entry)
                self._save()
                return r
        self._runs.append(entry)
        self._save()
        return entry

    def list_runs(self) -> List[Dict[str, Any]]:
        # reconcile finished status
        for r in self._runs:
            pid = r.get("pid", -1)
            if not r.get("finished"):
                if pid > 0 and not self.native.is_alive(pid):
                    r["finished"] = True
                    if r.get("exit_code") is None:
                        r["exit_code"] = None
        self._save()
        return list(self._runs)

    def get_run(self, run_id) -> Optional[Dict[str, Any]]:
        for r in self._runs:
            if r.get("run_id") == run_id:
                return r
        return None

    def stop(self, pid: int, force: bool = False) -> bool:
        pid = int(pid)
        if pid <= 0:
            return False
        sig = 9 if force else 15
        rc = self.native.kill(pid, sig)
        # update runs
        for r in self._runs:
            if r.get("pid") == pid and not r.get("finished"):
                r["finished"] = True
                r["exit_code"] = -sig
        self._save()
        return rc == 0

    def clear_finished(self):
        self._runs = [r for r in self._runs if not r.get("finished")]
        self._save()

    def log_path(self, run_id) -> Optional[str]:
        r = self.get_run(run_id)
        return r.get("log_path") if r else None

    def read_log(self, run_id, tail_lines: int = 100) -> str:
        lp = self.log_path(run_id)
        if not lp or not Path(lp).exists():
            return ""
        with open(lp, encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
        return "".join(lines[-tail_lines:])

    def live_wine_processes(self) -> List[Dict[str, Any]]:
        return self.native.list_wine_processes()