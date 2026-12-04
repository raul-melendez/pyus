from ytmusicapi import YTMusic

from .models import ItemInfo, SearchFilter, SearchResult


def search(
    query: str, search_filter: SearchFilter = SearchFilter.SONGS
) -> SearchResult | None:
    if not query:
        return None
    results = YTMusic().search(query, search_filter.value, limit=10)
    items = [
        ItemInfo(
            type=r["resultType"],
            index=i,
            url=_parse_url(r["videoId"]),
            title=r["title"],
            artists=[a["name"] for a in r.get("artists") or []],
            album=(r.get("album") or {}).get("name"),
        )
        for i, r in enumerate(results)
        if r["resultType"] in ("song", "video")
    ]
    return SearchResult(items=items)


def _parse_url(video_id: str) -> str:
    return f"https://music.youtube.com/watch?v={video_id}"
