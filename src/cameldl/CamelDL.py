from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING

import subprocess
import re

from ytmusicapi import YTMusic
from cameldl.music_classes import *

from cameldl.DownloadErrorManager import *
from cameldl.DownloadStateManager import *


class CamelDL:
    """This class allows you to search, download and do other stuff with the ultimate goal 
    of creating CamelDL app, for downloading any song consistently."""

    _ytmusic = YTMusic()
    downloads : list[DownloadState] = []
    _download_state_manager = DownloadStateManager()

    def __init__(self, max_download_tasks=2):
        self._executor = ThreadPoolExecutor(max_workers=max_download_tasks)


    def make_full_search(self, query : str, limit=20) -> dict[str, list[Song | Album]]:
        """Searches albums and songs based on the query, and returns a dict containing
        all the songs and albums it found."""

        results = {"songs": [],
                   "albums": []}

        results["songs"] = self.make_partial_search(query, "songs", limit)
        results["albums"] = self.make_partial_search(query, "albums", limit)
    
        return results


    def make_partial_search(self, query : str, filter : SearchFilter, limit=20) -> list[Album | Song]:
        """Searches either albums or song and returns a list containing the results"""

        search_results = self._ytmusic.search(query, filter=filter, limit=limit)

        ids = self.__get_ids(search_results, filter)
        titles = self.__get_titles(search_results)
        albums = self.__get_album_names(search_results, filter)
        track_counts = self.__get_track_counts(search_results, filter)
        album_covers = self.__get_album_covers(search_results)
        artists = self.__get_artists(search_results)

        MusicType = Album if filter == "albums" else Song
        return [MusicType(ids[i], titles[i], albums[i], album_covers[i], artists[i], track_counts[i]) for i in range(len(search_results))] 


    def download(self, music : Music, path : str) -> DownloadState:
        """Adds download to the ThreadPoolExecutor"""

        download_state = DownloadState(None, music=music)
        self._download_state_manager.add_download_state(download_state)
        self.downloads = self._download_state_manager.downloads

        path += "/" + music.album + "/"
        self._executor.submit(self._execute_spotdl, music, path, download_state)

        return download_state

        

    def _execute_spotdl(self, music : Music, path : str, download_state : DownloadState) -> None:
        """Uses subprocess to run spotdl with the url and output to path"""

        process = subprocess.Popen(
            [
                "spotdl", music.url,
                "--output", path + "{title}"
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        download_state.process = process

        self._read_spotdl_stdout(process, path)


    def _read_spotdl_stdout(self, process : subprocess.Popen, path : str) -> None:
        """Reads stdout and handles AudioProviderError if occurs"""

        handle_error = False
        while True:
            if process.stdout is None:
                continue

            line = process.stdout.readline()
            self._download_state_manager.manage_downloads(process, line)

            if line:
                print(line, end="")
            
            self.downloads = self._download_state_manager.downloads

            error_url = ""
            if handle_error and line.startswith("https://music.youtube.com/"):
                error_url = line.strip()
                handle_error = False

            if "AudioProviderError: YT-DLP download error" in line:
                line_match = re.search(r"https://music\.youtube\.com/\S+", line)
                if line_match:
                    error_url = line_match.group(0).strip()
                else:
                    handle_error = True
            
            if error_url != "":
                error_manager = self._handle_spotdl_error(path, error_url)
                self._download_state_manager.add_error_manager(error_manager, process)
                continue


            if process.poll() is not None:
                break
        
        self._download_state_manager.manage_downloads(process, "")


    def _handle_spotdl_error(self, path : str, url : str) -> DownloadErrorManager:
        """Creates a DownloadErrorManager and handles the error. Returns the error manager"""

        error_manager = DownloadErrorManager(path)
        error_manager.handle_audio_provider_error(url)
        return error_manager
    
    
    def __get_ids(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list with all the IDs in search results"""

        id_name = "playlistId" if filter == "albums" else "videoId"
        return [music[id_name] for music in search_results]


    def __get_titles(self, search_results) -> list[str]:
        """Returns a list with all the titles in search results"""

        return [music["title"] for music in search_results]
        

    def __get_album_names(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list with all the album names in search results"""

        if filter == "albums":
            return [re.sub(r'[<>:"/\\|?*]', "", music["title"]) for music in search_results]
        
        return [re.sub(r'[<>:"/\\|?*]', "", music.get("album")["name"]) for music in search_results]
    
    def __get_track_counts(self, search_results, filter : SearchFilter) -> list[int]:
        """Returns a list with the track count of each music in the given search results"""

        if filter == "songs":
            return [1] * len(search_results)
        
        track_counts = []

        for music in search_results:
            id = music["browseId"]
            album = self._ytmusic.get_album(id)

            track_counts.append(len(album.get("tracks", [])))

        return track_counts
    
    def __get_album_covers(self, search_results) -> list[str]:
        album_covers = []

        for music in search_results:
            album_covers_list = music.get("thumbnails", [])

            if len(album_covers_list) > 0:
                album_covers.append(album_covers_list[0]["url"])

        return album_covers

    def __get_artists(self, search_results) -> list[list[str]]:
        result = []
        artists_lists = [music["artists"] for music in search_results]

        for artists in artists_lists:
            result.append([artist["name"] for artist in artists])

        return result
