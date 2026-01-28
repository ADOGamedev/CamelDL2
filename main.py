
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QMovie
from Ui_CamelDL import Ui_CamelDL
from enum import Enum
import requests
from io import BytesIO
import os

from mutagen.easyid3 import EasyID3
from mutagen.mp3 import MP3

import re

import threading
import subprocess

import search_songs


NUMBER_OF_RESULTS = 5

from spotify_client_codes import client_id, client_secret

class Icon():
    LOADING = ":/img/images/sound_loading_animation.gif"
    COMPLETED = ":/img/images/download_completed.png"
    ERROR = ":/img/images/download_failed.png"

class DownloadStatus(Enum):
    LOADING = 0
    COMPLETED = 1
    ERROR = 2

class DownloadItem():
    def __init__(self, url, name="", album_name="", artist_name="", songs_list = [], status=DownloadStatus.LOADING):
        self.url = url
        self.name = name
        self.album_name = album_name
        self.artist_name = artist_name
        self.status = status
        self.songs_list = songs_list

        if album_name == "":
            self.album_name = self.name


class CamelDL(QMainWindow, Ui_CamelDL):
    def __init__(self):
        super().__init__()

        self.downloads_tab_visible = False
        self.downloads_list = []

        self.search_results = {"albums": [], "songs": []}

        self.loading_anim = QMovie(Icon.LOADING)
        self.loading_anim.start()

        self.window = QMainWindow()
        self.setupUi(self)

        self.setAttribute(Qt.WA_TranslucentBackground) #type: ignore
        self.setWindowFlags(Qt.FramelessWindowHint) #type: ignore

        self.initialPosition = self.pos()

        self.search_bar.returnPressed.connect(self.search_query)
        self.search_button.clicked.connect(self.search_query)
        self.downloads_button.clicked.connect(self.toggle_downloads_visibility)
        
        self.reset_search_results()

        for i in range(NUMBER_OF_RESULTS):
            getattr(self, f"album{i + 1}_download_button").clicked.connect(
                lambda _, i=i:  self.download(self.search_results["albums"][i]))
                                
            getattr(self, f"song{i + 1}_download_button").clicked.connect(
                lambda _, i=i: self.download(self.search_results["songs"][i]))

        self.search_bar.setFocus()
        self.results_widget.hide()
        self.downloads.hide()
        self.show()

        def moveApp(event):
            if event.buttons() == Qt.LeftButton: #type: ignore
                self.move(self.pos() + event.globalPos() - self.initialPosition)
                self.initialPosition = event.globalPos()
                event.accept()
        
        self.title_frame.mouseMoveEvent = moveApp
    

    def mousePressEvent(self, event): #type: ignore
        self.initialPosition = event.globalPos()


    def search_query(self):
        query = self.search_bar.text()

        if query == "":
            return

        if query.startswith("https"):
            if (query.startswith("https://open.spotify.com/intl-es/album/") or
                query.startswith("https://open.spotify.com/intl-es/track/") or
                query.startswith("https://open.spotify.com/intl-es/playlist/") or
                query.startswith("https://open.spotify.com/intl-es/artist/") or
                query.startswith("https://open.spotify.com/album/") or
                query.startswith("https://open.spotify.com/track/") or
                query.startswith("https://open.spotify.com/playlist/") or 
                query.startswith("https://open.spotify.com/artist/")):
                    self.download(DownloadItem(url=query, name=query))
            else:
                self.loading_label.setText("Invalid url")
                self.loading_icon.setPixmap(QPixmap(Icon.ERROR))
            return
        
        self.reset_search_results()
        self.results_widget.show()
        
        self.search_worker = search_songs.SearchWorker(query)
        self.search_worker.finished_signal.connect(self.on_search_finished)
        self.search_worker.start()

    def on_search_finished(self, json_data: dict):
        albums = json_data["albums"]["items"]
        songs = json_data["tracks"]["items"]

        self.search_results["albums"] = []
        self.search_results["songs"] = []

        for i in range(NUMBER_OF_RESULTS):
            if len(albums) > i:
                self.display_album_data(i, albums)

                songs_list = []

                for spotify_track in self.search_worker.get_album_tracks(albums[i]["id"]):
                    songs_list.append(DownloadItem(
                        url=spotify_track["external_urls"]["spotify"],
                        name=spotify_track["name"],
                        album_name=albums[i]["name"],
                        artist_name=spotify_track["artists"][0]["name"]
                    ))

                album = DownloadItem(
                    url=albums[i]["external_urls"]["spotify"],
                    name=albums[i]["name"],
                    artist_name=albums[i]["artists"][0]["name"],
                    songs_list=songs_list
                )

                self.search_results["albums"].append(album)

            if len(songs) > i:
                song = DownloadItem(
                    url=songs[i]["external_urls"]["spotify"],
                    name=songs[i]["name"],
                    album_name=songs[i]["album"]["name"],
                    artist_name=songs[i]["album"]["artists"][0]["name"],
                )

                song.songs_list = song

                self.display_song_data(i, songs)
                self.search_results["songs"].append(song)

        self.results_widget.show()

    def reset_search_results(self):
        for i in range(NUMBER_OF_RESULTS):
            getattr(self, f"album{i + 1}_icon").setMovie(self.loading_anim)
            getattr(self, f"album{i + 1}_label").setText("Loading...")
            getattr(self, f"album{i + 1}_artist_label").setText("Loading...")

            getattr(self, f"song{i + 1}_album_icon").setMovie(self.loading_anim)
            getattr(self, f"song{i + 1}_label").setText("Loading...")
            getattr(self, f"song{i + 1}_artist_label").setText("Loading...")

    def display_album_data(self, album_index: int, albums: list):
        if len(albums) <= album_index:
            return
        
        artists_names = ", ".join([artist["name"] for artist in albums[album_index]["artists"]])
        album_name = albums[album_index]["name"]

        album_icon = requests.get(albums[album_index]["images"][0]["url"])
        album_icon_data = BytesIO(album_icon.content)

        album_pixmap = QPixmap()
        album_pixmap.loadFromData(album_icon_data.read())

        getattr(self, f"album{album_index + 1}_icon").setPixmap(album_pixmap)
        getattr(self, f"album{album_index + 1}_label").setText(album_name)
        getattr(self, f"album{album_index + 1}_artist_label").setText(artists_names)

    def display_song_data(self, song_index: int, songs: list):
        if len(songs) <= song_index:
            return
        
        artists_names = ", ".join([artist["name"] for artist in songs[song_index]["artists"]])
        song_name = songs[song_index]["name"]

        song_album_icon = requests.get(songs[song_index]["album"]["images"][0]["url"])
        song_album_icon_data = BytesIO(song_album_icon.content)

        song_album_pixmap = QPixmap()
        song_album_pixmap.loadFromData(song_album_icon_data.read())

        getattr(self, f"song{song_index + 1}_album_icon").setPixmap(song_album_pixmap)
        getattr(self, f"song{song_index + 1}_label").setText(song_name)
        getattr(self, f"song{song_index + 1}_artist_label").setText(artists_names)

    def add_item_to_downloads_list(self, download_item: DownloadItem):
        self.downloads_list.append(download_item)
            
        if len(self.downloads_list) > 6:
            del self.downloads_list[:-6]
        
        self.update_downloads_tab()
    
    def update_downloads_tab(self):
        for i in range(6):
            index_in_download_list = -(i + 1)

            if len(self.downloads_list) <= i:
                break

            download_item = self.downloads_list[index_in_download_list]

            getattr(self, f"download{i + 1}_label").setText(download_item.name)

            if download_item.status == DownloadStatus.LOADING:  
                getattr(self, f"download{i + 1}_status").setMovie(self.loading_anim)
                
            elif download_item.status == DownloadStatus.COMPLETED:
                getattr(self, f"download{i + 1}_status").setPixmap(QPixmap(Icon.COMPLETED))
            else:
                getattr(self, f"download{i + 1}_status").setPixmap(QPixmap(Icon.ERROR))

    def download(self, download_item: DownloadItem):
        self.dir = QFileDialog.getExistingDirectory(
            self,
            caption="Select your destination folder",
            directory=":\\"
        )

        if not self.dir:
            return
        
        self.add_item_to_downloads_list(download_item)
        self.downloads.show()
        self.downloads_tab_visible = True
        
        for song_item in download_item.songs_list:
            self.loading_label.setText("Downloading Song / Album")
            self.loading_icon.setMovie(self.loading_anim)
        
            thread = threading.Thread(target=self.run_spotdl, args=(song_item, self.dir))
            thread.start()

    def run_spotdl(self, download_item: DownloadItem, dir: str):
        print("Download url: ", download_item.url)
        command = [ "py", "-m", "spotify_dlp", download_item.url,
                    "-i", client_id, "-s", client_secret, "-y",
                    "-o", os.path.join(self.dir, download_item.album_name),
                    "-f", "{title}", "-c", "mp3"]
        
        result = subprocess.run(command, capture_output=True, text=True)

        stripped_stdout = result.stdout.strip().split("\n")
        message = ""

        for line in stripped_stdout[::-1]:
            if self.is_final_line(line):
                message = line.strip()
                break

        self.on_download_finished(message, download_item)

        self.set_metadata_of_song(os.path.join(dir, download_item.album_name, download_item.name + ".mp3"), download_item)

    def on_download_finished(self, message: str, download_item: DownloadItem):
        print(message)
        if "downloaded" in message or "already exists" in message:
            download_item.status = DownloadStatus.COMPLETED
            self.loading_icon.setPixmap(QPixmap(Icon.COMPLETED))
            self.loading_label.setText(message)
        
        else:
            if download_item.url != download_item.name:
                download_item.url = download_item.name
                thread = threading.Thread(target=self.run_spotdl, args=(download_item, self.dir))
                thread.start()
                return

            download_item.status = DownloadStatus.ERROR
            self.loading_icon.setPixmap(QPixmap(Icon.ERROR))
            self.loading_label.setText(message)
        
        self.update_downloads_tab()

    def is_final_line(self, line):
        return re.search(r"(successfully|downloaded|Message: 'Downloaded|Downloaded|Error|ERROR|Failed|unable to download|No results found|Track not found|Video unavailable|ConnectionError|TimeoutError|Postprocessing failed|duplicate|already exists|invalid|Invalid)", line)
    
    def toggle_downloads_visibility(self):
        if self.downloads_tab_visible:
            self.downloads.hide()
        else:
            self.downloads.show()
        
        self.downloads_tab_visible = not self.downloads_tab_visible
    
    def set_metadata_of_album(self, path_to_album: str, download_item: DownloadItem):
        for song_file in os.listdir(path_to_album):
            if song_file.lower().endswith(".mp3"):
                path_to_song = os.path.join(path_to_album, song_file)
                self.set_metadata_of_song(path_to_song, download_item)

    def set_metadata_of_song(self, path_to_song: str, download_item: DownloadItem):
        print(f"Updating metadata of: {path_to_song}")
        if not os.path.exists(path_to_song):
            return
        
        audio = MP3(path_to_song, ID3=EasyID3)
        song_name = path_to_song.split("\\")[-1]
        song_name = song_name.removesuffix(".mp3")

        audio["title"] = song_name
        audio["artist"] = download_item.artist_name
        audio["album"] = download_item.album_name
        audio.save()
        print("¡Metadata updated!")
    

