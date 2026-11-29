"""ctypes bridge to the C++ native core (libexeloader_core.so)."""

import ctypes
import os
import sys

_LIB_NAMES = ("libexeloader_core.so", "exeloader_core.so")
_SEARCH = []

env = os.environ.get("EXELOADER_LIB")
if env:
    _SEARCH.append(env)

# project build dir
_here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_SEARCH.append(os.path.join(_here, "build"))
_SEARCH.append(os.path.join(_here, "core", "cpp", "build"))
# system
_SEARCH.append("/usr/lib")
_SEARCH.append("/usr/lib/exe-loader")
_SEARCH.append("/usr/local/lib")
_SEARCH.append("/usr/lib/x86_64-linux-gnu")


def _find_lib():
    for d in _SEARCH:
        if not d:
            continue
        for name in _LIB_NAMES:
            p = os.path.join(d, name)
            if os.path.isfile(p):
                return p
    # maybe on sys path
    for name in _LIB_NAMES:
        try:
            return ctypes.util.find_library(name.replace("lib", "").replace(".so", ""))
        except Exception:
            pass
    return None


class NativeCore:
    def __init__(self):
        path = _find_lib()
        if not path:
            raise RuntimeError(
                "Native core library not found. Build it with 'make' in the project root."
            )
        self._lib = ctypes.CDLL(path)
        self._lib.sys_os_name.restype = ctypes.c_char_p
        self._lib.sys_kernel_version.restype = ctypes.c_char_p
        self._lib.sys_is_debian_based.restype = ctypes.c_int
        self._lib.wine_find_binary.restype = ctypes.c_char_p
        self._lib.wine_get_version.restype = ctypes.c_char_p
        self._lib.wine_get_version.argtypes = [ctypes.c_char_p]
        self._lib.wine_is_installed.restype = ctypes.c_int
        self._lib.exe_is_valid_pe.restype = ctypes.c_int
        self._lib.exe_is_valid_pe.argtypes = [ctypes.c_char_p]
        self._lib.exe_architecture.restype = ctypes.c_char_p
        self._lib.exe_architecture.argtypes = [ctypes.c_char_p]
        self._lib.exe_machine.restype = ctypes.c_char_p
        self._lib.exe_machine.argtypes = [ctypes.c_char_p]
        self._lib.exe_subsystem.restype = ctypes.c_int
        self._lib.exe_subsystem.argtypes = [ctypes.c_char_p]
        self._lib.proc_list_json.restype = ctypes.c_char_p
        self._lib.proc_list_wine_json.restype = ctypes.c_char_p
        self._lib.proc_kill.restype = ctypes.c_int
        self._lib.proc_kill.argtypes = [ctypes.c_int, ctypes.c_int]
        self._lib.proc_is_alive.restype = ctypes.c_int
        self._lib.proc_is_alive.argtypes = [ctypes.c_int]

    def os_name(self):
        return self._lib.sys_os_name().decode("utf-8", "replace")

    def kernel_version(self):
        return self._lib.sys_kernel_version().decode("utf-8", "replace")

    def is_debian_based(self):
        return bool(self._lib.sys_is_debian_based())

    def wine_find_binary(self):
        v = self._lib.wine_find_binary().decode("utf-8", "replace")
        return v or None

    def wine_version(self, binary=None):
        b = (binary or self.wine_find_binary() or "").encode()
        return self._lib.wine_get_version(b).decode("utf-8", "replace")

    def wine_installed(self):
        return bool(self._lib.wine_is_installed())

    def exe_is_valid_pe(self, path):
        return bool(self._lib.exe_is_valid_pe(str(path).encode()))

    def exe_architecture(self, path):
        return self._lib.exe_architecture(str(path).encode()).decode("utf-8", "replace")

    def exe_machine(self, path):
        return self._lib.exe_machine(str(path).encode()).decode("utf-8", "replace")

    def exe_subsystem(self, path):
        return int(self._lib.exe_subsystem(str(path).encode()))

    def list_processes(self):
        import json
        raw = self._lib.proc_list_json().decode("utf-8", "replace")
        return json.loads(raw) if raw else []

    def list_wine_processes(self):
        import json
        raw = self._lib.proc_list_wine_json().decode("utf-8", "replace")
        return json.loads(raw) if raw else []

    def kill(self, pid, sig=15):
        return self._lib.proc_kill(int(pid), int(sig))

    def is_alive(self, pid):
        return bool(self._lib.proc_is_alive(int(pid)))