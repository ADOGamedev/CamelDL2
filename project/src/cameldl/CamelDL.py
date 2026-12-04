from abc import ABCMeta
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING

from mutagen import File
from mutagen.id3 import ID3, ID3NoHeaderError, TXXX
from pathlib import Path
import subprocess
import re
from urllib.parse import non_hierarchical, urlparse, urlsplit, parse_qs

from ytmusicapi import YTMusic, ytmusic
from cameldl.music_classes import *

from cameldl.DownloadErrorManager import *
from cameldl.DownloadStateManager import *
from cameldl.tools import *
from cameldl.Browsers import *
from cameldl.Settings import *


class CamelDL:
    """This class allows you to search, download and do other stuff with songs/albums.
    It uses spotdl, ytmusicapi, yt-dlp and ffmpeg for a reliable use"""

    _ytmusic = YTMusic()
    downloads : list[DownloadState] = []
    _download_state_manager = DownloadStateManager()

    def __init__(self, max_download_tasks=2):
        self._executor = ThreadPoolExecutor(max_workers=max_download_tasks)
    

    def update_max_download_tasks(self, max_download_tasks : int) -> None:
        self._executor.shutdown(wait=True)
        self._executor = ThreadPoolExecutor(max_workers=max_download_tasks)
        logger.print_debug(f"{Color.YELLOW} CAMELDL: updated max_download_tasks to {max_download_tasks}. {Color.RESET}")


    def make_full_search(self, query : str, limit=20) -> dict[str, list[Song | Album] | None]:
        """Searches albums and songs based on the query, and returns a dict containing
        all the songs and albums it found."""

        results = {}

        results["songs"] = self.make_partial_search(query, "songs", limit)
        results["albums"] = self.make_partial_search(query, "albums", limit)
    
        return results


    def make_partial_search(self, query : str, filter : SearchFilter, limit=20) -> list[Music] | None:
        """Searches either albums or song and returns a list containing the results"""

        search_results = self._ytmusic.search(query, filter=filter, limit=limit)
        search_results = search_results[:limit]

        try:
            return self._music_list_from_search_results(search_results, filter)
        except:
            logger.print_debug(f"{Color.RED} CAMELDL: error searching {limit} {filter} with query \"{query}\". {Color.RESET}")
            return None


    def download(self, music : Music, path : str, create_subfolder=True) -> DownloadState | None:
        """Adds download to the ThreadPoolExecutor."""

        path += "/"
        if create_subfolder:
            path += music.album + "/"
        
        directory = Path(path)
        
        if directory.is_dir():
            logger.print_debug(f"{Color.YELLOW} CAMELDL: path already exists: {path} {Color.RESET}")
            collision = self._handle_possible_path_collision(path, music)

            if collision:
                return None

        path_directory = Path(path)
        path_directory.mkdir(parents=True, exist_ok=True)

        if path_directory.is_dir() and not any(path_directory.iterdir()):
            with open(path + "album_id.txt", "w") as f:
                f.write(music.album_id)

        download_state = DownloadState(None, music=music)
        self._download_state_manager.add_download_state(download_state)
        self.downloads = self._download_state_manager.downloads

        self._executor.submit(self._execute_spotdl, music, path, download_state)

        return download_state

    def _handle_possible_path_collision(self, path : str, music : Music) -> bool:
        """Checks if you different albums collide in the same folder.
        Return a bool indicating if there was a collision."""

        if not Path(path).exists():
            return False

        other_album_id = ""
        list_dir = os.listdir(path)
        if len(list_dir) <= 0:
            return False
        
        if Path(path + "album_id.txt").is_file():
            with open(path + "album_id.txt", "r") as f:
                other_album_id = f.read().strip()
        else:
            audio = ID3(path + list_dir[0])
            audio_txxx_album_id = audio.get("TXXX:AlbumID")
            if not audio_txxx_album_id:
                return False
            
            other_album_id = audio_txxx_album_id.text[0]

        if music.album_id != other_album_id:
            logger.print_debug(f"{Color.YELLOW} CAMELDL: path collision: {path} {Color.RESET}")
            return True
        
        return False
        

    def url_to_music(self, url : str) -> Music | None:
        """Converts a given URL into the corresponding Music object."""

        parsed = urlparse(url)
        params = parse_qs(parsed.query)

        video_id = params.get("v", [None])[0]
        list_id = params.get("list", [None])[0]

        if video_id:
            return self._url_to_song(url, video_id)

        if list_id:
            return self._url_to_album(url, list_id)

        return None

    def _url_to_song(self, song_url : str, video_id : str) -> Music | None:
        """Returns a Song object corresponding to its URL."""

        music = Song(video_id, "Unknown", "Unknown")
        music.url = f"https://music.youtube.com/watch?v={video_id}"

        watch_data = self._ytmusic.get_watch_playlist(videoId=video_id)
        if not watch_data:
            return music

        try:
            music = self._song_from_watch_data(video_id, watch_data)
        except:
            logger.print_debug(f"{Color.RED} CAMELDL: could not get watch data of \"{song_url}\". {Color.RESET}")

        return music

    def _url_to_album(self, album_url : str, list_id : str) -> Music | None:
        """Returns an Album object corresponding to its URL."""

        browse_id = self._ytmusic.get_album_browse_id(list_id)
        if not browse_id:
            return None

        music = Album(browse_id, "Unknown", "Unknown")
        music.url = f"https://music.youtube.com/playlist?list={list_id}"

        album_info = self._ytmusic.get_album(browse_id)

        try:
            music = self._music_list_from_search_results([album_info], filter="albums")[0]
        except:
            logger.print_debug(f"{Color.RED} CAMELDL: could not get watch data of \"{album_url}\". {Color.RESET}")

        return music

    def _song_from_watch_data(self, id : str, watch_data : dict) -> Song | None:
        """Returns a Song object corresponding to ytmusicapi's watch data."""

        tracks = watch_data.get("tracks")
        if not tracks:
            return None
            
        title = ""
        if tracks:
            title = tracks[0].get("title", "")

        artists = []
        for artist in tracks[0].get("artists"):
            artists.append(artist.get("name"))

        song = Song(
            yt_id=id, 
            title=title, 
            album=tracks[0].get("album").get("name"),
            album_cover=tracks[0].get("thumbnail")[0].get("url"), 
            album_id=tracks[0].get("album").get("name").get("id"), 
            artists=artists, 
            track_count=1
        )

        return song


    def _music_list_from_search_results(self, search_results : list, filter : SearchFilter) -> list[Music]:
        """Converts ytmusicapi's search results into a list of Music objects."""

        ids = self.__get_ids(search_results, filter)
        titles = self.__get_titles(search_results)
        albums = self.__get_album_names(search_results, filter)
        albums_ids = self.__get_albums_ids(search_results, filter)
        album_covers = self.__get_album_covers(search_results)
        artists = self.__get_artists(search_results)

        MusicType = Album if filter == "albums" else Song
        return [MusicType(ids[i], titles[i], albums[i], album_covers[i], albums_ids[i], artists[i]) for i in range(len(search_results))] 


    def _execute_spotdl(self, music : Music, path : str, download_state : DownloadState) -> None:
        """Uses subprocess to run spotdl with the url and output to path"""

        args = [
            spotdl,
            music.url,
            "--preload",
            "--bitrate", "disable",
            "--lyrics",
            "--threads", str(settings.get_config("spotdl_threads")),
            "--ffmpeg", ffmpeg
        ]
        
        if os.path.exists(settings.COOKIES_FILE):
            args += ["--cookie-file", str(settings.COOKIES_FILE)]

        args += ["--output", f"{path}{{title}}"]

        process = run_tool(args)

        download_state.process = process

        self._read_spotdl_stdout(download_state, path)


    def _read_spotdl_stdout(self, download_state : DownloadState, path : str) -> None:
        """Reads stdout and handles AudioProviderError if occurs"""

        process = download_state.process
        if not process or not process.stdout:
            return

        handle_error = False
        for line in iter(process.stdout.readline, ""):
            if not line:
                continue
            
            self._read_spotdl_line(line, download_state, path)
            handle_error = self._handle_possible_spotdl_error(line, handle_error, process, path)

        self._download_state_manager.manage_downloads(process, "")
        logger.print_debug(f"{Color.YELLOW} CAMELDL: adding AlbumID metadata: {path}{Color.RESET}")
        self._add_album_id_metadata(path, download_state.music.album_id)
        logger.print_debug(f"{Color.YELLOW} CAMELDL: deleating {path}album_id.txt{Color.RESET}")
        (Path(path) / "album_id.txt").unlink(missing_ok=True)


    def _add_album_id_metadata(self, path : str, album_id : str) -> None:
        """Adds a custom field in the metadata of each song to identify which album it belongs to."""

        folder = Path(path)
        for file in folder.iterdir():
            if not file.is_file() or file.suffix.lower() != ".mp3":
                continue
        
            try:
                audio = ID3(file)
            except ID3NoHeaderError:
                audio = ID3()

            audio.add(TXXX(encoding=3, desc="AlbumID", text=album_id))
            audio.save()

    def _read_spotdl_line(self, line : str, download_state : DownloadState, path : str) -> str:
        """Reads a single line of SpotDL's output.
        Returns the read line"""

        process = download_state.process
        if not process or not process.stdout:
            return ""
        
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

        error_manager = DownloadErrorManager(path, cookies_file=settings.get_config("cookies_file"), browser=settings.get_config("browser"))
        error_manager.handle_audio_provider_error(url)
        return error_manager
    
    
    def __get_ids(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list with all the IDs in search results"""

        id_name = "playlistId" if filter == "albums" else "videoId"
        return [music.get(id_name) for music in search_results]


    def __get_titles(self, search_results) -> list[str]:
        """Returns a list with all the titles in search results"""

        return [music.get("title") for music in search_results]
        

    def __get_album_names(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list with all the album names in search results"""

        if filter == "albums":
            return [re.sub(r'[<>:"/\\|?*]', "", music.get("title")) for music in search_results]
        
        return [re.sub(r'[<>:"/\\|?*]', "", music.get("album").get("name")) for music in search_results]

    def __get_album_covers(self, search_results) -> list[str]:
        """Returns a list with all the album covers' URLs in search results."""

        album_covers = []

        for music in search_results:
            album_covers_list = music.get("thumbnails", [])

            if len(album_covers_list) > 0:
                album_covers.append(album_covers_list[0]["url"])

        return album_covers
    
    def __get_albums_ids(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list of all the album IDs in search results."""

        if filter == "albums":
            return [music.get("browseId", "") for music in search_results]
        
        return [music.get("album", {}).get("id", "") for music in search_results]

    def __get_artists(self, search_results) -> list[list[str]]:
        """Returns a list of all the artist lists in search results."""

        result = []
        artists_lists = [music.get("artists", []) for music in search_results]

        for artists in artists_lists:
            result.append([artist.get("name", "") for artist in artists])

        return result

    def is_any_download_active(self) -> bool:
        result = False
        for download in self.downloads:
            if not download.finished:
                logger.print_debug(f"{Color.YELLOW} CAMELDL: {download.music.title} hasnt finished downloading.{Color.RESET}")
                result = True
        
        return result

    
    def cancel_all_downloads(self) -> None:
        for download in self.downloads:
            download.kill()
