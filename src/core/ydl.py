import re
from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

from .models import Track

ProgressCallback = Callable[[dict], None]


class YDL:
    def __init__(
        self, tmp_dir: Path, quality: str = "256", ffmpeg_dir: Path | None = None
    ) -> None:
        self.tmp_dir = tmp_dir
        self.out_dir = tmp_dir / "in_progress"
        self.quality = quality
        self.ffmpeg = ffmpeg_dir
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def fetch_track(self, url: str) -> Track | None:
        opts = {**self._base_opts(), "skip_download": True}
        try:
            with YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
        except DownloadError:
            return None
        if not info:
            return None
        title = info.get("track") or info.get("title")
        album = info.get("album")
        return Track(
            out_file=Path(f"{self._sanitize(f'{album} - {title}')}.opus"),
            url=url,
            url_id=info.get("id"),
            title=title,
            artists=self._parse_artist(info.get("artist") or info.get("uploader")),
            album=album,
            date=self._parse_date(info.get("release_date")),
            thumbnail_url=info.get("thumbnail"),
        )

    def download(
        self, track: Track, progress_hook: ProgressCallback | None = None
    ) -> bool:
        target = self.out_dir / track.out_file
        opts = {
            **self._base_opts(),
            "format": "bestaudio/best",
            "outtmpl": str(target.with_suffix("")).replace("%", "%%") + ".%(ext)s",
            "progress_hooks": [progress_hook] if progress_hook else [],
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "opus",
                    "preferredquality": self.quality,
                }
            ],
            "postprocessor_args": {
                "extractaudio": ["-map_metadata", "-1", "-map_chapters", "-1"]
            },
        }
        try:
            with YoutubeDL(opts) as ydl:
                ydl.download([track.url])
        except DownloadError:
            return False
        track.out_file = self.out_dir / track.out_file
        return True

    def _base_opts(self) -> dict:
        return (
            {
                "quiet": True,
                "no_warnings": True,
                "ffmpeg_location": str(self.ffmpeg),
            }
            if self.ffmpeg
            else {
                "quiet": True,
                "no_warnings": True,
            }
        )

    @staticmethod
    def _parse_artist(value: str | None) -> list[str]:
        if not value:
            return []
        names = (a.strip() for a in value.split(","))
        return list(dict.fromkeys(a for a in names if a))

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
