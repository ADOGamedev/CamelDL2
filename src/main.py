import subprocess
import time

from ytmusicapi import YTMusic

from spotdl.types.song import Song
from spotdl.utils.search import SpotifyClient
import spotdl

from CamelDL import *



def main() -> None:
    cameldl = CamelDL()

    results = cameldl.make_full_search("The smiths")

    cameldl.download(results["albums"][15], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")


if __name__ == "__main__":
    main()