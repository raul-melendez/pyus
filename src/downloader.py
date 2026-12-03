from collections.abc import Callable
from pathlib import Path

from yt_dlp import YoutubeDL

from models import Track

ProgressCallback = Callable[[dict], None]


class Downloader:
    def __init__(self, output_dir: Path, dl_quality: str, id_history: str):
        self.output_dir = output_dir
        self.dl_quality = dl_quality
        self.id_history = output_dir / id_history
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.id_history.touch(exist_ok=True)

    def download(
        self,
        track: Track,
        progress_hook: ProgressCallback | None = None,
    ) -> bool:
        track.output_file = self.output_dir / track.output_file
        opts = {
            "format": "bestaudio/best",
            "outtmpl": str(track.output_file.with_suffix("")).replace("%", "%%")
            + ".%(ext)s",
            "quiet": True,
            "no_warnings": True,
            "progress_hooks": [progress_hook] if progress_hook else [],
            "postprocessors": [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "opus",
                    "preferredquality": self.dl_quality,
                }
            ],
            "postprocessor_args": {
                "extractaudio": ["-map_metadata", "-1", "-map_chapters", "-1"]
            },
        }
        try:
            with YoutubeDL(opts) as ydl:
                ydl.download([track.url])
            self._save(track.url_id)
            return True
        except Exception:  # noqa: BLE001
            return False

    def exists(self, track: Track) -> bool:
        ids = self.id_history.read_text().splitlines()
        return track.url_id in ids

    def _save(self, url_id: str) -> None:
        with self.id_history.open("a", encoding="utf-8") as f:
            f.write(f"{url_id}\n")
