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

    cameldl.download_path = "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests"
    cameldl._handle_audio_provider_error("https://music.youtube.com/watch?v=N5m9ZjwGQnY")
    return
    cameldl.download_url(results["albums"][0].url, "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download_url(results["albums"][1].url, "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download_url(results["albums"][2].url, "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download_url(results["albums"][3].url, "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")
    cameldl.download_url(results["albums"][4].url, "D:\\My Projects\\Python projects\\CamelDL2\\downloading_tests")


if __name__ == "__main__":
    main()