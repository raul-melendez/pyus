import base64
from io import BytesIO
from pathlib import Path

import requests
from mutagen.flac import Picture
from mutagen.oggopus import OggOpus
from PIL import Image

from .models import Track

CoverSource = str | Path  # ----- url or local path


class Tagger:
    def __init__(self, tmp_dir: Path = Path("tmp")) -> None:
        self.tmp_dir = tmp_dir
        self.out_dir = tmp_dir / "done"
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def tag(
        self,
        track: Track,
        cover: CoverSource | None = None,
        crop: bool = True,
    ) -> bool:
        try:
            self._write_tags(track, cover, crop)
            track.out_file = self._move(track.out_file)
        except Exception:  # noqa: BLE001
            return False
        return True

    def _write_tags(self, track: Track, cover: CoverSource | None, crop: bool) -> None:
        audio = OggOpus(track.out_file)
        fields = {
            "title": track.title,
            "artist": track.artists,
            "album": track.album,
            "date": track.date,
        }
        for key, value in fields.items():
            if value is None:
                continue
            audio[key] = value if isinstance(value, list) else [str(value)]
        cover = cover or track.thumbnail_url
        if cover:
            audio["metadata_block_picture"] = [self._build_cover(cover, crop)]
        audio.save()

    def _move(self, file: Path) -> Path:
        destination = self.out_dir / file.name
        file.rename(destination)
        return destination

    def _build_cover(self, source: CoverSource, crop: bool) -> str:
        img = self._load_image(source)
        if crop:
            img = self._square_crop(img)
        return self._encode_cover(img)

    @staticmethod
    def _load_image(source: CoverSource) -> Image.Image:
        if isinstance(source, str) and source.startswith(("http://", "https://")):
            response = requests.get(source, timeout=15)
            response.raise_for_status()
            return Image.open(BytesIO(response.content))
        return Image.open(Path(source))

    @staticmethod
    def _square_crop(img: Image.Image) -> Image.Image:
        width, height = img.size
        size = min(width, height)
        x = (width - size) // 2
        y = (height - size) // 2
        return img.crop((x, y, x + size, y + size))

    @staticmethod
    def _encode_cover(img: Image.Image) -> str:
        img = img.convert("RGB")
        output = BytesIO()
        img.save(output, format="JPEG", quality=90, optimize=True)
        pic = Picture()
        pic.data = output.getvalue()
        pic.type = 3  # ----- front cover
        pic.mime = "image/jpeg"
        pic.desc = "Cover"
        pic.width, pic.height = img.size
        pic.depth = 24
        return base64.b64encode(pic.write()).decode("ascii")
