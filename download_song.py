import spotdl
import sys
import os

client_id = "fa4da50aed8148f394e3b12ec10d808f"
client_secret = "cc841d9c17394bf19bd72dbd5e30dd60"

print("process started")
def get_ffmpeg_path():
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, "ffmpeg.exe")
    return "ffmpeg.exe"

ffmpeg_path = get_ffmpeg_path()


try:
    downloader_settings = spotdl.DownloaderOptions(output=sys.argv[1] + "/{album}/{title}", ffmpeg=ffmpeg_path)
    spotdl_handle = spotdl.Spotdl(client_id, client_secret, downloader_settings=downloader_settings)

    songs = spotdl_handle.search([sys.argv[2]])
    result = spotdl_handle.download_songs(songs)

except Exception as e:
    print(str(e))
