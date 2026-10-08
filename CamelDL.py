from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import re

from ytmusicapi import YTMusic
from music_classes import *

from DownloadErrorManager import *


class CamelDL:
    """This class allows you to search, download and do other stuff with the ultimate goal 
    of creating CamelDL app, for downloading any song consistently."""

    _ytmusic = YTMusic()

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

        MusicType = Album if filter == "albums" else Song
        return [MusicType(ids[i], titles[i]) for i in range(len(search_results))] 


    def download(self, music : Music, path : str) -> None:
        """Adds download to the ThreadPoolExecutor"""

        path += "/" + music.title + "/"
        self._executor.submit(self._execute_spotdl, music.url, path)
        

    def _execute_spotdl(self, url : str, path : str) -> None:
        """Uses subprocess to run spotdl with the url and output to path"""

        process = subprocess.Popen(
            [
                "spotdl", url,
                "--output", path + "{title}"
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        self._read_spotdl_stdout(process, path)


    def _read_spotdl_stdout(self, process : subprocess.Popen, path : str) -> None:
        """Reads stdout and handles AudioProviderError if occurs"""

        handle_error = False
        while True:
            if process.stdout is None:
                continue

            line = process.stdout.readline()

            if line:
                print(line, end="")

            if handle_error and line.startswith("https://music.youtube.com/"):
                handle_error = False
                error_manager = DownloadErrorManager(path)
                error_manager.handle_audio_provider_error(line)

            if "AudioProviderError: YT-DLP download error" in line:
                handle_error = True

            if process.poll() is not None:
                break
        
    
    def __get_ids(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list with all the IDs in search results"""

        id_name = "playlistId" if filter == "albums" else "videoId"
        return [music[id_name] for music in search_results]


    def __get_titles(self, search_results) -> list[str]:
        """Returns a list with all the titles in search results"""

        return [music["title"] for music in search_results]
        

