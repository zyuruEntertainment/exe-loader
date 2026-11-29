"""Settings page."""

try:
    from PySide6 import QtWidgets
except ImportError:
    QtWidgets = None


class SettingsPage(QtWidgets.QWidget if QtWidgets else object):
    def __init__(self, ctx):
        if QtWidgets is None:
            return
        super().__init__()
        layout = QtWidgets.QFormLayout(self)
        layout.addRow(QtWidgets.QLabel("Settings"))
        self.wine_edit = QtWidgets.QLineEdit(ctx["config"].config.wine_binary)
        layout.addRow("Wine binary", self.wine_edit)
        btn = QtWidgets.QPushButton("Save")
        btn.clicked.connect(self._save)
        layout.addRow(btn)
        self.ctx = ctx

    def _save(self):
        self.ctx["config"].config.wine_binary = self.wine_edit.text().strip()
        self.ctx["config"].save()
        QtWidgets.QMessageBox.information(self, "Saved", "Configuration saved.")