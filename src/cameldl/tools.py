import os
import shutil
import subprocess
import sys
from pathlib import Path


def bundled_bin(name : str) -> str:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))

    candidate = base / "bin" / name
    if candidate.exists():
        return str(candidate)
    
    found = shutil.which(name)
    if found:
        return found

    raise FileNotFoundError(f"{name} was not found")


def run_tool(args : list[str]) -> subprocess.Popen:
    env = os.environ.copy()
    for variable in (
        "LD_LIBRARY_PATH",
        "LD_PRELOAD",
        "PYTHONPATH",
        "PYTHONHOME",
    ):
        env.pop(variable, None)

    return subprocess.Popen(
        args,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env=env,
        text=True,
        bufsize=1
    )


if sys.platform == "win32":
    yt_dlp = bundled_bin("yt-dlp_windows.exe")
    ffmpeg = bundled_bin("ffmpeg_win.exe")
    spotdl = bundled_bin("spotdl_win/spotdl.exe")
else:
    yt_dlp = bundled_bin("yt-dlp_linux")
    ffmpeg = bundled_bin("ffmpeg_linux")
    spotdl = bundled_bin("spotdl-4.6.0-linux")