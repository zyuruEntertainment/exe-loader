import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in (ROOT, os.path.join(ROOT, "core", "python")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.native import NativeCore


def make_pe(path, machine=0x14c, magic=0x10b):
    data = b"MZ" + b"\x00" * 58 + (64).to_bytes(4, "little")
    data += b"PE\x00\x00" + machine.to_bytes(2, "little") + b"\x00" * 18
    data += magic.to_bytes(2, "little")
    with open(path, "wb") as f:
        f.write(data)


def test_valid_pe(tmp_path):
    p = tmp_path / "a.exe"
    make_pe(str(p))
    n = NativeCore()
    assert n.exe_is_valid_pe(str(p))
    assert n.exe_architecture(str(p)) == "PE32"
    assert n.exe_machine(str(p)) == "x86"


def test_pe32plus(tmp_path):
    p = tmp_path / "b.exe"
    make_pe(str(p), machine=0x8664, magic=0x20b)
    n = NativeCore()
    assert n.exe_is_valid_pe(str(p))
    assert n.exe_architecture(str(p)) == "PE32+"
    assert n.exe_machine(str(p)) == "x86-64"


def test_invalid_pe(tmp_path):
    p = tmp_path / "c.exe"
    with open(p, "wb") as f:
        f.write(b"not a pe file")
    n = NativeCore()
    assert not n.exe_is_valid_pe(str(p))