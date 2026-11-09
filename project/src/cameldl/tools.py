import os
import io
import shutil
import subprocess
import sys
from pathlib import Path



class Logger:
    # TODO: implement a debug logger and use argparse to only debug print when --debug is passed
    ...

creation_flags = 0
if sys.platform == "win32":
    creation_flags = subprocess.CREATE_NO_WINDOW

def bundled_bin(name : str) -> str:
    os = "windows" if sys.platform == "win32" else "linux"
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))

    candidate = base / "bin" / os / name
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

    if len(args) <= 0:
        print(f"\033[96m TOOLS: executing {args[0]} via subprocess\033[00m")

    return subprocess.Popen(
        args,
        creationflags=creation_flags,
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