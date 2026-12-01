from ytmusicapi import YTMusic

from models import ItemInfo, SearchFilter, SearchResult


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
