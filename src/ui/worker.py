from pathlib import Path

from PySide6.QtCore import QThread, Signal

from core import finish
from core.models import ItemInfo
from core.tagger import Tagger
from core.ydl import YDL


class Worker(QThread):
    done = Signal(object)
    failed = Signal(str)

    def __init__(self, fn, *args):
        super().__init__()
        self._fn = fn
        self._args = args

    def run(self) -> None:
        try:
            self.done.emit(self._fn(*self._args))
        except Exception as e:  # noqa: BLE001
            self.failed.emit(str(e))


class DownloadWorker(QThread):
    progress = Signal(int, str)  # ----- %, str
    item_done = Signal(object, bool)  # ----- item, ok
    completed = Signal(int, int)  # ----- n_ok, n_fail

    def __init__(
        self, items: list[ItemInfo], ydl: YDL, tagger: Tagger, music_dir: Path
    ) -> None:
        super().__init__()
        self._items = items
        self._ydl = ydl
        self._tagger = tagger
        self._music_dir = music_dir
        self._i = 0
        self._n = len(items)
        self._title = ""
        self._last: tuple[int, str] | None = None
        self._music_dir.mkdir(exist_ok=True)

    def run(self) -> None:
        ok_count = 0
        for i, item in enumerate(self._items):
            self._i, self._title = i, item.title
            try:
                ok = self._process(item)
            except Exception as e:  # noqa: BLE001
                print(f"[download error] {item.title}: {e}")
                ok = False
            ok_count += ok
            self.item_done.emit(item, ok)
        self.completed.emit(ok_count, self._n - ok_count)

    def _process(self, item: ItemInfo) -> bool:
        self._report(0.0, "Fetching info")
        track = self._ydl.fetch_track(item.url)
        if track is None:
            print(f"[fetch failed] {item.title}")
            return False

        self._report(0.05, "Downloading")
        if not self._ydl.download(track, self._on_ydl_progress):
            print(f"[download failed] {item.title}")
            return False

        self._report(0.85, "Tagging")
        if not self._tagger.tag(track):
            print(f"[tag failed] {item.title}")
            return False

        self._report(0.92, "Saving")
        if not finish(track.out_file, self._music_dir):
            print(f"[finish failed] {item.title}")
            return False

        self._report(1.0, "Done")
        return True

    def _on_ydl_progress(self, d: dict) -> None:
        status = d.get("status")
        if status == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            if total:
                frac = min(d.get("downloaded_bytes", 0) / total, 1.0)
                self._report(0.05 + 0.75 * frac, "Downloading")
        elif status == "finished":
            self._report(0.80, "Converting")

    def _report(self, frac: float, stage: str) -> None:
        pct = int((self._i + frac) / self._n * 100)
        key = (pct, stage)
        if key == self._last:
            return
        self._last = key
        text = f"[{self._i + 1}/{self._n}] {self._title} — {stage}"
        self.progress.emit(pct, text)
