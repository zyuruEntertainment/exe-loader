"""Process monitor page."""

try:
    from PySide6 import QtWidgets, QtCore
except ImportError:
    QtWidgets = None
    QtCore = None


class ProcessesPage(QtWidgets.QWidget if QtWidgets else object):
    def __init__(self, ctx):
        if QtWidgets is None:
            return
        super().__init__()
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(QtWidgets.QLabel("Process Monitor"))
        self.table = QtWidgets.QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["PID", "Command"])
        layout.addWidget(self.table)
        btn = QtWidgets.QPushButton("Refresh")
        btn.clicked.connect(self._refresh)
        layout.addWidget(btn)
        self.ctx = ctx
        self._refresh()

    def _refresh(self):
        procs = self.ctx["process"].live_wine_processes()
        self.table.setRowCount(len(procs))
        for i, p in enumerate(procs):
            self.table.setItem(i, 0, QtWidgets.QTableWidgetItem(str(p.get("pid"))))
            self.table.setItem(i, 1, QtWidgets.QTableWidgetItem(p.get("cmdline", "")))