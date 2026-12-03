import re
from datetime import datetime
from pathlib import Path

from yt_dlp import YoutubeDL

from models import Track


class Fetcher:
    def fetch(self, url: str) -> Track | str:
        opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
        }
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
        if info:
            title = info.get("track") or info.get("title")
            album = info.get("album")
            return Track(
                output_file=Path(f"{self._sanitize(f'{album} - {title}')}.opus"),
                url=url,
                url_id=info.get("id"),
                title=title,
                artists=self._parse_artist(info.get("artist")),
                album=album,
                date=self._parse_date(info.get("release_date")),
                thumbnail_url=info.get("thumbnail"),
            )
        return url  # ----- if it fails

    @staticmethod
    def _parse_artist(value: str) -> list[str]:
        names = (a.strip() for a in value.split(","))
        return list(dict.fromkeys(a for a in names))  # ----- removes duplicates

    @staticmethod
    def _parse_date(value: str | None) -> str | None:
        if not value:
            return None
        if len(value) == 8 and value.isdigit():
            return datetime.strptime(value, "%Y%m%d").strftime("%Y-%m-%d")
        return value

    @staticmethod
    def _sanitize(name: str) -> str:
        name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
        return name.strip(". ")
