# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files

datas = collect_data_files('ytmusicapi')
datas += collect_data_files('spotdl')
datas += [
    ('src/ui/style.css', 'ui'),
    ("bin/windows/spotdl_win", "bin/windows/spotdl_win")
]

binaries = [
    ('bin/windows/yt-dlp_windows.exe', 'bin'),
    ('bin/windows/ffmpeg_win.exe', 'bin'),
    ('bin/windows/ffprobe_win.exe', 'bin')
]

a = Analysis(
    ['src/run.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=['res_rc'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='CamelDL_v2.0',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="res/images/cameldl_icon.ico"
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CamelDL_v2.0',
)
