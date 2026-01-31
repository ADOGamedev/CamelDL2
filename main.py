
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
    def __init__(self, url, name="", status=DownloadStatus.LOADING):
        self.url = url
        self.name = name
        self.status = status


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

        self.reset_search_results()
        self.results_widget.show()
        
        self.search_worker = search_songs.SearchWorker(query)
        self.search_worker.finished_signal.connect(self.on_search_finished)
        self.search_worker.start()

    def on_search_finished(self, json_data: dict):
        albums = json_data["albums"]
        songs = json_data["songs"]

        self.search_results["albums"] = []
        self.search_results["songs"] = []

        for i in range(NUMBER_OF_RESULTS):
            if len(albums) > i:
                self.display_album_data(i, albums)

                url = f"https://music.youtube.com/playlist?list={albums[i]['playlistId']}"
                album = DownloadItem(
                    url=url,
                    name=albums[i]["title"]
                )

                self.search_results["albums"].append(album)

            if len(songs) > i:
                self.display_song_data(i, songs)

                url = f"https://music.youtube.com/watch?v={songs[i]['videoId']}"
                song = DownloadItem(
                    url=url,
                    name=songs[i]["title"]
                )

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
        album_name = albums[album_index]["title"]

        album_icon = requests.get(albums[album_index]["thumbnails"][0]["url"])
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
        song_name = songs[song_index]["title"]

        song_album_icon = requests.get(songs[song_index]["thumbnails"][0]["url"])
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
        
        self.loading_label.setText("Downloading Song / Album")
        self.loading_icon.setMovie(self.loading_anim)
        
        thread = threading.Thread(target=self.run_yt_dlp, args=(download_item, self.dir))
        thread.start()

    def run_yt_dlp(self, download_item: DownloadItem, dir: str):
        command = [ "py", "-m", "yt_dlp", "-x",
                    "--add-metadata", "--embed-thumbnail",
                    "-o", dir + "/%(album)s/%(title)s.%(ext)s",
                    "--audio-format", "mp3",
                    download_item.url]

        result = subprocess.run(command, capture_output=True, text=True)

        self.on_download_finished(result.returncode, download_item)

    def on_download_finished(self, returncode: int, download_item: DownloadItem):
        if returncode == 0:
            download_item.status = DownloadStatus.COMPLETED
            self.loading_icon.setPixmap(QPixmap(Icon.COMPLETED))
            self.loading_label.setText(f"Downloaded {download_item.name} successfully")
        
        else:
            download_item.status = DownloadStatus.ERROR
            self.loading_icon.setPixmap(QPixmap(Icon.ERROR))
            self.loading_label.setText(f'Downloaded "{download_item.name}" successfully')
        
        self.update_downloads_tab()

    def toggle_downloads_visibility(self):
        if self.downloads_tab_visible:
            self.downloads.hide()
        else:
            self.downloads.show()
        
        self.downloads_tab_visible = not self.downloads_tab_visible