# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for AT-Mind.exe — one-file desktop app (FastAPI + bundled Next.js UI).

Build from backend/:
    .venv\\Scripts\\python.exe -m PyInstaller --noconfirm --clean at-mind.spec
or from the repo root (also rebuilds the frontend first):
    powershell -ExecutionPolicy Bypass -File scripts\\build_exe.ps1
"""
from pathlib import Path

from PyInstaller.utils.hooks import collect_submodules
from PyInstaller.utils.win32.versioninfo import (
    FixedFileInfo,
    StringFileInfo,
    StringStruct,
    StringTable,
    VarFileInfo,
    VarStruct,
    VSVersionInfo,
)

BACKEND_DIR = Path(SPECPATH).resolve()
ROOT_DIR = BACKEND_DIR.parent
FRONTEND_OUT = ROOT_DIR / "frontend" / "out"
SCHEMA = ROOT_DIR / "docs" / "evaluation.schema.json"
APP_VERSION = (0, 1, 0, 0)

if not (FRONTEND_OUT / "index.html").is_file():
    raise SystemExit(
        "frontend/out غير موجود — شغّل أولاً: cd frontend && npm run build (أو استخدم scripts\\build_exe.ps1)"
    )


def _genai_filter(name: str) -> bool:
    parts = name.split(".")
    return "tests" not in parts and not parts[-1].startswith("_test")


# google.genai loads its submodules lazily via importlib → collect them explicitly.
hiddenimports = (
    collect_submodules("uvicorn")
    + collect_submodules("google.genai", filter=_genai_filter)
    + collect_submodules("google.auth")
    + collect_submodules("google.oauth2")
    + [
        "app.desktop_app",
        "app.agents.providers.gemini",
        "app.agents.providers.relay",
        "app.agents.providers.mock",
        "python_multipart",
        "multipart",
    ]
)

# Packages that belong to the server edition / dev tooling and are not needed by the desktop exe.
excludes = [
    "alembic",
    "anthropic",
    "IPython",
    "jupyter",
    "matplotlib",
    "numpy",
    "notebook",
    "openai",
    "pandas",
    "PIL",
    "pip",
    "psycopg",
    "pytest",
    "_pytest",
    "PyQt5",
    "PyQt6",
    "PySide2",
    "PySide6",
    "redis",
    "rq",
    "scipy",
    "setuptools",
    "sphinx",
    "sqlalchemy",
    "supabase",
    "tkinter",
    "wheel",
]

datas = [
    (str(FRONTEND_OUT), "web"),
    (str(SCHEMA), "docs"),
]

version_info = VSVersionInfo(
    ffi=FixedFileInfo(
        filevers=APP_VERSION,
        prodvers=APP_VERSION,
        mask=0x3F,
        flags=0x0,
        OS=0x40004,
        fileType=0x1,
        subtype=0x0,
        date=(0, 0),
    ),
    kids=[
        StringFileInfo(
            [
                StringTable(
                    "040904B0",
                    [
                        StringStruct("CompanyName", "QUTB LABS"),
                        StringStruct("FileDescription", "AT-Mind - Smart Lab Report Grader"),
                        StringStruct("FileVersion", "0.1.0"),
                        StringStruct("InternalName", "AT-Mind"),
                        StringStruct("LegalCopyright", "Copyright (c) 2026 QUTB LABS"),
                        StringStruct("OriginalFilename", "AT-Mind.exe"),
                        StringStruct("ProductName", "AT-Mind"),
                        StringStruct("ProductVersion", "0.1.0"),
                    ],
                )
            ]
        ),
        VarFileInfo([VarStruct("Translation", [1033, 1200])]),
    ],
)

a = Analysis(
    ["desktop_entry.py"],
    pathex=[str(BACKEND_DIR)],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="AT-Mind",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version=version_info,
)
