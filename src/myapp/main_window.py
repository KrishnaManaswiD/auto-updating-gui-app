from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QLabel, QMainWindow, QMessageBox

from myapp import APP_NAME, __version__, updater


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {__version__}")
        self.resize(640, 400)

        label = QLabel(f"Hello from {APP_NAME} v{__version__} - now with updates!")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(label)

        self._update_checker: updater.UpdateChecker | None = None
        if updater.updates_supported():
            # Wait a few seconds so the window appears before checking.
            QTimer.singleShot(3000, self.check_for_updates)

    def check_for_updates(self) -> None:
        if self._update_checker is not None and self._update_checker.isRunning():
            return
        checker = updater.UpdateChecker(self)
        checker.status.connect(self.statusBar().showMessage)
        checker.progress.connect(
            lambda p: self.statusBar().showMessage(f"Downloading update… {p}%")
        )
        checker.ready.connect(self._on_update_ready)
        self._update_checker = checker
        checker.start()

    def _on_update_ready(self, version: str) -> None:
        self.statusBar().showMessage(f"Version {version} is ready to install.")
        answer = QMessageBox.question(
            self,
            "Update ready",
            f"{APP_NAME} {version} has been downloaded.\n\n"
            "Restart now to update?\n"
            "If you choose No, it will be installed the next time you open the app.",
        )
        if answer == QMessageBox.StandardButton.Yes:
            updater.restart_into_update()

    def closeEvent(self, event) -> None:
        # If an update check is still running, give it a moment to finish.
        if self._update_checker is not None and self._update_checker.isRunning():
            self._update_checker.wait(3000)
        super().closeEvent(event)