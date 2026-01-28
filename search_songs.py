import urllib.request, urllib.parse, urllib, urllib.error
import json
from PyQt5.QtCore import QThread, pyqtSignal

import request_token

class SearchWorker(QThread):
    finished_signal = pyqtSignal(dict)
    json_data = {}

    def __init__(self, query):
        super().__init__()
        self.query = query
    
    def run(self):
        self.search_song_or_album(self.query)
        self.finished_signal.emit(self.json_data)

    def search_song_or_album(self, query : str) -> None :
        access_token = request_token.get_token()

        encoded_query = urllib.parse.quote(query)

        search_url = f"https://api.spotify.com/v1/search?q={encoded_query}&type=track,album&limit=5"
        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        try:
            request = urllib.request.Request(search_url, headers=headers)
            with urllib.request.urlopen(request) as response:
                data = response.read().decode()
        except Exception as e:
            print(e)
            return

        self.json_data = json.loads(data)
    
    def get_album_tracks(self, album_id: str) -> list:
        access_token = request_token.get_token()

        search_url = f"https://api.spotify.com/v1/albums/{album_id}"
        headers = {
            "Authorization": f"Bearer {access_token}"
        }

        try:
            request = urllib.request.Request(search_url, headers=headers)
            with urllib.request.urlopen(request) as response:
                data = response.read().decode()
                album_json_data = json.loads(data)

                return album_json_data["tracks"]["items"]
            
        except Exception as e:
            print(e)
            return
        
