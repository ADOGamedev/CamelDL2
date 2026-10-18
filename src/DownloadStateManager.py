import re 

from DownloadErrorManager import *

class DownloadState:
    """A struct which just stores variables. The functionatility is in DownloadStateManager"""

    downloaded_songs = 0
    finished = False
    error_count = 0

    def __init__(self, process : subprocess.Popen, title="", track_count=0, error_manager : DownloadErrorManager=None):
        self.title = title
        self.process = process
        self.track_count = track_count
        self.error_manager = error_manager


    def increment_downloaded_songs(self) -> None:
        self.downloaded_songs += 1

        if self.downloaded_songs >= self.track_count:
            self.finished = True


class DownloadStateManager:
    
    downloads : list[DownloadState] = []
    error_managers : dict[subprocess.Popen : DownloadErrorManager] = {}

    def add_download_state(self, state : DownloadState) -> None:
        self.downloads.append(state)


    def add_error_manager(self, error_manager : DownloadErrorManager, process : subprocess.Popen) -> None:
        self.error_managers[process] = error_manager


    def manage_downloads(self, process : subprocess.Popen, line : str) -> None:
        for download_state in self.downloads:
            if download_state.process == process:
                self._manage_download_state(download_state, line)
            
                if download_state.title != "La La Land (Original Motion Picture Soundtrack)":
                    continue
                print(line)
                print(f"""Title: {download_state.title}
                      Track count: {download_state.track_count}
                      Downloaded songs: {download_state.downloaded_songs}
                      Downloaded: {download_state.downloaded}
                      Error: {download_state.error}\n-----------""")


    def _manage_download_state(self, download_state : DownloadState, line : str) -> None:
        process = download_state.process

        error_manager = self.error_managers.get(process, None)
        if error_manager is not None:
            if error_manager.completed:
                if error_manager.error:
                    download_state.error_count += 1
                else:
                    download_state.increment_downloaded_songs()
                
                del self.error_managers[process]
                del error_manager

        song_just_downloaded = line.startswith("Downloaded")
        song_already_downloaded = line.startswith("Skipping") and "(file already exists) (duplicate)" in line

        if song_just_downloaded or song_already_downloaded:
            download_state.increment_downloaded_songs()

        if process.returncode is not None:
            download_state.finished = True
            if process.returncode != 0:
                download_state.error = True
    