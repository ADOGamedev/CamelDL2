import re
import subprocess
import os
from pathlib import Path

from ytmusicapi import YTMusic

from cameldl.tools import *

class DownloadErrorManager():
    _MAX_YT_DLP_RETRIES = 3

    completed = False
    error = False

    def __init__(self, path : str, cookies_file="") -> None:
        self._download_path = path
        self.cookies_file = cookies_file


    def handle_audio_provider_error(self, url : str,) -> None:
        """If spotdl fails downloading the songs, yt-dlp and ffmpeg work together to try it"""

        logger.print_debug(f"{Color.PINK} ERROR HANDLER: handling AudioProviderError{Color.RESET}")

        file_name = self._execute_and_read_yt_dlp(url)
        file_title = self.__remove_file_extension(file_name)
        
        if self.error:
            logger.print_debug(f"{Color.RED} ERROR HANDLER: error handling error{Color.RESET}")
            self.completed = True
            return 
            
        self._convert_video_to_audio(file_name, file_title)
    
    
    def _execute_and_read_yt_dlp(self, url : str, retries=0) -> str:
        """Tries downloading the song video and returns the file name of that video"""

        if retries > self._MAX_YT_DLP_RETRIES:
            self.error = True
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
                
                match = re.search(r'Merging formats into "(.*)"', line)
                if match:
                    file_name = match.group(1)

            if yt_dlp_process.poll() is not None:
                break
        
        return file_name
    
        
    def _execute_yt_dlp(self, url : str) -> subprocess.Popen:
        """Uses subprocess to execute yt-dlp""" 

        format = f"{self._download_path}/%(title)s.%(ext)s"
        if "watch?v=" in url:
            title = self.__get_song_title_from_url(url)
            clean_title = re.sub(r'[<>:"/\\|?*]', "", title)
            format = f"{self._download_path}/{clean_title}.%(ext)s"

        return run_tool([
            yt_dlp, url,
            "--cookies", self.cookies_file,
            "--embed-metadata", "--embed-thumbnail",
            "--ffmpeg-location", ffmpeg,
            "-o", format
        ])

    
    def _convert_video_to_audio(self, input_file : str, title : str) -> None:
        """Uses subprocess to call ffmpeg and convert from video to audio"""

        output_file = f"{self._download_path + title}.mp3"
        ffmpeg_process = run_tool([
            ffmpeg, "-y", "-i", input_file, output_file
        ])

        ffmpeg_process.wait()

        if ffmpeg_process.returncode is not None:
            self.completed = True

        if ffmpeg_process.returncode == 0 and os.path.exists(output_file):
            os.remove(input_file)
        else:
            self.error = True

    
    def __get_song_title_from_url(self, url : str) -> str:
        id = url.split("=")[1].split("&")[0]

        song_data = YTMusic().get_song(id)
        title = song_data.get("title") or song_data.get("videoDetails", {}).get(
            "title", ""
        )

        return title

    def __remove_file_extension(self, file_name : str) -> str:
        """Uses Path from pathlib to remove the file extension of a file name"""

        return Path(file_name).stem