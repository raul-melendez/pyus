from dataclasses import dataclass
from enum import Enum
from pathlib import Path


@dataclass
class Track:
    out_file: Path
    url: str
    url_id: str
    title: str
    artists: list[str]
    album: str
    date: str | None
    thumbnail_url: str


class SearchFilter(str, Enum):
    SONGS = "songs"
    VIDEOS = "videos"


@dataclass
class ItemInfo:
    type: str
    index: int
    url: str
    title: str
    artists: list[str]
    album: str | None = None


@dataclass
class SearchResult:
    items: list[ItemInfo]
