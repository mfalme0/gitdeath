# PyInstaller spec file for gitdeath
import sys
import os
from pathlib import Path

project_root = Path(os.getcwd())
gitdeath_dir = project_root / "gitdeath"
frontend_static = project_root / "gitdeath" / "static"

# Collect all data files
datas = [
    # Frontend static files
    (str(frontend_static), "gitdeath/static"),
    # Config example
    (str(project_root / "config.example.toml"), "."),
    # README
    (str(project_root / "README.md"), "."),
]

# Hidden imports for PyInstaller
hiddenimports = [
    "gitdeath",
    "gitdeath.config",
    "gitdeath.main",
    "gitdeath.scheduler",
    "gitdeath.db",
    "gitdeath.db.models",
    "gitdeath.db.session",
    "gitdeath.db.repo",
    "gitdeath.scanner",
    "gitdeath.scanner.discovery",
    "gitdeath.scanner.git",
    "gitdeath.scanner.extract",
    "gitdeath.scanner.incremental",
    "gitdeath.scanner.language",
    "gitdeath.scanner.todo",
    "gitdeath.scanner.manifest",
    "gitdeath.scanner.readme",
    "gitdeath.scanner.summary",
    "gitdeath.scanner.orchestrator",
    "gitdeath.api",
    "gitdeath.api.routes.projects",
    "gitdeath.api.routes.stats",
    "gitdeath.api.routes.scan",
    "gitdeath.api.routes.folders",
    "gitdeath.api.routes.open",
    "gitdeath.api.schemas",
    "gitdeath.api.deps",
    "sqlalchemy",
    "sqlalchemy.orm",
    "sqlalchemy.dialects.sqlite",
    "pydantic",
    "pydantic_settings",
    "tomli",
    "tomli_w",
    "httpx",
    "apscheduler",
    "apscheduler.schedulers.background",
    "apscheduler.triggers.interval",
    "uvicorn",
    "uvicorn.protocols.http.h11_impl",
    "uvicorn.protocols.http.auto",
    "uvicorn.lifespan.on",
    "click",
    "rich",
    "re",
    "re._casefix",
    "_re",
    "inspect",
    "functools",
    "collections",
    "collections.abc",
    "json",
    "json.decoder",
]

# Exclude unnecessary packages to reduce size
excludes = [
    "tkinter",
    "matplotlib",
    "numpy",
    "pandas",
    "scipy",
    "PIL",
    "pytest",
    "setuptools",
    "wheel",
    "pip",
    "distutils",
    "pkg_resources",
    "xml",
    "curses",
    "dbm",
    "itertools",
    "math",
    "os",
    "re._casefix",
    "statistics",
    "time",
]

# Build options
block_cipher = None

# Runtime hooks
runtime_hooks = ["runtime_hook_re.py"]

a = Analysis(
    ["gitdeath/__main__.py"],
    pathex=[str(project_root)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=runtime_hooks,
    excludes=excludes,
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="gitdeath",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    runtime_hooks=runtime_hooks,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)