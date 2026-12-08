# PyInstaller build recipe for My App.
# Run from the project root with:  pixi run build
import re
import sys
from pathlib import Path

ROOT = Path(SPECPATH).parent            # SPECPATH = the folder this file is in (packaging/)
SRC = ROOT / "src" / "myapp"

APP_NAME = "AutoUpdatingGuiApp"         # program file name; no spaces
BUNDLE_ID = "io.github.krishnamanaswid.autoupdatingguiapp" # macOS app ID; never change it after the first release

# Read the version from src/myapp/__init__.py, so it's set in only one place.
VERSION = re.search(
    r'__version__\s*=\s*"([^"]+)"',
    (SRC / "__init__.py").read_text(encoding="utf-8"),
).group(1)

# Include src/myapp/resources/ only if it contains files.
datas = []
resources = SRC / "resources"
if any(p.is_file() for p in resources.rglob("*")):
    datas.append((str(resources), "myapp/resources"))

a = Analysis(
    [str(SRC / "__main__.py")],         # the same entry point as `pixi run start`
    pathex=[str(ROOT / "src")],
    datas=datas,
    excludes=["tkinter"],               # not used; saves space
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,              # folder mode (required by Velopack)
    name=APP_NAME,
    console=False,                      # no black console window on Windows
    icon=None,                          # icons come later
)

coll = COLLECT(exe, a.binaries, a.datas, name=APP_NAME)

# On macOS, wrap the folder in a proper .app bundle.
if sys.platform == "darwin":
    app = BUNDLE(
        coll,
        name=f"{APP_NAME}.app",
        bundle_identifier=BUNDLE_ID,
        version=VERSION,
    )