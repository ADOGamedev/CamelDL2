import subprocess
import time

from ytmusicapi import YTMusic

from spotdl.types.song import Song
from spotdl.utils.search import SpotifyClient
from cameldl.tools import *

from cameldl.CamelDL import *


def main() -> None:
    cameldl = CamelDL()

    logger = Logger(debug=True)
    cameldl._handle_spotdl_error("/mnt/KINGSTON/My Projects/Python projects/CamelDL2/project/downloading_tests", "https://music.youtube.com/watch?v=DVUh7caufKU")


if __name__ == "__main__":
    main()