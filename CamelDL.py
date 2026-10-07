from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import re

from ytmusicapi import YTMusic
from music_classes import *


class CamelDL:
    """This class allows you to search, download and do other stuff with the ultimate goal 
    of creating CamelDL app, for downloading any song consistently."""

    _ytmusic = YTMusic()
    _max_yt_dlp_retries = 3


    def __init__(self, max_download_tasks=2):
        self._executor = ThreadPoolExecutor(max_workers=max_download_tasks)
        self.download_path = ""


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


    def download_url(self, url : str, path : str) -> None:
        """Adds download to the ThreadPoolExecutor"""

        self.download_path = path
        self._executor.submit(self._execute_spotdl, url)
        

    def _execute_spotdl(self, url : str) -> None:
        """Uses subprocess to run spotdl with the url and output to path"""

        process = subprocess.Popen(
            [
                "spotdl", url,
                "--output", self.download_path + "/{album}/{title}"
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )

        self._read_spotdl_stdout(process)


    def _read_spotdl_stdout(self, process : subprocess.Popen) -> None:
        """Reads stdout and handles AudioProviderError if occurs"""

        handle_error = False
        while True:
            if process.stdout is None:
                continue

            line = process.stdout.readline()

            if line:
                print(line, end="")

            # SpotDL provides the song url at the next line of the error.
            # Thats why I've put this condicional first
            if handle_error and line.startswith("https://music.youtube.com/"):
                handle_error = False
                print(line)
                self._handle_audio_provider_error(line)

            if "AudioProviderError: YT-DLP download error" in line:
                handle_error = True

            if process.poll() is not None:
                break
        

    def _handle_audio_provider_error(self, url : str) -> None:

        file_name = self._execute_and_read_yt_dlp(url)
        file_title = self.__remove_file_extension(file_name)
        
        self._convert_video_to_audio(file_name, file_title)


    def _execute_and_read_yt_dlp(self, url : str, retries=0) -> str:
        """Tries downloading the song video and returns the file name of that video"""

        if retries > self._max_yt_dlp_retries:
            return ""
    
        file_name = ""
        
        yt_dlp_process = self._execute_yt_dlp(url)

        while True:
            if yt_dlp_process.stdout is None:
                continue

            line = yt_dlp_process.stdout.readline()

            if line:
                if "ERROR" in line:
                    return self._execute_and_read_yt_dlp(url, retries + 1)
                
                print(line, end="")
                match = re.search(r'Merging formats into "(.*)"', line)
                if match:
                    file_name = match.group(1)

            if yt_dlp_process.poll() is not None:
                break
        
        # Removes the extension of the file name
        return file_name
    
        
    def _execute_yt_dlp(self, url : str) -> subprocess.Popen:
        """Uses subprocess to execute yt-dlp"""

        return subprocess.Popen([
            "yt-dlp", url,
            "-o", f"{self.download_path}/%(title)s.%(ext)s"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )


    def _convert_video_to_audio(self, input_file : str, title : str) -> None:
        """Uses subprocess to call ffmpeg and convert from video to audio"""

        ffmpeg_process = subprocess.run([
            "ffmpeg", "-y", "-i", input_file, f"{self.download_path}/{title}.mp3"
        ])

        if ffmpeg_process.returncode == 0:
            os.remove(input_file)


    def __remove_file_extension(self, file_name : str) -> str:
        """Uses Path from pathlib to remove the file extension of a file name"""

        return Path(file_name).stem

    
    def __get_ids(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list with all the IDs in search results"""

        id_name = "playlistId" if filter == "albums" else "videoId"
        return [music[id_name] for music in search_results]


    def __get_titles(self, search_results) -> list[str]:
        """Returns a list with all the titles in search results"""

        return [music["title"] for music in search_results]
        

