from PySide6.QtCore import QThread
from PySide6.QtWidgets import QFrame, QGridLayout, QMainWindow, QWidget

from core.config import Config
from core.models import ItemInfo, SearchFilter, SearchResult
from core.search import search
from core.tagger import Tagger
from core.ydl import YDL

from .consts import SP_LG
from .sections import DownloadsPanel, ResultsPanel, SearchBar, SelectedBar
from .status import DownloadStatus
from .worker import DownloadWorker, Worker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Pyus")
        self.resize(1100, 800)
        self.setMinimumSize(900, 600)

        # ----- state
        self.config = Config.load()
        self.ydl = YDL(self.config.tmp_dir, self.config.quality, self.config.ffmpeg_dir)
        self.tagger = Tagger(self.config.tmp_dir)
        self.result = SearchResult(items=[])
        self.to_download: list[ItemInfo] = []
        self._workers: set[QThread] = set()
        self._search_id = 0
        self._downloading = False
        self.search_bar = SearchBar()
        self.selected_bar = SelectedBar()
        self.results = ResultsPanel()
        self.downloads = DownloadsPanel()
        self.status = DownloadStatus()
        self._build_layout()
        self._connect()

    def _build_layout(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)
        grid = QGridLayout(root)
        grid.setContentsMargins(SP_LG, SP_LG, SP_LG, SP_LG)
        grid.setHorizontalSpacing(SP_LG)
        grid.setVerticalSpacing(SP_LG)
        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setFrameShadow(QFrame.Sunken)
        grid.addWidget(self.search_bar, 0, 0)
        grid.addWidget(self.selected_bar, 0, 2)
        grid.addWidget(self.results, 1, 0)
        grid.addWidget(self.downloads, 1, 2)
        grid.addWidget(sep, 0, 1, 2, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 0)
        grid.setColumnStretch(2, 1)
        grid.setRowStretch(0, 0)
        grid.setRowStretch(1, 1)
        self.statusBar().setSizeGripEnabled(False)
        self.statusBar().addWidget(self.status, 1)

    def _connect(self) -> None:
        self.search_bar.search_requested.connect(self.on_search)
        self.results.item_clicked.connect(self.on_add)
        self.downloads.item_clicked.connect(self.on_remove)
        self.selected_bar.download_requested.connect(self.on_download)

    def _start(self, worker: QThread) -> None:
        self._workers.add(worker)
        worker.finished.connect(self._on_worker_finished)
        worker.start()

    def _on_worker_finished(self) -> None:
        worker = self.sender()
        if isinstance(worker, QThread):
            worker.wait()
            self._workers.discard(worker)

    def closeEvent(self, event) -> None:
        for w in list(self._workers):
            w.requestInterruption()
        for w in list(self._workers):
            w.wait()
        super().closeEvent(event)

    def on_search(self, query: str, filter: SearchFilter) -> None:
        self._search_id += 1
        w = Worker(search, query, filter)
        w.request_id = self._search_id
        w.done.connect(self._on_search_done)
        w.failed.connect(self._on_search_failed)
        self._start(w)

    def _is_stale(self) -> bool:
        w = self.sender()
        return getattr(w, "request_id", None) != self._search_id

    def _on_search_done(self, res: SearchResult) -> None:
        if self._is_stale():
            return
        self.result = res
        self.results.set_items(res.items)

    def _on_search_failed(self, msg: str) -> None:
        if self._is_stale():
            return
        print(f"[search error]: {msg}")

    def on_add(self, item: ItemInfo) -> None:
        print(f"[on_add]: {item}")
        if item not in self.to_download:
            self.to_download.append(item)
            self.refresh_downloads()

    def on_remove(self, item: ItemInfo) -> None:
        print(f"[on_remove]: {item}")
        if item in self.to_download:
            self.to_download.remove(item)
            self.refresh_downloads()

    def refresh_downloads(self) -> None:
        self.downloads.set_items(self.to_download)
        self.selected_bar.set_count(len(self.to_download))

    def on_download(self) -> None:
        print("[on_download]: ")
        if self._downloading or not self.to_download:
            return
        self._downloading = True
        self.selected_bar.set_busy(True)
        self.status.set_progress(0, "Starting…")
        w = DownloadWorker(
            list(self.to_download), self.ydl, self.tagger, self.config.music_dir
        )
        w.progress.connect(self.status.set_progress)
        w.item_done.connect(self._on_item_done)
        w.completed.connect(self._on_download_completed)
        self._start(w)

    def _on_item_done(self, item: ItemInfo, ok: bool) -> None:
        if ok and item in self.to_download:
            self.to_download.remove(item)
            self.refresh_downloads()

    def _on_download_completed(self, n_ok: int, n_fail: int) -> None:
        self._downloading = False
        self.selected_bar.set_busy(False)
        if n_fail:
            self.status.set_done(f"Finished: {n_ok} ok, {n_fail} failed")
        else:
            self.status.set_done(f"Finished: {n_ok} downloaded")
