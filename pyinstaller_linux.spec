# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files

datas = collect_data_files('ytmusicapi')
datas += collect_data_files('spotdl')
datas += [
    ('project/src/ui/style.css', 'ui'),
    ('project/config.default.json', '.')
]

binaries = [
    ('project/bin/linux/yt-dlp_linux', 'bin'),
    ('project/bin/linux/ffmpeg_linux', 'bin'),
    ('project/bin/linux/ffprobe_linux', 'bin'),
    ('project/bin/linux/spotdl-4.6.0-linux', 'bin'),
    ('project/bin/linux/deno_linux', 'bin')
]

a = Analysis(
    ['project/src/run.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=[],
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
    name='CamelDL_v2.1',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='CamelDL_v2.1',
)