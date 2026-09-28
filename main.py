import subprocess
import time

from ytmusicapi import YTMusic

from spotdl.types.song import Song
from spotdl.utils.search import SpotifyClient
import spotdl

import CamelDL



def main() -> None:
    ytmusic = YTMusic()
    search_results = ytmusic.search("a", filter="albums")

    album_ids = [search_results[i]["playlistId"] for i in range(min(len(search_results), 5))]
    #songs_ids = [track["videoId"] for track in album["tracks"]]
    #songs_urls = [f"https://music.youtube.com/watch?v={id}" for id in songs_ids]

    #for id in album_ids:
    subprocess.run([
        "spotdl", "download",
        f"https://open.spotify.com/playlist/46KaowzEEfEz6XBfqu86SG",
        "--output", "downloading_tests/{album}/{title}",
        "--log-level", "DEBUG"
    ])


start_time = time.time()
main()
print("--- %s seconds ---" % (time.time() - start_time))