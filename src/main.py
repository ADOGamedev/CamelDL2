import subprocess
import time

from ytmusicapi import YTMusic

from spotdl.types.song import Song
from spotdl.utils.search import SpotifyClient
import spotdl

from CamelDL import *


def main() -> None:
    cameldl = CamelDL()

    results = cameldl.make_full_search("Bohemian Rhapsody", limit=1)

    #cameldl.download(results["songs"][0], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")

    print(results["songs"][0].album_cover)
    print(results["songs"][1].album_cover)
    print(results["songs"][2].album_cover)
    print(results["albums"][0].album_cover)
    print(results["albums"][1].album_cover)
    print(results["albums"][2].album_cover)


if __name__ == "__main__":
    main()