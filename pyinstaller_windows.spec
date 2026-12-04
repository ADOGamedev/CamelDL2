# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_data_files

datas = collect_data_files('ytmusicapi')
datas += collect_data_files('spotdl')
datas += collect_data_files('ssl')
datas += collect_data_files('mutagen')
datas += collect_data_files('psutil')
datas += [
    ('project/src/ui/style.css', 'ui'),
    ('project/bin/windows/spotdl_win', 'bin/spotdl_win'),
    ('project/config.default.json', '.')

]

binaries = [
    ('project/bin/windows/yt-dlp_win.exe', 'bin'),
    ('project/bin/windows/ffmpeg_win.exe', 'bin'),
    ('project/bin/windows/ffprobe_win.exe', 'bin'),
    ('project/bin/windows/deno_win.exe', 'bin'),
    ('project/bin/windows/libssl-3.dll', '.'),
    ('project/bin/windows/libcrypto-3.dll', '.'),
]

a = Analysis(
    ['project/src/run.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=['res_rc', 'mutagen', 'ssl', 'psutil'],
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
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="project/res/images/cameldl_icon.ico"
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
