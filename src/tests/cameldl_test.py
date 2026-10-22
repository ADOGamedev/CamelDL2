import time

from CamelDL import *

# Download a buch of songs
# Check how many are then checking the actual files
# Check how many songs the program thinks it downloaded
# Check if it detected any error

TOTAL_DOWNLOADS = 10

def test_cameldl() -> None:
    cameldl = CamelDL(max_download_tasks=3)
    results = cameldl.make_full_search("Queen", TOTAL_DOWNLOADS)

    for i in range(TOTAL_DOWNLOADS):
        cameldl.download(results["albums"][i], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")

    all_finished = None
    while all_finished is None or not all_finished:
        if len(cameldl.downloads) < TOTAL_DOWNLOADS:
            continue

        all_finished = True
        time.sleep(1)
        for download in cameldl.downloads:
            if not download.finished:
                all_finished = False
    
    for download in cameldl.downloads:
        print(f"Title: {download.title}\n    Finished: {download.finished} ({download.downloaded_songs}/{download.track_count})\n    Errors: {download.error_count}")

    assert all_finished


if __name__ == "__main__":
    test_cameldl()