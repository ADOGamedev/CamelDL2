import re
import subprocess

from ytmusicapi import YTMusic

from cameldl.tools import *
from cameldl.Browsers import *
from cameldl.Settings import *


class DownloadErrorManager():
    _MAX_YT_DLP_RETRIES = 3

    completed = False
    error = False

    def __init__(self, path : str, cookies_file="", browser="") -> None:
        self._download_path = path
        self.cookies_file = cookies_file
        self.browser = browser


    def handle_audio_provider_error(self, url : str,) -> None:
        """If spotdl fails downloading the songs, yt-dlp and ffmpeg work together to try it"""

        logger.print_debug(f"{Color.PINK} ERROR HANDLER: handling AudioProviderError{Color.RESET}")

        self._execute_and_read_yt_dlp(url)
        
        if self.error:
            logger.print_debug(f"{Color.RED} ERROR HANDLER: error handling error{Color.RESET}")
            self.completed = True
            return 
        

    def _execute_and_read_yt_dlp(self, url : str, retries=0) -> None:
        """Tries downloading the song video and returns the file name of that video"""

        if retries > self._MAX_YT_DLP_RETRIES:
            self.error = True
            return
            
        yt_dlp_process = self._execute_yt_dlp(url)
        if yt_dlp_process.stdout is None:
            self.error = True
            return

        for line in iter(yt_dlp_process.stdout.readline, ""):
            if line:
                logger.print_debug(f"{Color.BLUE}YT-DLP: {line} {Color.RESET}", end="")
                if "ERROR" in line:
                    logger.print_debug(f"{Color.RED} YT-DLP ERROR: {line} {Color.RESET}", end="")
                    self._execute_and_read_yt_dlp(url, retries + 1)
                    return
        
        self.completed = True

        
    def _execute_yt_dlp(self, url : str) -> subprocess.Popen:
        """Uses subprocess to execute yt-dlp""" 

        format = f"{self._download_path}/%(title)s.%(ext)s"
        if "watch?v=" in url:
            title = self.__get_song_title_from_url(url)
            clean_title = re.sub(r'[<>:"/\\|?*]', "", title)
            format = f"{self._download_path}/{clean_title}.%(ext)s"

        args = [
            yt_dlp, url,
            "-x",
            "--audio-format", "mp3",
            "--js-runtimes", f"deno:{deno}",
            "--embed-metadata", "--embed-thumbnail",
            "--ffmpeg-location", ffmpeg, 
        ]

        if os.path.exists(settings.COOKIES_FILE):
            args += ["--cookies", settings.COOKIES_FILE]
        elif self.browser and self.browser != Browsers.none:
            args += ["--cookies-from-browser", self.browser]

        args += ["-o", format]

        return run_tool(args)
    

    def __get_song_title_from_url(self, url : str) -> str:
        id = url.split("=")[1].split("&")[0]

        song_data = YTMusic().get_song(id)
        title = song_data.get("title") or song_data.get("videoDetails", {}).get(
            "title", ""
        )

        return title
