from PySide6.QtWidgets import QApplication

from myapp import APP_NAME, __version__
from myapp.main_window import MainWindow


def run(argv: list[str]) -> int:
    app = QApplication(argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)

    window = MainWindow()
    window.show()
    return app.exec()