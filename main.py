
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QMovie
from Ui_CamelDL import Ui_CamelDL
from enum import Enum
import requests
from io import BytesIO
from mutagen.id3 import ID3
from mutagen.id3._util import ID3NoHeaderError
from mutagen.id3._frames import TIT2, TPE1, TALB, TRCK, APIC
import os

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
    def __init__(self, url, name="", album_cover="", album_name="", status=DownloadStatus.LOADING):
        self.url = url
        self.name = name
        self.album_name = name if album_name == "" else album_name
        self.status = status
        self.path_to_album_cover = album_cover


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
                    name=albums[i]["title"],
                    album_cover=albums[i]["thumbnails"][-1]
                )

                self.search_results["albums"].append(album)

            if len(songs) > i:
                self.display_song_data(i, songs)

                url = f"https://music.youtube.com/watch?v={songs[i]['videoId']}"
                song = DownloadItem(
                    url=url,
                    name=songs[i]["title"],
                    album_cover=songs[i]["thumbnails"][-1],
                    album_name=songs[i]["album"]["name"],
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
        
        self.dir += "/" + download_item.album_name
        
        self.add_item_to_downloads_list(download_item)
        self.downloads.show()
        self.downloads_tab_visible = True
        
        self.loading_label.setText("Downloading Song / Album")
        self.loading_icon.setMovie(self.loading_anim)
        
        thread = threading.Thread(target=self.run_yt_dlp, args=(download_item, self.dir))
        thread.start()

    def run_yt_dlp(self, download_item: DownloadItem, dir: str):
        command = [ "py", "-m", "yt_dlp", "-x",
                    "--add-metadata", 
                    "-o", dir + "/%(title)s.%(ext)s",
                    "--audio-format", "mp3",
                    download_item.url]

        print(" ".join(command))

        result = subprocess.run(command, capture_output=True, text=True)

        if result.returncode == 0:
            self.embed_cover_to_new_files(dir, download_item.path_to_album_cover)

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

    def embed_cover_to_new_files(self, dir: str, album_cover):
        cover_url = album_cover["url"] if isinstance(album_cover, dict) else album_cover

        try:
            response = requests.get(cover_url)
            cover_data = response.content
            mime = "image/jpeg" if cover_url.lower().endswith((".jpg", ".jpeg")) or "jpeg" in response.headers.get("Content-Type", "") else "image/png"
        except Exception as e:
            print(f"Error downloading cover: {e}")
            return

        for root, _, files in os.walk(dir):
            for file in files:
                if not file.endswith(".mp3"):
                    continue

                filepath = os.path.join(root, file)

                try:
                    try:
                        tags = ID3(filepath)
                    except ID3NoHeaderError:
                        tags = ID3()

                    tags["APIC"] = APIC(
                        encoding=3,
                        mime=mime,
                        type=3,
                        desc="Cover",
                        data=cover_data
                    )

                    tags.save(filepath, v2_version=3)
                    print(f"Album cover added: {filepath}")

                except Exception as e:
                    print(f"Error in {filepath}: {e}")

    def toggle_downloads_visibility(self):
        if self.downloads_tab_visible:
            self.downloads.hide()
        else:
            self.downloads.show()
        
        self.downloads_tab_visible = not self.downloads_tab_visible