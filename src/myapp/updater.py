"""Checks GitHub Releases for a newer version and installs it, using Velopack."""

from __future__ import annotations

import sys

import velopack
from PySide6.QtCore import QThread, Signal

REPO_URL = "https://github.com/KrishnaManaswiD/auto-updating-gui-app"


def updates_supported() -> bool:
    """Only the built app can update itself. Running from source (pixi run start) cannot."""
    return getattr(sys, "frozen", False)


def _manager() -> velopack.UpdateManager:
    """Create a Velopack update manager that reads from this repo's GitHub Releases.

    Raises RuntimeError if this copy wasn't installed with Velopack's installer.
    """
    return velopack.UpdateManager(velopack.GithubSource(REPO_URL))


def _first_line(exc: Exception) -> str:
    """Return a one-line summary of an error, for the status bar.

    Velopack's errors can include a long technical trace; only the first line is useful to users.
    """
    return str(exc).splitlines()[0] if str(exc) else type(exc).__name__


class UpdateChecker(QThread):
    """Checks for an update and downloads it in the background, so the window never freezes."""

    status = Signal(str)    # short message for the status bar
    progress = Signal(int)  # download progress, 0-100
    ready = Signal(str)     # an update has been downloaded; carries its version number

    def run(self) -> None:
        try:
            manager = _manager()
        except RuntimeError:
            self.status.emit("Automatic updates are off: this copy wasn't installed with the installer.")
            return

        try:
            self.status.emit("Checking for updates…")
            info = manager.check_for_updates()
            if not info:
                self.status.emit("You have the latest version.")
                return

            version = info.TargetFullRelease.Version
            self.status.emit(f"Downloading version {version}…")
            manager.download_updates(info, self._on_progress)
            self.ready.emit(version)
        except Exception as exc:  # noqa: BLE001 - an update check must never crash the app
            # no internet, GitHub unavailable, etc.
            self.status.emit(f"Couldn't check for updates: {_first_line(exc)}")

    def _on_progress(self, percent, *_args) -> None:
        self.progress.emit(int(percent))


def restart_into_update() -> None:
    """Close the app, install the downloaded update and start the new version."""
    manager = _manager()
    pending = manager.get_update_pending_restart()
    if pending:
        manager.apply_updates_and_restart(pending)