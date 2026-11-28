import logging
import sys
import threading

import velopack
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow


RELEASES_URL = "https://github.com/KrishnaManaswiD/auto-updating-gui-app"


def check_for_updates():
    try:
        manager = velopack.UpdateManager(velopack.GithubSource(RELEASES_URL))
        update = manager.check_for_updates()
        if update is not None:
            manager.download_updates(update)
            manager.apply_updates_and_restart(update)
    except Exception:
        logging.exception("Could not check for or install updates")


def main():
    velopack.App().run()

    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("Hello")
    label = QLabel("Hello")
    label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    window.setCentralWidget(label)
    window.resize(400, 200)
    window.show()

    if sys.platform == "win32" and getattr(sys, "frozen", False):
        threading.Thread(target=check_for_updates, daemon=True).start()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
