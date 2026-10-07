from typing import Literal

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
