"""CLI command implementations (business logic)."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (ROOT, os.path.join(ROOT, "core", "python"), os.path.join(ROOT, "interface")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.application import ApplicationManager
from core.python.configuration import Configuration
from core.python.launcher import Launcher
from core.python.native import NativeCore
from core.python.prefix_manager import PrefixManager
from core.python.process_manager import ProcessManager
from core.python.wine_manager import WineManager


def build_context():
    native = NativeCore()
    config = Configuration()
    config.load()
    wine = WineManager(native=native, config=config.config)
    prefix = PrefixManager(config=config, wine_manager=wine)
    process = ProcessManager(native=native)
    launcher = Launcher(config=config, wine_manager=wine,
                        prefix_manager=prefix, process_manager=process,
                        native=native)
    appmgr = ApplicationManager(config=config, launcher=launcher, native=native)
    return {
        "native": native,
        "config": config,
        "wine": wine,
        "prefix": prefix,
        "process": process,
        "launcher": launcher,
        "app": appmgr,
    }