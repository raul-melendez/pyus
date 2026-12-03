# search.py
from pathlib import Path

from ytmusicapi import YTMusic

from models import ItemInfo, SearchFilter, SearchResult


def search(
    query: str,
    search_filter: SearchFilter = SearchFilter.SONGS,
) -> SearchResult:
    results = YTMusic().search(query, search_filter.value, limit=10)
    items = [
        ItemInfo(
            type=r["resultType"],
            url=_parse_url(r["videoId"]),
            title=r["title"],
            artists=[a["name"] for a in r.get("artists") or []],
            album=(r.get("album") or {}).get("name"),
        )
        for r in results
        if r["resultType"] in ("song", "video")
    ]
    return SearchResult(items=items)


def _parse_url(video_id: str) -> str:
    return f"https://music.youtube.com/watch?v={video_id}"


def urls_from_txt(txt: Path) -> list[str]:
    return [line.strip() for line in txt.read_text().splitlines() if line.strip()]


def show_search_results(search_result: SearchResult) -> None:
    for i, item in enumerate(search_result.items, start=1):
        print(f"{i}. {item.title} - {', '.join(item.artists)}")


def select_result(i: int, search_result: SearchResult) -> str:
    return search_result.items[i - 1].url
