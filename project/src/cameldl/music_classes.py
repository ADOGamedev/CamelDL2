from typing import Literal

SearchFilter = Literal[
    "songs",
    "albums"
]


class Music:
    url = ""
    
    def __init__(self, id="", title="", album="",  album_cover="", album_id="", artists=[], track_count=1) -> None:
        self.id = id
        self.title = title
        self.album = album
        self.album_cover = album_cover
        self.album_id = album_id
        self.artists = artists
        self.track_count = track_count

class Song(Music):
    def __init__(self, yt_id="", title="", album="",  album_cover="", album_id="", artists=[], track_count=1) -> None:
        super().__init__(yt_id, title, album, album_cover, album_id, artists, track_count)
        self.url = f"https://music.youtube.com/watch?v={self.id}"


class Album(Music):
    def __init__(self, yt_id="", title="", album="",  album_cover="", album_id="", artists=[], track_count=0) -> None:
        super().__init__(yt_id, title, album, album_cover, album_id, artists, track_count)
        self.url = f"https://music.youtube.com/playlist?list={self.id}"
