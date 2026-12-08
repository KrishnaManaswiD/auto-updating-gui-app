# Auto Updating GUI App

[![CI](https://github.com/KrishnaManaswiD/auto-updating-gui-app/actions/workflows/ci.yml/badge.svg)](https://github.com/KrishnaManaswiD/auto-updating-gui-app/actions/workflows/ci.yml)

A desktop app built with Python and PySide6 (Qt). It runs on Windows, macOS and Linux, and **updates itself automatically** from this repository's GitHub Releases.

It also serves as a template for shipping Python GUI apps to people who don't know (or care) what Python is: they download an installer, and updates arrive on their own.

**Contents:**
[Using the app](#using-the-app) ·
[Supported systems](#supported-systems) ·
[How it's built](#how-its-built) ·
[Developer setup](#developer-setup) ·
[Everyday commands](#everyday-commands) ·
[Project layout](#project-layout) ·
[Where do new packages go?](#where-do-new-packages-go) ·
[Making a release](#making-a-release) ·
[Troubleshooting](#troubleshooting) ·
[License](#license)

For how the program works internally (startup, update checks, the build and release pipelines), see **[docs/how-it-works.md](docs/how-it-works.md)**.

---

## Just want to use the app?

> You don't need Python or anything else from this page to *use* the app.

1. Open the **[Releases](../../releases/latest)** page.
2. Under **Assets**, download the file for your system:

   | System  | File to download          |
   |---------|---------------------------|
   | Windows | the file ending in `-win-Setup.exe` |
   | macOS   | the file ending in `-osx-Setup.pkg` |
   | Linux   | the file ending in `.AppImage` |

   The other files (`.nupkg`, `.json`, `-Portable.zip`, `-delta` files) are used by the updater. You don't need them.

3. Install and open it:

   - **Windows:** run the `Setup.exe`. Because the app isn't code-signed yet, Windows shows **"Windows protected your PC"**. Click **More info → Run anyway**. The app installs for your user account only (no admin password), adds Desktop and Start-menu shortcuts, and opens.
   - **macOS:** open the `.pkg`. Because the app isn't signed or notarized yet, macOS blocks it the first time. Go to **System Settings → Privacy & Security**, scroll down, click **Open Anyway** and enter your password.
   - **Linux:** make the file executable and run it:
     ```bash
     chmod +x *.AppImage
     ./*.AppImage
     ```

### Updates

You don't need to do anything. A few seconds after the app opens, it checks for a newer version in the background (the status bar at the bottom of the window shows progress). If one exists, it downloads it and asks **"Restart now to update?"**:

- **Yes:** the app restarts into the new version.
- **No:** carry on. The update is installed automatically the next time you open the app.

### Uninstalling

- **Windows:** Settings → Apps → Installed apps → *Auto Updating GUI App* → Uninstall.
- **macOS:** drag the app from Applications to the Bin.
- **Linux:** delete the `.AppImage` file.

---

## Supported systems

| System  | Minimum version | Notes |
|---------|-----------------|-------|
| Windows | Windows 10 or 11, 64-bit | |
| macOS   | macOS 14 (Sonoma) | Apple Silicon (M1 or later). Intel Macs aren't built yet. |
| Linux   | 64-bit with glibc 2.34+ | e.g. Ubuntu 22.04+, Debian 12+, Fedora 35+ |

These minimums come from PySide6 6.12, the Qt version the app uses.

---

## How it's built

| Tool | Job |
|------|-----|
| [PySide6](https://doc.qt.io/qtforpython-6/) | The GUI toolkit (Qt for Python) |
| [Pixi](https://pixi.sh) | Installs Python and every package, and locks exact versions for all three OSes |
| [PyInstaller](https://pyinstaller.org) | Turns the Python code into a standalone program, with Python bundled inside |
| [Velopack](https://velopack.io) | Makes the installers, and powers the automatic updates |
| [GitHub Actions](https://docs.github.com/actions) | Tests, builds and releases on Windows, macOS and Linux |
| [GitHub Releases](../../releases) | Hosts the installers and acts as the update server |
| [Ruff](https://docs.astral.sh/ruff/) and [pytest](https://pytest.org) | Code checking and automated tests |

---

## Developer setup

You only need two tools: **Git**, to download the code, and **Pixi**, which installs everything else, including Python. You do **not** need to install Python yourself.

### 1. Install Git

- **Windows:** download and run the installer from <https://git-scm.com/download/win>. The default options are fine.
- **macOS:** open **Terminal** and run `xcode-select --install`, then click **Install**.
- **Linux:** `sudo apt install git` (Ubuntu/Debian) or `sudo dnf install git` (Fedora).

Check it worked: `git --version`

### 2. Install Pixi

**Windows** (PowerShell):
```powershell
powershell -ExecutionPolicy ByPass -c "irm -useb https://pixi.sh/install.ps1 | iex"
```
**macOS / Linux:**
```bash
curl -fsSL https://pixi.sh/install.sh | sh
```

**Close the terminal and open a new one**, so it finds the `pixi` command. Check: `pixi --version`.
The project's CI uses **Pixi 0.86.0**. Using the same version locally avoids surprises.

### 3. Linux only: Qt's system library

```bash
sudo apt install libxcb-cursor0      # Ubuntu/Debian
sudo dnf install xcb-util-cursor     # Fedora
```

### 4. Get the code

```bash
git clone git@github.com:KrishnaManaswiD/auto-updating-gui-app.git
cd auto-updating-gui-app
```
This uses SSH (see [Git sign-in problems](#git-sign-in-problems)). If you haven't set up SSH, use `https://github.com/KrishnaManaswiD/auto-updating-gui-app.git` instead.

### 5. Install the project and run it

```bash
pixi install       # first time: downloads Python and all packages (a few minutes)
pixi run start     # opens the app
```

Everything installs into a private `.pixi` folder inside the project. Nothing is installed system-wide.

### 6. Editor setup (optional)

Point your editor at the project's Python so it recognises the installed packages:

- **VS Code:** Ctrl+Shift+P → **Python: Select Interpreter** → pick the one inside `.pixi/envs/default/`.
- **PyCharm:** Settings → Python Interpreter → add the same path.

---

## Everyday commands

| Command           | What it does |
|-------------------|--------------|
| `pixi run start`  | Run the app from source |
| `pixi run test`   | Run the automated tests |
| `pixi run lint`   | Check the code for mistakes |
| `pixi run format` | Tidy the code layout automatically |
| `pixi run build`  | Build the standalone app into `dist/` (see below) |
| `pixi install`    | Re-sync after `pixi.toml`, `pyproject.toml` or `pixi.lock` change |
| `pixi update`     | Upgrade packages to their newest allowed versions (then test, and commit `pixi.lock`) |

### Building locally

You don't need to build locally to release; GitHub does that. A local build is useful for troubleshooting packaging problems quickly.

```bash
pixi run build
```

| OS | Result |
|----|--------|
| Windows | `dist\AutoUpdatingGuiApp\AutoUpdatingGuiApp.exe` |
| macOS   | `dist/AutoUpdatingGuiApp.app` |
| Linux   | `dist/AutoUpdatingGuiApp/AutoUpdatingGuiApp` |

The `_internal` folder next to the program holds Python, Qt and the app's code, so the whole folder is needed. `build/` holds PyInstaller's temporary working files. Both folders are ignored by Git.

A local build isn't *installed*, so its status bar says "Automatic updates are off". That's expected.

---

## Project layout

```
auto-updating-gui-app/
├── .github/
│   ├── dependabot.yml      Keeps GitHub Actions versions up to date
│   └── workflows/
│       ├── ci.yml          Lint, test and build on every push
│       └── release.yml     Build, package and publish on every version tag
├── docs/
│   └── how-it-works.md     How the program, builds and releases work
├── packaging/
│   └── myapp.spec          PyInstaller build recipe (same file for all OSes)
├── src/myapp/
│   ├── __init__.py         App name and version number (the ONLY place the version is set)
│   ├── __main__.py         Entry point: lets Velopack run first, then starts the app
│   ├── app.py              Creates the Qt application
│   ├── main_window.py      The main window; starts the update check
│   ├── updater.py          Checks for, downloads and installs updates
│   └── resources/          Images and other files used by the app
├── tests/                  Automated tests (pytest + pytest-qt)
├── pixi.toml               Development environment: Python version, tools, tasks
├── pixi.lock               Exact package versions for every OS (always commit this)
├── pyproject.toml          The app itself: name, version source, runtime libraries
└── LICENSE
```

---

## Where do new packages go?

The project has two configuration files, and each has its own job:

- **`pyproject.toml` describes the app**: its name, version, and the libraries it needs **to run**. Everything listed here ends up inside the installed app.
- **`pixi.toml` describes the development environment**: which Python to use, the tools developers need **to build and check** the app, and shortcut commands. None of these are shipped to users.

They're linked by one line in `pixi.toml`:
```toml
myapp = { path = ".", editable = true }
```
That tells Pixi to install the app, so Pixi reads `pyproject.toml` to see what the app needs and installs those libraries too:

```
pixi.toml       →  "install myapp"
                       ↓
pyproject.toml  →  "myapp needs pyside6, velopack, …"
                       ↓
Pixi installs them all and records exact versions in pixi.lock
```

| Package | Listed in | Shipped to users? |
|---------|-----------|-------------------|
| Python | `pixi.toml` | Yes, bundled into the build |
| PySide6, Velopack (app libraries) | `pyproject.toml` | Yes |
| PyInstaller, pytest, pytest-qt, ruff | `pixi.toml` | No |

**A library the app uses** (e.g. `pandas`): edit `pyproject.toml` **by hand**, add it to `dependencies`, then run `pixi install`. Don't use `pixi add` for these; it writes to `pixi.toml` instead.

**A developer-only tool** (e.g. `mypy`): `pixi add --pypi mypy`.

**Native, non-Python software** (e.g. `ffmpeg`): add it under `[dependencies]` in `pixi.toml`, from conda-forge.

**Always commit the updated `pixi.lock`** along with the file you changed.

There's only one environment. The libraries the app needs to run and the tools you develop with live together in the same .pixi environment. The split between the two files only decides what gets shipped to users, not what you can use locally.

---

## Making a release

1. Bump the version in `src/myapp/__init__.py`:
   ```python
   __version__ = "0.3.0"
   ```
2. Commit and push, and make sure CI is green.
3. Tag the commit and push the tag:
   ```bash
   git tag v0.3.0
   git push origin v0.3.0
   ```

The **Release** workflow then builds on all three OSes, packages each build with Velopack and publishes **Auto Updating GUI App 0.3.0** on the Releases page. Installed copies pick it up the next time they're opened. The whole run takes roughly 10–15 minutes.

### Version rules

- **The tag must match `__version__`.** The workflow stops if `v0.3.0` doesn't match `__version__ = "0.3.0"`.
- **Versions only go up, and each one is used once.** Installed apps only update to a *higher* version. Re-using or lowering a version number does nothing for existing users and creates confusing duplicates.
- **To undo a bad release, roll forward.** Revert the change and release it as the next version (e.g. `0.3.1`). To stop a bad release from spreading quickly, delete that release on GitHub; the next higher version fixes anyone who already has it.

### Versions to keep in sync

Dependabot keeps the `uses: …@vX` action versions current. These have to be updated by hand:

| Setting | Where | Must match |
|---------|-------|------------|
| `pixi-version: v0.86.0` | `ci.yml` and `release.yml` | your local `pixi --version` |
| `VPK_VERSION: 1.2.161` | `release.yml` | `velopack==1.2.161` in `pyproject.toml` |
| Python `3.14.*` | `pixi.toml` | `requires-python` in `pyproject.toml` |

### Never change

- **`PACK_ID: KrishnaManaswiD.AutoUpdatingGuiApp`** in `release.yml`. Installed copies use it to find their updates.
- **The program name `AutoUpdatingGuiApp`** in `packaging/myapp.spec`, and the **macOS `BUNDLE_ID`**.
- **The repository must stay public.** The app reads releases anonymously; a private repository makes every update check fail with a 404.

---

## Troubleshooting

### Running and building

**`pixi: command not found`**
Close the terminal and open a new one. If it still fails, restart your computer.

**`pixi install` fails: "pyside6 … has no wheels with a matching platform tag (e.g. manylinux_2_28_x86_64)"**
Pixi assumes an older Linux or macOS than PySide6 supports. The `platforms` list in `pixi.toml` sets the minimums (`glibc = "2.34"`, `macos = "14.0"`). Don't remove them.

**`qt.gui.icc: Bad XYZ content type`**
A harmless Qt message about your monitor's colour profile.

**Linux: `Could not load the Qt platform plugin "xcb"`**
Install the system library from [step 3](#3-linux-only-qts-system-library).

**The built app opens and immediately closes**
In `packaging/myapp.spec`, temporarily set `console=True`, rebuild, run the program from a terminal and read the error. Missing modules are often listed in `build/myapp/warn-myapp.txt`.

**CI test builds (from the Actions tab) won't start on macOS or Linux**
GitHub's artifact zips don't keep file permissions. After unzipping:
```bash
chmod +x AutoUpdatingGuiApp/AutoUpdatingGuiApp                    # Linux
chmod +x AutoUpdatingGuiApp.app/Contents/MacOS/AutoUpdatingGuiApp  # macOS
xattr -dr com.apple.quarantine AutoUpdatingGuiApp.app              # macOS
```
Real releases don't have this problem.

### Updates

**Status bar: "Automatic updates are off: this copy wasn't installed with the installer."**
Expected for local builds and CI test builds. Only copies installed from a release's installer update themselves.

**Status bar: "Couldn't check for updates: … http status: 404"**
The app can't see the repository's releases. Almost always this means the **repository is private**. Make it public (Settings → General → Danger Zone → Change visibility), and the installed app will work on its next launch. Also check that `REPO_URL` in `src/myapp/updater.py` exactly matches the repository address.

**A Publish job in the Release workflow is very slow or fails**
Usually GitHub is slow or short of machines. If it fails, open the run and click **Re-run failed jobs**. The upload adds to the existing release, so re-running is safe.

### Problems that only appear on Linux CI

Windows and macOS ignore upper/lower case in file names; Linux doesn't. So something can work locally and fail on the Linux job.

- **Errors like `file does not exist: src/myApp/__init__.py`:** a path somewhere uses different capitalisation from the real folder. Find leftovers with `git grep -n myApp`.
- **Renaming a file or folder to change only its case** must be done in two steps, or Windows won't notice:
  ```bash
  git mv src/myApp src/tmpname
  git mv src/tmpname src/myapp
  ```
- **Package folders must be all lowercase** (Ruff's rule N999 enforces this).

### Files that silently don't get committed

**CI says `Spec file "packaging/myapp.spec" not found!`**
GitHub's standard Python `.gitignore` template contains a `*.spec` rule. Remove that line, because our spec file is hand-written and needed, then commit the spec file. Check with:
```bash
git check-ignore -v packaging/myapp.spec   # prints the rule if the file is ignored
git ls-files packaging                     # lists what Git is actually tracking
```

**Workflow error: `Unexpected value 'version'`, `Unexpected value 'updates'`, `Required property is missing: jobs`**
`dependabot.yml` was put inside `.github/workflows/`, so GitHub tried to run it as a workflow. It belongs directly in `.github/`:
```bash
git mv .github/workflows/dependabot.yml .github/dependabot.yml
```

### Git sign-in problems

**`git push` fails: `refusing to allow an OAuth App to create or update workflow '.github/workflows/ci.yml' without 'workflow' scope`**

Files in `.github/workflows/` can run code on GitHub's machines, so GitHub requires an extra permission, the **workflow scope**, to change them. Your saved GitHub sign-in doesn't have it. Things to try, in order:

1. **If you use the GitHub CLI:**
   ```bash
   gh auth refresh -h github.com -s workflow
   ```
2. **Check which credential helper Git uses:**
   ```bash
   git config --show-origin --get-all credential.helper
   ```
   `manager-core` is an old name; switch to the current one with
   `git config --global credential.helper manager`.
3. **Sign out of the Git Credential Manager and sign in again:**
   ```bash
   git credential-manager github list                 # shows saved GitHub accounts
   git credential-manager github logout YOUR-USERNAME
   ```
   On Windows, also remove any `git:https://github.com…` entries in **Credential Manager → Windows Credentials**. The next `git push` should open a sign-in window. Choose **Sign in with your browser**, and check that the permissions it asks for include *workflows*.
4. **If the account keeps coming back** (it still shows up in `github list`, and `git push` never asks you to sign in), **switch to SSH**. That's what fixed it for this repository. SSH pushes aren't subject to the workflow-scope check, and the credential manager isn't involved.

**Switching to SSH:**

1. If you don't have a key yet, create one (accept the defaults):
   ```bash
   ssh-keygen -t ed25519 -C "your-email@example.com"
   ```
2. Copy the **public** key (the `.pub` file, never the one without an extension):
   ```powershell
   Get-Content $HOME\.ssh\id_ed25519.pub | Set-Clipboard   # Windows
   ```
   ```bash
   pbcopy < ~/.ssh/id_ed25519.pub                           # macOS
   ```
3. On GitHub: profile picture → **Settings → SSH and GPG keys → New SSH key**, paste it and save.
4. Test it. Type `yes` if asked about GitHub's fingerprint:
   ```bash
   ssh -T git@github.com
   ```
   You should see *"Hi YOUR-USERNAME! You've successfully authenticated…"*
5. Point the repository at SSH, then push:
   ```bash
   git remote set-url origin git@github.com:KrishnaManaswiD/auto-updating-gui-app.git
   git push
   ```

**`git push` says "No configured push destination"**
The project was started with `git init` rather than cloned. Connect it:
```bash
git remote add origin git@github.com:KrishnaManaswiD/auto-updating-gui-app.git
git branch -M main
git push -u origin main
```

**Pushing a tag doesn't start a release**
Tags aren't pushed by a plain `git push`. Push the tag explicitly: `git push origin v0.3.0`.

---

## License

This project's code is released under the [MIT License](LICENSE).

The installed app also bundles third-party software under its own licenses, notably **Qt and PySide6 (LGPL-3.0)**, **Python (PSF License)** and **Velopack (MIT)**.