# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller konfigürasyon dosyası – Gerçek Zamanlı Sinyal Analizi.

Kullanım:
    pyinstaller signal_analyzer.spec

Bu spec dosyası basic paketleme yapılandırması sağlar.
Tek dosya (onefile) yerine dizin tabanlı dağıtım kullanır.
"""

import sys
from pathlib import Path

block_cipher = None

# Proje kök dizini
project_root = Path(SPECPATH)

a = Analysis(
    [str(project_root / 'main.py')],
    pathex=[str(project_root)],
    binaries=[],
    datas=[],
    hiddenimports=[
        'PySide6.QtWidgets',
        'PySide6.QtCore',
        'PySide6.QtGui',
        'pyqtgraph',
        'pyqtgraph.graphicsItems',
        'numpy',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib',
        'scipy',
        'pandas',
        'pytest',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='signal_analyzer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # GUI uygulama – konsol penceresi açılmaz
    disable_windowed_traceback=False,
    argv_emulation=True,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='signal_analyzer',
)
