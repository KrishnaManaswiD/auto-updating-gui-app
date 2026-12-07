# Auto updating GUI app

A desktop app built with Python and PySide6 (Qt). It runs on Windows, macOS and Linux and updates itself automatically.

> **Just want to use the app?** You don't need anything on this page. Download the installer for your system from the [Releases](../../releases) page and run it.

The rest of this page is for people who want to **work on the code**.

---

## Supported systems

| System  | Minimum version                                      |
|---------|------------------------------------------------------|
| Windows | Windows 10 or 11, 64-bit                             |
| macOS   | macOS 14 (Sonoma), Apple Silicon or Intel            |
| Linux   | 64-bit with glibc 2.34+ (Ubuntu 22.04+, Debian 12+, Fedora 35+) |

---

## Setup from scratch

You only need two tools: **Git**, to download the code, and **Pixi**, which installs everything else, including Python. You do **not** need to install Python yourself.

### 1. Install Git

**Windows**
Download and run the installer from <https://git-scm.com/download/win>. The default options are fine.

**macOS**
Open the **Terminal** app and run:
```bash
xcode-select --install
```
Click **Install** in the window that appears.

**Linux** (Ubuntu/Debian)
```bash
sudo apt update && sudo apt install git
```
Fedora: `sudo dnf install git`

Check that it worked: `git --version`

### 2. Install Pixi

**Windows**: open **PowerShell** and run:
```powershell
powershell -ExecutionPolicy ByPass -c "irm -useb https://pixi.sh/install.ps1 | iex"
```

**macOS / Linux**: open a terminal and run:
```bash
curl -fsSL https://pixi.sh/install.sh | sh
```

Then **close the terminal and open a new one**, so it can find the `pixi` command. Check that it worked:
```bash
pixi --version
```

### 3. Linux only: install Qt's system library

Qt needs one system library that minimal Linux installs sometimes lack:
```bash
sudo apt install libxcb-cursor0      # Ubuntu/Debian
sudo dnf install xcb-util-cursor     # Fedora
```

### 4. Download the code

```bash
git clone https://github.com/KrishnaManaswiD/auto-updating-gui-app.git
cd myapp
```

### 5. Install the project

```bash
pixi install
```

This downloads the right Python version and every package the project needs into a private `.pixi` folder inside the project. Nothing is installed system-wide. The first run takes a few minutes.

### 6. Run the app

```bash
pixi run start
```

A window titled **My App** should open.

---

## Everyday commands

| Command           | What it does                                    |
|-------------------|-------------------------------------------------|
| `pixi run start`  | Run the app from source                         |
| `pixi run test`   | Run the automated tests                         |
| `pixi run lint`   | Check the code for mistakes                     |
| `pixi run format` | Tidy the code layout automatically              |
| `pixi install`    | Re-sync packages after `pixi.toml`, `pyproject.toml` or `pixi.lock` changes |

---

## Project layout

```
myapp/
├── .github/workflows/   GitHub Actions: tests, builds and releases
├── packaging/           Build-only files (PyInstaller recipe, icons)
├── src/myapp/           The app's source code
│   ├── __init__.py      App name and version number (the only place the version is set)
│   ├── __main__.py      Entry point
│   ├── app.py           Creates the Qt application
│   └── main_window.py   The main window
├── tests/               Automated tests (pytest + pytest-qt)
├── pixi.toml            Development environment: Python version, dev tools, tasks
├── pixi.lock            Exact package versions for every OS (always commit this)
└── pyproject.toml       The app itself: name, version, runtime libraries
```

### Where do new packages go?

The project has two configuration files, and each has its own job:

- **`pyproject.toml` describes the app**: its name, its version, and the libraries it needs **to run**. Everything listed here ends up inside the installed app that users get.
- **`pixi.toml` describes the development environment**: which Python to use, the tools developers need **to build and check** the app, and shortcut commands like `pixi run start`. None of these tools are shipped to users.

The two files are linked by one line in `pixi.toml`:

```toml
myapp = { path = ".", editable = true }
```

This tells Pixi to install the app. To do that, Pixi reads `pyproject.toml` to see what the app needs, and installs those libraries too:

```
pixi.toml       →  "install myapp"
                       ↓
pyproject.toml  →  "myapp needs pyside6, velopack, …"
                       ↓
Pixi installs them all and records the exact versions in pixi.lock
```

So **every package is listed in exactly one place**:

| Package                              | Listed in        | Shipped to users? |
|--------------------------------------|------------------|-------------------|
| Python                               | `pixi.toml`      | Yes, bundled into the build |
| PySide6, Velopack (app libraries)    | `pyproject.toml` | Yes |
| PyInstaller, pytest, pytest-qt, ruff | `pixi.toml`      | No  |

#### Adding a library the app uses (e.g. `pandas`)

Edit `pyproject.toml` **by hand**:

```toml
dependencies = [
    "pyside6>=6.12",
    "velopack==1.2.161",
    "pandas>=2.2",
]
```

Then run `pixi install`, and check it worked with `pixi list pandas`.

Don't also add it to `pixi.toml`. Listing a package in two places lets the version rules drift apart. And **don't use `pixi add` for app libraries**: it writes to `pixi.toml`, not `pyproject.toml`.

#### Adding a developer-only tool (e.g. `mypy`)

```bash
pixi add --pypi mypy
```

This adds it to `pixi.toml` for you.

#### The exception: native, non-Python software

App libraries come from PyPI, the standard Python package index. Some native software (e.g. `ffmpeg`, `gdal`) installs better from **conda-forge**. Add those to the `[dependencies]` section of `pixi.toml` instead:

```toml
[dependencies]
python = "3.14.*"
ffmpeg = "*"
```

There's only one environment. The libraries the app needs to run and the tools you develop with live together in the same .pixi environment. The split between the two files only decides what gets shipped to users, not what you can use locally.

#### In every case

Commit **both** the file you changed **and** the updated `pixi.lock`, so everyone (including the GitHub build machines) gets exactly the same versions.

---

## Troubleshooting

**`pixi: command not found`**
Close the terminal and open a new one. If it still fails, restart your computer.

**`VelopackApp: ... NotInstalled` when running `pixi run start`**
This is expected. The updater only works in the installed app, not when running from source.

**`qt.gui.icc: Bad XYZ content type`**
This is a harmless Qt message about your monitor's colour profile, and you can ignore it.

**Linux: `Could not load the Qt platform plugin "xcb"`**
Install the system library from step 3.
