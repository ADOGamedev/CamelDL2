from ytmusicapi import YTMusic
from PyQt5.QtCore import QThread, pyqtSignal
import json

class SearchWorker(QThread):
    finished_signal = pyqtSignal(dict)
    search_results = {}
    yt = YTMusic()

    def __init__(self, query):
        super().__init__()
        self.query = query
    
    def run(self):
        self.search(self.query)
        self.finished_signal.emit(self.search_results)

    def search(self, query : str) -> None:
        songs = self.yt.search(query, filter="songs", limit=5)
        albums = self.yt.search(query, filter="albums", limit=5)

        #print(json.dumps(songs, indent=2))

        self.search_results["songs"] = songs
        self.search_results["albums"] = albums