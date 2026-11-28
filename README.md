# Hello auto-updating app

A PySide6 window packaged with PyInstaller and updated with Velopack. The
automated installer and updates target 64-bit Windows.

## Run from source

Install Python 3.12, then run:

```shell
python -m pip install -r requirements.txt
python main.py
```

Update checks run only in the packaged Windows app installed by Velopack, not
when running from source. When an update is available, the app downloads it in
the background and restarts automatically to install it. Network or update
failures do not prevent the window from opening; another check occurs the next
time the app starts.

## Build and release

GitHub Actions builds a Windows installer on branch pushes and pull requests;
download the `Hello-Windows` workflow artifact to try it. To publish an update,
push a new increasing version tag such as `v1.0.0`, then `v1.0.1`. The workflow
creates a GitHub Release containing the setup executable, update package, and
Velopack release feed. Install the setup executable from the first release and
launch the installed app to receive later releases automatically.

The repository must be public so the app can read its release feed without
embedding credentials. The workflow needs permission to write repository
contents. The update source is fixed to this repository in `main.py`; change it
if distributing from a fork. Releases are full packages (not delta updates).
The installer is unsigned and Windows may display a SmartScreen warning.
