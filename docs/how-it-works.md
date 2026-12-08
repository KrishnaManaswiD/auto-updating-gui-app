# How it works

This document explains what happens inside the app and its pipelines: how it starts, how it updates itself, and how code on GitHub becomes an installer on someone's computer. For setup and everyday use, see the [README](../README.md).

**Contents:**
1. [The big picture](#1-the-big-picture)
2. [Three kinds of copy](#2-three-kinds-of-copy)
3. [Startup](#3-startup)
4. [The update check](#4-the-update-check)
5. [Installing an update](#5-installing-an-update)
6. [Versions: where they live and how they're compared](#6-versions-where-they-live-and-how-theyre-compared)
7. [The build (PyInstaller)](#7-the-build-pyinstaller)
8. [CI: every push](#8-ci-every-push)
9. [Releases: every tag](#9-releases-every-tag)
10. [Design decisions](#10-design-decisions)

---

## 1. The big picture

```mermaid
flowchart LR
    dev["Developer<br/>edits code"] -->|git push| ci["CI workflow<br/>lint · test · build<br/>(Win, macOS, Linux)"]
    dev -->|git push tag vX.Y.Z| rel["Release workflow<br/>build · package · publish"]
    rel -->|installers +<br/>update files| gh[("GitHub Releases")]
    gh -->|download Setup| user["User installs app"]
    user --> app["Installed app"]
    app -->|"checks for newer version<br/>(GitHub API)"| gh
    gh -->|"update package<br/>(full or delta)"| app
```

GitHub Releases does two jobs at once: it's the **download page** for new users, and the **update server** for existing ones.

---

## 2. Three kinds of copy

The same code runs in three situations, and the updater behaves differently in each:

| Copy | How it's started | `sys.frozen` | Installed by Velopack? | Updater |
|------|------------------|:---:|:---:|---------|
| **Source** | `pixi run start` | No | No | Skipped entirely. No timer, no network. |
| **Build** (local, or a CI artifact) | Running the program in `dist/` | Yes | No | Starts, finds it isn't installed, shows *"Automatic updates are off"* |
| **Installed** | From a release's installer | Yes | Yes | Fully active |

`sys.frozen` is set by PyInstaller in built programs. Velopack knows a copy is installed because its installer lays down its own files and records the version next to the app.

---

## 3. Startup

```mermaid
flowchart TD
    A["Program starts<br/>src/myapp/__main__.py → main()"] --> B{"sys.frozen?<br/>(built app)"}
    B -- No --> D
    B -- Yes --> C["velopack.App().run()"]
    C --> C1{"Started by Velopack<br/>for install / update /<br/>uninstall tasks?"}
    C1 -- Yes --> C2["Run the task<br/>and exit"]
    C1 -- No --> C3{"A downloaded update<br/>is waiting?"}
    C3 -- Yes --> C4["Apply it and restart<br/>into the new version"]
    C3 -- No --> D["myapp.app.run()<br/>create QApplication"]
    D --> E["MainWindow()<br/>title shows APP_NAME + __version__"]
    E --> F{"updates_supported()?<br/>(sys.frozen)"}
    F -- Yes --> G["Start a 3-second timer<br/>→ check_for_updates()"]
    F -- No --> H["Window shown,<br/>no update check"]
    G --> H2["Window shown"]
```

Key points:

- **`velopack.App().run()` must come first**, before any window is created. When Velopack installs, updates or uninstalls the app, it launches the program briefly with special arguments to run setup tasks, and the program must exit straight away rather than open a window.
- **Pending updates are applied here.** If the user clicked **No** on "Restart now?", the downloaded update waits on disk. On the next launch, `App().run()` sees it (its *auto-apply on startup* setting is on by default), installs it and restarts into the new version before the window ever appears.
- **The import of `myapp.app` happens after Velopack runs**, so a setup-task launch doesn't pay the cost of loading Qt.

---

## 4. The update check

All update logic lives in `src/myapp/updater.py`. `MainWindow` only starts it and reacts to its signals.

```mermaid
sequenceDiagram
    autonumber
    participant W as MainWindow<br/>(main thread)
    participant T as UpdateChecker<br/>(background thread)
    participant V as Velopack
    participant G as GitHub

    W->>T: start() — 3 s after the window opens
    T->>V: UpdateManager(GithubSource(REPO_URL))
    alt not installed by Velopack
        V-->>T: RuntimeError
        T-->>W: status "Automatic updates are off…"
    else installed
        T-->>W: status "Checking for updates…"
        T->>V: check_for_updates()
        V->>G: list releases (anonymous API call)
        V->>G: fetch releases.<channel>.json
        V->>V: compare highest version with installed version
        alt nothing newer
            V-->>T: None
            T-->>W: status "You have the latest version."
        else newer version found
            V-->>T: UpdateInfo (target version, package)
            T-->>W: status "Downloading version X…"
            T->>V: download_updates(info, progress)
            V->>G: download delta or full package
            V->>V: verify SHA-256, store locally
            V-->>T: progress 0…100 %
            T-->>W: progress → "Downloading update… N%"
            T-->>W: ready(version)
            W->>W: ask "Restart now to update?"
        end
    end
    Note over T,W: Any error (no internet, GitHub down…)<br/>→ status "Couldn't check for updates: …"
```

### Why a background thread?

Network calls can take seconds. Run on Qt's main thread, they'd freeze the window, and the OS would label it *"Not responding"*. `UpdateChecker` is a `QThread`. It talks back to the window only through **signals** (`status`, `progress`, `ready`), which Qt safely delivers to the main thread.

The Velopack `UpdateManager` is created **inside** the thread and used only there. When the user chooses to install, a fresh manager is created on the main thread (see [section 5](#5-installing-an-update)). Velopack objects are never passed between threads.

### What "checking" means

1. `GithubSource` asks GitHub's API for this repository's **published releases**. Drafts are ignored, and pre-releases are skipped by default.
2. Each release contains small index files, one per **channel**: `releases.win.json`, `releases.osx.json` and `releases.linux.json`. A copy only reads the index for the channel it was built for, so a Windows install never looks at Mac files.
3. The index lists every version with its package file name, size and **SHA-256** fingerprint.
4. Velopack takes the **highest version number** (by semantic versioning, not by date) and compares it with the **installed** version.

### Status bar messages

| Message | Meaning |
|---------|---------|
| *(empty)* | Running from source; the updater is switched off |
| Automatic updates are off: this copy wasn't installed with the installer. | A local or CI build, not an installed copy |
| Checking for updates… | Talking to GitHub |
| You have the latest version. | Nothing newer is published |
| Downloading version X… / Downloading update… N% | An update is being fetched |
| Version X is ready to install. | Downloaded; the restart dialog is showing or was dismissed |
| Couldn't check for updates: … | Network problem, GitHub unavailable, or (with a 404) a private repository |

Errors only ever reach the status bar. An update problem never crashes the app or interrupts the user. That's why `UpdateChecker.run()` deliberately catches every exception (`# noqa: BLE001`).

---

## 5. Installing an update

```mermaid
flowchart TD
    R["ready(version) signal"] --> Q{"Restart now<br/>to update?"}
    Q -- Yes --> Y["restart_into_update()<br/>new UpdateManager on main thread<br/>→ get_update_pending_restart()<br/>→ apply_updates_and_restart()"]
    Y --> Y2["App exits · Velopack swaps in the<br/>new files · new version starts"]
    Q -- No --> N["User keeps working<br/>(update stays downloaded)"]
    N --> N2["Next launch:<br/>velopack.App().run()<br/>applies it automatically"]
```

Velopack does the file swapping with its own small updater program, because a running program can't replace its own files, which matters most on Windows, where open files are locked. On macOS it replaces the whole `.app` bundle; on Linux it replaces the AppImage.

When the app closes while a check is still running, `closeEvent` waits up to 3 seconds for the thread, to avoid Qt destroying a running thread.

---

## 6. Versions: where they live and how they're compared

There is **one** source of truth:

```python
# src/myapp/__init__.py
__version__ = "0.2.0"
```

Everything else reads from it or is checked against it:

| Who | Gets the version from |
|-----|-----------------------|
| Window title | `__version__` |
| `pyproject.toml` (package metadata) | `__init__.py`, via `[tool.hatch.version]` |
| macOS bundle (`Info.plist`) | `packaging/myapp.spec` reads `__init__.py` |
| Release workflow | Checks the **tag** equals `__version__`, then passes it to `vpk pack --packVersion` |
| Velopack (installed copy) | The `--packVersion` it was packaged with |

Velopack compares **its own record** (from `--packVersion`), not the Python `__version__`. The tag check in `release.yml` keeps the two identical, so the window title and the updater always agree.

### Comparison rules

| Highest published vs installed | Result |
|---|---|
| Higher | Update offered |
| Same | "You have the latest version." |
| Lower | Ignored (Velopack only downgrades if `AllowVersionDowngrade` is turned on, and the `UpdateInfo` it returns would have `IsDowngrade = True`) |

This is why versions must only go up and never be reused. See *Version rules* in the README.

---

## 7. The build (PyInstaller)

`pixi run build` runs `pyinstaller packaging/myapp.spec --noconfirm --clean`. The spec file is the build recipe, and the same file is used on every OS:

1. **Analysis**: starts from `src/myapp/__main__.py` (the same entry point as `pixi run start`), follows every import, and collects Python, PySide6/Qt, Velopack's native library and the app's code. `src/myapp/resources/` is included if it has files.
2. **EXE + COLLECT** (folder mode): produces a small launcher program plus an `_internal/` folder holding everything else. `console=False` hides the console window on Windows.
3. **BUNDLE** (macOS only): wraps the folder in a proper `AutoUpdatingGuiApp.app` with the bundle ID and version.

**Folder mode is required.** Velopack updates a folder of files; PyInstaller's single-file mode (`--onefile`) isn't compatible. It's also faster to start and less likely to trigger antivirus false positives.

The version is read from `__init__.py` by a small regular expression in the spec, so it's never typed twice.

---

## 8. CI: every push

`.github/workflows/ci.yml` runs on every push to `main`, every pull request, and on demand.

```mermaid
flowchart LR
    P["push / PR"] --> M{"3 machines<br/>in parallel"}
    M --> W["Windows"]
    M --> Mac["macOS (Apple Silicon)"]
    M --> L["Linux (Ubuntu 22.04)"]
    W & Mac & L --> S["setup-pixi<br/>(exact versions from pixi.lock)"]
    S --> Li["lint"] --> Te["test<br/>(Qt offscreen)"] --> B["build"] --> A["upload dist/<br/>as artifact (7 days)"]
```

- **`setup-pixi`** installs the pinned Pixi version and recreates the environment **exactly** from `pixi.lock`. If the lock file is out of date with `pixi.toml` or `pyproject.toml`, this step fails on purpose.
- **Linux runs on Ubuntu 22.04** (glibc 2.35): just new enough for PySide6, and old enough that builds work on as many Linux systems as possible. It also catches upper/lower-case mistakes that Windows and macOS hide.
- **`QT_QPA_PLATFORM=offscreen`** lets Qt create windows on machines without a screen, so GUI tests run.
- **Permissions are read-only.** CI can't change the repository or publish anything.

---

## 9. Releases: every tag

`.github/workflows/release.yml` runs when a tag like `v0.3.0` is pushed. It has two stages.

```mermaid
flowchart TD
    T["git push origin v0.3.0"] --> B
    subgraph B["Stage 1 · Build (3 OSes in parallel)"]
        direction TB
        B1["Check tag == __version__"] --> B2["pixi run build<br/>(PyInstaller)"]
        B2 --> B3["Install .NET + vpk"]
        B3 --> B4["vpk download github<br/>(previous release, for deltas)"]
        B4 --> B5["vpk pack<br/>installer + full & delta packages<br/>+ releases.&lt;channel&gt;.json"]
        B5 --> B6["Keep Releases/ as artifact"]
    end
    B -->|all 3 succeeded| P
    subgraph P["Stage 2 · Publish (one OS at a time)"]
        direction TB
        P1["Windows: vpk upload github<br/>creates + publishes the release"] --> P2["macOS: adds its files (--merge)"]
        P2 --> P3["Linux: adds its files (--merge)"]
    end
    P --> R[("GitHub Release<br/>Auto Updating GUI App 0.3.0")]
```

### Stage 1: Build and package

| Step | Purpose |
|------|---------|
| Tag check | Stops the release if `v0.3.0` ≠ `__version__`, so the title, the package version and the release name always agree |
| `pixi run build` | The same PyInstaller build as CI |
| Install .NET 10 + `vpk` | `vpk` is Velopack's command-line packager. It's a .NET tool; `DOTNET_ROLL_FORWARD=Major` lets it (built for .NET 8) run on .NET 10. Its version must match the `velopack` Python package. |
| `vpk download github` | Fetches the previous release so `vpk pack` can create **delta** packages (only what changed). On the very first release there's nothing to fetch, which is fine. |
| `vpk pack` | Creates the installer (`Setup.exe` / `Setup.pkg` / `.AppImage`), the full update package (`.nupkg`), any delta packages, and the channel index (`releases.<channel>.json`). On macOS it's given the finished `.app` bundle. |

If **any** OS fails, nothing is published.

### Stage 2: Publish

Each OS uploads its own `Releases/` folder with `vpk upload github --merge --publish`. They run **one at a time** (`max-parallel: 1`), so they never race to create the same release: Windows creates it, and macOS and Linux add to it.

For the minute or two between the first and last upload, the release has only some platforms' files. A Mac or Linux user checking during that window simply sees no update yet. Harmless.

### Permissions and secrets

- `permissions: contents: write` allows the workflow to create releases.
- `secrets.GITHUB_TOKEN` is a temporary token GitHub creates for each run. Nothing to set up or renew.

---

## 10. Design decisions

| Decision | Why |
|----------|-----|
| **Pixi** for the environment | Installs Python itself and locks exact versions for all three OSes in one file; still allows conda-forge packages if native software is ever needed |
| **Runtime libraries in `pyproject.toml`, tools in `pixi.toml`** | One place per package; `pyproject.toml` stays a complete, standard description of the app |
| **PySide6 from PyPI, not conda-forge** | PyInstaller's Qt support is tested against the PyPI packages |
| **PyInstaller** (not Nuitka, for now) | Fast builds, mature PySide6 support, simplest to debug. Nuitka remains an option for faster startup or harder-to-decompile code. |
| **Velopack** (not tufup) | Makes the installers *and* handles updates, works natively with GitHub Releases, per-user installs without admin rights. Trade-off: update security relies on HTTPS, checksums and (later) code signing rather than TUF's signed metadata. |
| **Public repository** | The app reads releases anonymously. A private repo would need a token inside the app, which anyone could extract and use to read the source code. Alternatives (a separate public releases repo, S3/Azure hosting) are possible later. |
| **Updater skipped when running from source** | Avoids noisy errors and pointless network calls during development |
| **Updater runs in a `QThread`** | Keeps the window responsive during network calls |
| **3-second delay before checking** | Lets the window appear first, so startup feels instant |
| **"Later" installs on next launch** | Never interrupts the user; Velopack applies pending updates at startup automatically |
| **Version only in `__init__.py`, tag checked in CI** | One number to change, and the release can't drift from the code |
| **Two-stage release, sequential publish** | All-or-nothing releases, with no race between OSes creating the same release |
| **Linux built on Ubuntu 22.04** | Oldest supported base, for maximum compatibility |
| **SSH for pushing** | Avoids credential-manager sign-ins that lack the *workflow* permission needed to edit workflow files |