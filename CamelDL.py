from enum import Enum
import subprocess
from typing import Any, Literal
import threading

from ytmusicapi import YTMusic


SearchFilter = Literal[
    "songs",
    "albums"
]


class Music:
    id = ""
    url = ""
    title = ""

    def __init__(self, id="", title="") -> None:
        self.id = id
        self.title = title

class Song(Music):
    def __init__(self, yt_id="", title="") -> None:
        super().__init__(yt_id, title)
        self.url = f"https://music.youtube.com/watch?v={self.id}"

class Album(Music):
    def __init__(self, yt_id="", title="") -> None:
        super().__init__(yt_id, title)
        self.url = f"https://music.youtube.com/playlist?list={self.id}"


class CamelDL:
    """This class allows you to search, download and do other stuff with the ultimate goal 
    of creating CamelDL app, for downloading any song consistently."""

    ytmusic = YTMusic()

    def __init__(self):
        ...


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

        search_results = self.ytmusic.search(query, filter=filter, limit=limit)

        ids = self.__get_ids(search_results, filter)
        titles = self.__get_titles(search_results)

        MusicType = Album if filter == "albums" else Song
        return [MusicType(ids[i], titles[i]) for i in range(len(search_results))] 


    def download_url(self, url : str, path : str) -> None:
        """Creates a separate thread downloading the specified url"""
        
        thread = threading.Thread(target=self.__execute_spotdl, args=(url, path))
        thread.run()


    def __execute_spotdl(self, url : str, path : str) -> None:
        """Uses subprocess to run spotdl with the url and output to path"""

        subprocess.run([
            "spotdl", url,
            "--output", path + "/{album}/{title}"
        ])


    def __get_ids(self, search_results, filter : SearchFilter) -> list[str]:
        """Returns a list with all the IDs in search results"""

        id_name = "playlistId" if filter == "albums" else "videoId"
        return [music[id_name] for music in search_results]


    def __get_titles(self, search_results) -> list[str]:
        """Returns a list with all the titles in search results"""

        return [music["title"] for music in search_results]
        

