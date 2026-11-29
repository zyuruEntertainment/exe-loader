"""Main application window (PySide6). Optional at runtime."""

try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError as e:  # pragma: no cover
    raise ImportError(
        "PySide6 is required for the GUI. Install it with: "
        "pip install PySide6  (or 'sudo apt install python3-pyside6')"
    ) from e

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (ROOT, os.path.join(ROOT, "core", "python"), os.path.join(ROOT, "interface")):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.python.configuration import Configuration


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.setWindowTitle("EXE Loader")
        self.resize(900, 600)
        self._apply_style()

        central = QtWidgets.QWidget()
        self.setCentralWidget(central)
        layout = QtWidgets.QHBoxLayout(central)

        self.sidebar = QtWidgets.QListWidget()
        self.sidebar.addItems(["Dashboard", "Library", "Settings", "Processes"])
        self.sidebar.setFixedWidth(160)
        layout.addWidget(self.sidebar)

        self.stack = QtWidgets.QStackedWidget()
        layout.addWidget(self.stack, 1)

        from interface.gui.pages.home import HomePage
        from interface.gui.pages.library import LibraryPage
        from interface.gui.pages.settings import SettingsPage
        from interface.gui.pages.processes import ProcessesPage

        self.pages = {
            "Dashboard": HomePage(ctx),
            "Library": LibraryPage(ctx),
            "Settings": SettingsPage(ctx),
            "Processes": ProcessesPage(ctx),
        }
        for name in ["Dashboard", "Library", "Settings", "Processes"]:
            self.stack.addWidget(self.pages[name])

        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)
        self.sidebar.setCurrentRow(0)

    def _apply_style(self):
        # monochrome minimal stylesheet
        self.setStyleSheet("""
            QWidget { background: #1e1e1e; color: #e0e0e0; font-family: monospace; }
            QMainWindow { background: #1e1e1e; }
            QListWidget { background: #252525; border: none; }
            QListWidget::item:selected { background: #404040; }
            QPushButton { background: #2a2a2a; border: 1px solid #444; padding: 6px 12px; }
            QPushButton:hover { background: #333; }
            QLineEdit, QTextEdit { background: #252525; border: 1px solid #444; }
            QTableWidget { background: #252525; gridline-color: #333; }
            QHeaderView::section { background: #2a2a2a; border: 1px solid #444; }
        """)


def run_gui(ctx=None):
    import sys as _sys
    if ctx is None:
        from interface.cli.commands import build_context
        ctx = build_context()
    app = QtWidgets.QApplication(_sys.argv)
    w = MainWindow(ctx)
    w.show()
    return app.exec()