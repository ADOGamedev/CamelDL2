import psutil

from cameldl.DownloadErrorManager import *
from cameldl.music_classes import Music

class DownloadState:
    """A struct which just stores variables. The functionatility is in DownloadStateManager"""

    downloaded_songs = 0
    finished = False
    error_count = 0

    def __init__(self, process : None|subprocess.Popen, music : Music, error_manager : None|DownloadErrorManager=None):
        self.music = music
        self.process = process
        self.error_manager = error_manager


    def increment_downloaded_songs(self) -> None:
        self.downloaded_songs += 1

        if self.downloaded_songs >= self.music.track_count:
            self.finished = True
    
    def set_finished(self, finished : bool) -> None:
        self.finished = finished
        if finished:
            self.error_count = self.music.track_count - self.downloaded_songs

    def kill(self) -> None:
        logger.print_debug(f"{Color.MAGENTA} STATE MANAGER: about to kill process {self.music.title} {Color.RESET}")
        proc = self.process
        if proc is None or proc.poll() is not None:
            return

        logger.print_debug(f"{Color.MAGENTA} STATE MANAGER: killing process {self.music.title} {Color.RESET}")

        children = psutil.Process(proc.pid).children(recursive=True)
        for child in children:
            child.terminate()



class DownloadStateManager:
    """A class which handles reading spotdl's output to determine the DownloadState's state"""

    downloads : list[DownloadState] = []
    error_managers : dict[subprocess.Popen, DownloadErrorManager] = {}

    def add_download_state(self, state : DownloadState) -> None:
        self.downloads.append(state)


    def add_error_manager(self, error_manager : DownloadErrorManager, process : subprocess.Popen) -> None:
        self.error_managers[process] = error_manager


    def manage_downloads(self, process : subprocess.Popen, line : str) -> None:
        """For each DownloadState, updates its variables according to the new spotdl output"""

        for download_state in self.downloads:
            if download_state.process == process:
                self._manage_download_state(download_state, line)


    def _manage_download_state(self, download_state : DownloadState, line : str) -> None:
        """Updates the download_state variables according to the new spotdl output"""

        process = download_state.process
        if process is None:
            return

        error_manager = self.error_managers.get(process, None)
        if error_manager is not None:
            if error_manager.completed:
                if not error_manager.error:
                    download_state.increment_downloaded_songs()
                
                del self.error_managers[process]
                del error_manager

        song_just_downloaded = line.startswith("Downloaded") or line.startswith("Message: 'Downloaded")
        song_already_downloaded = line.startswith("Skipping") and "(file already exists)" in line

        if song_just_downloaded or song_already_downloaded:
            download_state.increment_downloaded_songs()
        
        if process.poll() is not None:
            download_state.set_finished(True)
    