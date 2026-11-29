import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.native import NativeCore


def test_native_os():
    n = NativeCore()
    assert n.os_name()
    assert n.kernel_version()
    assert isinstance(n.is_debian_based(), bool)


def test_native_wine_detection():
    n = NativeCore()
    # wine may or may not be installed; just ensure no crash
    b = n.wine_find_binary()
    assert b is None or isinstance(b, str)
    assert isinstance(n.wine_installed(), bool)


def test_native_process_list():
    n = NativeCore()
    procs = n.list_processes()
    assert isinstance(procs, list)
    if procs:
        assert "pid" in procs[0]
        assert "cmdline" in procs[0]