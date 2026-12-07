from myapp import __version__
from myapp.main_window import MainWindow


def test_window_title_shows_version(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    assert __version__ in window.windowTitle()