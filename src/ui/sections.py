"""
┌───────────────┬───────────────┐
│ SearchBar     │ SelectedBar   │
├───────────────┼───────────────┤
│ ResultsPanel  │ DownloadsPanel│
└───────────────┴───────────────┘
"""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QWidget,
)

from core.models import SearchFilter

from .consts import SP_MD
from .item_list import ItemList


class SearchBar(QWidget):
    search_requested = Signal(str, object)

    FILTERS: list[tuple[str, SearchFilter]] = [  # noqa: RUF012
        ("Song", SearchFilter.SONGS),
        ("Video", SearchFilter.VIDEOS),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.entry = QLineEdit()
        self.filter_box = QComboBox()
        for label, _ in self.FILTERS:
            self.filter_box.addItem(label)
        self.button = QPushButton("Search")

        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(SP_MD)
        row.addWidget(self.entry, 1)
        row.addWidget(self.filter_box)
        row.addWidget(self.button)

        self.entry.returnPressed.connect(self._emit)
        self.button.clicked.connect(self._emit)

    def current_filter(self) -> SearchFilter:
        # Por índice (no con currentData) para no depender de cómo Qt
        # convierte el enum a QVariant.
        return self.FILTERS[self.filter_box.currentIndex()][1]

    def _emit(self) -> None:
        query = self.entry.text().strip()
        if query:
            self.search_requested.emit(query, self.current_filter())

    def set_busy(self, busy: bool) -> None:
        self.button.setEnabled(not busy)


class SelectedBar(QWidget):
    download_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.label = QLabel("Selected: 0")
        self.button = QPushButton("Download")
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(self.label)
        row.addStretch(1)
        row.addWidget(self.button)
        self.button.clicked.connect(self.download_requested)

    def set_count(self, n: int) -> None:
        self.label.setText(f"Selected: {n}")

    def set_busy(self, busy: bool) -> None:
        self.button.setEnabled(not busy)


class ResultsPanel(ItemList):
    def __init__(self, parent=None):
        super().__init__("plus", parent)


class DownloadsPanel(ItemList):
    def __init__(self, parent=None):
        super().__init__("cross", parent)
