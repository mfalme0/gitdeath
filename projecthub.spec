# PyInstaller spec file for ProjectHub
import sys
import os
from pathlib import Path

project_root = Path(os.getcwd())
projecthub_dir = project_root / "projecthub"
frontend_static = project_root / "projecthub" / "static"

# Collect all data files
datas = [
    # Frontend static files
    (str(frontend_static), "projecthub/static"),
    # Config example
    (str(project_root / "config.example.toml"), "."),
    # README
    (str(project_root / "README.md"), "."),
]

# Hidden imports for PyInstaller
hiddenimports = [
    "projecthub",
    "projecthub.config",
    "projecthub.main",
    "projecthub.scheduler",
    "projecthub.db",
    "projecthub.db.models",
    "projecthub.db.session",
    "projecthub.db.repo",
    "projecthub.scanner",
    "projecthub.scanner.discovery",
    "projecthub.scanner.git",
    "projecthub.scanner.extract",
    "projecthub.scanner.incremental",
    "projecthub.scanner.language",
    "projecthub.scanner.todo",
    "projecthub.scanner.manifest",
    "projecthub.scanner.readme",
    "projecthub.scanner.summary",
    "projecthub.scanner.orchestrator",
    "projecthub.api",
    "projecthub.api.routes.projects",
    "projecthub.api.routes.stats",
    "projecthub.api.routes.scan",
    "projecthub.api.routes.folders",
    "projecthub.api.routes.open",
    "projecthub.api.schemas",
    "projecthub.api.deps",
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
    ["projecthub/__main__.py"],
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
    name="projecthub",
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