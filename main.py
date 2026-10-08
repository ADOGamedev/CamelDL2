import subprocess
import time

from ytmusicapi import YTMusic

from spotdl.types.song import Song
from spotdl.utils.search import SpotifyClient
import spotdl

from CamelDL import *



def main() -> None:
    cameldl = CamelDL()

    results = cameldl.make_full_search("Melendi")

    cameldl.download(results["albums"][0], "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download(results["albums"][1], "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download(results["albums"][2], "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download(results["albums"][3], "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download(results["albums"][4], "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")


if __name__ == "__main__":
    main()