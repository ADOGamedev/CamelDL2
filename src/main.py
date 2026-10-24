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

    cameldl.download(results["songs"][0], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")

    all_finished = None
    while all_finished is None or not all_finished:
        if len(cameldl.downloads) <= 0:
            continue

        all_finished = True
        time.sleep(1)
        for download in cameldl.downloads:
            if not download.finished:
                all_finished = False

    for download in cameldl.downloads:
        print(f"Title: {download.title} | Finished: {download.finished} | Errors: {download.error_count}")


if __name__ == "__main__":
    main()