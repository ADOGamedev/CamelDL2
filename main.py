import subprocess
import time

from ytmusicapi import YTMusic

from spotdl.types.song import Song
import spotdl



def main() -> None:
    ytmusic = YTMusic()
    search_results = ytmusic.search("Lalaland")

    album_id = search_results[0]["playlistId"]
    #songs_ids = [track["videoId"] for track in album["tracks"]]
    #songs_urls = [f"https://music.youtube.com/watch?v={id}" for id in songs_ids]

    subprocess.run([
        "spotdl", "download",
        f"https://music.youtube.com/playlist?list={album_id}",
        "--output", "downloading_tests/"
    ])
    """for i in range(len(songs_urls) - 1):
        subprocess.run([
            "spotdl", "download", 
            songs_urls[i], 
            "--output", "downloading_tests/{album}/{title}"
        ])"""


start_time = time.time()
main()
print("--- %s seconds ---" % (time.time() - start_time))