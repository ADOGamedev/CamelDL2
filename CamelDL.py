from typing import Any
import subprocess

import ytmusicapi

class Song:
    ...


class Album:
    ...


class CamelDL:
    """This class allows you to search, download and do other stuff with the ultimate goal 
    of creating CamelDL app, for downloading any song consistently."""

    def __init__(self):
        ...

    def make_full_search(self, query : str, limit=20) -> dict[str, list[Song | Album]]:
        """Searches albums and songs based on the query, and returns a dict containing
        all the songs and albums it found."""
        ...
