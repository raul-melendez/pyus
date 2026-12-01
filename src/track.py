from dataclasses import dataclass
from pathlib import Path


@dataclass
class TrackInfo:
    output_file: Path
    url: str
    url_id: str
    title: str
    artists: list[str]
    album: str
    date: str | None
    thumbnail_url: str
