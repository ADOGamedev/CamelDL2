import time

from CamelDL import *

# Download a buch of songs
# Check how many are then checking the actual files
# Check how many songs the program thinks it downloaded
# Check if it detected any error

def test_cameldl() -> None:
    cameldl = CamelDL(max_download_tasks=5)
    results = cameldl.make_full_search("Queen", 5)

    cameldl.download(results["albums"][0], "/run/media/adorian/KINGSTON/My Projects/Python projects/CamelDL2/downloading_tests")

    time.sleep(10)
    for download_state in cameldl.downloads:
        if not download_state.downloaded:
            assert False
    
    assert True

if __name__ == "__main__":
    test_cameldl()