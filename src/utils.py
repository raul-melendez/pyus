import base64
from io import BytesIO
from pathlib import Path

import requests
from mutagen.flac import Picture
from mutagen.oggopus import OggOpus
from PIL import Image
from ytmusicapi import YTMusic

from models import ItemInfo, SearchFilter, SearchResult, Track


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


def tag(track: Track) -> None:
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


def search(
    query: str,
    filter: SearchFilter = SearchFilter.SONGS,
) -> SearchResult:
    ytmusic = YTMusic()
    results = ytmusic.search(query, filter.value)
    items = []
    for result in results:
        if result["resultType"] not in ["song", "video"]:
            continue

        items.append(
            ItemInfo(
                type=result["resultType"],
                url=_parse_url(result["videoId"]),
                title=result["title"],
                artists=[artist["name"] for artist in result.get("artists", [])],
                album=result.get("album", {}).get("name")
                if result.get("album")
                else None,
            )
        )
    return SearchResult(items=items)


def _parse_url(video_id: str) -> str:
    return f"https://music.youtube.com/watch?v={video_id}"


def show_search_results(search_result: SearchResult) -> None:
    for i, item in enumerate(search_result.items):
        print(f"{i + 1}. {item.title} - {item.artists}")


def select_result(i: int, search_result: SearchResult) -> str:
    return search_result.items[i - 1].url
