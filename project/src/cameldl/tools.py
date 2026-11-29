import os
import shutil
import subprocess
import sys
from pathlib import Path
from enum import StrEnum

class Color(StrEnum):
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    PINK = "\033[95m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
    RESET = "\033[0m"


class Logger:
    def __init__(self, debug=False) -> None:
        self.debug = debug
    
    def print_debug(self, msg : str, end="\n") -> None:
        if not self.debug:
            return

        print(msg, end=end)


logger = Logger()

creation_flags = 0
if sys.platform == "win32":
    creation_flags = subprocess.CREATE_NO_WINDOW

def bundled_bin(name : str) -> str:
    os = "windows" if sys.platform == "win32" else "linux"
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))

    candidate = base / "bin" / os / name
    if candidate.exists():
        return str(candidate)
    else:
        candidate = base / "bin" / name
    
    if candidate.exists():
        return str(candidate)
    
    found = shutil.which(name)
    if found:
        return found

    print(base)
    print(candidate)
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

    if len(args) > 0:
        logger.print_debug(f"{Color.CYAN} TOOLS: executing {args[0]} via subprocess{Color.RESET}")
        logger.print_debug(f'{Color.CYAN} TOOLS: {" ".join(args)} {Color.RESET}')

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
    yt_dlp = bundled_bin("yt-dlp_win.exe")
    ffmpeg = bundled_bin("ffmpeg_win.exe")
    spotdl = bundled_bin("spotdl_win/spotdl.exe")
    deno = bundled_bin("deno_win.exe")
else:
    yt_dlp = bundled_bin("yt-dlp_linux")
    ffmpeg = bundled_bin("ffmpeg_linux")
    spotdl = bundled_bin("spotdl-4.6.0-linux")
    deno = bundled_bin("deno_linux")