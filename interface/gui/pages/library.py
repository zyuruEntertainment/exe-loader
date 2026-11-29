"""Application library page."""

try:
    from PySide6 import QtWidgets
except ImportError:
    QtWidgets = None

import os


class LibraryPage(QtWidgets.QWidget if QtWidgets else object):
    def __init__(self, ctx):
        if QtWidgets is None:
            return
        super().__init__()
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(QtWidgets.QLabel("Application Library"))
        self.table = QtWidgets.QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Name", "Prefix", "Executable"])
        layout.addWidget(self.table)
        row = QtWidgets.QHBoxLayout()
        self.path_edit = QtWidgets.QLineEdit()
        self.path_edit.setPlaceholderText("Path to .exe")
        row.addWidget(self.path_edit)
        btn = QtWidgets.QPushButton("Add")
        btn.clicked.connect(self._add)
        row.addWidget(btn)
        layout.addLayout(row)
        self.ctx = ctx
        self._refresh()

    def _refresh(self):
        apps = self.ctx["app"].list()
        self.table.setRowCount(len(apps))
        for i, a in enumerate(apps):
            self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(a.name))
            self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(a.prefix or "-"))
            self.table.setItem(i, 2, QtWidgets.QTableWidgetItem(a.exe_path))

    def _add(self):
        path = self.path_edit.text().strip()
        if not path:
            return
        try:
            self.ctx["app"].add(path)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, "Error", str(e))
            return
        self.path_edit.clear()
        self._refresh()