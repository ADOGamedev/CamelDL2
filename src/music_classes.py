from typing import Literal

SearchFilter = Literal[
    "songs",
    "albums"
]


class Music:
    id = ""
    url = ""
    title = ""
    album  = ""

    def __init__(self, id="", title="", album="") -> None:
        self.id = id
        self.title = title
        self.album = album

class Song(Music):
    def __init__(self, yt_id="", title="", album="") -> None:
        super().__init__(yt_id, title, album)
        self.url = f"https://music.youtube.com/watch?v={self.id}"


class Album(Music):
    def __init__(self, yt_id="", title="", album="") -> None:
        super().__init__(yt_id, title, album)
        self.url = f"https://music.youtube.com/playlist?list={self.id}"
