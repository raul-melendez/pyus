import base64
from io import BytesIO
from pathlib import Path

import requests
from mutagen.flac import Picture
from mutagen.oggopus import OggOpus
from PIL import Image

from track import TrackInfo


def _cover(url: str) -> str:
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    img = Image.open(BytesIO(response.content))
    width, height = img.size
    size = min(width, height)
    x = (width - size) // 2
    y = (height - size) // 2
    img = img.crop((x, y, x + size, y + size)).convert("RGB")
    output = BytesIO()
    img.save(output, format="JPEG", quality=90, optimize=True)
    pic = Picture()
    pic.data = output.getvalue()
    pic.type = 3
    pic.mime = "image/jpeg"
    pic.desc = "Cover"
    pic.width = size
    pic.height = size
    pic.depth = 24
    return base64.b64encode(pic.write()).decode("ascii")


def tag(track: TrackInfo) -> None:
    audio = OggOpus(track.output_file)
    fields = {
        "title": track.title,
        "artist": track.artists,
        "album": track.album,
        "date": track.date,
    }
    img_str = _cover(track.thumbnail_url)
    for key, value in fields.items():
        if value is None:
            continue
        audio[key] = value if isinstance(value, list) else [str(value)]
    if img_str is not None:
        audio["metadata_block_picture"] = [img_str]
    audio.save()


def urls_from_txt(txt: Path) -> list[str]:
    return txt.read_text().splitlines()
