from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING

import subprocess
import re
from urllib.parse import urlsplit, parse_qs

from ytmusicapi import YTMusic
from cameldl.music_classes import *

from cameldl.DownloadErrorManager import *
from cameldl.DownloadStateManager import *
from cameldl.tools import *
from cameldl.Browsers import *


class CamelDL:
    """This class allows you to search, download and do other stuff with songs/albums.
    It uses spotdl, ytmusicapi, yt-dlp and ffmpeg for a reliable use"""

    _ytmusic = YTMusic()
    downloads : list[DownloadState] = []
    _download_state_manager = DownloadStateManager()
    spotdl_threads = 4
    cookies_file = ""
    browser = ""
    album_subfolder = True

    def __init__(self, max_download_tasks=2):
        self._executor = ThreadPoolExecutor(max_workers=max_download_tasks)


    def set_max_download_tasks(self, max_download_tasks : int) -> None:
        self._executor.shutdown(wait=True)
        self._executor = ThreadPoolExecutor(max_workers=max_download_tasks)

    def set_spotdl_threads(self, spotdl_threads : int) -> None:
        self.spotdl_threads = spotdl_threads

    def set_cookies_file(self, file_path : str) -> None:
        self.cookies_file = file_path
    
    def set_browser(self, browser : str) -> None:
        self.browser = browser
    
    def set_album_subfolder(self, val : bool) -> None:
        self.album_subfolder = val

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
        search_results = search_results[:limit]

        ids = self.__get_ids(search_results, filter)
        titles = self.__get_titles(search_results)
        albums = self.__get_album_names(search_results, filter)
        album_covers = self.__get_album_covers(search_results)
        artists = self.__get_artists(search_results)

        MusicType = Album if filter == "albums" else Song
        return [MusicType(ids[i], titles[i], albums[i], album_covers[i], artists[i]) for i in range(len(search_results))] 


    def download(self, music : Music, path : str) -> DownloadState:
        """Adds download to the ThreadPoolExecutor"""

        download_state = DownloadState(None, music=music)
        self._download_state_manager.add_download_state(download_state)
        self.downloads = self._download_state_manager.downloads

        path += "/"
        if self.album_subfolder:
            path += music.album + "/"

        self._executor.submit(self._execute_spotdl, music, path, download_state)

        return download_state

        
    def _execute_spotdl(self, music : Music, path : str, download_state : DownloadState) -> None:
        """Uses subprocess to run spotdl with the url and output to path"""
        args = [
            spotdl,
            music.url,
            "--preload",
            "--bitrate", "disable",
            "--lyrics",
            "--threads", str(self.spotdl_threads),
            "--ffmpeg", ffmpeg
        ]

        if self.cookies_file:
            args += ["--cookie-file", self.cookies_file]
        elif self.browser and self.browser != Browsers.none:
            args += ["--yt-dlp-args", f"--cookies-from-browser {self.browser}"]

        args += ["--output", f"{path}{{title}}"]

        process = run_tool(args)

        download_state.process = process

        self._read_spotdl_stdout(download_state, path)


    def _read_spotdl_stdout(self, download_state : DownloadState, path : str) -> None:
        """Reads stdout and handles AudioProviderError if occurs"""

        process = download_state.process
        if not process:
            return

        handle_error = False
        while True:
            if process.stdout is None:
                continue
            
            line = self._read_spotdl_line(download_state, path)
            handle_error = self._handle_possible_spotdl_error(line, handle_error, process, path)

            if process.poll() is not None:
                break
        
        self._download_state_manager.manage_downloads(process, "")


    def _read_spotdl_line(self, download_state : DownloadState, path : str) -> str:
        """Reads a single line of SpotDL's output.
        Returns the read line"""

        process = download_state.process
        if not process or not process.stdout:
            return ""
        
        line = process.stdout.readline()

        self._download_state_manager.manage_downloads(process, line)

        if line:
            logger.print_debug(f"{Color.GREEN} SPOTDL: {line}{Color.RESET}", end="")

        match = re.search(r"Found (\d+) songs in", line)
        if match:
            download_state.music.track_count = int(match.group(1))

        self.downloads = self._download_state_manager.downloads

        return line


    def _handle_possible_spotdl_error(self, line : str, handle_error : bool, process : subprocess.Popen, path : str) -> bool:
        """If there is an error, this function handles it.
        Returns a boolean indicating if next line should be treated as error."""

        error_url = ""
        if handle_error and line.startswith("https://music.youtube.com/"):
            error_url = line.strip()
            handle_error = False

        if "AudioProviderError: YT-DLP download error" in line:
            logger.print_debug(f"{Color.PINK} CAMELDL: AudioProviderError: YT-DLP Error{Color.RESET}")

            line_match = re.search(r"https://music\.youtube\.com/\S+", line)
            if line_match:
                error_url = line_match.group(0).strip()
            else:
                handle_error = True
            
        if error_url != "":
            error_manager = self._handle_spotdl_error(path, error_url)
            self._download_state_manager.add_error_manager(error_manager, process)
        
        return handle_error


    def _handle_spotdl_error(self, path : str, url : str) -> DownloadErrorManager:
        """Creates a DownloadErrorManager and handles the error. Returns the error manager"""

        error_manager = DownloadErrorManager(path, cookies_file=self.cookies_file, browser=self.browser)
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

    def is_any_download_active(self) -> bool:
        for download in self.downloads:
            if not download.finished:
                return True
        
        return False

    
    def cancel_all_downloads(self) -> None:
        for download in self.downloads:
            download.kill()
