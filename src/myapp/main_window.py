from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMainWindow

from myapp import APP_NAME, __version__


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.resize(640, 480)

        label = QLabel(f"Hello from {APP_NAME} v{__version__}")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(label)