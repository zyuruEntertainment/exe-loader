"""Dashboard page."""

try:
    from PySide6 import QtWidgets
except ImportError:
    QtWidgets = None


class HomePage(QtWidgets.QWidget if QtWidgets else object):
    def __init__(self, ctx):
        if QtWidgets is None:
            return
        super().__init__()
        layout = QtWidgets.QVBoxLayout(self)
        layout.addWidget(QtWidgets.QLabel("Dashboard"))
        native = ctx["native"]
        info = QtWidgets.QLabel(f"OS: {native.os_name()}  |  Kernel: {native.kernel_version()}")
        layout.addWidget(info)
        wi = ctx["wine"].detect()
        layout.addWidget(QtWidgets.QLabel(f"Wine installed: {wi.installed}  {wi.binary or ''}"))
        layout.addWidget(QtWidgets.QLabel(f"Prefixes: {len(ctx['config'].config.prefixes)}"))
        layout.addWidget(QtWidgets.QLabel(f"Applications: {len(ctx['config'].config.applications)}"))
        layout.addStretch()